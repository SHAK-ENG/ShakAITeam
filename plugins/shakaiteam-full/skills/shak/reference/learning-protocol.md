# Learning protocol — every agent, every task

ShakAITeam learns the way a machine-learning loop does, except that it changes the team's **decisions, procedures,
knowledge and code**, not the AI model's weights:

| ML idea | ShakAITeam equivalent | Where it lives (team data folder, synced by /sync) |
|---|---|---|
| Training example | One finished task (episode) | `ledger/tasks.csv`, `ledger/steps.csv` |
| Actions taken | Decisions: team, model per role, level, recipe version, techniques | `ledger/decisions.csv` |
| Reward / loss | Numeric rating 1–5 (feedback form) + scorecard score − token-cost penalty | computed by `toolkit/learn/learn.py` |
| Model / policy | What /shak recommends next time (best team, model, recipe, technique) | `policy.json`, `policy.md` |
| Exploration vs exploitation | UCB bandit: tries promising cheaper options, then keeps the winners | `learn.py` |
| Learned procedures | Recipes: the step-by-step way that worked for a task type | `recipes/<task-type>.md` |
| Feature memory | Knowledge about each entity (codebase map, commands, systems, audience) | `entities/<slug>/knowledge.md` |
| Learned skills | Reusable code, prompts, queries | `toolkit-candidates/` → plugin `toolkit/` |
| Regularisation | Retro merges, prunes and reverts changes that made rewards worse | `/shakaiteam:retro` |

## What every agent does
**Before working:** read what the brief gives you: the recipe for this task type, ≤5 playbook lines, and the entity knowledge lines. Follow the recipe unless it clearly doesn't fit, and say so if it doesn't. Don't re-discover anything the knowledge already states (repo layout, test commands, brand facts).

**After working**, end your return with any of these lines that apply (each ≤1 line):
- `LESSON: <reusable craft lesson for your role>`
- `KNOWLEDGE: <durable fact about this entity/codebase that would save the next agent time>`. Examples: "tests: `pnpm test -- <file>`, ~20 s"; "auth lives in src/server/auth/*".
- `RECIPE: <step that should be added to, removed from or changed in this task type's recipe, and why>`
- `PROMOTE: <path> — <reusable script/snippet/prompt and what it does>`
- `SELF-SCORE: <n>/<max> — <weakest item>` against the task type's scorecard
- `COST-NOTE: <where tokens were wasted and how to avoid it next time>`

Keep it honest. A lesson that isn't reusable is noise and the front desk will drop it.

## What the front desk does with them (step 7 of /shak)
1. Lessons → `playbooks/<role>.md`. Knowledge → `entities/<slug>/knowledge.md`. Promote → `toolkit-candidates/`.
2. Recipe notes → edit `recipes/<task-type>.md` and bump its version line (`v<n> · <date> · <why>`). Record the version used in `decisions.csv`.
3. Log every decision in `decisions.csv`, then run `python3 -I <plugin>/toolkit/learn/learn.py <data>` once the user rates the task.
4. Next task: step 3 staffing starts from `policy.md` → "recommend" for that context. Explore arms are labelled as such in the options.
