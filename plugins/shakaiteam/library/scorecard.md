# Ad-video scorecard (0–2 per item, max 20)

The reviewer (or the front desk at Draft) scores every video before delivery, and the score is written to
`ledger/tasks.csv` (column `score`). Scores over time are how we see the team improving. `/shakaiteam:stats`
plots them per task type.

| # | Check | 0 | 1 | 2 | How to measure |
|---|---|---|---|---|---|
| 1 | Hook in 0–2 s | nothing happens | motion, no idea | a clear idea or question | watch the first 2 s |
| 2 | One main device | none or several | weak | one device carried through | storyboard |
| 3 | Beat sync | cuts ignore the beat | some | every visual change on a beat | cut times vs beat grid |
| 4 | Sound busyness fits the energy | silent or chaotic | off by >0.5 onsets/s | within the target band | timing sheet: hits per second |
| 5 | Voice clarity | masked | OK | crisp, music ducked, transcript 100% | read each line against its time window |
| 6 | Legibility | text unreadable on a phone | some small text | everything ≥ 40 px at 1080 w, high contrast | stills |
| 7 | Brand fidelity | invented logo/colours | partly | real logo, palette, fonts | stills |
| 8 | Claims safe | unbacked numbers/claims | vague | only provable claims | script review |
| 9 | Originality vs reference | copies layout/text | close | technique learned, content ours | side-by-side |
| 10 | Technical | wrong size/length/audio | minor issue | spec exact | file properties |

Quality bar: ≥14 for Draft, ≥16 for Balanced, ≥18 for Polished. Below the bar → fix before delivery.
