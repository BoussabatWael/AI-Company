# Decisions waiting for the founder

Newest first. Each item has the question, the options, a recommendation and a deadline. Move answered items to "Decided" with the date and the answer.

## Open

Items 1–6 come from the T07 check of `offers/` and `templates/`. Details and sources: `reports/proposals/2026-11-09-T07.md`.

1. **What to sell Bitcoin companies, the first segment.** The report says they buy "a maintenance retainer: upgrades, fixes and on-call advice", and `sales/outreach/templates.md` offers to take a backlog item off their plate in two to four weeks. No package in `offers/packages.md` fits: the care plan covers monitoring, upgrade pull requests, liquidity advice and business-hours incident response, not fixes or advice, and does not say whether it covers a system the studio did not build. Care plans also have no minimum term, notice period or start date.
   - Options: (a) backlog items go through a scoping week and a fixed-price statement of work, and a care plan (self-hosted node tier) can follow a scoping week on a setup the studio did not build; (b) a new retainer package with its own price; (c) only scoped builds for this segment.
   - Recommendation: (a), with "business-hours advice" instead of "on-call advice", since there is no 24/7 cover. Care plans start after the 30 days of fixes and run month to month with 30 days' notice, for the T16 lawyer review. No new prices.
   - Deadline: 2026-11-16 (first outreach).
2. **The scoping agreement is missing.** `templates/scoping-offer.md` and the report's Sales playbook say the client signs "the short scoping agreement" from `templates/`, but there is none. The commercial terms need a lawyer review before first use, and T16 is due 2026-11-27, after outreach starts.
   - Options: (a) Proposals drafts `templates/scoping-agreement.md` now from `offers/commercial-terms.md`, it joins the T16 review, and nothing is signed before the lawyer approves; (b) wait for the lawyer to supply one.
   - Recommendation: (a), and bring T16 forward if a call is booked before 2026-11-27.
   - Deadline: 2026-11-16.
3. **Scoping-fee rules.** The scoping offer adds two terms found nowhere else: it is valid for 14 days, and the USD 2,500 credit holds only if the statement of work is signed within 30 days. Also unstated: when the scoping invoice is due (the invoice template says 14 days; the terms say 100% up front), which build invoice the credit comes off, and how it works with the 40% design-partner price. Example: a design-partner checkout is 4,800, so its signing invoice of 2,400 is smaller than the 2,500 credit.
   - Options: keep, change or drop each rule.
   - Recommendation: keep the 14-day validity and the 30-day window; the scoping invoice is due before kickoff; the scoping week stays at full price for design partners; the 40% comes off the build's list price, then the credit comes off the signing invoice and any remainder off the go-live invoice. Proposals then writes these into `offers/commercial-terms.md` and the templates.
   - Deadline: 2026-11-20.
4. **Exchange rates and transfer fees.** Prices are in USD. `offers/packages.md` converts AED at the 3.6725 peg, but `offers/commercial-terms.md` does not; nothing sets the rate for EUR invoices or for the USD 2,500 credit on an AED or EUR statement of work; the bitcoin rate source is a blank in `templates/invoice.md`; and nothing says who pays bank-transfer fees.
   - Options: a named rate or source for each, chosen by you.
   - Recommendation: AED at the 3.6725 peg; EUR at one named public reference rate on the invoice date; bitcoin at one named price source at the time of the quote; the client pays all transfer fees so the full amount arrives. Add them to the commercial terms and confirm with the accountant at T10.
   - Deadline: 2026-11-20 (T10 meeting).
5. **Design-partner duties in writing.** The 40% is only for a public case study and a reference call (decided 2026-11-09), but no template records those duties, when they are due, or what happens if the client does not deliver. The report's Sales playbook answers "You are new" with "40% off in exchange for a reference", without the case study.
   - Options: (a) Proposals adds an optional design-partner section to the statement of work and a discount line to the invoice, for the T16 review; (b) the lawyer drafts a separate side letter.
   - Recommendation: (a), and you correct the playbook line in the report.
   - Deadline: 2026-11-20.
6. **Wording fixes to match the report.** Eight small changes in `offers/` (T07 report, items 5–12): the fuller custody table, the payment-safety rules written out, "only" in the design-partner rule, "(UTC+4)", "Scoping checks all three", and an AI-provider consent question for the lawyer. Two lines in the report's Sales playbook for you to change (items 13–14). No price or term changes.
   - Options: approve all, approve some, or reject.
   - Recommendation: approve all; Proposals applies the `offers/` changes in one commit.
   - Deadline: 2026-11-14.
7. **NWC client library for the NWC demo variant (T21).** Engineering proposes one with its maintainer, permissions and risk.
   - Recommendation: decide when Engineering proposes it, before T21 starts.
   - Deadline: 2026-11-30.

## Decided

| Date | Decision |
| --- | --- |
| 2026-11-09 | **Prices:** keep the list prices. The 40% design-partner discount is offered only in exchange for a public case study and a reference call. |
| 2026-11-09 | **Getting paid:** bank transfer in AED, USD or EUR, or bitcoin on-chain or over Lightning to the founder's own Wallet of Satoshi. The founder fills in payment details; agents never get wallet access. Each bitcoin receipt is recorded at its AED value on the day it arrives. Raise it with the accountant at the T10 meeting. |
| 2026-11-09 | **Public L402 demo hosting:** both. First a small VPS with LND and Aperture (seed stays on that server). Then a variant on a hosted wallet with an NWC connection limited to `make_invoice` and `lookup_invoice`, using a small custom L402 middleware. |
| 2026-11-09 | **Aperture approved:** Lightning Labs' L402 proxy, official releases or the `lightninglabs/aperture` Docker image only, for the L402 demo (T11, T15). |
| 2026-11-09 | **lnget not approved:** the L402 demo keeps `curl` and `lncli` for the agent example and the landing page. Revisit only if a prospect asks for it. |
| 2026-11-09 | **Outreach channels:** email, plus Nostr DMs through the founder's remote signer where the contact is active on Nostr. |
