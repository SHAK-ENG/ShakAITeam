---
name: sync
description: "ShakAITeam memory sync — keeps the team data folder (entities, playbooks, ledger, learned library) in the user's own private GitHub repo, so learning survives cloud sessions, new laptops and plugin updates. Use when the user invokes /sync, at the start and end of every /shak and /study run, or when asked to back up, restore or set up ShakAITeam memory."
argument-hint: "[pull | push | setup <owner>/<repo>]"
---

# /shakaiteam:sync: memory that never resets

Why: the team data folder `<user home>/.claude/shakaiteam/` is local. In cloud sessions or on a new machine it
starts empty, so everything learned would be lost. Sync makes that folder a clone of a **private** repo.

Memory repo: the default is `<github login>/shakaiteam-memory`. You can override it with the first line of `<user home>/.claude/shakaiteam-memory-repo`.
Never sync it into the public plugin repo: entities hold client and business details.

## Automatic (no command needed)
The plugin ships hooks: **SessionStart** (`hooks/memory_start.sh`) pulls or clones memory, or creates local starter memory for a new user. **SessionEnd** (`hooks/memory_end.sh`) commits and pushes, and skips the push if the changes contain anything that looks like a secret.
- New users get local memory immediately. On their first `/shak` they get one click to create the private repo.
- Fully automatic, no question: set `SHAKAITEAM_AUTO_CREATE=1` in the environment (e.g. `~/.claude/settings.json` → `env`). The private repo is then created on the first session.
- Use a different or shared repo: `SHAKAITEAM_MEMORY_REPO=owner/name`, or the one-line file `~/.claude/shakaiteam-memory-repo`.
- Needs the `gh` CLI signed in for GitHub backup; without it, memory still works locally.

## setup (once, manual)
1. `gh api user --jq .login` to get the login. Then check whether the repo exists: `gh api repos/<login>/shakaiteam-memory`.
2. If it's missing, ask the user (AskUserQuestion) before creating it: "Create private repo <login>/shakaiteam-memory for team memory?" If they approve, create it: `gh api user/repos -f name=shakaiteam-memory -F private=true`.
3. If the local data folder already has content and isn't a git repo: `git init`, commit everything, add the remote, push. Otherwise clone the repo into the data folder.
4. Add `.gitignore`: `*.wav *.mp4 *.mov *.png *.jpg node_modules/ *.onnx *.bin`. Memory is text only.

## pull (start of every /shak and /study run; silent)
- If the folder is a git repo: `git -C <data> pull --rebase --autostash -q`.
- If the folder is missing or empty and the memory repo is reachable: clone it into `<data>`.
- If the repo can't be reached: carry on locally and mention it once in the final report.
- If `<data>/library/` exists, read the library from there (it's newer than the plugin's copy).

## push (end of every /shak and /study run; silent)
- `git -C <data> add -A && git -C <data> commit -qm "<date> <task-id or study>: <one-line outcome>" && git -C <data> push -q`.
- If the push is rejected: pull with rebase once, then push again. If it's still rejected, report it and leave the commit local.
- Never commit secrets. Before committing, grep the diff for `api[_-]?key|token|password|secret|BEGIN .*PRIVATE` and drop any match.

## Folder layout in the memory repo
```
entities/<slug>/{profile,brand,learnings,history}.md
playbooks/<role>.md
ledger/{tasks,steps,retros}.csv
library/{techniques.md, scorecard.md, scorecards.md, references/INDEX.md, references/data/*.json}   ← grows with /study and every job
recipes/<task-type>.md   ← learned procedures, versioned
entities/<slug>/knowledge.md   ← durable facts (commands, module maps, assets)
ledger/decisions.csv  policy.json  policy.md   ← the learner's training data and output
toolkit-candidates/   ← reusable code waiting for promotion
routing-overrides.md  cost-weights.md
```
