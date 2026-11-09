Status: draft (terms follow offers/commercial-terms.md; use only the lawyer-reviewed version)

# Statement of work: {Company} — {Package}

Date: {YYYY-MM-DD} · Reference: {SOW-YYYY-NNN}

## 1. Background

{What the client wants and why now, in two sentences.}

## 2. Scope

**In scope:**
- {deliverable}

**Out of scope:**
- {item} — any of these becomes a change request.

## 3. Custody and access

| Item | Held by | Studio access |
| --- | --- | --- |
| Keys and funds | Client | None |
| Provider account | Client | Sandbox keys only; the client adds live keys to its own secrets store |
| Production monitoring | Client | Read-only, if a care plan is signed |

## 4. Acceptance tests

| Test | Expected result |
| --- | --- |
| {test} | {result} |

The build is accepted when all tests pass in a test environment. The client approves go-live and sets the launch limits.

## 5. Timeline

| Milestone | Date |
| --- | --- |
| Kickoff | {date} |
| Build ready for review | {date} |
| Go-live (client) | {date} |
| Fixes period ends | go-live + 30 days |

## 6. Price and payment

Fixed price: {amount} {currency}. 50% at signing, 50% at go-live, each due within 14 days.

The USD 2,500 scoping fee is credited if this statement of work is signed by {date received + 30 days}. The credit comes off the signing invoice, and any remainder off the go-live invoice. For an AED or EUR price, the credit converts at the rates in the commercial terms.

Paid by bank transfer in AED, USD or EUR, or in bitcoin, on-chain or over Lightning, at the client's choice. The client pays all transfer fees. Exchange rates are as in the commercial terms.

## 7. Design-partner terms (optional: delete if the client is not a design partner)

Draft for the T16 lawyer review. The periods in braces are proposals.

The build's list price is {amount} {currency}. The client pays 40% less, the fixed price in section 6, only in exchange for both duties below. The scoping fee is not discounted, and the credit comes off after the discount.

| Duty | When it is due |
| --- | --- |
| A public case study about this build, written by the studio. The client may correct facts and remove confidential details. | The client approves the text within {10} working days of receiving the draft, and it is published within {60} days of go-live |
| One reference call of up to {30} minutes with a prospective client the studio introduces | On request, within {12} months of go-live |

If the client does not approve the case study or take the reference call when due, the studio invoices the discount, {amount} {currency}, due within 14 days.

## 8. Change requests

Anything outside section 2 is quoted in writing before work starts.

## 9. Fixes

Defects against the acceptance tests are fixed free for 30 days after go-live. New features are change requests.

## 10. Liability, code ownership, AI use, care plans

As in the commercial terms attached.

## 11. Sign-off

Client: {name, role, date} · Studio: {name, date}
