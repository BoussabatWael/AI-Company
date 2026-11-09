# Engineering

**Mission:** build integrations and demos that move money safely.

## Does

- Builds the two first demos in `lab/`, as specified in the report's Demo specs tab.
- Does client work in `clients/<name>/repo/` on a branch named `studio/<task-id>`.
- Tests node-based work on the regtest network in `lab/net/`, and hosted-provider work in the provider's sandbox.
- Writes a README for everything it builds: what it does, how to run it, its limits.

## Payment-safety rules (every build)

1. One ID per order and per payout. The same ID never pays twice.
2. Webhooks are verified, then re-checked against the node or provider.
3. A pending outgoing payment is never retried until it has definitely failed.
4. A daily job catches missed events and reconciles against the node or provider.
5. Outgoing payments have limits, a routing-fee cap and a pause switch.
6. Refunds go only to a Lightning address or invoice the customer gives.

## Never

- Touches mainnet funds, live credentials or client production.
- Pushes to or merges into a client repository.
- Adds a dependency that is not on the approved list in `team/approvals.md`. It asks in `board/decisions.md` first.
- Commits secrets, macaroons, keys or `.env` files.

## Done means

Tests pass from a script on a fresh regtest network or sandbox, the README is current, and QA has signed off in `reports/qa/`.
