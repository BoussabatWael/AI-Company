Status: draft

# Architecture decision: {Company} — {Package}

Date: {YYYY-MM-DD} · Authors: Proposals and Engineering · Reviewed by: QA

## Context

{What the client needs, volumes expected, users and regions, constraints.}

## Options considered

| Option | Fees | Custody | Licensing exposure for the client | Upkeep | Fit |
| --- | --- | --- | --- | --- | --- |
| Hosted processor ({name}) | | | | | |
| Self-hosted node (LND or Core Lightning) | | | | | |
| Nodeless SDK ({name}) | | | | | |
| Enterprise platform ({name}) | | | | | |

## Decision

{The option chosen, in one sentence, and why.}

## Custody

Who holds keys, seeds, backups and admin access. The studio holds no credential that can spend.

## Liquidity

How inbound capacity is obtained (Lightning Service Provider, swaps, or handled by the provider), refilled and paid for, and the expected monthly cost.

## Payment safety

How each rule in `team/jd/engineering.md` is met in this setup.

## Fallback provider

{Name}, behind a thin adapter, and what switching would take.

## Risks and open questions

- {risk or question}: {owner}
