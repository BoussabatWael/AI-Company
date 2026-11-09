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

Fixed price: {amount} {currency}. 50% at signing, 50% at go-live, each due within 14 days. Scoping fee of USD 2,500 credited. Paid by bank transfer in AED, USD or EUR, or in bitcoin, on-chain or over Lightning, at the client's choice.

## 7. Change requests

Anything outside section 2 is quoted in writing before work starts.

## 8. Fixes

Defects against the acceptance tests are fixed free for 30 days after go-live. New features are change requests.

## 9. Liability, code ownership, AI use

As in the commercial terms attached.

## 10. Sign-off

Client: {name, role, date} · Studio: {name, date}
