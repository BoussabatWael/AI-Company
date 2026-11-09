#!/usr/bin/env bash
# Run the L402 demo tests on a fresh regtest network, in one command:
#   1. stop the demo and wipe its state,
#   2. rebuild the lab from nothing with ../net/reset.sh,
#   3. start the demo with ./up.sh,
#   4. run tests.py and save the output to run/test-results.txt.
# Options: --no-reset skips step 2 and tests the lab as it is.
#          Any other arguments pick tests by number, for example: ./test.sh --no-reset 1 2
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools
require_regtest

reset=yes
if [ "${1:-}" = "--no-reset" ]; then
  reset=no
  shift
fi

# The demo must be down first: Aperture sits on the lab's network, and reset.sh removes that network.
"$DEMO_DIR/down.sh" --wipe
if [ "$reset" = yes ]; then
  log "rebuilding the regtest lab from nothing (../net/reset.sh)"
  "$NET_DIR/reset.sh"
fi
"$DEMO_DIR/up.sh"

log "running tests"
python3 "$DEMO_DIR/tests.py" "$@" 2>&1 | tee "$RUN_DIR/test-results.txt"
