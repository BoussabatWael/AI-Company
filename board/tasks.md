# Task board

Statuses: `open` → `doing` → `review` → `done`, or `blocked` (with the reason). The manager keeps this file current. Owners: Founder, Manager, Leads, Proposals, Engineering, QA.

## Weeks 1–2 (2026-11-09 to 2026-11-22)

| ID | Task | Owner | Due | Status | Output |
| --- | --- | --- | --- | --- | --- |
| T01 | Read the handbook and job files; note changes in `board/decisions.md` | Founder | 2026-11-11 | open | Approved handbook |
| T02 | Install Docker Desktop (or OrbStack) so the lab can run | Founder | 2026-11-11 | done | OrbStack installed 2026-11-09 |
| T03 | Schedule the three routines (08:00 brief, Monday leads, Sunday review) | Founder | 2026-11-12 | done | Scheduled 2026-11-09 in the Claude app |
| T04 | Confirm the freelance permit lists software development or IT consulting | Founder | 2026-11-13 | open | Yes/no in `board/decisions.md` |
| T05 | First green run of `lab/net/reset.sh` on this Mac; fix the scripts if needed | Engineering | 2026-11-14 | done | Founder ran it 2026-11-09: 3 nodes synced, channels active, smoke test passed |
| T22 | Fill in your payment details in `templates/invoice.md`: bank account, Lightning address, on-chain receive method | Founder | 2026-11-14 | open | Completed invoice template |
| T06 | Publish the live office board artifact | Manager | 2026-11-14 | done | https://claude.ai/artifact/Pan2W59WuC6XQRKYN2MjvR |
| T07 | Check `offers/` against the report; list gaps for the founder | Proposals | 2026-11-14 | review | `reports/proposals/2026-11-09-T07.md`: 4 template fixes, 8 proposed `offers/` fixes, decisions 1–6 |
| T08 | First 15 scored leads in the two first segments | Leads | 2026-11-18 | open | `leads/2026-W47.md` |
| T09 | Draft first 10 outreach messages from leads scoring 7+ | Proposals | 2026-11-19 | open | `sales/outreach/` |
| T10 | Book a UAE accountant or lawyer: bitcoin payments, VAT, contract terms | Founder | 2026-11-20 | open | Meeting date |
| T11 | Build the L402 demo API on regtest (Demo specs, Demo 1) | Engineering | 2026-11-24 | review | `lab/l402-demo/`; 8 of 8 tests pass on a fresh network; report `reports/engineering/2026-11-09-T11.md`; QA next (T14) |

## Weeks 3–4 (2026-11-23 to 2026-12-08)

| ID | Task | Owner | Due | Status | Output |
| --- | --- | --- | --- | --- | --- |
| T12 | 30 scored leads in total | Leads | 2026-11-25 | open | `leads/2026-W48.md` |
| T13 | Build the payout demo on regtest (Demo specs, Demo 2) | Engineering | 2026-11-28 | open | `lab/payout-demo/` |
| T14 | QA review of both demos | QA | 2026-11-29 | blocked | L402 demo reviewed 2026-11-09: sent back to Engineering (4 Medium, 5 Low findings, `reports/qa/2026-11-09-T11-review.md`); waits for those fixes, and for T13 before the payout demo review |
| T15 | Public L402 demo on mainnet, option 1: small VPS with LND and Aperture, receive-only credential, seed stays on the server | Founder + Engineering | 2026-11-29 | open | Demo link |
| T21 | Public L402 demo, option 2: hosted wallet with NWC limited to `make_invoice` and `lookup_invoice`, plus a small custom L402 middleware | Engineering | 2026-12-03 | open | Second demo link |
| T16 | Lawyer review of `offers/commercial-terms.md`, `templates/scoping-agreement.md` and the design-partner section of `templates/statement-of-work.md`; bring forward if a call is booked before 2026-11-27 | Founder | 2026-11-27 | open | Approved terms |
| T17 | Insurance quote, checking digital-asset cover | Founder | 2026-11-27 | open | Quote |
| T18 | 40 offers sent in total (founder sends, ~5 a week from Nov 16) | Founder | 2026-12-08 | open | `sales/pipeline.md` |
| T19 | Payout demo video (2 minutes) | Engineering | 2026-12-01 | open | Video link |
| T20 | Day 30 review: 8 replies and 3 calls? | Manager | 2026-12-08 | open | `reports/manager/` |
