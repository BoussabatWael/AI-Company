# Decisions waiting for the founder

Newest first. Each item has the question, the options, a recommendation and a deadline. Move answered items to "Decided" with the date and the answer.

## Open

1. **NWC client library for the NWC demo variant (T21).** Engineering proposes one with its maintainer, permissions and risk.
   - Recommendation: decide when Engineering proposes it, before T21 starts.
   - Deadline: 2026-11-30.

## Decided

| Date | Decision |
| --- | --- |
| 2026-11-09 | **Bitcoin companies (T07):** backlog items are sold as a scoping week plus a fixed-price build; a care plan (self-hosted node tier) may follow a scoping week on a setup the studio did not build; business-hours advice only. Care plans run month to month with 30 days' notice. |
| 2026-11-09 | **Scoping agreement (T07):** Proposals drafts `templates/scoping-agreement.md` for the T16 lawyer review. Nothing is signed before the lawyer approves it; T16 moves earlier if a call is booked before 2026-11-27. |
| 2026-11-09 | **Scoping fee (T07):** offer valid 14 days; credit only if the statement of work is signed within 30 days; invoice due before kickoff; design partners pay the full fee; the 40% comes off the build's list price, then the credit comes off the signing invoice and any remainder off the go-live invoice. |
| 2026-11-09 | **Rates and fees (T07):** AED at the 3.6725 peg; EUR at the ECB euro reference rate and bitcoin at CoinGecko's price, both proposed until the accountant confirms at T10; the client pays all transfer fees. |
| 2026-11-09 | **Design-partner duties (T07):** an optional section in the statement of work and a discount line on the invoice, both for the T16 lawyer review. |
| 2026-11-09 | **Wording fixes (T07):** report items 5–12 applied to `offers/`; the manager fixes items 13–14 in the project report. |
| 2026-11-09 | **Prices:** keep the list prices. The 40% design-partner discount is offered only in exchange for a public case study and a reference call. |
| 2026-11-09 | **Getting paid:** bank transfer in AED, USD or EUR, or bitcoin on-chain or over Lightning to the founder's own Wallet of Satoshi. The founder fills in payment details; agents never get wallet access. Each bitcoin receipt is recorded at its AED value on the day it arrives. Raise it with the accountant at the T10 meeting. |
| 2026-11-09 | **Public L402 demo hosting:** both. First a small VPS with LND and Aperture (seed stays on that server). Then a variant on a hosted wallet with an NWC connection limited to `make_invoice` and `lookup_invoice`, using a small custom L402 middleware. |
| 2026-11-09 | **Aperture approved:** Lightning Labs' L402 proxy, official releases or the `lightninglabs/aperture` Docker image only, for the L402 demo (T11, T15). |
| 2026-11-09 | **lnget not approved:** the L402 demo keeps `curl` and `lncli` for the agent example and the landing page. Revisit only if a prospect asks for it. |
| 2026-11-09 | **QR code kept:** `lab/l402-demo/web/qr.js` stays; Engineering adds Project Nayuki's full MIT notice (QA finding F1). |
| 2026-11-09 | **Outreach channels:** email, plus Nostr DMs through the founder's remote signer where the contact is active on Nostr. |
