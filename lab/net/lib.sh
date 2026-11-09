#!/usr/bin/env bash
# Shared helpers for the regtest lab. Source this file from the other scripts; do not run it directly.
# Works with the bash 3.2 that ships with macOS.
set -euo pipefail

NET_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CREDS_DIR="$NET_DIR/creds"
NODES=(alice bob carol)
WALLET=lab

log() { printf '[lab] %s\n' "$*"; }
die() { printf '[lab] error: %s\n' "$*" >&2; exit 1; }

compose() { docker compose -f "$NET_DIR/docker-compose.yml" "$@"; }
btc() { compose exec -T bitcoind bitcoin-cli -regtest -rpcuser=lab -rpcpassword=lab "$@"; }
btcw() { btc -rpcwallet="$WALLET" "$@"; }
lnc() {
  local node="$1"
  shift
  compose exec -T "$node" lncli --network=regtest "$@"
}

require_tools() {
  command -v docker >/dev/null 2>&1 || die "docker is not installed. Install Docker Desktop or OrbStack first."
  docker compose version >/dev/null 2>&1 || die "docker compose is not available."
  command -v jq >/dev/null 2>&1 || die "jq is not installed."
}

# retry <tries> <command...>: run the command until it succeeds, 2 seconds apart.
retry() {
  local tries="$1" i
  shift
  for ((i = 1; i <= tries; i++)); do
    if "$@" >/dev/null 2>&1; then
      return 0
    fi
    sleep 2
  done
  return 1
}

ensure_wallet() {
  if ! btcw getwalletinfo >/dev/null 2>&1; then
    btc loadwallet "$WALLET" >/dev/null 2>&1 || btc createwallet "$WALLET" >/dev/null
  fi
}

# mine [n]: mine n blocks (default 1) to the lab wallet.
mine() {
  local n="${1:-1}" addr
  addr="$(btcw getnewaddress)"
  btcw generatetoaddress "$n" "$addr" >/dev/null
}

pubkey() { lnc "$1" getinfo | jq -r '.identity_pubkey'; }
is_synced() { [ "$(lnc "$1" getinfo | jq -r '.synced_to_chain')" = "true" ]; }
confirmed_balance() { lnc "$1" walletbalance | jq -r '.confirmed_balance'; }
has_funds() { [ "$(confirmed_balance "$1")" -gt 0 ]; }
active_channels() { lnc "$1" listchannels --active_only | jq '.channels | length'; }
has_active_channels() { [ "$(active_channels "$1")" -ge "$2" ]; }

# has_channel_with <node> <remote pubkey>: true if an open or pending channel exists.
has_channel_with() {
  local node="$1" pk="$2" open pending
  open="$(lnc "$node" listchannels | jq --arg pk "$pk" '[.channels[] | select(.remote_pubkey == $pk)] | length')"
  pending="$(lnc "$node" pendingchannels | jq --arg pk "$pk" '[.pending_open_channels[] | select(.channel.remote_node_pub == $pk)] | length')"
  [ "$((open + pending))" -gt 0 ]
}

wait_all_synced() {
  local n
  for n in "${NODES[@]}"; do
    retry 60 is_synced "$n" || die "$n did not sync to the chain."
  done
}

# Copy each node's TLS cert and regtest macaroons to creds/ for demo services on the host.
# These are test-only credentials; creds/ is gitignored and blocked from Claude's file reads.
export_creds() {
  local n dir
  for n in "${NODES[@]}"; do
    dir="$CREDS_DIR/$n"
    mkdir -p "$dir"
    compose cp "$n:/root/.lnd/tls.cert" "$dir/tls.cert" >/dev/null
    compose cp "$n:/root/.lnd/data/chain/bitcoin/regtest/admin.macaroon" "$dir/admin.macaroon" >/dev/null
    compose cp "$n:/root/.lnd/data/chain/bitcoin/regtest/invoice.macaroon" "$dir/invoice.macaroon" >/dev/null
  done
  log "regtest credentials exported to $CREDS_DIR"
}
