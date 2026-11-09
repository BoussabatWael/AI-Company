# How the studio works

## The company

- **Founder:** sales calls, architecture, final review and every approval. 10–25 hours a week.
- **Studio Manager (CEO session):** the only session the founder talks to. Plans the week, assigns tasks, reads reports and sends the 08:00 brief.
- **Departments from day 1:** Leads, Proposals, Engineering, QA and Security.
- **Added later:** Docs and Delivery (at the first signed client) and Care (at the first care plan).

## How work moves

1. The founder tells the manager what matters.
2. The manager writes tasks to `board/tasks.md` (ID, task, owner, due date, status), then starts or messages that department's session.
3. The department reads its job file and open tasks, does the work, and writes a report to `reports/<department>/`.
4. The manager reads the reports, updates the board, and puts anything that needs the founder in `board/decisions.md`.
5. The founder decides. Nothing leaves the studio before that.

The board file is the record. Sessions do not remember past conversations, so anything that matters goes into a file.

## Starting a session

- **Manager:** "You are the Studio Manager. Read CLAUDE.md, team/README.md and team/jd/manager.md, then give me today's brief."
- **Department:** "You are <Department>. Read CLAUDE.md, team/README.md and team/jd/<file>.md, then work on your open tasks in board/tasks.md."
- QA always reviews in a fresh session that sees the code and the test results, not Engineering's reasoning.

## Routines (Gulf Standard Time)

| When | Who | What |
| --- | --- | --- |
| Daily 08:00 | Manager | Brief: decisions waiting, today's tasks, blockers, pipeline counts |
| Monday 09:00 | Leads | The week's scored lead list in `leads/` |
| Sunday 21:30 | Manager | Weekly review in `reports/manager/`: what went wrong, the fix, what changes next week |
| Friday 16:00 | Docs and Delivery | Weekly client updates (starts with the first client) |

The first three run as scheduled tasks in the Claude desktop app (sidebar → Scheduled): `studio-daily-brief`, `studio-weekly-leads` and `studio-weekly-review`. They start a few minutes after the hour, and only while the app is open; a missed run happens at the next launch. The Friday routine is added when Docs and Delivery starts.

## Office board

The live office board is at https://claude.ai/artifact/Pan2W59WuC6XQRKYN2MjvR. It shows decisions and tasks waiting for the founder, each department's status, the 60-day gates and every task. The manager refreshes it from the board files, as described in `team/office-board.md`.

## Task statuses

`open` → `doing` → `review` (waiting for QA or the founder) → `done`, or `blocked` with the reason.

## Autonomy

A department gets more freedom only when the founder changes a permission rule in `.claude/settings.json` or the approved list in `team/approvals.md`. A title or level alone changes nothing.

## The weekly library hour

Once a week a department may propose a new skill, plugin or tool in `board/decisions.md`. The proposal says what it adds, who maintains it, what it can access, and the risk. Nothing is installed before the founder approves it.
