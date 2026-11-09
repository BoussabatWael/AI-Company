#!/usr/bin/env python3
"""Tests for the L402 demo. Standard library only.

Run them with ./test.sh, which rebuilds the regtest lab from nothing first.
They need the demo running (./up.sh) and the lab containers reachable with docker.

  1. A request without payment gets 402 with a macaroon and an invoice.
  2. A paid request with the right preimage gets 200 with fee data.
  3. A wrong or missing preimage is rejected, and nothing is served.
  4. An invoice that expired before payment leads to a fresh 402 on the next request.
  5. With the Lightning backend down, the response is 503, never free data.
  6. At 50 requests a minute from one agent, every paid request is served and none is served unpaid.
  7. (extra) Public mode reads the fee source and caches it for 60 seconds.
  8. (extra) The edge fails closed if the payment gateway misbehaves.

Test 5 stops alice, so it runs after test 6, and alice is always started again.
"""

import base64
import hashlib
import http.client
import http.server
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
NET_COMPOSE = os.path.normpath(os.path.join(HERE, "..", "net", "docker-compose.yml"))
EDGE = f"http://127.0.0.1:{os.environ.get('L402_EDGE_PORT', '8402')}"
API = f"http://127.0.0.1:{os.environ.get('L402_API_PORT', '8401')}"
PRICE = int(os.environ.get("L402_PRICE_SAT", "10"))
FEES_PATH = "/v1/fees"
FEE_KEYS = ("fastestFee", "halfHourFee", "hourFee", "economyFee", "minimumFee")


# ---------------------------------------------------------------- helpers

class Resp:
    def __init__(self, status, headers, body):
        self.status = status
        self.headers = headers
        self.body = body

    def json(self):
        return json.loads(self.body)

    @property
    def has_fee_data(self):
        return b"fastestFee" in self.body


def request(url, headers=(), method="GET", timeout=30):
    """HTTP request; headers is a list of (name, value), so a name may repeat."""
    u = urllib.parse.urlsplit(url)
    conn = http.client.HTTPConnection(u.hostname, u.port, timeout=timeout)
    try:
        conn.putrequest(method, u.path + (f"?{u.query}" if u.query else ""))
        for name, value in headers:
            conn.putheader(name, value)
        conn.endheaders()
        r = conn.getresponse()
        return Resp(r.status, r.headers, r.read())
    finally:
        conn.close()


def fees(token=None, extra=()):
    headers = list(extra)
    if token:
        headers.append(("Authorization", token))
    return request(EDGE + FEES_PATH, headers)


def challenge(resp):
    """(macaroon, invoice) from an L402 challenge, or None."""
    for value in resp.headers.get_all("WWW-Authenticate") or []:
        if value.startswith("L402 "):
            parts = dict(p.strip().split("=", 1) for p in value[5:].split(","))
            return parts["macaroon"].strip('"'), parts["invoice"].strip('"')
    return None


def macaroon_payment_hash(mac_b64):
    """The payment hash inside an Aperture macaroon's identifier."""
    raw = base64.b64decode(mac_b64 + "=" * (-len(mac_b64) % 4))
    assert raw[0] == 2, "not a version 2 macaroon"
    pos = 1

    def varint():
        nonlocal pos
        result, shift = 0, 0
        while True:
            b = raw[pos]
            pos += 1
            result |= (b & 0x7F) << shift
            if not b & 0x80:
                return result
            shift += 7

    while pos < len(raw):
        field = varint()
        if field == 0:
            break
        n = varint()
        data = raw[pos:pos + n]
        pos += n
        if field == 2:
            return data[2:34].hex()
    raise AssertionError("macaroon has no identifier")


def tamper(mac_b64):
    raw = bytearray(base64.b64decode(mac_b64 + "=" * (-len(mac_b64) % 4)))
    raw[-1] ^= 0x01  # the last byte belongs to the signature
    return base64.b64encode(bytes(raw)).decode()


def compose(*args, timeout=90):
    return subprocess.run(["docker", "compose", "-f", NET_COMPOSE, *args], capture_output=True, text=True, timeout=timeout)


