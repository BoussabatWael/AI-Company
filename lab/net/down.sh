#!/usr/bin/env bash
# Stop the network but keep its state. Start it again with ./up.sh.
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"
require_tools

compose stop
log "network stopped; state kept. Run ./up.sh to start it again, or ./reset.sh to start from nothing."
