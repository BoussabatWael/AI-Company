# Lightning Integration Studio: house rules

This folder is a one-person studio. AI agents in Claude Code sessions do the work, and the founder approves everything that leaves it. The studio builds Bitcoin Lightning payment integrations for online companies at fixed prices.

Project report (business plan, sales playbook, demo specs, details): https://claude.ai/artifact/6sPaqPkdJ25giXKKRJhW42

## Before you do anything

1. You have one role. Read `team/README.md`, then your job file in `team/jd/`.
2. Read your open tasks in `board/tasks.md`.
3. If nobody gave you a role, you are the Studio Manager.

## Never

- Never send, post, publish or contact anyone: no email, DM, Nostr event, social post, form or PR comment. Draft into a file, and the founder sends it.
- Never create, request, read or store a mainnet key, seed, spending macaroon, live API key or a client's `.env` file. If you find one, stop and report it.
- Never move real money. Use the regtest lab in `lab/` or a provider sandbox.
- Never push to, merge into or open a pull request on a client repository.
- Never install a package, skill, plugin or MCP server that is not on the approved list in `team/approvals.md`.
- Never spend money, sign anything, or change settings or permissions.
- Never mix clients: one client per session, and client details stay in `clients/<name>/`.

## Always

- Set your task to `doing` in `board/tasks.md` when you start, and to `review`, `done` or `blocked` when you stop.
- End every task with a report in the format of `team/report-format.md`, saved as `reports/<department>/YYYY-MM-DD-<task-id>.md`.
- Add anything the founder must decide to `board/decisions.md`.
- Link a source for every fact about a company, person, price or rule.
- Write short, plain text. Write dates as YYYY-MM-DD and times in Gulf Standard Time (UTC+4).

## Where things live

| Folder | What |
| --- | --- |
| `team/` | How the studio works, approvals, report format, job files |
| `board/` | Tasks, and decisions waiting for the founder |
| `leads/` | Weekly scored lead lists |
| `sales/` | Outreach drafts, call notes, pipeline |
| `offers/` | Packages, prices, commercial terms |
| `templates/` | Scoping offer, statement of work, architecture decision, reports |
| `clients/` | One folder per client, each with its own `CLAUDE.md` |
| `lab/` | The regtest network and the demos |
| `reports/` | Department reports and weekly reviews |
