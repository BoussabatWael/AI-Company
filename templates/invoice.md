Status: draft

# Invoice {INV-YYYY-NNN}

**From:** {founder's legal name} · Freelance permit {number}, {free zone}, UAE · {email}
**To:** {client legal name} · {address} · {contact}
**Date:** {YYYY-MM-DD} · **Due:** {date + 14 days} · **Reference:** {SOW reference}

| Item | Amount ({currency}) |
| --- | --- |
| {Scoping week / Build milestone 1 of 2 / Care plan, month} | {amount} |
| **Total** | **{amount}** |

## How to pay (choose one)

1. **Bank transfer (AED, USD or EUR):** {bank name} · {account name} · IBAN {IBAN} · SWIFT {SWIFT}. Put the invoice number in the reference.
2. **Bitcoin over Lightning:** pay {amount in sats} sats to {founder's Lightning address}, with the invoice number in the note.
3. **Bitcoin on-chain:** send {amount in BTC} BTC to {receive address generated for this invoice}.

Bitcoin amounts use {rate source} at {rate} {currency}/BTC on {date, time GST}. The quote is valid for 24 hours, after which we send a fresh one.

---

Rules for whoever drafts this file:

- Only the founder fills in bank details, the Lightning address and receive addresses. Agents never get wallet access.
- Use a fresh on-chain receive address per invoice.
- When paid, the founder records the AED value on the day it arrives in `reports/manager/` for the books.
- Add the VAT registration number (TRN) here once the studio is registered.
