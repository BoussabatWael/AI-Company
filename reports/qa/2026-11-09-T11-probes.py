#!/usr/bin/env python3
"""QA probes for the L402 demo (T14, review of T11). Regtest only. Standard library only.

Evidence for reports/qa/2026-11-09-T11-review.md. Engineering may turn these into tests in tests.py.
Run from the repository root with the lab and the demo up (./lab/l402-demo/test.sh leaves both up):

    python3 -I reports/qa/2026-11-09-T11-probes.py lab/l402-demo

Side effects: bob pays about 15 regtest invoices; api.py and edge.py are killed and started again;
the Aperture container is stopped and started; alice gets one extra invoice with memo "qa-not-l402".
Prints one line per probe. Never prints preimages or macaroons.
"""
import hashlib
import http.client
import json
import os
import secrets
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

DEMO = os.path.abspath(sys.argv[1])
NET = os.path.join(DEMO, "..", "net", "docker-compose.yml")
EDGE = ("127.0.0.1", 8402)
results = []


def req(method, path, headers=(), host=EDGE):
    c = http.client.HTTPConnection(*host, timeout=30)
    c.putrequest(method, path, skip_accept_encoding=True)
    for k, v in headers:
        c.putheader(k, v)
    c.endheaders()
    r = c.getresponse()
    body = r.read()
    c.close()
    return r.status, r.headers, body


def safe(*a, **kw):
    try:
        return req(*a, **kw)
    except OSError as e:
        return (type(e).__name__, None, b"")


def data(body):
    return b"fastestFee" in body


def challenge(h):
    for v in h.get_all("WWW-Authenticate") or []:
        if v.startswith("L402 "):
            parts = dict(p.strip().split("=", 1) for p in v[5:].split(","))
            return parts["macaroon"].strip('"'), parts["invoice"].strip('"')
    return None


def lncli(node, *args):
    p = subprocess.run(["docker", "compose", "-f", NET, "exec", "-T", node, "lncli", "--network=regtest", *args],
                       capture_output=True, text=True, timeout=90)
    return p.stdout


def pay(inv):
    out = lncli("bob", "payinvoice", "--force", "--json", "--fee_limit", "10", inv)
    dec, pos, last = json.JSONDecoder(), 0, None
    while pos < len(out):
        while pos < len(out) and out[pos].isspace():
            pos += 1
        if pos >= len(out):
            break
        try:
            obj, pos = dec.raw_decode(out, pos)
        except ValueError:
            break
        if isinstance(obj, dict) and obj.get("status") == "SUCCEEDED":
            last = obj.get("payment_preimage")
    return last


def paid():
    s, h, b = req("GET", "/v1/fees")
    mac, inv = challenge(h)
    pre = pay(inv)
    assert pre, "bob could not pay"
    return mac, pre


def tok(mac, pre, scheme="L402"):
    return ("Authorization", f"{scheme} {mac}:{pre}")


def check(name, ok, detail):
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)


def restart(script, port):
    pid = open(os.path.join(DEMO, "run", f"{script}.pid")).read().strip()
    subprocess.run(["kill", pid])
    time.sleep(1)


def start(script, port):
    subprocess.run(["bash", "-c", f"source ./lib.sh; nohup python3 {script}.py >> run/{script}.log 2>&1 & echo $! > run/{script}.pid"],
                   cwd=DEMO)
    for _ in range(40):
        try:
            if req("GET", "/healthz", host=("127.0.0.1", port))[0] == 200:
                return
        except OSError:
            time.sleep(0.25)


# P1 replay of a paid token, in both schemes
mac, pre = paid()
s1, h1, b1 = req("GET", "/v1/fees", [tok(mac, pre)])
s2, h2, b2 = req("GET", "/v1/fees", [tok(mac, pre)])
s3, h3, b3 = req("GET", "/v1/fees", [tok(mac, pre, "LSAT")])
c2 = challenge(h2)
check("P1 replay", s1 == 200 and data(b1) and s2 == 402 and not data(b2) and s3 == 402 and not data(b3) and c2 and c2[0] != mac,
      f"first use {s1}; replay L402 {s2} (new invoice: {bool(c2 and c2[0] != mac)}, X-L402-Token: {h2.get('X-L402-Token')!r}); replay as LSAT {s3}")

# P2 malformed or wrong tokens on a paid, unused token; then the token must still work once
mac, pre = paid()
variants = {
    "uppercase preimage": [("Authorization", f"L402 {mac}:{pre.upper()}")],
    "lowercase scheme": [("Authorization", f"l402 {mac}:{pre}")],
    "preimage with trailing junk": [("Authorization", f"L402 {mac}:{pre}00")],
    "payment hash instead of preimage": [("Authorization", f"L402 {mac}:{hashlib.sha256(bytes.fromhex(pre)).hexdigest()}")],
    "macaroon only in Grpc-Metadata-Macaroon": [("Grpc-Metadata-Macaroon", mac)],
    "X-Upstream-Key guess through the edge": [("X-Upstream-Key", secrets.token_hex(32))],
    "oversized Authorization": [("Authorization", "L402 " + "A" * 9000 + ":" + pre)],
}
bad = []
for name, hdrs in variants.items():
    s, h, b = req("GET", "/v1/fees", hdrs)
    if s != 402 or data(b):
        bad.append(f"{name}->{s}")
s, h, b = req("GET", "/v1/fees", [tok(mac, pre)])
check("P2 wrong/malformed tokens", not bad and s == 200 and data(b),
      f"{len(variants)} variants all 402 with no data{'' if not bad else ' EXCEPT ' + ', '.join(bad)}; genuine token afterwards: {s}")

