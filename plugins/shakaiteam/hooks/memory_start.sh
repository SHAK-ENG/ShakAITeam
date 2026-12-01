#!/usr/bin/env bash
# ShakAITeam: make team memory ready at session start. Never blocks or fails the session.
# 1) Repo already linked → pull.  2) Private memory repo exists on GitHub → clone it.
# 3) Nothing yet → create local memory from the plugin's starter files, then either
#    auto-create the private repo (SHAKAITEAM_AUTO_CREATE=1) or tell /shak to offer it with one click.
set +e
PLUGIN="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
D="${SHAKAITEAM_DATA:-$HOME/.claude/shakaiteam}"
T() { timeout 20 "$@" 2>/dev/null; }
say() { echo "ShakAITeam memory: $*"; }

repo=""
[ -f "$HOME/.claude/shakaiteam-memory-repo" ] && repo=$(head -1 "$HOME/.claude/shakaiteam-memory-repo" | tr -d '[:space:]')
[ -n "$SHAKAITEAM_MEMORY_REPO" ] && repo="$SHAKAITEAM_MEMORY_REPO"
GH=0; command -v gh >/dev/null && T gh auth status >/dev/null && GH=1
if [ -z "$repo" ] && [ $GH = 1 ]; then login=$(T gh api user --jq .login); [ -n "$login" ] && repo="$login/shakaiteam-memory"; fi

seed() {  # starter memory for a brand-new user (text only, no client data)
  mkdir -p "$D"/{entities,playbooks,ledger,toolkit-candidates,library}
  [ -f "$D/entities/INDEX.md" ] || echo "# Entities" > "$D/entities/INDEX.md"
  [ -d "$D/recipes" ] || cp -r "$PLUGIN/recipes" "$D/recipes"
  [ -f "$D/library/techniques.md" ] || cp -r "$PLUGIN/library/." "$D/library/"
  [ -f "$D/ledger/tasks.csv" ] || echo "task_id,date,entity,task_type,complexity,polish,team,questions_asked,agent_tokens,cost_units,baseline_units,saved_pct,revisions,escalations,rating,score" > "$D/ledger/tasks.csv"
  [ -f "$D/ledger/steps.csv" ] || echo "task_id,date,step,role,level,model,tokens,tool_uses,duration_s,result" > "$D/ledger/steps.csv"
  [ -f "$D/ledger/decisions.csv" ] || echo "task_id,dimension,context,choice" > "$D/ledger/decisions.csv"
  [ -f "$D/ledger/feedback.csv" ] || echo "task_id,date,overall,aspects,comment" > "$D/ledger/feedback.csv"
  [ -f "$D/cost-weights.md" ] || printf "haiku: 1\nsonnet: 3\nopus: 5\nfable: 8\n" > "$D/cost-weights.md"
  printf '*.wav\n*.mp4\n*.mov\n*.png\n*.jpg\nnode_modules/\n*.onnx\n*.bin\n.needs-remote\n' > "$D/.gitignore"
  [ -f "$D/README.md" ] || printf "# ShakAITeam memory (PRIVATE)\nTeam memory for the ShakAITeam plugin. Synced automatically. Keep this repo private.\n" > "$D/README.md"
}
commit() { git -C "$D" add -A >/dev/null 2>&1; git -C "$D" -c user.name=ShakAITeam -c user.email=noreply@shakaiteam commit -qm "$1" >/dev/null 2>&1; }

# 1) already a linked repo → pull
if [ -d "$D/.git" ] && git -C "$D" remote get-url origin >/dev/null 2>&1; then
  T git -C "$D" pull --rebase --autostash -q && say "synced from $(git -C "$D" remote get-url origin | sed 's#.*github.com[:/]##;s#\.git$##')." || say "offline, using the local copy."
  exit 0
fi

# 2) remote exists → clone (keep any local files by merging them in)
if [ -n "$repo" ] && [ $GH = 1 ] && T gh api "repos/$repo" --jq .private >/dev/null; then
  tmp=$(mktemp -d); if T git clone -q "https://github.com/$repo.git" "$tmp/m"; then
    [ -d "$D" ] && cp -rn "$D/." "$tmp/m/" 2>/dev/null; rm -rf "$D.bak"; [ -d "$D" ] && mv "$D" "$D.bak"; mv "$tmp/m" "$D"
    seed; commit "Merge local memory on $(hostname)"; T git -C "$D" push -q
    say "connected to private repo $repo."; exit 0
  fi
fi

# 3) nothing yet → local memory now
seed; [ -d "$D/.git" ] || git -C "$D" init -q; commit "Start ShakAITeam memory"
if [ $GH = 1 ] && [ -n "$repo" ] && [ "${SHAKAITEAM_AUTO_CREATE:-0}" = 1 ]; then
  owner=${repo%%/*}; name=${repo#*/}; login=$(T gh api user --jq .login)
  if [ "$owner" = "$login" ]; then T gh api user/repos -f name="$name" -F private=true >/dev/null; else T gh api "orgs/$owner/repos" -f name="$name" -F private=true >/dev/null; fi
  git -C "$D" remote add origin "https://github.com/$repo.git" 2>/dev/null; git -C "$D" branch -M main
  T git -C "$D" push -q -u origin main && { say "created private repo $repo and backed up memory."; exit 0; }
fi
touch "$D/.needs-remote"
if [ $GH = 1 ]; then say "local only. On the first /shakaiteam:shak run, offer ONE click to create the private repo $repo (then run /shakaiteam:sync setup)."
else say "local only (GitHub CLI not signed in). Memory works on this machine; for backup across machines: gh auth login, then /shakaiteam:sync setup."; fi
exit 0
