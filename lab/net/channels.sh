#!/usr/bin/env bash
# Open the lab channels:
#   bob -> alice  (alice can receive: the demo services sit on alice)
#   alice -> carol (alice can pay out: carol is the payout recipient)
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

CHANNEL_SAT=1000000

# open_channel <from> <to>
open_channel() {
  local from="$1" to="$2" pk
  pk="$(pubkey "$to")"
  if has_channel_with "$from" "$pk"; then
    log "$from -> $to: channel already exists"
    return 0
  fi
  lnc "$from" connect "$pk@$to:9735" >/dev/null 2>&1 || true
  lnc "$from" openchannel --node_key "$pk" --local_amt "$CHANNEL_SAT" >/dev/null
  log "$from -> $to: opening a $CHANNEL_SAT sat channel"
}

wait_all_synced
open_channel bob alice
open_channel alice carol

mine 6
retry 60 has_active_channels bob 1 || die "bob's channel did not become active."
retry 60 has_active_channels alice 2 || die "alice's channels did not become active."
retry 60 has_active_channels carol 1 || die "carol's channel did not become active."
log "channels active: alice=$(active_channels alice) bob=$(active_channels bob) carol=$(active_channels carol)"
