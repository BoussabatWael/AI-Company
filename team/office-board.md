# Office board

**Link:** https://claude.ai/artifact/Pan2W59WuC6XQRKYN2MjvR (private: only the founder can open it unless they share it)

It shows what is waiting for the founder (open decisions and founder tasks), each department's status and current task, progress on the 60-day gates, and every task.

## Where its data comes from

```text
board/tasks.md ─┐
board/decisions.md ─┼─> python3 board/snapshot.py ─> board/office/*.json ─> uploaded to the board
sales/pipeline.md ─┘
```

- The page's source is `board/office/index.html`. It is stored in the board as `files/index.html`; to change the page, edit this file and write it back to that document.
- The board's three data sources are `tasks`, `decisions` and `pipeline`. Each points to one uploaded JSON file.

## Refresh (the manager, after board changes and in every daily brief)

1. Run `python3 board/snapshot.py`.
2. For each source whose file changed (`tasks`, `decisions`, `pipeline`):
   1. With the ArtifactData tool, `get` collection `datasets`, doc id `<source>` on the board link. Note its `version` and the old `source.url` (`/_blob/<old id>`).
   2. With the Artifact tool, upload the new file: `publish`, `url` = the board link, `file_path` = `board/office/<source>.json`, `asset: true`. Note the new `/_blob/<new id>`.
   3. With ArtifactData, `update` `datasets/<source>` with `if_version` = the version from step 1: `source.url` = the new url, `updated` = `{at: <now, UTC ISO>, by: "board/snapshot.py"}`, `edit` = `{via: "claude", at: <now, UTC ISO>}`. Send the whole `source` object again (kind, url, name, format).
   4. With the Artifact tool, delete the old upload: `action: "delete"`, `url` = the board link, `path` = the old id.
3. If a step waits for an approval nobody gives, skip it and say so in the brief.

The status of a department comes from its tasks: `Stuck` if any task is blocked, `In review` if any is in review, `Working` if any is in progress, `Ready` if it has open tasks, `Free` if it has none.
