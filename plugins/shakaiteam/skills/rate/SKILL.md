---
name: rate
description: "ShakAITeam feedback form — rates a finished task with numbers (1–5 overall plus optional aspect scores and a comment) so the team can recommend better staffing next time. Rating only records how good the work was; it never starts rework by itself. Use at the end of every /shak task, when the user invokes /rate (optionally with a task id), or when the user types a rating like 'rate 4' or '4/5'."
argument-hint: "[task-id] [1-5] [optional comment]"
---

# /shakaiteam:rate: numeric feedback form

**Rating ≠ rework.** The form records how good the result was. What happens next (done, tweak, redo) is a
separate question asked afterwards, and only that answer starts any new work.

## 1. Which task
- With a task id → that task. Without one → the most recent task in `ledger/tasks.csv` whose `rating` is `pending` (or the task just delivered).
- Ratings typed in plain text count as the form: `rate 4`, `4/5`, `4 — loved the sound, voice too fast`. Parse the number and keep the rest as the comment. Skip step 2 in that case.

## 2. The form (one AskUserQuestion call, 3 questions)
Q1 **Overall** (header "Overall"), single choice:
- "5 — Excellent", "4 — Good", "3 — Okay", "2 — Poor"
- The automatic "Other" lets the user type any number 1–5, including 1.

Q2 **What stood out?** (header "Aspects", multiSelect). Offer the 4 aspects most relevant to the task type:
- video/design: Creativity · Sound/voice · Brand fit · Pacing
- code: Correctness · Code quality · Speed · Followed the brief
- writing/research: Accuracy · Clarity · Tone · Depth
Option description: "Select the strong points. Anything left unselected counts as average." In Other the user can type `aspect=score` pairs (e.g. `sound=2, creativity=5`).

Q3 **Comment** (header "Comment"), single choice:
- "No comment" (Recommended), "Spot on — keep this style", "Too slow / too costly", "Missed the brief"
- Other = free text.

## 3. Record (only if the user keeps a notes folder)
No notes folder → thank the user, skip to step 4 and record nothing.
- `ledger/tasks.csv`: set `rating` to the number 1–5. Words in older rows map as good=4, fixes=3, redo=1.
- Append to `ledger/feedback.csv` (create it with this header): `task_id,date,overall,aspects,comment`. `aspects` = `name:score;…`: selected = 5, typed pairs as given, unselected = blank.
- A comment that states a preference ("keep this style", "no voice") → entity `learnings.md`, once, no duplicates.
- If the overall rating is ≤2, add one line to the making role's playbook naming the weakest aspect.
- Update the technique `used` column and the recipe version entry with the number (e.g. `20261201-1327 (4)`).
- Update `policy.md` by the rule in `../shak/reference/ledger-format.md`.

## 4. Then ask what's next (separate AskUserQuestion, 1 question, header "Next")
- "Done — ship it" (Recommended when overall ≥4)
- "Small tweaks" → start a revision with the original agent; the brief lists the comment and the weak aspects
- "Rework" → back to /shak step 3 with the comment as new input; the rework is recorded as its own task
- "Later": stop here

Report in ≤2 lines: the rating saved, plus the current recommendation for this task type.
