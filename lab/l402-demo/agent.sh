#!/usr/bin/env bash
# What an AI agent does with an L402 API, step by step, on the regtest lab:
#   1. call the API and get 402 with a macaroon and an invoice,
#   2. check the invoice, then pay it from bob's node (lncli in the bob container),
#   3. call again with the L402 token and get the data.
# Usage: ./agent.sh [url]     (default: $L402_PUBLIC_URL/v1/fees)
# Limits: refuses invoices above L402_AGENT_MAX_SAT, and caps routing fees at L402_AGENT_FEE_LIMIT_SAT.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools
require_regtest

URL="${1:-$L402_PUBLIC_URL/v1/fees}"
step() { printf '\n\033[1m%s\033[0m\n' "$*"; }

step "1. Ask for the data without paying"
echo "GET $URL"
headers="$(curl -s -D - -o /dev/null "$URL" | tr -d '\r')"
status="$(printf '%s\n' "$headers" | head -n 1 | awk '{print $2}')"
echo "-> HTTP $status"
[ "$status" = "402" ] || die "expected 402 Payment Required, got $status"
challenge="$(printf '%s\n' "$headers" | grep -i '^www-authenticate: L402 ' | head -n 1)"
macaroon="$(printf '%s' "$challenge" | sed -E 's/.*macaroon="([^"]+)".*/\1/')"
invoice="$(printf '%s' "$challenge" | sed -E 's/.*invoice="([^"]+)".*/\1/')"
[ -n "$macaroon" ] && [ -n "$invoice" ] || die "the 402 answer has no L402 challenge"
echo "macaroon: ${macaroon:0:32}... (${#macaroon} chars)"
echo "invoice:  ${invoice:0:32}... (${#invoice} chars)"

step "2. Check the invoice, then pay it from bob's node"
decoded="$(lnc bob decodepayreq "$invoice")"
amount="$(printf '%s' "$decoded" | jq -r '.num_satoshis')"
hash="$(printf '%s' "$decoded" | jq -r '.payment_hash')"
echo "amount: $amount sat, payment hash: $hash"
[ "$amount" -le "$L402_AGENT_MAX_SAT" ] || die "invoice asks $amount sat, above the agent's limit of $L402_AGENT_MAX_SAT sat. Not paying."
result="$(lnc bob payinvoice --force --json --fee_limit "$L402_AGENT_FEE_LIMIT_SAT" "$invoice" 2>/dev/null || true)"
preimage="$(printf '%s' "$result" | jq -rs 'map(select(type == "object" and .status == "SUCCEEDED")) | last | .payment_preimage // empty' 2>/dev/null || true)"
[ -n "$preimage" ] || die "payment failed: $(printf '%s' "$result" | jq -rs 'last | "\(.status // "no status") \(.failure_reason // "")"' 2>/dev/null || echo 'no answer from lncli')"
echo "paid. preimage: ${preimage:0:16}... (proof of payment)"

step "3. Ask again with the L402 token"
echo "Authorization: L402 <macaroon>:<preimage>"
body="$(curl -s -w '\n%{http_code}' -H "Authorization: L402 $macaroon:$preimage" "$URL")"
code="$(printf '%s' "$body" | tail -n 1)"
echo "-> HTTP $code"
printf '%s\n' "$body" | sed '$d' | jq .
[ "$code" = "200" ] || die "the paid request was not served"

step "4. The same token again (each payment buys one answer)"
again="$(curl -s -o /dev/null -w '%{http_code}' -H "Authorization: L402 $macaroon:$preimage" "$URL")"
echo "-> HTTP $again (a new invoice to pay)"
