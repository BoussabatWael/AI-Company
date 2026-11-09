# Approvals

The company prepares, and the founder decides.

## Always needs the founder

| Action | Who decides |
| --- | --- |
| Contacting anyone (email, DM, Nostr or social post) | The founder sends it |
| Sending a proposal, quote, contract or invoice | Founder |
| Merging code into a client repository | Founder, after QA signs off |
| Any mainnet payment or use of real keys | The client, in its own environment |
| Spending money on tools or servers | Founder |
| Installing anything not on the approved list below | Founder |
| Changing permissions or settings | Founder |
| Publishing a demo, write-up or case study | Founder |

## Approved without asking

- Reading and writing files inside this folder.
- `git` for local work, with no push. `jq`, `python3` and `node`, with no new packages.
- `docker` and `docker compose` for the regtest lab in `lab/net/`.
- `lncli` and `bitcoin-cli` inside the lab containers, on regtest only.
- Web search, and reading public web pages for research.

## Approved packages and tools

Add each approval with its date, for example: `2026-11-20 — Aperture (Lightning Labs L402 proxy) for the L402 demo`.

- 2026-11-09 — Aperture (Lightning Labs' L402 reverse proxy, github.com/lightninglabs/aperture), official releases or the `lightninglabs/aperture` Docker image only, for the L402 demo (T11, T15).
