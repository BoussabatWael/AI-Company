#!/usr/bin/env bash
# Stop the L402 demo. Keeps Aperture's token secrets and the spent-token list,
# unless you pass --wipe, which deletes them and every token already sold.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

stop_process edge
stop_process api

if [ "${1:-}" = "--wipe" ]; then
  compose down --volumes --remove-orphans >/dev/null 2>&1 || true
  rm -rf -- "$RUN_DIR"
  log "demo stopped and wiped (Aperture data, spent tokens, upstream key, logs)"
else
  compose down --remove-orphans >/dev/null 2>&1 || true
  log "demo stopped; state kept. Start it again with ./up.sh"
fi