def lncli(node, *args, check=True):
    p = compose("exec", "-T", node, "lncli", "--network=regtest", *args)
    if check and p.returncode != 0:
        raise AssertionError(f"lncli {node} {args[0]} failed: {p.stderr.strip()[:200]}")
    return p.stdout


def lncli_json(node, *args):
    return json.loads(lncli(node, *args))


def json_objects(text):
    dec, pos, out = json.JSONDecoder(), 0, []
    while True:
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            return out
        try:
            obj, pos = dec.raw_decode(text, pos)
        except ValueError:
            return out
        out.append(obj)


def pay(invoice):
    """bob pays; returns the preimage hex, or None if the payment failed."""
    out = lncli("bob", "payinvoice", "--force", "--json", "--fee_limit", "10", invoice, check=False)
    for obj in reversed(json_objects(out)):
        if isinstance(obj, dict) and obj.get("status") == "SUCCEEDED" and obj.get("payment_preimage"):
            return obj["payment_preimage"]
    return None


def new_challenge():
    r = fees()
    expect(r.status == 402, f"expected 402, got {r.status}")
    c = challenge(r)
    expect(c is not None, "402 without an L402 challenge")
    return c


def paid_token():
    mac, inv = new_challenge()
    pre = pay(inv)
    expect(pre is not None, "bob could not pay the invoice")
    return mac, pre


def token(mac, pre):
    return f"L402 {mac}:{pre}"


def expect(cond, msg):
    if not cond:
        raise AssertionError(msg)


def settled_l402_invoices():
    data = lncli_json("alice", "listinvoices", "--max_invoices", "100000")
    return [i for i in data.get("invoices", []) if i.get("memo") == "L402" and i.get("state") == "SETTLED"]


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for(url, status=200, tries=40):
    for _ in range(tries):
        try:
            if request(url, timeout=2).status == status:
                return True
        except OSError:
            pass
        time.sleep(0.25)
    return False


class StubServer:
    """A tiny HTTP server in a thread. handler(path, headers) -> (status, headers dict, body bytes)."""

    def __init__(self, handler):
        outer = self
        self.hits = 0

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                outer.hits += 1
                status, headers, body = handler(self.path, self.headers)
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


# ---------------------------------------------------------------- tests

def test_1():
    r = fees()
    expect(r.status == 402, f"status {r.status}, expected 402")
    expect(not r.has_fee_data, "a 402 answer contained fee data")
    c = challenge(r)
    expect(c is not None, "no 'WWW-Authenticate: L402 macaroon=..., invoice=...' header")
    mac, inv = c
    dec = lncli_json("bob", "decodepayreq", inv)
    alice = lncli_json("alice", "getinfo")["identity_pubkey"]
    expect(int(dec["num_satoshis"]) == PRICE, f"invoice asks {dec['num_satoshis']} sat, expected {PRICE}")
    expect(dec["destination"] == alice, "invoice is not payable to alice")
    expect(macaroon_payment_hash(mac) == dec["payment_hash"], "macaroon is not tied to the invoice's payment hash")
    state = lncli_json("alice", "lookupinvoice", dec["payment_hash"])["state"]
    expect(state == "OPEN", f"invoice state at alice is {state}, expected OPEN")
    return [
        "HTTP 402 with an L402 challenge and no fee data",
        f"invoice: {PRICE} sat to alice, OPEN at alice, expiry {dec['expiry']} s",
        "the macaroon carries the invoice's payment hash",
    ]


def test_2():
    mac, inv = new_challenge()
    pay_hash = macaroon_payment_hash(mac)
    pre = pay(inv)
    expect(pre is not None, "bob could not pay")
    expect(hashlib.sha256(bytes.fromhex(pre)).hexdigest() == pay_hash, "preimage does not match the payment hash")
    inv_state = lncli_json("alice", "lookupinvoice", pay_hash)
    expect(inv_state["state"] == "SETTLED" and int(inv_state["amt_paid_sat"]) == PRICE, "alice did not receive the payment")
    r = fees(token(mac, pre))
    expect(r.status == 200, f"paid request got {r.status}, expected 200")
    body = r.json()
    expect(all(isinstance(body["fees"].get(k), (int, float)) for k in FEE_KEYS), "fee data incomplete")
    again = fees(token(mac, pre))
    expect(again.status == 402 and not again.has_fee_data, f"a used token was served again ({again.status})")
    c2 = challenge(again)
    expect(c2 and macaroon_payment_hash(c2[0]) != pay_hash, "the replay did not get a fresh invoice")
    return [
        f"bob paid {PRICE} sat; alice shows the invoice SETTLED",
        f"HTTP 200 with fee data: {json.dumps(body['fees'])}",
        "the same token a second time: 402 with a new invoice, no data",
    ]


