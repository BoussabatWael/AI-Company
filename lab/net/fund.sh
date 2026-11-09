#!/usr/bin/env bash
# Send 1 regtest BTC to each node's on-chain wallet and confirm it.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

for n in "${NODES[@]}"; do
  addr="$(lnc "$n" newaddress p2tr | jq -r '.address')"
  btcw sendtoaddress "$addr" 1 >/dev/null
  log "sent 1 BTC to $n"
done

mine 6
for n in "${NODES[@]}"; do
  retry 60 has_funds "$n" || die "$n has no confirmed funds."
  log "$n on-chain balance: $(confirmed_balance "$n") sat"
done
