#!/usr/bin/env python3
"""Build the office board's data from the board files.

Reads board/tasks.md, board/decisions.md and sales/pipeline.md, and writes
board/office/tasks.json, decisions.json and pipeline.json. The manager uploads
these three files to the Studio Office Board after every board change.

Standard library only. Run from anywhere:  python3 board/snapshot.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "board" / "office"


def clean(text):
    """Remove Markdown emphasis and code marks from a cell."""
    return re.sub(r"[`*]", "", text).strip()


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def tables(text, first_header):
    """Return the rows of every Markdown table whose first header cell matches."""
    rows, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines):
            header = split_row(line)
            divider = lines[i + 1].replace("|", "").strip()
            if header[0] == first_header and divider and set(divider) <= set("-: "):
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = split_row(lines[i])
                    if len(cells) == len(header):
                        rows.append(dict(zip(header, cells)))
                    i += 1
                continue
        i += 1
    return rows


def build_tasks():
    text = (ROOT / "board" / "tasks.md").read_text(encoding="utf-8")
    return [
        {
            "id": clean(r["ID"]),
            "task": clean(r["Task"]),
            "owner": clean(r["Owner"]),
            "due": clean(r["Due"]),
            "status": clean(r["Status"]).lower(),
            "output": clean(r["Output"]),
        }
        for r in tables(text, "ID")
    ]


def build_decisions():
    text = (ROOT / "board" / "decisions.md").read_text(encoding="utf-8")
    open_part, _, decided_part = text.partition("## Decided")
    rows = []

    items = re.split(r"\n(?=\d+\. \*\*)", open_part)
    for item in items:
        head = re.match(r"\d+\. \*\*(.+?)\*\*\s*(.*)", item.strip(), re.S)
        if not head:
            continue
        body = head.group(2)
        deadline = re.search(r"Deadline:\s*(\d{4}-\d{2}-\d{2})", body)
        rec = re.search(r"Recommendation:\s*(.+)", body)
        rows.append(
            {
                "title": clean(head.group(1)).rstrip("."),
                "status": "open",
                "detail": clean(rec.group(1)) if rec else "",
                "deadline": deadline.group(1) if deadline else "",
                "date": "",
            }
        )

    for r in tables(decided_part, "Date"):
        decision = r["Decision"]
        title = re.match(r"\*\*(.+?):\*\*\s*(.*)", decision)
        rows.append(
            {
                "title": clean(title.group(1)) if title else clean(decision)[:40],
                "status": "decided",
                "detail": clean(title.group(2)) if title else clean(decision),
                "deadline": "",
                "date": clean(r["Date"]),
            }
        )
    return rows


def build_pipeline():
    text = (ROOT / "sales" / "pipeline.md").read_text(encoding="utf-8")
    fields = {
        "Leads": "leads",
        "Contacted": "contacted",
        "Replied": "replied",
        "Calls": "calls",
        "Scoping signed": "scoping_signed",
        "Builds signed": "builds_signed",
    }
    rows = []
    for r in tables(text, "Week of"):
        row = {"week_of": clean(r["Week of"])}
        for label, key in fields.items():
            row[key] = int(clean(r[label]) or 0)
        rows.append(row)
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    outputs = {
        "tasks.json": build_tasks(),
        "decisions.json": build_decisions(),
        "pipeline.json": build_pipeline(),
    }
    for name, rows in outputs.items():
        (OUT / name).write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main()
