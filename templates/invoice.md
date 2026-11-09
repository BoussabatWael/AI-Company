Status: draft

# Invoice {INV-YYYY-NNN}

**From:** {founder's legal name} · Freelance permit {number}, {free zone}, UAE · {email}
**To:** {client legal name} · {address} · {contact}
**Date:** {YYYY-MM-DD} · **Due:** {build milestone: date + 14 days / scoping week: before kickoff on {date} / care plan: before {month} starts} · **Reference:** {scoping agreement or SOW reference}

| Item | Amount ({currency}) |
| --- | --- |
| {Scoping week / Build milestone 1 of 2, 50% at signing / Build milestone 2 of 2, 50% at go-live / Care plan, {month}} | {amount} |
| {Design partner only: 40% design-partner discount on this milestone, SOW section 7} | −{amount} |
| {Build invoices only: scoping fee credit, USD 2,500{ at {rate}}} | −{amount} |
| **Total** | **{amount}** |

Prices are set in USD. AED amounts use the 3.6725 peg. EUR amounts use the European Central Bank's euro reference rate (proposed; confirm with the accountant at T10), the last one published on or before the invoice date: {rate} USD per EUR on {date}.

## How to pay (choose one)

1. **Bank transfer (AED, USD or EUR):** {bank name} · {account name} · IBAN {IBAN} · SWIFT {SWIFT}. Put the invoice number in the reference.
2. **Bitcoin over Lightning:** pay {amount in sats} sats to {founder's Lightning address}, with the invoice number in the note.
3. **Bitcoin on-chain:** send {amount in BTC} BTC to {receive address generated for this invoice}.

Bitcoin amounts use CoinGecko's bitcoin price in {currency} (proposed; confirm with the accountant at T10) at {rate} {currency}/BTC on {date, time GST}. The quote is valid for 24 hours, after which we send a fresh one.

Whichever you choose, you pay all transfer fees, so the full amount arrives.

---

Rules for whoever drafts this file:

- Only the founder fills in bank details, the Lightning address and receive addresses. Agents never get wallet access.
- Use a fresh on-chain receive address per invoice.
- Rate sources: ECB euro reference rates, https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html, and CoinGecko, https://www.coingecko.com/en/coins/bitcoin. Remove the "(proposed; ...)" notes once the accountant confirms them at T10.
- Scoping credit: only if the client signed the statement of work within 30 days of receiving it. It comes off the signing invoice, up to that invoice's amount, and any remainder off the go-live invoice. On an AED or EUR invoice, convert it at the rates above.
- Design partner: show each build milestone at the list price and the 40% discount on its own line, then the credit. The scoping week invoice has no discount.
- Delete the lines that do not apply.
- When paid, the founder records the AED value on the day it arrives in `reports/manager/` for the books.
- Add the VAT registration number (TRN) here once the studio is registered.
