#!/usr/bin/env bash
# Shared settings and helpers for the L402 demo. Source this file from the other scripts; do not run it.
# Works with the bash 3.2 that ships with macOS.
set -euo pipefail

DEMO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NET_DIR="$(cd "$DEMO_DIR/../net" && pwd)"
RUN_DIR="$DEMO_DIR/run"

log() { printf '[l402] %s\n' "$*"; }
die() { printf '[l402] error: %s\n' "$*" >&2; exit 1; }

# Read lab/l402-demo/.env without overriding variables already set in the shell.
if [ -f "$DEMO_DIR/.env" ]; then
  while IFS= read -r line || [ -n "$line" ]; do
    case "$line" in '' | \#*) continue ;; esac
    key="${line%%=*}"
    val="${line#*=}"
    val="${val%\"}"; val="${val#\"}"; val="${val%\'}"; val="${val#\'}"
    case "$key" in L402_*) ;; *) continue ;; esac
    if [ -z "${!key+x}" ]; then export "$key=$val"; fi
  done < "$DEMO_DIR/.env"
fi

# Defaults: the regtest lab (see env.example).
: "${L402_NETWORK:=regtest}"
: "${L402_LND_HOST:=alice:10009}"
: "${L402_LND_TLS_CERT:=../net/creds/alice/tls.cert}"
: "${L402_LND_INVOICE_MACAROON:=../net/creds/alice/invoice.macaroon}"
: "${L402_LND_REST_URL:=https://localhost:8081}"
: "${L402_DOCKER_NETWORK:=ln-lab_default}"
: "${L402_PRICE_SAT:=10}"
: "${L402_MODE:=regtest}"
: "${L402_FEES_URL:=https://mempool.space/api/v1/fees/recommended}"
: "${L402_CACHE_SECONDS:=60}"
: "${L402_EDGE_ADDR:=127.0.0.1}"
: "${L402_EDGE_PORT:=8402}"
: "${L402_PUBLIC_URL:=http://localhost:$L402_EDGE_PORT}"
: "${L402_APERTURE_PORT:=8700}"
: "${L402_API_PORT:=8401}"
: "${L402_API_UPSTREAM:=host.docker.internal:$L402_API_PORT}"
: "${L402_APERTURE_IMAGE:=lightninglabs/aperture:v0.6.0}"
: "${L402_AGENT_MAX_SAT:=100}"
: "${L402_AGENT_FEE_LIMIT_SAT:=10}"

# Relative credential paths start in lab/l402-demo/.
abs_path() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "$DEMO_DIR" "$1" ;; esac; }
L402_LND_TLS_CERT="$(abs_path "$L402_LND_TLS_CERT")"
L402_LND_INVOICE_MACAROON="$(abs_path "$L402_LND_INVOICE_MACAROON")"

export L402_NETWORK L402_LND_HOST L402_LND_TLS_CERT L402_LND_INVOICE_MACAROON L402_LND_REST_URL \
  L402_DOCKER_NETWORK L402_PRICE_SAT L402_MODE L402_FEES_URL L402_CACHE_SECONDS L402_EDGE_ADDR \
  L402_EDGE_PORT L402_PUBLIC_URL L402_APERTURE_PORT L402_API_PORT L402_API_UPSTREAM L402_APERTURE_IMAGE \
  L402_AGENT_MAX_SAT L402_AGENT_FEE_LIMIT_SAT
export L402_APERTURE_URL="http://127.0.0.1:$L402_APERTURE_PORT"
export L402_UPSTREAM_KEY_FILE="$RUN_DIR/upstream.key"
export L402_DB_FILE="$RUN_DIR/edge.sqlite"

compose() { docker compose -f "$DEMO_DIR/docker-compose.yml" "$@"; }
net_compose() { docker compose -f "$NET_DIR/docker-compose.yml" "$@"; }
# lnc <node> <lncli args...>: lncli inside a lab container, regtest only.
lnc() {
  local node="$1"
  shift
  net_compose exec -T "$node" lncli --network=regtest "$@"
}

require_tools() {
  local t
  for t in docker curl jq python3; do
    command -v "$t" >/dev/null 2>&1 || die "$t is not installed."
  done
  docker compose version >/dev/null 2>&1 || die "docker compose is not available."
}

# Refuse anything but regtest unless the caller opts in (task T15 runs on its own server).
require_regtest() {
  if [ "$L402_NETWORK" != "regtest" ] && [ "${L402_ALLOW_NON_REGTEST:-}" != "yes" ]; then
    die "L402_NETWORK is $L402_NETWORK. This studio machine runs regtest only."
  fi
}

# pid_alive <name>: true if run/<name>.pid holds a running process.
pid_alive() {
  local f="$RUN_DIR/$1.pid"
  [ -f "$f" ] && kill -0 "$(cat "$f")" 2>/dev/null
}

stop_process() {
  local name="$1" f="$RUN_DIR/$1.pid" pid i
  if pid_alive "$name"; then
    pid="$(cat "$f")"
    kill "$pid" 2>/dev/null || true
    for i in 1 2 3 4 5 6 7 8 9 10; do
      kill -0 "$pid" 2>/dev/null || break
      sleep 0.5
    done
    kill -9 "$pid" 2>/dev/null || true
    log "stopped $name"
  fi
  rm -f "$f"
}

# wait_http <tries> <url> <expected status>: poll once a second until the URL answers with that status.
wait_http() {
  local tries="$1" url="$2" want="$3" i code
  for ((i = 1; i <= tries; i++)); do
    code="$(curl -s -o /dev/null -m 5 -w '%{http_code}' "$url" || true)"
    [ "$code" = "$want" ] && return 0
    sleep 1
  done
  return 1
}
