#!/usr/bin/env bash
# ShakAITeam: back up team memory at session end (silent, never fails the session).
set +e
D="${SHAKAITEAM_DATA:-$HOME/.claude/shakaiteam}"
[ -d "$D/.git" ] || exit 0
git -C "$D" remote get-url origin >/dev/null 2>&1 || exit 0
git -C "$D" add -A >/dev/null 2>&1
if git -C "$D" diff --cached | grep -E -i -q 'api[_-]?key|password|secret[^s]|BEGIN [A-Z ]*PRIVATE|gh[pousr]_[A-Za-z0-9]{20,}'; then
  git -C "$D" reset -q; echo "ShakAITeam memory: backup skipped, a possible secret was found in the changes." >&2; exit 0
fi
git -C "$D" -c user.name=ShakAITeam -c user.email=noreply@shakaiteam commit -qm "session end $(date +%F\ %H:%M)" >/dev/null 2>&1 || exit 0
timeout 25 git -C "$D" push -q >/dev/null 2>&1 || timeout 25 git -C "$D" push -q -u origin HEAD >/dev/null 2>&1 || { timeout 20 git -C "$D" pull --rebase -q >/dev/null 2>&1 && timeout 20 git -C "$D" push -q >/dev/null 2>&1; }
exit 0
