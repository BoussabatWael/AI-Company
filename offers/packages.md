# Packages and prices

Starting prices to test with the first clients. They are not market data. Prices are in USD. Invoices can be paid by bank transfer in AED (at the 3.6725 peg), USD or EUR, or in bitcoin on-chain or over Lightning. Payment timing, exchange rates and transfer fees are in `commercial-terms.md`.

**Design partners:** up to two builds at 40% off, only in exchange for a public case study and a reference call. The 40% comes off the build's list price. Design partners pay the full scoping fee.

| Package | Outcome for the client | Target timeline | Starting price (USD) |
| --- | --- | --- | --- |
| Scoping week | Architecture recommendation, cost estimate, fixed-price statement of work | 1 week | 2,500, credited to the build |
| Lightning checkout | Customers pay by Lightning at checkout; orders are marked paid automatically | 2 weeks | 8,000 |
| Agent-payable API | AI agents pay per request through L402, or x402's Lightning scheme once stable | 2–3 weeks | 10,000–15,000 |
| Global payouts | Sellers or creators paid in seconds, with limits, approvals and reports | 3–4 weeks | 15,000–25,000 |
| Stablecoin pilot | Send and receive USDT over Lightning through Taproot Assets | 4–6 weeks | Fixed after scoping |
| Exchange rail | Lightning deposits and withdrawals, with liquidity, monitoring and hot-wallet limits | 6 weeks | 30,000–50,000 |
| Care plan | Monitoring, upgrade pull requests, liquidity recommendations, business-hours advice and incident response, monthly report | Monthly | Hosted setup 500–1,000; self-hosted node 1,500–3,000; exchange rail from 4,000 |

## Work on an existing Lightning setup

For teams that already run Lightning, such as Bitcoin companies short on staff. There is no separate package or price:

- A backlog item, such as an upgrade, a fix or a new feature, is sold as a scoping week plus a fixed-price build. The price is set in the statement of work.
- A care plan (self-hosted node tier) may follow a scoping week on a setup the studio did not build. It starts after that scoping week.
- Advice is given in business hours only. There is no on-call or 24/7 cover.

## Every build includes

- A written architecture decision: custody, provider choice, fees, and how inbound liquidity is bought, refilled and paid for.
- Code delivered in the client's own repository.
- Payment safety by design:
  - One ID per order and per payout, so the same ID never pays twice.
  - Webhooks are verified, then re-checked against the node or provider.
  - A pending outgoing payment is never retried until it has definitely failed.
  - A daily job catches missed events and reconciles against the node or provider.
  - Outgoing payments have limits, a routing-fee cap and a pause switch.
  - Refunds go only to a Lightning address or invoice the customer gives.
- Tests before real money: node-based builds on regtest, hosted builds in the provider's sandbox, then one small mainnet payment by the client with low limits.
- A security review and a launch checklist.
- A handover session and 30 days of fixes after launch.

## Who holds the keys

The client holds the keys and funds in every package. The studio never holds a credential that can spend.

| Package | Who holds keys and funds | What the studio gets |
| --- | --- | --- |
| Checkout on a hosted provider | The client, in its own provider account | Sandbox keys only; the client adds live keys to its own secrets store |
| Checkout or L402 on a self-hosted node | The client: seed, backups, admin access | Read-only monitoring, on a care plan |
| Payouts and exchange rail | The client, whose own system signs payouts | No spending rights; limits are set in code and in the node or provider |
| Stablecoin pilot | The client's LND and Taproot Assets node | Same as a self-hosted node |
| Care plan | The client | Read-only monitoring; changes ship as pull requests or runbook steps the client runs |

## Rules for the stablecoin pilot

Sold only after the studio has a working regtest demo. It needs LND with Taproot Assets, an asset channel to a node holding USDT liquidity, and wallets that support it. Scoping checks all three. It is not offered to EU users without the client's legal sign-off.

## Care response hours

Monday to Friday, 12:00–20:00 Gulf Standard Time (UTC+4), with a first response within 4 hours inside those hours. Advice and incident response run in these hours only; there is no on-call or 24/7 cover. Every runbook shows the client how to pause payments.
