#!/usr/bin/env python3
"""Public front of the L402 demo. Standard library only.

  client --> edge (this file) --> Aperture (checks payment) --> api.py

What the edge does:
  * Serves the landing page and its scripts.
  * Passes /v1/* to Aperture. Aperture alone decides whether a request is paid.
  * Makes each paid token single-use, so 10 sats buys one answer. A token that
    was already used is passed on without credentials, and Aperture answers
    with a fresh 402 and a new invoice.
  * Fails closed: if Aperture is unreachable or answers 5xx, the client gets
    503. If Aperture ever answers 2xx to a request that carried no token, the
    edge refuses to pass the data on (503), because that means Aperture is
    misconfigured.
  * GET /l402/invoice/<payment hash>: the invoice's state, read from LND with
    the invoice (receive-only) macaroon. It shows the preimage only once the
    invoice is SETTLED, so a phone wallet user's browser can finish the request.

The edge can make a request less authorized (it can strip a token), never more.

Settings (environment variables):
  L402_EDGE_ADDR, L402_EDGE_PORT    listen address (default 127.0.0.1:8402)
  L402_APERTURE_URL                 Aperture's address (default http://127.0.0.1:8700)
  L402_DB_FILE                      SQLite file of spent tokens (default run/edge.sqlite)
  L402_PRICE_SAT, L402_NETWORK, L402_PUBLIC_URL   shown on the landing page
  L402_LND_REST_URL                 LND REST address for invoice lookups (default https://localhost:8081)
  L402_LND_TLS_CERT                 LND TLS certificate
  L402_LND_INVOICE_MACAROON         LND invoice macaroon (receive-only)
  L402_INVOICE_MEMO                 only invoices with this memo are shown (default L402, Aperture's memo)
"""

import base64
import hashlib
import http.client
import json
import os
import re
import sqlite3
import ssl
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(HERE, "web")

# Only this token format is accepted. Anything else is dropped, and Aperture answers 402.
TOKEN_RE = re.compile(r"(?:L402|LSAT) ([A-Za-z0-9+/_=-]{20,8192}):([0-9a-f]{64})")
HASH_RE = re.compile(r"[0-9a-f]{64}")

# Request headers passed on to Aperture. Everything else (Macaroon, Grpc-Metadata-Macaroon,
# cookies, X-Upstream-Key...) is dropped.
FORWARD_REQUEST_HEADERS = ("Accept", "User-Agent")
# Response headers passed back to the client.
FORWARD_RESPONSE_HEADERS = (
    "Content-Type",
    "WWW-Authenticate",
    "Cache-Control",
    "Retry-After",
    "Access-Control-Allow-Origin",
    "Access-Control-Allow-Headers",
    "Access-Control-Allow-Methods",
    "Access-Control-Expose-Headers",
)

STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/qr.js": ("qr.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
}


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(msg):
    sys.stderr.write(f"[edge] {utc_now()} {msg}\n")
    sys.stderr.flush()


