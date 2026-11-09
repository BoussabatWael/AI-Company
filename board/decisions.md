# Decisions waiting for the founder

Newest first. Each item has the question, the options, a recommendation and a deadline. Move answered items to "Decided" with the date and the answer.

## Open

1. **Third-party QR code in the L402 demo (T11).** `lab/l402-demo/web/qr.js` is a close port of Project Nayuki's QR Code generator ([source](https://github.com/nayuki/QR-Code-generator/blob/master/typescript-javascript/qrcodegen.ts), [MIT licence](https://opensource.org/license/mit)). It is copied code, not an installed package, but the landing page serves it to every visitor, and will do so publicly in T15. The MIT licence requires its copyright and permission notice in the file, and that notice is missing (QA finding F1, `reports/qa/2026-11-09-T11-review.md`).
   - Options: (a) keep `qr.js` and add Nayuki's full MIT notice; (b) have Engineering write a QR encoder from the QR standard alone, which takes days and adds no value; (c) drop the QR code, which breaks the phone-wallet flow.
   - Recommendation: (a). It is a well-known library, MIT allows this use, and the fix is a comment block. QA checked that the code decodes correctly.
   - Deadline: 2026-11-24 (T11 due date), before Engineering's fix round ends.

2. **NWC client library for the NWC demo variant (T21).** Engineering proposes one with its maintainer, permissions and risk.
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
