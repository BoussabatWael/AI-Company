#!/usr/bin/env bash
# Start the L402 demo: Aperture (Docker), then api.py and edge.py on this machine.
# Needs the regtest lab running: ../net/up.sh (or ../net/reset.sh for a fresh one).
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools
require_regtest

[ -r "$L402_LND_TLS_CERT" ] || die "no TLS cert at $L402_LND_TLS_CERT. Run ../net/up.sh first."
[ -r "$L402_LND_INVOICE_MACAROON" ] || die "no invoice macaroon at $L402_LND_INVOICE_MACAROON. Run ../net/up.sh first."
case "$(basename "$L402_LND_INVOICE_MACAROON")" in
  admin.macaroon) die "refusing the admin macaroon: the demo needs only invoice.macaroon." ;;
esac

mkdir -p "$RUN_DIR"
chmod 700 "$RUN_DIR"

# The key Aperture adds to every request it lets through; api.py refuses requests without it.
if [ ! -s "$L402_UPSTREAM_KEY_FILE" ]; then
  (umask 077 && python3 -c 'import secrets; print(secrets.token_hex(32))' > "$L402_UPSTREAM_KEY_FILE")
fi

# Write run/aperture.yaml from the template.
(umask 077 && python3 - "$DEMO_DIR/aperture.yaml.tmpl" "$RUN_DIR/aperture.yaml" <<'EOF'
import os, string, sys
src, dst = sys.argv[1], sys.argv[2]
with open(os.environ["L402_UPSTREAM_KEY_FILE"]) as f:
    key = f.read().strip()
values = dict(os.environ, L402_UPSTREAM_KEY=key)
price = values["L402_PRICE_SAT"]
if not price.isdigit() or int(price) < 1:
    sys.exit("L402_PRICE_SAT must be a whole number of sats, 1 or more (0 would serve the API for free)")
with open(src) as f:
    text = string.Template(f.read()).substitute(values)
with open(dst, "w") as f:
    f.write(text)
EOF
)

log "starting Aperture ($L402_APERTURE_IMAGE) on 127.0.0.1:$L402_APERTURE_PORT, backend $L402_LND_HOST"
compose up -d --force-recreate >/dev/null

start_process() {
  local name="$1" script="$2"
  if pid_alive "$name"; then
    stop_process "$name"
  fi
  nohup python3 "$DEMO_DIR/$script" >> "$RUN_DIR/$name.log" 2>&1 &
  echo $! > "$RUN_DIR/$name.pid"
}

start_process api api.py
start_process edge edge.py

wait_http 20 "http://127.0.0.1:$L402_API_PORT/healthz" 200 || die "api.py did not start. See $RUN_DIR/api.log"
wait_http 20 "http://127.0.0.1:$L402_EDGE_PORT/healthz" 200 || die "edge.py did not start. See $RUN_DIR/edge.log"
# End to end: an unpaid request must get 402 from Aperture through the edge.
wait_http 60 "http://127.0.0.1:$L402_EDGE_PORT/v1/fees" 402 \
  || die "no 402 from Aperture. See: docker compose -f $DEMO_DIR/docker-compose.yml logs aperture"

log "demo is up ($L402_NETWORK, $L402_PRICE_SAT sat per request, data mode $L402_MODE)"
log "landing page: $L402_PUBLIC_URL/"
log "paid API:     $L402_PUBLIC_URL/v1/fees"
log "agent demo:   $DEMO_DIR/agent.sh"