class TokenStore:
    """Remembers which payments were already used. Survives restarts (SQLite)."""

    def __init__(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS spent (payment_hash TEXT PRIMARY KEY, spent_at TEXT NOT NULL)")
        self.db.commit()
        self.lock = threading.Lock()
        self.in_flight = set()

    def claim(self, payment_hash):
        """True if this token may be used now. Blocks reuse and concurrent use."""
        with self.lock:
            if payment_hash in self.in_flight:
                return False
            if self.db.execute("SELECT 1 FROM spent WHERE payment_hash = ?", (payment_hash,)).fetchone():
                return False
            self.in_flight.add(payment_hash)
            return True

    def spend(self, payment_hash):
        with self.lock:
            self.db.execute("INSERT OR IGNORE INTO spent VALUES (?, ?)", (payment_hash, utc_now()))
            self.db.commit()
            self.in_flight.discard(payment_hash)

    def release(self, payment_hash):
        with self.lock:
            self.in_flight.discard(payment_hash)


class Lnd:
    """Reads invoices from LND over REST with the invoice macaroon. Never pays."""

    def __init__(self, rest_url, cert_path, macaroon_path):
        self.rest_url = rest_url.rstrip("/")
        self.ctx = ssl.create_default_context(cafile=cert_path)
        with open(macaroon_path, "rb") as f:
            self.macaroon_hex = f.read().hex()

    def lookup_invoice(self, payment_hash_hex):
        """The invoice as LND returns it, or None if LND does not know it. Raises OSError if LND is down."""
        req = urllib.request.Request(
            f"{self.rest_url}/v1/invoice/{payment_hash_hex}",
            headers={"Grpc-Metadata-macaroon": self.macaroon_hex},
        )
        try:
            with urllib.request.urlopen(req, timeout=5, context=self.ctx) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            if exc.code == 404 or (exc.code == 500 and b"unable to locate invoice" in exc.read()):
                return None
            raise OSError(f"LND answered {exc.code}") from exc


class Handler(BaseHTTPRequestHandler):
    server_version = "l402-demo-edge"
    sys_version = ""

    def log_message(self, fmt, *args):
        log(f"{self.address_string()} {fmt % args}")

    # ---- small helpers -------------------------------------------------

    def send_body(self, status, body, content_type, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for k, v in SECURITY_HEADERS.items():
            self.send_header(k, v)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, status, obj, extra=None):
        headers = {"Cache-Control": "no-store"}
        headers.update(extra or {})
        self.send_body(status, json.dumps(obj, indent=2).encode() + b"\n", "application/json", headers)

    def unavailable(self, reason):
        log(f"503: {reason}")
        self.send_json(
            503,
            {"error": "service unavailable", "reason": reason, "retry_after_seconds": 10},
            {"Retry-After": "10"},
        )

    # ---- routes --------------------------------------------------------

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path.startswith("/v1/"):
            return self.proxy_to_aperture()
        if path == "/healthz":
            return self.send_json(200, {"ok": True})
        if path == "/config.json":
            cfg = self.server.cfg
            return self.send_json(200, {k: cfg[k] for k in ("price_sat", "network", "public_url")})
        if path.startswith("/l402/invoice/"):
            return self.invoice_status(path[len("/l402/invoice/"):])
        if path in STATIC_FILES:
            name, ctype = STATIC_FILES[path]
            with open(os.path.join(WEB_DIR, name), "rb") as f:
                return self.send_body(200, f.read(), ctype, {"Cache-Control": "no-cache"})
        return self.send_json(404, {"error": "not found"})

    def do_OPTIONS(self):
        if urllib.parse.urlsplit(self.path).path.startswith("/v1/"):
            return self.proxy_to_aperture()
        return self.send_json(404, {"error": "not found"})

    def proxy_to_aperture(self):
        store = self.server.tokens
        headers = {k: self.headers[k] for k in FORWARD_REQUEST_HEADERS if self.headers.get(k)}
        headers["X-Forwarded-For"] = self.client_address[0]

        payment_hash = None
        token_note = "none"
        auth_values = self.headers.get_all("Authorization") or []
        if len(auth_values) == 1:
            m = TOKEN_RE.fullmatch(auth_values[0].strip())
            if m:
                candidate = hashlib.sha256(bytes.fromhex(m.group(2))).hexdigest()
                if store.claim(candidate):
                    payment_hash = candidate
                    headers["Authorization"] = auth_values[0].strip()
                    token_note = "presented"
                else:
                    token_note = "spent"
            else:
                token_note = "malformed"
        elif len(auth_values) > 1:
            token_note = "malformed"

        try:
            url = self.server.cfg["aperture"]
            conn_cls = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
            conn = conn_cls(url.hostname, url.port, timeout=15)
            conn.request(self.command, self.path, headers=headers)
            resp = conn.getresponse()
            body = resp.read(1_048_576)
            conn.close()
        except (OSError, http.client.HTTPException) as exc:
            if payment_hash:
                store.release(payment_hash)
            return self.unavailable(f"payment gateway unreachable ({exc.__class__.__name__})")

        status = resp.status
        if status >= 500:
            if payment_hash:
                store.release(payment_hash)  # the paid token stays usable for a retry
            return self.unavailable(f"payment gateway answered {status}")

        if 200 <= status < 300 and self.command == "GET":
            if payment_hash is None:
                # Aperture let an unpaid request through. Never pass that data on.
                return self.unavailable("gateway served a request without a payment token; refusing (check Aperture's price and auth settings)")
            store.spend(payment_hash)
            token_note = "used"
        elif payment_hash:
            store.release(payment_hash)

        out = {}
        for name in FORWARD_RESPONSE_HEADERS:
            values = resp.headers.get_all(name) or []
            if values:
                out[name] = values
        if token_note == "spent":
            out["X-L402-Token"] = ["already used: pay the new invoice"]
        log(f"/v1 {status} token={token_note}" + (f" hash={payment_hash[:12]}" if payment_hash else ""))

        self.send_response(status)
        for name, values in out.items():
            for v in values:
                self.send_header(name, v)
        for k, v in SECURITY_HEADERS.items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def invoice_status(self, payment_hash):
        if not HASH_RE.fullmatch(payment_hash):
            return self.send_json(400, {"error": "payment hash must be 64 lowercase hex characters"})
        lnd = self.server.lnd
        if lnd is None:
            return self.unavailable("invoice lookups are not configured")
        try:
            inv = lnd.lookup_invoice(payment_hash)
        except (OSError, ValueError) as exc:
            return self.unavailable(f"Lightning node unreachable ({exc.__class__.__name__})")
        if inv is None or inv.get("memo") != self.server.cfg["memo"]:
            return self.send_json(404, {"error": "unknown invoice"})
        answer = {"payment_hash": payment_hash, "state": inv.get("state"), "amount_sat": int(inv.get("value", "0"))}
        # Only a settled invoice shows its preimage: by then it is paid for.
        if inv.get("state") == "SETTLED" and inv.get("r_preimage"):
            answer["preimage"] = base64.b64decode(inv["r_preimage"]).hex()
        return self.send_json(200, answer)


def main():
    aperture = urllib.parse.urlsplit(os.environ.get("L402_APERTURE_URL", "http://127.0.0.1:8700"))
    if aperture.scheme not in ("http", "https") or not aperture.hostname:
        sys.exit("L402_APERTURE_URL must be http(s)://host:port")
    port = int(os.environ.get("L402_EDGE_PORT", "8402"))
    addr = os.environ.get("L402_EDGE_ADDR", "127.0.0.1")
    cfg = {
        "aperture": aperture,
        "price_sat": int(os.environ.get("L402_PRICE_SAT", "10")),
        "network": os.environ.get("L402_NETWORK", "regtest"),
        "public_url": os.environ.get("L402_PUBLIC_URL", f"http://localhost:{port}"),
        "memo": os.environ.get("L402_INVOICE_MEMO", "L402"),
    }

    lnd = None
    cert = os.environ.get("L402_LND_TLS_CERT", "")
    mac = os.environ.get("L402_LND_INVOICE_MACAROON", "")
    if cert and mac:
        try:
            lnd = Lnd(os.environ.get("L402_LND_REST_URL", "https://localhost:8081"), cert, mac)
        except (OSError, ssl.SSLError) as exc:
            sys.exit(f"cannot load LND credentials: {exc}")
    else:
        log("no LND credentials: /l402/invoice/ lookups are off")

    server = ThreadingHTTPServer((addr, port), Handler)
    server.daemon_threads = True
    server.cfg = cfg
    server.lnd = lnd
    server.tokens = TokenStore(os.environ.get("L402_DB_FILE", os.path.join(HERE, "run", "edge.sqlite")))
    log(f"listening on {addr}:{port}, gateway {aperture.geturl()}, network={cfg['network']}, price={cfg['price_sat']} sat")
    server.serve_forever()


if __name__ == "__main__":
    main()
