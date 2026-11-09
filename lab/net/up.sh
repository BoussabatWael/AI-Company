#!/usr/bin/env bash
# Start the regtest network (bitcoind + alice, bob, carol). Safe to run again; it keeps existing state.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

log "starting containers"
compose up -d

retry 60 btc getblockchaininfo || die "bitcoind did not start. Check: docker compose -f $NET_DIR/docker-compose.yml logs bitcoind"
ensure_wallet

height="$(btc getblockcount)"
if [ "$height" -lt 101 ]; then
  log "mining $((101 - height)) blocks so the first coinbase matures"
  mine $((101 - height))
fi

for n in "${NODES[@]}"; do
  retry 60 lnc "$n" getinfo || die "$n did not start. Check: docker compose -f $NET_DIR/docker-compose.yml logs $n"
done

mine 1
wait_all_synced
export_creds
log "network is up at block $(btc getblockcount). Next: ./fund.sh then ./channels.sh, or ./reset.sh for everything."
