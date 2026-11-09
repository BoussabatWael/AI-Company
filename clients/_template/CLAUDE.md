# Client: {name}

This session works on {name} only. The studio rules in the top-level `CLAUDE.md` still apply.

- Never read or copy files from another client's folder.
- Code lives in `repo/`, cloned without push rights. Work on a branch named `studio/<task-id>`. The founder merges after QA.
- No secrets here. The client keeps live keys. Sandbox keys come from environment variables set outside this folder.
- Scope is in `sow.md`. Anything outside it is a change request: write it to `../../board/decisions.md` tagged `[{name}]`.
- Weekly updates go in `reports.md`, using `../../templates/client-report.md`.