# P3 double submit: 20 parallel requests on one fresh token, 3 rounds (connection resets counted, not fatal)
for rnd in range(3):
    mac, pre = paid()
    with ThreadPoolExecutor(20) as ex:
        rs = list(ex.map(lambda _: safe("GET", "/v1/fees", [tok(mac, pre)]), range(20)))
    served = sum(1 for s, h, b in rs if s == 200 and data(b))
    outcomes = {}
    for s, h, b in rs:
        outcomes[s] = outcomes.get(s, 0) + 1
    if served == 0:  # every try was reset: the token must still be unused
        served = 1 if req("GET", "/v1/fees", [tok(mac, pre)])[0] == 200 else 0
    check(f"P3 double submit x20 (round {rnd + 1})", served == 1, f"served {served}; outcomes {outcomes}")

# P4 API (api.py) down: paid token gets 503 and is not burned; served once after the API is back
mac, pre = paid()
restart("api", 8401)
s, h, b = req("GET", "/v1/fees", [tok(mac, pre)])
su = req("GET", "/v1/fees")[0]
start("api", 8401)
s2, h2, b2 = req("GET", "/v1/fees", [tok(mac, pre)])
s3 = req("GET", "/v1/fees", [tok(mac, pre)])[0]
check("P4 API down", s == 503 and not data(b) and h.get("Retry-After") and s2 == 200 and data(b2) and s3 == 402,
      f"paid token while api.py down: {s} (Retry-After {h.get('Retry-After')}); unpaid while down: {su}; after restart: {s2}; replay: {s3}")

# P5 Aperture down: 503, token kept, served once after restart
mac, pre = paid()
subprocess.run(["docker", "stop", "l402-demo-aperture-1"], capture_output=True)
s, h, b = req("GET", "/v1/fees", [tok(mac, pre)])
su, hu, bu = req("GET", "/v1/fees")
lp = req("GET", "/")[0]
subprocess.run(["docker", "start", "l402-demo-aperture-1"], capture_output=True)
for _ in range(30):
    if req("GET", "/v1/fees")[0] == 402:
        break
    time.sleep(1)
s2, h2, b2 = req("GET", "/v1/fees", [tok(mac, pre)])
s3 = req("GET", "/v1/fees", [tok(mac, pre)])[0]
check("P5 Aperture down", s == 503 and su == 503 and not data(b) and not data(bu) and s2 == 200 and s3 == 402,
      f"paid token: {s}; unpaid: {su}; landing page: {lp}; after restart paid token: {s2}; replay: {s3}")

# P6 other methods and paths without payment
probes = [("OPTIONS", "/v1/fees"), ("HEAD", "/v1/fees"), ("POST", "/v1/fees"), ("GET", "/v1/fees?x=1"),
          ("GET", "/v1//fees"), ("GET", "/v1/./fees"), ("GET", "/v1/%66ees"), ("GET", "/v1/../v1/fees"),
          ("GET", "http://evil.example/v1/fees")]
out, leak = [], False
for m, p in probes:
    s, h, b = req(m, p)
    out.append(f"{m} {p} -> {s}")
    leak |= data(b) or (200 <= s < 300 and m == "GET")
check("P6 methods/paths unpaid", not leak, "; ".join(out))

# P7 a paid token on a wrong path is not burned
mac, pre = paid()
s = req("GET", "/v1/nothing", [tok(mac, pre)])[0]
s2, h2, b2 = req("GET", "/v1/fees", [tok(mac, pre)])
check("P7 paid token on wrong path", s2 == 200 and data(b2), f"/v1/nothing -> {s}; then /v1/fees -> {s2}")

# P8 invoice status lookup: bad input, unknown hash, a settled invoice that is not an L402 invoice
s_bad = req("GET", "/l402/invoice/" + "A" * 64)[0]
s_unk = req("GET", "/l402/invoice/" + secrets.token_hex(32))[0]
inv = json.loads(lncli("alice", "addinvoice", "--amt", "5", "--memo", "qa-not-l402"))
pay(inv["payment_request"])
s_other, h_other, b_other = req("GET", "/l402/invoice/" + inv["r_hash"])
check("P8 status lookup", s_bad == 400 and s_unk == 404 and s_other == 404 and b"preimage" not in b_other,
      f"uppercase hash: {s_bad}; unknown hash: {s_unk}; settled non-L402 invoice: {s_other}, preimage shown: {b'preimage' in b_other}")

# P9 an edge restart keeps spent tokens (single use survives a restart)
mac, pre = paid()
s1 = req("GET", "/v1/fees", [tok(mac, pre)])[0]
restart("edge", 8402)
start("edge", 8402)
s2, h2, b2 = req("GET", "/v1/fees", [tok(mac, pre)])
check("P9 edge restart", s1 == 200 and s2 == 402 and not data(b2), f"first use {s1}; replay after edge restart {s2}")

# P10 burst: N connections at once to the edge, api.py and Aperture (no payment involved)
def burst(port, path, n):
    with ThreadPoolExecutor(n) as ex:
        rs = list(ex.map(lambda _: safe("GET", path, host=("127.0.0.1", port))[0], range(n)))
    return sum(1 for r in rs if not isinstance(r, int))

lines, edge_errors = [], 0
for port, path in ((8402, "/healthz"), (8401, "/healthz"), (8700, "/v1/fees")):
    for n in (5, 10, 20, 40):
        e = burst(port, path, n)
        if port == 8402 and n >= 10:
            edge_errors += e
        lines.append(f"{port} x{n}: {e} errors")
check("P10 burst of connections", edge_errors == 0, "; ".join(lines))

print(f"\n{sum(results)} of {len(results)} probes passed.")
