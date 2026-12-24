---
name: stats
description: "ShakAITeam token tracker report — tokens and cost units per task, savings versus the all-top-model baseline, trends per task type, and which roles/models consume the most. Use when the user invokes /stats or asks how many tokens ShakAITeam used or saved."
argument-hint: "[last N | <task-type> | <entity>]"
---

# ShakAITeam stats

Data: `ledger/tasks.csv` and `ledger/steps.csv` in the notes folder (`./.shakaiteam/` if it exists, else `<user home>/.claude/shakaiteam/`) (format: `../shak/reference/ledger-format.md`). If they don't exist yet, say "No tasks tracked yet — run `/shakaiteam:shak <task>` first." and stop.

Read the CSVs (only the rows needed: default the last 30 tasks; filter by the argument). Do the arithmetic carefully and show the row count it rests on.

Report (≤25 lines, tables, no prose padding):

1. **Totals** — tasks, agent tokens, cost units, baseline units, overall saved % (routing).
2. **Per task type** — count, avg agent tokens, avg cost units, avg saved %, and the trend: average of the first half vs the second half of that type's tasks (↓ = the team got more efficient). Mark types with fewer than 4 tasks as "too few to trend".
3. **Per role** — total tokens and share of the total, escalation count, revision count. Top 3 most expensive roles first.
4. **Quality** — average rating (1–5) and rating spread and average scorecard score per task type, first half vs second half (↑ = the team is getting better). Cheap but redone is not a saving: flag any type with >25% fixes/redo.
5. **Learning curve** — from `policy.md` and `tasks.csv`: average rating first half vs second half per task type, and the current recommended team per context.
6. **One recommendation** — the single change most likely to cut cost without hurting quality, and "run `/shakaiteam:retro` to apply it".

Always add this line under the totals: "Saved % counts routing only (cheaper models per step). Savings from fewer questions and remembered context show in the falling token trend."
Never invent numbers; anything missing shows as `n/a`.
