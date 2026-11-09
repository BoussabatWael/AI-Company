# Clients

One folder per client: `clients/<name>/`, created by copying `clients/_template/`.

```text
clients/<name>/
├── CLAUDE.md        # rules for sessions working on this client only
├── sow.md           # the signed statement of work
├── decisions/       # architecture decision(s)
├── call-notes/      # call summaries
├── reports.md       # weekly client updates
└── repo/            # the client's code, cloned without push rights
```

Rules:

- A session works on one client only. It never reads another client's folder.
- No secrets in client folders. The client keeps live keys; sandbox keys come from environment variables set outside this folder.
- Generic patterns move to `lab/` only after every client detail is removed.
