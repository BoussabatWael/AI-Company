# Lab

Everything here runs on a local regtest network. No real money, no mainnet keys.

## Quick start

Needs Docker (Docker Desktop or OrbStack) and `jq`.

```bash
cd lab/net
./reset.sh      # build from nothing: start, fund, open channels, smoke test, status
./status.sh     # show heights, balances and channels
./down.sh       # stop, keeping state
./up.sh         # start again
```

## The network

| Node | Role | gRPC | REST |
| --- | --- | --- | --- |
| `alice` | Runs the demo services (receives from bob, pays carol) | `localhost:10001` | `https://localhost:8081` |
| `bob` | Plays the customer or AI agent | `localhost:10002` | `https://localhost:8082` |
| `carol` | Receives payouts | `localhost:10003` | `https://localhost:8083` |
| `bitcoind` | Regtest chain | RPC `localhost:18443` (lab/lab) | |

Channels: `bob → alice` and `alice → carol`, 1,000,000 sat each.

`up.sh` copies each node's TLS cert and regtest macaroons to `lab/net/creds/<node>/` for demo services running on the host. That folder is gitignored, and Claude Code's file tools are blocked from reading it. Use `invoice.macaroon` wherever a service only needs to receive.

## Scripts

| Script | What it does |
| --- | --- |
| `up.sh` | Starts containers, mines to block 101+, waits for sync, exports credentials |
| `fund.sh` | Sends 1 BTC to each node and confirms it |
| `channels.sh` | Opens the two channels and waits until they are active |
| `smoke.sh` | bob pays alice, alice pays carol, and checks both settled |
| `status.sh` | Prints heights, balances, channels and host ports |
| `down.sh` | Stops containers and keeps state |
| `reset.sh` | Deletes everything and runs up, fund, channels, smoke and status |

## Versions

The images are set in `net/docker-compose.yml`, and can be overridden with `net/.env` (copy `net/env.example`). Checked on 2026-11-09: LND `v0.21.6-beta`, Bitcoin Core `29.5`.

## Demos

- `lab/l402-demo/`: L402 demo API (task T11): Aperture in front of a fee API, paid from bob. Start it with `l402-demo/up.sh`; test it on a fresh network with `l402-demo/test.sh`. See [l402-demo/README.md](l402-demo/README.md). Stop it (`l402-demo/down.sh`) before `net/reset.sh`.
- `lab/payout-demo/`: payout demo (task T13, to build). See the report's Demo specs tab.

The public L402 demo node does not live here. It runs on a separate server the founder controls, and the studio machine never holds its seed.
