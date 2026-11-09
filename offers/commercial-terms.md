# Commercial terms (DRAFT: a lawyer must review before first use)

- **Price:** fixed at the end of the scoping week, in a statement of work with a scope list and acceptance tests.
- **Payment:** scoping week 100% up front, with the invoice due before kickoff. Builds 50% at signing and 50% at go-live, due within 14 days. Care plans monthly in advance, due before the month starts.
- **Scoping fee:** USD 2,500. A scoping offer is valid for 14 days. The fee is credited in full to the build if the client signs the statement of work within 30 days of receiving it. The credit comes off the build's signing invoice, and any remainder off the go-live invoice.
- **Currency:** invoices in AED, USD or EUR by bank transfer, or in bitcoin, on-chain or over Lightning, at the client's choice. A bitcoin invoice states the BTC amount, the rate used and its source, and the quote is valid for 24 hours.
- **Exchange rates:** prices are set in USD. The same rates convert the scoping credit on an AED or EUR statement of work.
  - AED at the 3.6725 peg.
  - EUR at the European Central Bank's euro reference rate, the last one published on or before the invoice date (proposed; confirm with the accountant at T10). Source: https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html
  - Bitcoin at CoinGecko's bitcoin price in the invoice currency at the time of the quote (proposed; confirm with the accountant at T10). Source: https://www.coingecko.com/en/coins/bitcoin
- **Transfer fees:** the client pays all transfer fees, so the full invoice amount arrives.
- **Scope:** anything outside the statement of work is a change request, quoted before work starts.
- **Acceptance:** the build is accepted when its acceptance tests pass in a test environment. The client approves go-live and sets the launch limits.
- **Fixes:** 30 days of fixes covers defects against the acceptance tests, not new features.
- **Care plans:** start after the 30 days of fixes, or after the scoping week for a setup the studio did not build. They run month to month, with 30 days' notice.
- **Liability:** capped at the fees paid, with no liability for indirect loss or lost digital assets.
- **Code ownership:** the client owns code written for it. The studio keeps its own tools and generic patterns, and the client gets a permanent licence to use them.
- **AI use:** AI tools are used under the founder's review. Client code and data stay in the client's own folder and sessions, and no live credentials are shared with the studio.
- **Custody:** the client holds all keys and funds. The studio receives sandbox keys or read-only monitoring access only.
- **Design partners:** up to two builds at 40% off, only in exchange for a public case study and a reference call. The 40% comes off the build's list price, before the scoping credit. Design partners pay the full scoping fee. The duties, when they are due and what happens if they are not met are in the design-partner section of the statement of work.
- **Insurance:** get a quote before the first contract, and check whether it covers lost digital assets.

## Open questions for the lawyer

1. Liability cap wording and exclusions under UAE law, for clients abroad.
2. Whether the freelance permit allows this activity and contracting with foreign companies.
3. Confirm the founder's bitcoin receipts (on-chain and Lightning) fit the central-bank payment-token rules, and how to record them for VAT and tax.
4. VAT treatment of services to clients outside the UAE (expected: zero-rated).
5. Whether the AI-use clause must name the AI provider and get the client's consent to send code and data to it.
6. Care plans: month to month with 30 days' notice, starting after the fixes period or after the scoping week. Is this wording enough, and is a minimum term needed?
7. The design-partner section of `templates/statement-of-work.md`: the duties, the proposed deadlines, and invoicing the discount if the client does not deliver.
8. The whole of `templates/scoping-agreement.md`. Nothing is signed before the lawyer approves it.
