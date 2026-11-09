#!/usr/bin/env bash
# Smoke test: bob pays alice (receiving works) and alice pays carol (payouts work).
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

# pay <payer> <payee> <sat>
pay() {
  local payer="$1" payee="$2" sat="$3" inv req hash state
  inv="$(lnc "$payee" addinvoice --amt "$sat" --memo "lab smoke test")"
  req="$(printf '%s' "$inv" | jq -r '.payment_request')"
  hash="$(printf '%s' "$inv" | jq -r '.r_hash')"
  lnc "$payer" payinvoice --force "$req" >/dev/null 2>&1 || true
  state="$(lnc "$payee" lookupinvoice "$hash" | jq -r '.state')"
  [ "$state" = "SETTLED" ] || die "$payer -> $payee: $sat sat payment not settled (state: $state)"
  log "$payer -> $payee: $sat sat settled"
}

pay bob alice 1000
pay alice carol 1000
log "smoke test passed"
