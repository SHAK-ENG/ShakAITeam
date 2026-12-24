# ShakAITeam

An AI R&D team inside Claude. Say what you want in plain words. The front desk asks a few click-to-answer questions, proposes a team, and gives each step the cheapest model that can do it well.

## Try it

- `/shakaiteam:shak write a landing page for my booking app`
- `/shakaiteam:shak fix the login error in this repo and add a test`
- `/shakaiteam:shak plan a two-week launch campaign for my store`

## How it works

1. You describe the job. The front desk picks a task template and asks only for what is missing.
2. You choose the polish level (Draft, Balanced or Polished) and approve the team.
3. The agents do the work. At Balanced and Polished, a reviewer checks it.
4. You get the result, the token count per step, and a 1–5 rating form.

## Commands

| Command | What it does |
|---|---|
| `/shakaiteam:shak <request>` | Runs a job from request to result |
| `/shakaiteam:team` | Shows the 19 agents and their default models |
| `/shakaiteam:entity` | Shows, edits or deletes saved notes about a brand or project |
| `/shakaiteam:rate` | Rates a finished job from 1 to 5 |
| `/shakaiteam:stats` | Reports tokens and cost units per job |
| `/shakaiteam:retro` | Suggests staffing changes from your ratings and applies the ones you approve |
| `/shakaiteam:study` | Extracts techniques from reference ads or designs you share |

## What it runs, saves and sends

- **Contents:** instructions in Markdown, plus one icon. The plugin has no hooks, scripts, servers or downloads.
- **Agents:** they use Claude's own tools under your normal permission settings. Engineering agents can run commands in your project, such as its tests. Research and marketing agents can search the web.
- **Notes:** on the first job it asks whether to keep notes. If you agree, it writes plain text files to `~/.claude/shakaiteam/` or to `.shakaiteam/` in your project: brand facts you gave, job results, token counts, ratings and lessons. It doesn't save conversation text. If you decline, it saves nothing.
- **Sending:** the plugin has no server and no analytics, and its author receives no data.
- **Deleting:** delete the notes folder, or use `/shakaiteam:entity delete <name>` for one brand.

## Limits

- Very small jobs are cheaper without it, because each agent starts fresh.
- "Saved %" covers model routing only.
- For video jobs it delivers the storyboard, voiceover script and motion-graphics source. It does not generate voice, footage or music.

## Troubleshooting

- **Commands don't appear:** start a new session after installing.
- **It asks the same things each time:** you declined notes. Run `/shakaiteam:entity new <name>` to start keeping them.
- **An agent returns `ESCALATE`:** the job was bigger than it looked. The front desk moves it up one level.

## Support

Open an issue at https://github.com/SHAK-ENG/ShakAITeam/issues.

MIT license. See `LICENSE.txt`.