def test_3():
    notes = []
    mac, inv = new_challenge()

    cases = [
        ("random preimage", [("Authorization", token(mac, secrets.token_hex(32)))]),
        ("all-zero preimage", [("Authorization", token(mac, "0" * 64))]),
        ("no preimage", [("Authorization", f"L402 {mac}")]),
        ("empty preimage", [("Authorization", f"L402 {mac}:")]),
        ("short preimage", [("Authorization", f"L402 {mac}:{'ab' * 16}")]),
        ("no Authorization header", []),
        ("macaroon in the Macaroon header", [("Macaroon", base64.b64decode(mac + "=" * (-len(mac) % 4)).hex())]),
        ("two Authorization headers", [("Authorization", token(mac, "1" * 64)), ("Authorization", token(mac, "2" * 64))]),
    ]
    for name, headers in cases:
        r = request(EDGE + FEES_PATH, headers)
        expect(r.status == 402 and not r.has_fee_data, f"{name}: got {r.status}, expected 402 and no data")
    notes.append(f"{len(cases)} unpaid variants (random, zero, missing, empty, short preimage...): all 402, no data")

    # A real preimage from another payment does not unlock this macaroon, and the failed try does not burn it.
    mac2, pre2 = paid_token()
    r = fees(token(mac, pre2))
    expect(r.status == 402 and not r.has_fee_data, f"preimage of another invoice accepted ({r.status})")
    # A tampered macaroon with the right preimage is refused.
    r = fees(token(tamper(mac2), pre2))
    expect(r.status == 402 and not r.has_fee_data, f"tampered macaroon accepted ({r.status})")
    r = fees(token(mac2, pre2))
    expect(r.status == 200 and r.has_fee_data, f"the genuine token failed after the refused tries ({r.status})")
    notes.append("another invoice's preimage: 402; tampered macaroon: 402; the genuine token still works once")

    # Calling the API directly, around Aperture, gets nothing.
    r = request(API + FEES_PATH)
    expect(r.status == 403 and not r.has_fee_data, f"direct API call got {r.status}")
    r = request(API + FEES_PATH, [("X-Upstream-Key", secrets.token_hex(32))])
    expect(r.status == 403 and not r.has_fee_data, f"direct API call with a guessed key got {r.status}")
    notes.append("direct calls to the API, skipping Aperture: 403, no data")

    # The landing page's status lookup never shows the preimage of an unpaid invoice.
    st = request(f"{EDGE}/l402/invoice/{macaroon_payment_hash(mac)}").json()
    expect(st["state"] == "OPEN" and "preimage" not in st, f"status of an unpaid invoice: {st}")
    notes.append("invoice status for the unpaid invoice: OPEN, no preimage")
    return notes


def test_4():
    mac, inv = new_challenge()
    old_hash = macaroon_payment_hash(mac)
    # Aperture does not set an invoice expiry, so LND uses its 24-hour default. When an invoice
    # expires, LND marks it CANCELED. cancelinvoice puts it in that same state now.
    lncli("alice", "cancelinvoice", old_hash)
    state = lncli_json("alice", "lookupinvoice", old_hash)["state"]
    expect(state == "CANCELED", f"invoice state {state}, expected CANCELED")
    expect(pay(inv) is None, "bob paid an expired invoice")
    st = request(f"{EDGE}/l402/invoice/{old_hash}").json()
    expect(st["state"] == "CANCELED" and "preimage" not in st, f"status of the expired invoice: {st}")

    r = fees()
    c = challenge(r)
    expect(r.status == 402 and c and macaroon_payment_hash(c[0]) != old_hash, "no fresh 402 after expiry")
    r2 = fees(token(mac, secrets.token_hex(32)))
    c2 = challenge(r2)
    expect(r2.status == 402 and c2 and macaroon_payment_hash(c2[0]) != old_hash and not r2.has_fee_data,
           "the expired invoice's macaroon did not lead to a fresh 402")
    pre = pay(c[1])
    expect(pre is not None, "bob could not pay the fresh invoice")
    r3 = fees(token(c[0], pre))
    expect(r3.status == 200 and r3.has_fee_data, f"the fresh invoice's token got {r3.status}")
    return [
        "invoice expired before payment (CANCELED at alice); bob's payment fails",
        "next request: 402 with a new invoice; the old macaroon also gets a fresh 402",
        "the fresh invoice pays and serves normally",
        "note: Aperture's invoices live 24 h (LND default); the test cancels the invoice to reach the expired state now",
    ]


