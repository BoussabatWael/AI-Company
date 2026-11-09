# L402 demo API

An API that any Lightning wallet or AI agent can pay per request, with no account and no API key. `GET /v1/fees` returns Bitcoin fee estimates for 10 sats. This is Demo 1 in the Demo specs tab of the [project report](https://claude.ai/artifact/6sPaqPkdJ25giXKKRJhW42) (task T11).

Regtest only on this machine. The public mainnet version runs on a separate server (task T15).

## What it shows

- An unpaid request gets `402 Payment Required` with an invoice and a token (macaroon) tied to it.
- Paying the invoice reveals the preimage. The token plus the preimage gets one answer.
- Nothing is served unpaid: not with a wrong preimage, not by replaying a used token, not by calling the API around the proxy, and not when the Lightning node is down (`503`).
- The node credential can only receive: Aperture and the landing page use alice's invoice macaroon, never the admin one.

## Run it

Needs the regtest lab (see [../README.md](../README.md)), Docker, `python3`, `curl` and `jq`. No packages to install.

```bash
cd lab/net && ./up.sh
```

```bash
cd lab/l402-demo && ./up.sh
```

Then open http://localhost:8402/ for the landing page, or run the agent example:

```bash
./agent.sh
```

Run every test on a fresh regtest network (a few minutes; it runs `../net/reset.sh` first):

```bash
./test.sh
```

Stop it with `./down.sh`. `./down.sh --wipe` also deletes Aperture's secrets, so every token already sold stops working.

## How it fits together

```
wallet, browser or agent
        │  GET /v1/fees
        ▼
edge.py    127.0.0.1:8402   landing page; one answer per payment; 503 when anything behind it fails
        ▼
Aperture   127.0.0.1:8700   Docker, on the lab network: checks macaroon + preimage, asks alice for invoices
        │                     └─ alice LND gRPC with invoice.macaroon (receive-only)
        ▼
api.py     127.0.0.1:8401   GET /v1/fees; refuses any request without the key Aperture adds
```

- **Aperture** ([Lightning Labs' L402 proxy](https://github.com/lightninglabs/aperture), image `lightninglabs/aperture:v0.6.0`) decides whether a request is paid. Price, backend node and network come from the settings.
- **edge.py** is the public front. It can make a request less authorized (it drops a used or malformed token), never more. If Aperture is unreachable or answers 5xx, the client gets `503` with `Retry-After`. If Aperture ever answers 2xx to a request that carried no token, the edge refuses to pass the data on, because that means Aperture is misconfigured.
- **api.py** serves the data. In `regtest` mode it returns a fixed sample, because regtest has no fee market. In `public` mode it reads [mempool.space's recommended fees](https://mempool.space/docs/api/rest#get-recommended-fees) and caches them for 60 seconds.
- **Landing page** (`web/`): explains L402, shows the invoice as a QR code for phone wallets, waits for the payment, then fetches the answer. On regtest it also gives the `lncli` command to pay from bob. The QR encoder is in `web/qr.js` (no library).

## Files

| File | What |
| --- | --- |
| `up.sh`, `down.sh` | Start and stop the demo |
| `test.sh`, `tests.py` | Fresh lab plus all tests, in one command |
| `agent.sh` | The agent example: 402, check the amount, bob pays with `lncli`, replay with the token |
| `edge.py`, `api.py` | The two Python services (standard library only) |
| `docker-compose.yml`, `aperture.yaml.tmpl` | Aperture on the `ln-lab_default` network; `up.sh` renders the config into `run/` |
| `env.example`, `lib.sh` | Settings and their defaults |
| `web/` | Landing page |
| `run/` | Runtime files, gitignored: rendered config, upstream key, spent tokens, logs, last test output |

## Settings

Defaults run on the regtest lab. Change them in `lab/l402-demo/.env` (copy `env.example`; gitignored) or in the shell. The important ones:

| Setting | Default | What |
| --- | --- | --- |
| `L402_NETWORK` | `regtest` | Network of the backend node. Anything else also needs `L402_ALLOW_NON_REGTEST=yes`. |
| `L402_LND_HOST` | `alice:10009` | Node gRPC address as Aperture's container sees it |
| `L402_LND_TLS_CERT`, `L402_LND_INVOICE_MACAROON` | `../net/creds/alice/...` | Credential files. `up.sh` refuses an admin macaroon. |
| `L402_PRICE_SAT` | `10` | Price per request. `up.sh` refuses 0. |
| `L402_MODE` | `regtest` | `regtest` (fixed sample) or `public` (mempool.space, cached 60 s) |
| `L402_PUBLIC_URL` | `http://localhost:8402` | URL shown on the landing page |

## Tests

`./test.sh` runs these after `../net/reset.sh` and `./up.sh`:

| # | Test | Checks |
| --- | --- | --- |
| 1 | Request without payment | 402, L402 challenge, invoice for 10 sat to alice, macaroon tied to the invoice, no data |
| 2 | Paid request with the right preimage | 200 with fee data; alice shows the invoice settled; the same token again gets a new 402 |
| 3 | Wrong or missing preimage | 8 unpaid variants, another invoice's preimage, a tampered macaroon and direct API calls are all refused with no data; a refused try does not burn a good token; the status lookup never shows an unpaid preimage |
| 4 | Invoice expired before payment | bob cannot pay it; the next request gets a fresh 402 with a new invoice, which works |
| 5 | Lightning backend down | alice stopped: unpaid requests get 503 with no data; after alice restarts, 402 and paid requests work again |
| 6 | 50 requests a minute from one agent | 50 paid requests in 60 s, all served; every unpaid request and every replay gets 402; 10 races of 3 requests on one token serve it once; alice settled exactly 50 invoices |
| 7 | Public mode (extra) | Serves the source's numbers, caches for 60 s, answers 502 when the source is dead and nothing is cached |
| 8 | Edge fails closed (extra) | A gateway that serves unpaid requests, answers 500, or is down: 503, no data |

## Limits and known gaps

- **Invoices live 24 hours.** Aperture sets no invoice expiry, so LND's 24-hour default applies, and v0.6.0 has no setting for it ([source](https://github.com/lightninglabs/aperture/blob/master/aperture.go)). Test 4 cancels the invoice with `lncli cancelinvoice`, which puts it in the same `CANCELED` state LND gives an expired invoice.
- **One answer per payment comes from edge.py, not Aperture.** On its own, Aperture accepts a paid token again and again until its optional timeout. Anything that reaches Aperture directly skips that rule: port 8700 on this machine, or any container on `ln-lab_default`, bob included. The public server must let only the edge reach Aperture.
- **A token paid before an outage still works during it.** Aperture checks tokens without the node, because `strictverify` is off. That data was paid for. Unpaid requests get 503.
- **Spent tokens are stored in `run/edge.sqlite`.** Deleting that file alone lets each used token be replayed once more. `./down.sh --wipe` deletes it together with Aperture's secrets, so old tokens die with it.
- **The invoice status lookup has no rate limit.** The landing page polls `/l402/invoice/<hash>` every 2 seconds, and each call reads the node. Add a limit before the public demo.
- **Plain HTTP.** The edge and Aperture talk HTTP over loopback, and the edge itself serves HTTP. TLS for the public demo goes in front of the edge.
- **The Python services run on the host, not in Docker**, because no Python image is on the approved list. Aperture reaches `api.py` through `host.docker.internal`, which OrbStack and Docker Desktop provide. On a Linux server, add `extra_hosts: ["host.docker.internal:host-gateway"]` and have `api.py` listen where the container can reach it, or run Aperture with host networking.
- **Stop the demo before `../net/reset.sh`.** Aperture is attached to the lab's network, and the reset cannot remove that network while it is. `./test.sh` does this for you.
- **lnget is not used.** The spec names `lnget` from Lightning Agent Tools for the agent example and the landing page. The founder chose `curl` and `lncli` instead on 2026-11-09 (see `board/decisions.md`), so `agent.sh` and the landing page use those.
- **The QR encoder is checked by hand, not by the tests.** Five sample codes (versions 1 to 29, all four error-correction levels) decoded correctly with macOS's built-in QR detector on 2026-11-09. A real phone wallet cannot pay a regtest invoice, so the phone flow was checked in a browser, paying from bob.
- **Public mode is tested against a local stand-in for mempool.space**, plus one manual call to the real API on 2026-11-09.

## For the public demo (T15)

Run the same files on the separate server with `L402_NETWORK=mainnet`, `L402_ALLOW_NON_REGTEST=yes`, `L402_MODE=public`, the node's address, its TLS cert and invoice macaroon, and the public URL. Before going live: TLS in front of the edge, Aperture reachable only from the edge, a rate limit on the status lookup, a volume backup for Aperture's data, and a capped node balance.

## Sources

- Aperture: [repository](https://github.com/lightninglabs/aperture), [sample config](https://github.com/lightninglabs/aperture/blob/master/sample-conf.yaml), [Docker Hub tags](https://hub.docker.com/r/lightninglabs/aperture/tags) (v0.6.0 released 2026-11-05, checked 2026-11-09). Approved by the founder on 2026-11-09.
- L402: [Lightning Labs' L402 docs](https://docs.lightning.engineering/the-lightning-network/l402).
- Fee source: [mempool.space REST API, recommended fees](https://mempool.space/docs/api/rest#get-recommended-fees).
- QR encoding: after [Project Nayuki's QR Code generator](https://www.nayuki.io/page/qr-code-generator-library) (MIT License), rewritten.
