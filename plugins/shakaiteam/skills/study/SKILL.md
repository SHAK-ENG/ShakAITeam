---
name: study
description: "ShakAITeam training — studies reference videos (ads, reels, motion graphics) the user likes, measures them, extracts the techniques into the team's reference library and technique catalog, and updates the creative playbooks, so every future video job starts from what the team has learned. Use when the user invokes /study, shares reference videos to 'learn from', says 'train the team', or attaches ads they like."
argument-hint: "[videos attached or paths] [optional: what to focus on]"
---

# /shakaiteam:study: turn references into team knowledge

The library lives in two places:
- **Shared craft library** (techniques, benchmarks, no client data): `<plugin>/library/` and the user's memory repo `library/` copy (see `/shakaiteam:sync`). The memory-repo copy wins when both exist, because it's newer.
- **Client-specific taste** (what this brand liked or rejected): `entities/<slug>/learnings.md`.

## Steps
1. **Sync first.** Run the pull step of `/shakaiteam:sync`, so you build on the latest library.
2. **Measure each video** (run in parallel; skip any video whose id is already a row in `references/INDEX.md`):
   `python3 -I <plugin>/toolkit/analyze/analyze_video.py <video> <tmp>/study --transcript`
   The id is the first 8 characters of the file name, or a short hash.
3. **Look at the contact sheets.** Group 3 sheets per image and read them. For each video note: format, hook (0–2 s), the ONE repeating device, type style, colour logic, sound busyness (onsets/s), CTA, and why it works, in one sentence.
4. **Write knowledge, not descriptions:**
   - Add one row per video to `library/references/INDEX.md` (nickname, numbers, format, why it works, technique ids). Copy the trimmed JSON to `library/references/data/<id>.json` (drop the onset and cut-time lists).
   - For a technique not yet in `library/techniques.md`, add a row with the next free id: technique, use-when, build recipe for OUR toolkit (HTML/CSS/three.js), sound, refs. If the technique already exists, just add the ref id.
   - Update the "Benchmarks" section with recomputed medians.
   - If a reference contradicts a rule in `techniques.md` → "Combining rules", rewrite the rule. Don't append a second, conflicting one.
5. **Playbooks.** Add ≤3 `YYYY-MM-DD | lesson` lines per affected role (creative-director, video-producer) to `playbooks/<role>.md` in the team data folder. Keep each file ≤25 lines.
6. **Entity taste.** If the user said which references they like for a brand, add one line to that entity's `learnings.md`: `liked refs: <ids> (why)`.
7. **Never store** the reference videos themselves, people's faces, other creators' handles in prose, or any copied script. Store numbers, techniques and our own wording only.
8. **Sync push**, then report in ≤10 lines: refs added, new technique ids, top 3 takeaways, and a proposal of which 2–3 techniques to try in the next job for the active entity.

## Cost rule
Do steps 2–5 with the cheapest capable setup: the analysis script is free, and the reading/writing can run on Sonnet (video-producer or creative-director at Sonnet) unless the user asks for Opus.