def test_6():
    n, window = 50, 60.0
    spacing = window / n  # one paid request every 1.2 s
    before = len(settled_l402_invoices())
    lock = threading.Lock()
    stats = {"paid": 0, "served_paid": 0, "served_unpaid": 0, "unpaid_402": 0, "replay_402": 0,
             "race_extra_served": 0, "failures": []}
    starts = []

    def cycle(i):
        with lock:
            starts.append(time.monotonic())
        try:
            r = fees()
            c = challenge(r)
            with lock:
                if r.status == 200 or r.has_fee_data:
                    stats["served_unpaid"] += 1
                elif r.status == 402:
                    stats["unpaid_402"] += 1
            if not c:
                raise AssertionError(f"cycle {i}: no challenge ({r.status})")
            pre = pay(c[1])
            if not pre:
                raise AssertionError(f"cycle {i}: payment failed")
            with lock:
                stats["paid"] += 1
            tok = token(c[0], pre)
            if i % 5 == 0:
                # Three requests with the same new token at once: exactly one may be served.
                with ThreadPoolExecutor(3) as ex:
                    rs = list(ex.map(lambda _: fees(tok), range(3)))
                served = [x for x in rs if x.status == 200 and x.has_fee_data]
                with lock:
                    stats["served_paid"] += min(1, len(served))
                    stats["race_extra_served"] += max(0, len(served) - 1)
                if not served:
                    raise AssertionError(f"cycle {i}: paid token not served ({[x.status for x in rs]})")
            else:
                r = fees(tok)
                if r.status != 200 or not r.has_fee_data:
                    raise AssertionError(f"cycle {i}: paid request got {r.status}")
                with lock:
                    stats["served_paid"] += 1
            r = fees(tok)  # replay: must not be served
            with lock:
                if r.status == 200 or r.has_fee_data:
                    stats["served_unpaid"] += 1
                elif r.status == 402:
                    stats["replay_402"] += 1
        except Exception as exc:  # noqa: BLE001
            with lock:
                stats["failures"].append(str(exc))

    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=12) as ex:
        futures = []
        for i in range(n):
            delay = t0 + i * spacing - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            futures.append(ex.submit(cycle, i))
        for f in futures:
            f.result()
    elapsed = time.monotonic() - t0
    span = max(starts) - min(starts)
    after = settled_l402_invoices()
    new_settled = len(after) - before

    expect(not stats["failures"], f"{len(stats['failures'])} cycles failed, first: {stats['failures'][:1]}")
    expect(span <= window, f"the 50 paid requests started over {span:.1f} s, more than {window:.0f} s")
    expect(stats["paid"] == n and stats["served_paid"] == n, f"paid {stats['paid']}, served {stats['served_paid']}")
    expect(stats["served_unpaid"] == 0 and stats["race_extra_served"] == 0,
           f"served unpaid: {stats['served_unpaid']}, extra served in races: {stats['race_extra_served']}")
    expect(new_settled == n, f"alice settled {new_settled} new L402 invoices, expected {n}")
    return [
        f"{n} paid requests started over {span:.1f} s (rate {n / span * 60:.0f} a minute); all done in {elapsed:.1f} s",
        f"paid {stats['paid']}, served {stats['served_paid']}; alice settled {new_settled} new invoices ({new_settled * PRICE} sat)",
        f"unpaid requests: {stats['unpaid_402']} got 402; replays of used tokens: {stats['replay_402']} got 402",
        f"10 races of 3 requests on one fresh token: one served each, {stats['race_extra_served']} extra",
        "served without payment: 0",
    ]


