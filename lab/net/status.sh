#!/usr/bin/env bash
# Show the state of the regtest network.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

log "block height: $(btc getblockcount)"
for n in "${NODES[@]}"; do
  info="$(lnc "$n" getinfo)"
  local_sat="$(lnc "$n" channelbalance | jq -r '.local_balance.sat // .balance')"
  printf '%-6s synced=%s active_channels=%s on-chain=%s sat channels(local)=%s sat pubkey=%s\n' \
    "$n" \
    "$(printf '%s' "$info" | jq -r '.synced_to_chain')" \
    "$(printf '%s' "$info" | jq -r '.num_active_channels')" \
    "$(confirmed_balance "$n")" \
    "$local_sat" \
    "$(printf '%s' "$info" | jq -r '.identity_pubkey')"
done
cat <<'EOF'
Host access (regtest only):
  alice  gRPC localhost:10001  REST https://localhost:8081
  bob    gRPC localhost:10002  REST https://localhost:8082
  carol  gRPC localhost:10003  REST https://localhost:8083
  bitcoind RPC localhost:18443 (user lab, password lab)
  TLS certs and macaroons: lab/net/creds/<node>/
EOF
