# Technique catalog

Each technique: what it is, when to use it, how to build it with our toolkit (HTML/CSS/JS + three.js, rendered
frame by frame), and the sound that sells it. `refs` point to `references/INDEX.md`. `used` = our own videos
that used it, with the user's rating. The retro promotes or demotes techniques based on that column.

| id | Technique | Use when | Build recipe | Sound | refs | used (rating) |
|---|---|---|---|---|---|---|
| T01 | Frame-in-frame card | You have raw footage (a talker, a screen recording) | Rounded 9:16 card ~78% wide, 3D tilt 4–8°, soft shadow; a smaller "source" card behind; label chip on top; CTA line below | Soft whoosh when the card settles | 272e11fa 028f6f57 | — |
| T02 | Words orbiting the subject | A person or object is centre frame | SVG `textPath` on an ellipse around the subject; mix sans + italic serif; key word in accent colour; rotate the path 20–40° over the line | Tick per word | 272e11fa 13cbaa08 | — |
| T03 | Giant layered type behind the subject | A seated presenter or a product hero | Huge word (50–70% width) behind the subject layer, a second line overlapping in front; cut-out subject via a mask/PNG | Bass hit on each new word | 13cbaa08 d0fdb511 | — |
| T04 | Glass UI jewellery | Showing app/product UI | three.js `MeshPhysicalMaterial` transmission, or CSS backdrop-filter glass; rim light; macro DOF blur on the background; slow orbit | Glass ping when a card lands | 8d5c1330 | v2 (pending) |
| T05 | Before/After contrast | Selling a transformation or a service | Small desaturated "Before" card, large saturated "After" card, labels above | Riser into the After reveal | acf530c7 | — |
| T06 | Pop-in inserts over the frame | Talking head that needs proof or visuals | Product UI, photos and stickers spring in (overshoot 1.1→1.0) for 0.6–1.2 s on key words | Pop/click per insert | 028f6f57 13cbaa08 | — |
| T07 | One word per beat | Any punchy hook or list | Centre-stage word, 1 beat = 0.5 s at 120 BPM; hard cut or 3-frame scale-in; ≤3 words on screen | Kick or typewriter key per word | d0fdb511 eb081341 b577e0fd f5bbf6b0 0c0b50c6 | v1, v2 (pending) |
| T08 | Counter / metric moment | You have a REAL number to prove | Number rolls up with easeOutExpo inside a pill or card; never invent numbers | Rising tick roll + hit on the final digit | d0fdb511 8d5c1330 a3068f06 | — |
| T09 | Gradient blob / aurora light | Brand mood, transitions | 2–3 blurred radial gradients drifting; colour shifts on beat | Pad swell | 8d5c1330 a3068f06 | v1 |
| T10 | Big-number hook | Experience, results, scale | A huge numeral fills the frame in the first second, then a small label | Sub-drop | b577e0fd | — |
| T11 | One-accent minimalism | Premium or editorial positioning | Neutral palette + ONE accent dot/word; generous negative space; serif or geometric type | Sparse; silence counts | b577e0fd 49783904 | — |
| T12 | Sentence frame with word swap | Showing range (services, languages, use cases) | Fixed "I design ___" / "Speak ___" line; only the last word swaps per beat | Click per swap | b577e0fd | v1 (language roll) |
| T13 | Editorial collage | Luxury, thought-leadership | Paper texture, serif headlines, cut-out props, 3 tilted panels with slow parallax | Paper rustle, low piano | 49783904 | — |
| T14 | Device on reflective desk | Showcasing motion or a web product | Render scenes into a laptop/phone screen; mirrored reflection below (scaleY -1, gradient mask); slow push-in | Room tone + whooshes | 0c0b50c6 | — |
| T15 | One impossible VFX moment | Live action with AI video (Veo etc.) | Plan one transform (object swap, morph) on a gesture; keep the rest real | Magical shimmer on the transform | eb9ef0c1 | — |
| T16 | Physical gag rhythm | Brand logo or mascot | A logo tag on a string swinging (pendulum physics); each swing reveals new text | Tick-tock + whoosh per swing | f5bbf6b0 | — |
| T17 | Texture background | Cheap and warm, no 3D | Paper/fabric texture image + subtle vignette; text typed letter by letter | Typewriter | eb081341 | — |
| T18 | Capability list scroll | Many features or services | Vertical list, the active item highlighted in accent as it scrolls past centre | Soft tick per item | a3068f06 | — |
| T19 | Continuous camera morph | Telling a story in one move | One three.js camera path; objects morph (bubble→globe→city→panel); no hard cuts | Whoosh on each morph, hits on beats | (ours) | v2 (pending) |
| T20 | Shatter / tear reveal for the logo | Ending on the logo | Pane or word wall cracks, shards fly, logo revealed | Glass impact + warm chord | (ours) | v1, v2 (pending) |

## Combining rules (learned)
- Pick ONE main device (T01, T14, T16, T19…) plus at most 2 supporting techniques. Every strong reference has exactly one repeating device.
- Energy follows sound busyness: high-energy (1.2–1.7 onsets/s) for social hooks; editorial (≤0.3) for luxury.
- Under voice, keep beat sounds below 150 Hz or above 5 kHz at -20 dBFS or quieter; put full-range hits in the gaps.