def alice_ready():
    try:
        info = lncli_json("alice", "getinfo")
        if not info.get("synced_to_chain"):
            return False
        bob = lncli_json("bob", "getinfo")["identity_pubkey"]
        chans = lncli_json("alice", "listchannels", "--active_only")["channels"]
        return any(c["remote_pubkey"] == bob for c in chans)
    except (AssertionError, ValueError, KeyError):
        return False


def test_5():
    notes = []
    # Prepared before the outage: one paid but unused token, and one unpaid challenge.
    paid_mac, paid_pre = paid_token()
    unpaid_mac, _ = new_challenge()
    p = compose("stop", "alice")
    expect(p.returncode == 0, f"could not stop alice: {p.stderr[:200]}")
    try:
        time.sleep(1)
        statuses = []
        for _ in range(10):
            r = fees()
            statuses.append(r.status)
            expect(not r.has_fee_data, "fee data served without payment while the backend was down")
        expect(all(s == 503 for s in statuses), f"unpaid requests during the outage: {statuses}")
        expect(r.headers.get("Retry-After"), "503 without Retry-After")
        r = fees(token(unpaid_mac, secrets.token_hex(32)))
        expect(r.status == 503 and not r.has_fee_data, f"wrong preimage during the outage: {r.status}")
        st = request(f"{EDGE}/l402/invoice/{macaroon_payment_hash(unpaid_mac)}")
        expect(st.status == 503, f"invoice status during the outage: {st.status}")
        notes.append("alice stopped: 10 unpaid requests and a wrong preimage all got 503, with Retry-After and no data")
        r = fees(token(paid_mac, paid_pre))
        expect(r.status == 200 and r.has_fee_data, f"a token paid before the outage got {r.status}")
        notes.append("a token paid before the outage is still honored once (Aperture checks tokens without the node)")
        lp = request(EDGE + "/")
        expect(lp.status == 200, "landing page down during the outage")
    finally:
        compose("start", "alice")
    ready = False
    for _ in range(60):
        if alice_ready():
            ready = True
            break
        time.sleep(2)
    expect(ready, "alice did not come back with an active channel to bob")
    recovered = False
    for _ in range(30):
        if fees().status == 402:
            recovered = True
            break
        time.sleep(2)
    expect(recovered, "no 402 after alice came back")
    mac, pre = paid_token()
    r = fees(token(mac, pre))
    expect(r.status == 200 and r.has_fee_data, f"paid request after recovery got {r.status}")
    notes.append("alice started again: 402 again, and a new paid request is served")
    return notes


