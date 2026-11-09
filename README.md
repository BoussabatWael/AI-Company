# AI-Company: Lightning Integration Studio

A one-person studio that builds Bitcoin Lightning payment integrations for online companies, at fixed prices. AI agents running as Claude Code sessions do the work. The founder approves everything that leaves the studio.

**Status (2026-11-09):** the workspace is set up and the regtest lab runs green. Next come the two demos, the first leads and the first outreach. Checkpoints: Day 30 on 2026-12-08 (8 replies, 3 calls), Day 60 on 2027-01-07 (one paid scoping week or a signed design partner).

The full plan is in the [project report](https://claude.ai/artifact/6sPaqPkdJ25giXKKRJhW42), which has four tabs: Report, Sales playbook, Demo specs and Details.

## How the company works

```mermaid
flowchart LR
    F[Founder] <-->|asks and decides| M[Studio Manager<br/>CEO session]
    M <-->|tasks and reports| D[Departments<br/>one session each]
    D -->|drafts, code, invoices| G{Founder approval}
    G -->|approved| O[Clients, mainnet,<br/>public posts]
```

- The founder talks only to the **Studio Manager**. The manager writes tasks to [`board/tasks.md`](board/tasks.md), starts the department sessions, reads their reports and brings back only decisions.
- Each **department** reads its job file, does its tasks and ends each one with a report in [`reports/`](reports/README.md).
- Nothing leaves the studio without the founder's approval: no message, post, proposal, invoice, merge or payment.
- The live [office board](https://claude.ai/artifact/Pan2W59WuC6XQRKYN2MjvR) shows what waits for the founder, each department's status, the 60-day gates and every task. See [`team/office-board.md`](team/office-board.md).

| Department | Job | Starts |
| --- | --- | --- |
| [Studio Manager](team/jd/manager.md) | Plans, assigns, reads reports, sends the 08:00 brief | Day 1 |
| [Leads](team/jd/leads.md) | Finds and scores companies that need Lightning | Day 1 |
| [Proposals](team/jd/proposals.md) | Outreach drafts, call summaries, scoping offers, statements of work | Day 1 |
| [Engineering](team/jd/engineering.md) | Builds demos and client integrations on regtest or provider sandboxes | Day 1 |
| [QA and Security](team/jd/qa-security.md) | Tests and reviews every change in a fresh session | Day 1 |
| Docs and Delivery | Handover docs and weekly client updates | First signed client |
| Care | Reads monitoring for clients on care plans | First care plan |

## What the studio sells

| Package | Starting price (USD) |
| --- | --- |
| Scoping week | 2,500, credited to the build |
| Lightning checkout | 8,000 |
| Agent-payable API (L402) | 10,000–15,000 |
| Global payouts | 15,000–25,000 |
| Stablecoin pilot (USDT on Lightning) | Fixed after scoping |
| Exchange rail | 30,000–50,000 |
| Care plan | 500–4,000+ a month, by setup |

The client always holds the keys and funds. Details, custody by package and draft terms are in [`offers/`](offers/packages.md).

## Repository layout

| Path | What |
| --- | --- |
| [`CLAUDE.md`](CLAUDE.md) | House rules, loaded automatically by every Claude Code session |
| [`team/`](team/README.md) | How the studio works, [approvals](team/approvals.md), [report format](team/report-format.md), job files |
| [`board/`](board/tasks.md) | [Tasks](board/tasks.md), and [decisions](board/decisions.md) waiting for the founder |
| [`leads/`](leads/README.md) | Weekly scored lead lists, sources and scoring rubric |
| [`sales/`](sales/pipeline.md) | [Pipeline](sales/pipeline.md), [outreach templates](sales/outreach/templates.md), [call notes](sales/call-notes/README.md) |
| [`offers/`](offers/packages.md) | [Packages and prices](offers/packages.md), [commercial terms (draft)](offers/commercial-terms.md) |
| [`templates/`](templates/) | Scoping offer, statement of work, architecture decision, call summary, client report, invoice |
| [`clients/`](clients/README.md) | One folder per client, created from [`clients/_template/`](clients/_template/CLAUDE.md) |
| [`lab/`](lab/README.md) | Regtest Lightning network and the demos |
| [`reports/`](reports/README.md) | Department reports and weekly reviews |
| [`.claude/settings.json`](.claude/settings.json) | Permission rules and sandbox for every session |

## Getting started

### Requirements

- [Claude Code](https://claude.com/claude-code) (desktop app or CLI)
- Docker: [OrbStack](https://orbstack.dev) or Docker Desktop
- `git` and `jq`

### Start the regtest lab

```bash
cd lab/net
./reset.sh    # build from nothing: start, fund, open channels, smoke test
./status.sh   # heights, balances, channels, host ports
./down.sh     # stop, keeping state (./up.sh to start again)
```

Three LND nodes run against a regtest bitcoind: `alice` runs the demo services, `bob` plays the customer or agent, and `carol` receives payouts. See [`lab/README.md`](lab/README.md).

### Start the sessions

Open Claude Code in this folder.

- **Manager:** `You are the Studio Manager. Read CLAUDE.md, team/README.md and team/jd/manager.md, then give me today's brief.`
- **A department:** `You are <Department>. Read CLAUDE.md, team/README.md and team/jd/<file>.md, then work on your open tasks in board/tasks.md.`

### Routines (Gulf Standard Time)

| When | Who | What |
| --- | --- | --- |
| Daily 08:00 | Manager | Brief: decisions waiting, today's tasks, blockers, pipeline |
| Monday 09:00 | Leads | The week's scored lead list |
| Sunday 21:30 | Manager | Weekly review and pipeline counts |
| Friday 16:00 | Docs and Delivery | Weekly client updates (from the first client) |

The first three are scheduled tasks in the Claude desktop app. They run only while the app is open; a missed run happens at the next launch.

## Safety rules

- **No live credentials in the studio.** No mainnet keys, seeds, spending macaroons, live API keys or client `.env` files live on the studio machine. A payment the studio cannot sign cannot be sent.
- **Real money only in client environments.** Real payments happen only in the client's own environment. All studio testing uses regtest or provider sandboxes.
- **Agents draft, the founder sends.** Every email, Nostr DM and post is sent by the founder. Nostr posts are signed through a remote signer (NIP-46).
- **One client per session.** Client data stays in `clients/<name>/`.
- **Enforced by files:** the rules in [`CLAUDE.md`](CLAUDE.md), the permission rules and sandbox in [`.claude/settings.json`](.claude/settings.json) (secret files blocked; push, installs, `curl`, `ssh` and `gh` need approval), and [`.gitignore`](.gitignore) for secrets and regtest credentials.

The sandbox protects `.git/config`, so commands that change git settings (for example `git remote add`) must run outside it.

## Keeping this README current

Update the **Status** line and the package table when [`board/tasks.md`](board/tasks.md) or [`offers/packages.md`](offers/packages.md) change. The Studio Manager checks this README in the Sunday review.
