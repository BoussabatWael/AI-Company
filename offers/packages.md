# Packages and prices

Starting prices to test with the first clients. They are not market data. Prices are in USD. Invoices can be paid by bank transfer in AED (at the 3.6725 peg), USD or EUR, or in bitcoin on-chain or over Lightning.

**Design partners:** up to two builds at 40% off, only in exchange for a public case study and a reference call.

| Package | Outcome for the client | Target timeline | Starting price (USD) |
| --- | --- | --- | --- |
| Scoping week | Architecture recommendation, cost estimate, fixed-price statement of work | 1 week | 2,500, credited to the build |
| Lightning checkout | Customers pay by Lightning at checkout; orders are marked paid automatically | 2 weeks | 8,000 |
| Agent-payable API | AI agents pay per request through L402, or x402's Lightning scheme once stable | 2–3 weeks | 10,000–15,000 |
| Global payouts | Sellers or creators paid in seconds, with limits, approvals and reports | 3–4 weeks | 15,000–25,000 |
| Stablecoin pilot | Send and receive USDT over Lightning through Taproot Assets | 4–6 weeks | Fixed after scoping |
| Exchange rail | Lightning deposits and withdrawals, with liquidity, monitoring and hot-wallet limits | 6 weeks | 30,000–50,000 |
| Care plan | Monitoring, upgrade pull requests, liquidity recommendations, business-hours incident response, monthly report | Monthly | Hosted setup 500–1,000; self-hosted node 1,500–3,000; exchange rail from 4,000 |

## Every build includes

- A written architecture decision: custody, provider choice, fees, and how inbound liquidity is bought, refilled and paid for.
- Code delivered in the client's own repository.
- The payment-safety rules in `team/jd/engineering.md`.
- Tests before real money: node-based builds on regtest, hosted builds in the provider's sandbox, then one small mainnet payment by the client with low limits.
- A security review and a launch checklist.
- A handover session and 30 days of fixes after launch.

## Who holds the keys

The client holds the keys and funds in every package. The studio never holds a credential that can spend.

| Package | Who holds keys and funds | What the studio gets |
| --- | --- | --- |
| Checkout on a hosted provider | The client, in its own provider account | Sandbox keys only |
| Checkout or L402 on a self-hosted node | The client: seed, backups, admin access | Read-only monitoring, on a care plan |
| Payouts and exchange rail | The client, whose own system signs payouts | No spending rights |
| Stablecoin pilot | The client's LND and Taproot Assets node | Same as a self-hosted node |
| Care plan | The client | Read-only monitoring; changes ship as pull requests or runbook steps |

## Rules for the stablecoin pilot

Sold only after the studio has a working regtest demo. It needs LND with Taproot Assets, an asset channel to a node holding USDT liquidity, and wallets that support it. It is not offered to EU users without the client's legal sign-off.

## Care response hours

Monday to Friday, 12:00–20:00 Gulf Standard Time, with a first response within 4 hours inside those hours. No 24/7 cover. Every runbook shows the client how to pause payments.
