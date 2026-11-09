#!/usr/bin/env bash
# Destroy the network and build it again from nothing: start, fund, open channels, smoke test.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

log "removing containers and all regtest state"
compose down --volumes --remove-orphans
rm -rf -- "$CREDS_DIR"

"$NET_DIR/up.sh"
"$NET_DIR/fund.sh"
"$NET_DIR/channels.sh"
"$NET_DIR/smoke.sh"
"$NET_DIR/status.sh"
