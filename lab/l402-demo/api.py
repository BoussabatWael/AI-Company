#!/usr/bin/env python3
"""Demo API behind Aperture: GET /v1/fees returns on-chain fee estimates.

Standard library only. It answers only requests that carry the upstream key
Aperture adds, so a caller who skips Aperture (and the payment) gets 403.

Settings (environment variables):
  L402_MODE            regtest (fixed sample, default) or public (public mempool API)
  L402_API_ADDR        listen address (default 127.0.0.1)
  L402_API_PORT        listen port (default 8401)
  L402_UPSTREAM_KEY_FILE  file holding the key Aperture sends in X-Upstream-Key
  L402_FEES_URL        public mode: fee source (default mempool.space recommended fees)
  L402_CACHE_SECONDS   public mode: cache lifetime (default 60)
  L402_STALE_SECONDS   public mode: how long a stale value may be served if the source fails (default 600)
"""

import hmac
import json
import os
import sys
import threading
import time
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FEE_KEYS = ("fastestFee", "halfHourFee", "hourFee", "economyFee", "minimumFee")

# Regtest has no fee market, so regtest mode serves this fixed sample.
REGTEST_FIXTURE = {
    "fastestFee": 12,
    "halfHourFee": 8,
    "hourFee": 5,
    "economyFee": 2,
    "minimumFee": 1,
}


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class FeeSource:
    """Gives fee estimates, from the regtest fixture or a cached public API."""

    def __init__(self, mode, url, cache_seconds, stale_seconds):
        self.mode = mode
        self.url = url
        self.cache_seconds = cache_seconds
        self.stale_seconds = stale_seconds
        self.lock = threading.Lock()
        self.cached = None  # (fees, fetched_monotonic, fetched_at_iso)
        self.upstream_calls = 0

    def get(self):
        if self.mode == "regtest":
            return {
                "network": "regtest",
                "source": "fixture",
                "note": "Regtest has no fee market. These numbers are a fixed sample.",
                "unit": "sat/vB",
                "fees": dict(REGTEST_FIXTURE),
                "fetched_at": utc_now(),
                "cached": False,
            }
        with self.lock:  # one fetch at a time; others wait and reuse it
            now = time.monotonic()
            if self.cached and now - self.cached[1] < self.cache_seconds:
                return self._answer(cached=True, stale=False)
            try:
                fees = self._fetch()
                self.cached = (fees, now, utc_now())
                return self._answer(cached=False, stale=False)
            except Exception as exc:  # noqa: BLE001 - any source failure is handled the same way
                log(f"fee source failed: {exc.__class__.__name__}: {exc}")
                if self.cached and now - self.cached[1] < self.stale_seconds:
                    return self._answer(cached=True, stale=True)
                return None

    def _fetch(self):
        self.upstream_calls += 1
        req = urllib.request.Request(self.url, headers={"User-Agent": "l402-demo/1.0", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read(65536))
        fees = {}
        for key in FEE_KEYS:
            value = data.get(key)
            if not isinstance(value, (int, float)) or value < 0:
                raise ValueError(f"source answer has no valid {key}")
            fees[key] = value
        return fees

    def _answer(self, cached, stale):
        fees, _, fetched_at = self.cached
        return {
            "network": "mainnet",
            "source": self.url,
            "unit": "sat/vB",
            "fees": dict(fees),
            "fetched_at": fetched_at,
            "cached": cached,
            "stale": stale,
            "max_age_seconds": self.cache_seconds,
        }


def log(msg):
    sys.stderr.write(f"[api] {utc_now()} {msg}\n")
    sys.stderr.flush()


class Handler(BaseHTTPRequestHandler):
    server_version = "l402-demo-api"
    sys_version = ""

    def log_message(self, fmt, *args):
        log(f"{self.address_string()} {fmt % args}")

    def send_json(self, status, body):
        raw = json.dumps(body, indent=2).encode() + b"\n"
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/healthz":
            return self.send_json(200, {"ok": True, "mode": self.server.fees.mode})
        if path != "/v1/fees":
            return self.send_json(404, {"error": "not found"})
        sent = self.headers.get("X-Upstream-Key", "")
        if not hmac.compare_digest(sent.encode(), self.server.upstream_key.encode()):
            # Not from Aperture: nobody paid for this request.
            return self.send_json(403, {"error": "forbidden: requests must come through the payment proxy"})
        answer = self.server.fees.get()
        if answer is None:
            # The edge turns this into 503 and frees the token, so the caller can retry without paying again.
            return self.send_json(502, {"error": "fee source unavailable"})
        return self.send_json(200, answer)


def main():
    mode = os.environ.get("L402_MODE", "regtest")
    if mode not in ("regtest", "public"):
        sys.exit(f"L402_MODE must be regtest or public, not {mode!r}")
    key_file = os.environ.get("L402_UPSTREAM_KEY_FILE", "")
    try:
        with open(key_file) as f:
            upstream_key = f.read().strip()
    except OSError as exc:
        sys.exit(f"cannot read L402_UPSTREAM_KEY_FILE: {exc}")
    if len(upstream_key) < 32:
        sys.exit("upstream key is missing or too short")

    addr = os.environ.get("L402_API_ADDR", "127.0.0.1")
    port = int(os.environ.get("L402_API_PORT", "8401"))
    server = ThreadingHTTPServer((addr, port), Handler)
    server.daemon_threads = True
    server.upstream_key = upstream_key
    server.fees = FeeSource(
        mode,
        os.environ.get("L402_FEES_URL", "https://mempool.space/api/v1/fees/recommended"),
        int(os.environ.get("L402_CACHE_SECONDS", "60")),
        int(os.environ.get("L402_STALE_SECONDS", "600")),
    )
    log(f"listening on {addr}:{port}, mode={mode}")
    server.serve_forever()


if __name__ == "__main__":
    main()