def test_7():
    """Public mode: mempool-style source, cached for 60 seconds."""
    sample = {"fastestFee": 21, "halfHourFee": 13, "hourFee": 8, "economyFee": 3, "minimumFee": 1}
    stub = StubServer(lambda path, h: (200, {"Content-Type": "application/json"}, json.dumps(sample).encode()))
    tmp = tempfile.mkdtemp(prefix="l402-test-")
    key = secrets.token_hex(32)
    with open(os.path.join(tmp, "key"), "w") as f:
        f.write(key)
    port = free_port()
    env = dict(os.environ, L402_MODE="public", L402_API_PORT=str(port), L402_UPSTREAM_KEY_FILE=os.path.join(tmp, "key"),
               L402_FEES_URL=f"http://127.0.0.1:{stub.port}/api/v1/fees/recommended", L402_CACHE_SECONDS="60")
    proc = subprocess.Popen([sys.executable, os.path.join(HERE, "api.py")], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        expect(wait_for(f"http://127.0.0.1:{port}/healthz"), "public-mode api.py did not start")
        url = f"http://127.0.0.1:{port}{FEES_PATH}"
        first = request(url, [("X-Upstream-Key", key)]).json()
        second = request(url, [("X-Upstream-Key", key)]).json()
        expect(first["fees"] == sample and second["fees"] == sample, "public mode did not return the source's numbers")
        expect(first["cached"] is False and second["cached"] is True and stub.hits == 1,
               f"cache not used: source called {stub.hits} times")
        expect(second["max_age_seconds"] == 60, "cache lifetime is not 60 s")
        r = request(url)
        expect(r.status == 403, "public mode served without the upstream key")
    finally:
        proc.terminate()
        proc.wait(5)
        stub.close()

    # A dead source with nothing cached: 502 (the edge turns it into 503).
    port = free_port()
    env.update(L402_API_PORT=str(port), L402_FEES_URL=f"http://127.0.0.1:{free_port()}/none")
    proc = subprocess.Popen([sys.executable, os.path.join(HERE, "api.py")], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        expect(wait_for(f"http://127.0.0.1:{port}/healthz"), "public-mode api.py did not start")
        r = request(f"http://127.0.0.1:{port}{FEES_PATH}", [("X-Upstream-Key", key)])
        expect(r.status == 502 and not r.has_fee_data, f"dead source gave {r.status}")
    finally:
        proc.terminate()
        proc.wait(5)
    return [
        "public mode returns the source's numbers; the second call within 60 s comes from the cache (1 source call)",
        "no upstream key: 403; dead source and empty cache: 502, which the edge answers as 503",
    ]


def test_8():
    """The edge never passes on data from a gateway that served an unpaid request."""
    data = json.dumps({"fees": {k: 1 for k in FEE_KEYS}}).encode()
    leaky = StubServer(lambda path, h: (200, {"Content-Type": "application/json"}, data))
    broken = StubServer(lambda path, h: (500, {"Content-Type": "text/plain"}, b"challenge failure"))
    notes = []
    tmp = tempfile.mkdtemp(prefix="l402-test-")
    try:
        for name, gateway_port, want in (("gateway serving unpaid requests", leaky.port, 503),
                                         ("gateway answering 500", broken.port, 503),
                                         ("gateway not running", free_port(), 503)):
            port = free_port()
            env = dict(os.environ, L402_EDGE_PORT=str(port), L402_APERTURE_URL=f"http://127.0.0.1:{gateway_port}",
                       L402_DB_FILE=os.path.join(tmp, f"{port}.sqlite"), L402_LND_TLS_CERT="", L402_LND_INVOICE_MACAROON="")
            proc = subprocess.Popen([sys.executable, os.path.join(HERE, "edge.py")], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                expect(wait_for(f"http://127.0.0.1:{port}/healthz"), "test edge did not start")
                r = request(f"http://127.0.0.1:{port}{FEES_PATH}")
                expect(r.status == want and not r.has_fee_data, f"{name}: got {r.status}, expected {want} and no data")
                notes.append(f"{name}: {r.status}, no data")
            finally:
                proc.terminate()
                proc.wait(5)
    finally:
        leaky.close()
        broken.close()
    return notes


TESTS = [
    ("8", "(extra) The edge fails closed if the payment gateway misbehaves", test_8),
    ("7", "(extra) Public mode reads the fee source and caches it for 60 seconds", test_7),
    ("1", "A request without payment gets 402 with a macaroon and an invoice", test_1),
    ("2", "A paid request with the right preimage gets 200 with fee data", test_2),
    ("3", "A wrong or missing preimage is rejected, and nothing is served", test_3),
    ("4", "An invoice that expired before payment leads to a fresh 402 on the next request", test_4),
    ("6", "At 50 requests a minute from one agent, every paid request is served and none unpaid", test_6),
    ("5", "With the Lightning backend down, the response is 503, never free data", test_5),
]


def main():
    only = set(sys.argv[1:])
    results = []
    for num, title, fn in TESTS:
        if only and num not in only:
            continue
        t = time.monotonic()
        try:
            notes = fn()
            results.append((num, title, True, notes, time.monotonic() - t))
            mark = "PASS"
        except Exception as exc:  # noqa: BLE001
            notes = [f"{exc.__class__.__name__}: {exc}"]
            if not isinstance(exc, AssertionError):
                notes.append(traceback.format_exc().strip().splitlines()[-3])
            results.append((num, title, False, notes, time.monotonic() - t))
            mark = "FAIL"
        print(f"[{mark}] {num}. {title} ({results[-1][4]:.1f} s)", flush=True)
        for line in notes:
            print(f"       - {line}", flush=True)

    passed = sum(1 for r in results if r[2])
    print(f"\n{passed} of {len(results)} tests passed.")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
