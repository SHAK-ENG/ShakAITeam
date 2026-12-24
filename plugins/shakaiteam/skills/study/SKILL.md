---
name: study
description: "ShakAITeam reference study — looks at reference videos or designs the user shares, extracts the techniques into the user's technique library, and reuses them in later creative briefs. Use when the user invokes /study or shares reference ads to learn a style from."
argument-hint: "[reference files or paths] [optional: what to focus on]"
---

# /shakaiteam:study: turn references into reusable techniques

Works only on files the user shares. The starter library is `../../library/`. Additions go to `<data>/library/` in the user's notes folder (`./.shakaiteam/` if it exists, else `<user home>/.claude/shakaiteam/`). If there is no notes folder, ask before creating one, or just report the findings.

## Steps
1. **Look at each reference.** Images: read them. Videos: if the session already has a video tool or ffmpeg, take about 12 evenly spaced stills and read the length and size. If not, ask the user for a few screenshots and the length. Never install anything for this.
2. **Note for each one:** format, hook (0–2 s), the ONE repeating device, type style, colour logic, sound (only if the user describes it or a tool measures it), CTA, and why it works, in one sentence. Write `n/a` for anything not measured.
3. **Save knowledge, not descriptions** (notes folder only):
   - One row per reference in `library/references/INDEX.md`.
   - A new technique gets a row in `library/techniques.md` with the next free id. A known technique just gets the reference id added.
   - If a reference contradicts a rule in "Combining rules", propose the rewrite to the user.
4. **Taste.** If the user said which references they like for a brand, add one line to that entity's `learnings.md`: `liked refs: <ids> (why)`.
5. **Never store** the reference files, faces, other creators' handles or copied scripts. Store numbers, techniques and original wording only.
6. **Report** in ≤10 lines: references added, new technique ids, top 3 takeaways, and 2–3 techniques to try next.
