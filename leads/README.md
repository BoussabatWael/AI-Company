# Leads

Leads writes one file a week: `leads/YYYY-Www.md` (ISO week, e.g. `2026-W47.md`).

## Sources to check each week

| Source | What to look for | Segment |
| --- | --- | --- |
| Bitcoin job boards and career pages | Lightning roles open for more than 30 days | Bitcoin companies |
| GitHub | Company repos with open issues on LND, Core Lightning, LDK, BOLT12 or L402 | Bitcoin companies |
| Nostr and Stacker News | Teams asking for Lightning help, or launching Lightning features | Bitcoin companies |
| MCP registries and API directories | Useful APIs agents call, still sold by API key and card | API and AI companies |
| Hacker News and Product Hunt launches | New developer APIs and agent tools | API and AI companies |
| The founder's network | Lightning and Nostr developers, and their employers | Both |

Public business information only. Follow each site's terms. Never collect personal data beyond a work contact.

## Score (0–2 per line, 10 maximum)

| Criterion | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Uses Lightning or bitcoin | No | Plans to | In production |
| Hiring or backlog signal | None | Indirect | Open Lightning role or public backlog |
| Problem one package fixes | Unclear | Likely | Named in public |
| Budget signal | None | Small paid product | Funded or clear revenue |
| Reachable decision-maker | Unknown | Generic inbox | Named person with a direct channel |

7 or more: contact this week. 4–6: nurture list, re-check monthly. 3 or less: drop.

## File format

```markdown
# Leads, 2026-W47

| Company | Segment | Score | Why (one line per point) | Package | First-message angle | Contact channel | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Nurture list
| Company | Score | Re-check on | Source |
| --- | --- | --- | --- |
```
