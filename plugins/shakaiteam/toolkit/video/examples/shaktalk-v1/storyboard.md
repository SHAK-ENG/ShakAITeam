# ShakTalk — "Clarity Sweep" — 15 s vertical reel storyboard

1080x1920 · 30 fps (450 frames) · 120 BPM (1 beat = 0.5 s = 15 f; 1 bar = 2.0 s = 60 f) · H.264 + AAC

---

## 0. Concepts considered (pick: A)

| | One-line idea | Why it fits | Hook (0–2 s) | Key visual | Risk |
|---|---|---|---|---|---|
| **A. Clarity Sweep (RECOMMENDED)** | A mint light-sweep passes over frosted glass, and whatever it touches comes out clear in *your* language. At the end the glass pane breaks: "Break the Barrier." | It turns the tagline into one visual idea that keeps coming back. Glassmorphism is the ref C look, so the style also carries the meaning. Shows value, not failure. | Macro frosted pane, a word in Spanish behind it, mint light slices across, and the word resolves into English, razor sharp. | Tilted glass cards in deep navy, mint scan line, glass shards revealing the real logo. | Shatter needs careful easing or it looks cheap. Non-Latin glyphs need Noto fallbacks. |
| B. Word Roulette | One giant word slot-rolls through 6 languages on every 1/8 note, then locks onto the viewer's language. | Fast, loopable kinetic type, in the ref A league. | "Hello" spins through scripts at 16th-note speed. | Giant Sora type with motion-blurred vertical roll. | Too close to rows 2–3 (word-by-word type). The glass/depth criterion becomes an add-on. |
| C. Glass City | A low-angle skyline built from gradient glass slabs, with every window a live translated message. | It's the "businesses go global" message, and it's Teams-led. | Camera tilts up a glass tower and windows light up mint one by one. | 2.5D parallax skyline. | Heavier to build. The app gets less screen time. |

A uses the best parts of B (the slot-roll in Scene 3) and C (the glass skyline in Scene 5).

---

## 1. Global rules for the build

- **Palette:** bg night `#060A12` · mint `#2FE0A4` (the only bright accent) · azure glow `#4C8DFF` (light and glow only, never text) · off-white `#F3EEE6` · muted `#A3B1AE`. Light scenes use bg `#F3EEE6` with text `#060A12`. **Never put mint text on off-white.** Use a mint pill with dark text instead.
- **Type:** Sora 700 for headlines, letter-spacing -0.03em, line-height 0.95. Inter 500/600 for UI and body. Minimum text size is 40 px, kinetic words are 150–190 px, UI card text is 40–56 px. Non-Latin fallback fonts: Noto Sans Arabic, Noto Sans Devanagari, Noto Sans JP. Embed them locally and check every glyph renders (no tofu).
- **Safe area:** all text between y=260 and y=1480 and x=80–1000. The bottom ~420 px and the right 120 px are covered by the Reels UI.
- **Glass card recipe:** `background: linear-gradient(145deg, rgba(255,255,255,.16), rgba(255,255,255,.04)); backdrop-filter: blur(28px) saturate(140%); border: 1.5px solid rgba(255,255,255,.22); border-radius: 44px; box-shadow: 0 40px 80px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.35);`. Add a specular highlight: a `::before` diagonal white gradient at 12% opacity that slides 30 px with camera moves. Rim light uses mint or azure `box-shadow: 0 0 60px <color>55`.
- **Camera:** wrap each scene in `.cam` with `perspective: 1400px`. Camera moves are transforms on `.cam`. Layers carry `data-depth` from 0 to 1, and parallax offset = camera delta x depth.
- **Depth of field:** far layers get `filter: blur(6–14px)` and the foreground hero layer is sharp. That gives the ref C macro feel.
- **Grain:** full-frame SVG `feTurbulence` overlay, 5% opacity, `mix-blend-mode: overlay`, with a new seed every frame. Also a vignette, a radial `#000` at 35% on the edges.
- **Motion blur:** render at 60 fps, then `ffmpeg -vf "tmix=frames=2,fps=30"`. For whips and zooms, also add a directional SVG blur (`stdDeviation="40 0"` or radial zoom-blur via 6 stacked scaled copies at 8% opacity).
- **Easing:** `cubic-bezier(.16,1,.3,1)` (expo-out) for entrances, `cubic-bezier(.7,0,.84,0)` (expo-in) for exits. Word pops overshoot to 104% and settle by 6 f.
- **Signature device, the "Clarity Sweep":** a vertical mint light band 140 px wide (`linear-gradient(90deg, transparent, #2FE0A4cc, #ffffff, #2FE0A4cc, transparent)` with a `blur(20px)` glow and a 2 px white core) moving left to right. It drives a mask so content behind it switches from `blur(18px)` (state A) to sharp (state B). Use it 3 times: hook, Scene 4, end card.

---

## 2. Beat-by-beat

### SCENE 1 — HOOK "Clarity Sweep" · 0.00–2.00 s (f 0–59) · DARK
- **0.00 (f0):** Frame opens already moving, with no fade-in. Bg `#060A12` with an azure radial glow (`#4C8DFF` at 35%) at centre-top. A large glass card (880x560, radius 56) is centred at y=760, tilted `rotateX(14deg) rotateY(-18deg)`. Camera starts at `scale(1.35)` and pushes to `1.15` by f59 (slow dolly-in, ease-out).
- On the card, a speech bubble outline icon (mint stroke 4 px) sits top-left. Large text is centred in Sora 700 at 120 px: **"¿Hablamos?"** in off-white, shown through `blur(18px)`. It reads as soft and dreamy, not broken.
- **0.50 (f15, beat 2):** The Clarity Sweep enters from the left and crosses the card in 18 f with expo-in-out. Behind the band the text crossfades and sharpens to **"Shall we talk?"** (Sora 700, 104 px, off-white, with "talk?" in mint). Small chips appear under it in Inter 600 at 40 px, muted on a glass pill: `ES → EN`.
- **1.10–1.50:** The card does a micro-tilt settle (`rotateY -18 → -10deg`). Tiny mint dust particles (2–4 px, 20 of them, depth-blurred) drift up.
- **1.75–2.00 (f52–59):** ZOOM-BLUR OUT. `.cam` scales 1.15 → 1.9 and blur goes 0 → 30 px over 8 f. White flash at 25% on f59.
- SFX: f0 sub-boom with a glass "tink" (high sine 3.2 kHz, quick decay). f15 sweep "shhhk" (filtered noise riser, 0.6 s). f52 reverse whoosh into the cut.
- Music: filtered pad (low-pass 600 Hz), closed hats on 1/16 at low volume, no kick yet.

### SCENE 2 — "Your business goes global." · 2.00–4.00 s (f60–119) · OFF-WHITE (hard cut on downbeat)
- **2.00 (f60):** HARD CUT to `#F3EEE6`. Background has faint meridian/latitude lines: a flattened globe wireframe, 1.5 px `#A3B1AE` at 30%, centred at y=900, 1300 px wide, slowly rotating horizontally (lines slide 40 px/s). This is our replacement for ref A's concentric circles.
- Kinetic words, Sora 700, `#060A12`, centred, one per beat. Each pops from `scale(.85) blur(12px) translateY(30px)` to sharp in 6 f, and the previous word gets pushed up 210 px and fades to 25% opacity:
  - **2.00 (f60):** "Your" (180 px)
  - **2.50 (f75):** "business" (170 px)
  - **3.00 (f90):** "goes" (180 px)
  - **3.50 (f105):** "global." (190 px) inside a **mint pill** (`#2FE0A4`, radius 999, padding 10/44, dark text). The pill draws in left to right in 5 f with a 2-frame overshoot.
- At the same time (f90–119), 4 small tilted glass chips fly in from the frame edges with depth parallax, in Inter 600 at 40 px: `Dubai`, `São Paulo`, `Tokyo`, `Berlin`. Each sits on a white glass pill with a soft drop shadow, rotated ±6–10deg, and they settle at the four corners of the safe area.
- Camera: slow push-in `scale 1 → 1.06` across the scene, plus a 2deg `rotateZ` drift.
- **3.85–4.00 (f115–119):** WHIP-PAN left. Everything translates X -1200 px in 5 f with horizontal motion blur `stdDeviation 40 0`.
- SFX: **KICK DROPS at 2.00** (four-on-the-floor sine kick at 55 Hz with click). Each word lands on a kick plus a soft "pop" (pitched click). f115 whoosh.

### SCENE 3 — "Your message must land in their language. First." · 4.00–6.00 s (f120–179) · OFF-WHITE
- **4.00 (f120):** Whip continues in from the right (translateX +1200 → 0 in 5 f, blur decaying). Same off-white bg with the globe lines carried over (continuity).
- Two-line kinetic stack, centred, Sora 700, 130 px:
  - **4.00:** "Your message"
  - **4.50 (f135):** "must land in"
  - **5.00 (f150):** **WORD ROULETTE.** A slot window (height 170 px) shows a vertical roll of the word *language* in different languages on 1/16 notes (every 4 f), with vertical motion blur: `idioma` → `langue` → `भाषा` → `لغة` → `言語` → `Sprache` → it lands on **"their language."** at 5.40 (f162) with a 104% overshoot. The final word is dark text in a mint pill.
  - **5.50 (f165):** "First." smashes in large (220 px) under the stack. It scales from 1.4 → 1 in 4 f, the whole frame gets a 6 px screen-shake for 3 f, and "First." has a dark `#060A12` fill.
- **5.85–6.00 (f175–179):** BLUR-WIPE. A vertical band with `backdrop-filter: blur(40px)` (300 px wide) sweeps right to left and the dark scene is revealed behind it.
- SFX: roulette = rapid ticking clicks (16 ticks, rising pitch). "First." gets a snare and a short low boom. f175 air whoosh.

### SCENE 4 — "You speak yours. They hear theirs." · 6.00–8.00 s (f180–239) · DARK · HERO
- **6.00 (f180):** Night bg with two radial glows: mint (bottom-left, 30%) and azure (top-right, 35%). This is a 3D scene with the camera **orbiting**: `.cam rotateY(-22deg) → (+16deg)` across 2 s with a slight crane up (`translateY 40 → -40`).
- **Card L, "You"** (glass, 620x300, depth 0.8, at x=90, y=560, `rotateY(12deg)`): mint rim light. Header in Inter 600, 40 px, muted: `You · English`. An animated voice waveform: 28 rounded bars in mint, heights driven by `sin` noise that reacts to the beat. Body in Sora 600, 56 px, off-white: **"Let's launch on Friday."**
- **Card R, "Them"** (glass, 620x300, depth 0.5, at x=370, y=1000, `rotateY(-12deg)`): azure rim light. Header `Them · Español`. Its waveform is in azure. Body text starts `blur(18px)`.
- A **mint light beam** (a 3 px line with glow, curved SVG path) draws from Card L to Card R between f186 and f200, carrying a bright travelling dot.
- **6.50 (f195):** When the dot arrives, the Clarity Sweep crosses Card R and its text resolves to **"Lanzamos el viernes."** Card R pulses (scale 1 → 1.03 → 1).
- Kinetic captions in the top safe zone (y=300), Sora 700, 112 px, off-white:
  - **6.00 (f180):** "You speak yours."
  - **7.00 (f210):** "They hear theirs." Swap with a vertical slide and blur. "theirs." is mint (mint on navy is fine for contrast).
- **7.80–8.00 (f234–239):** ZOOM-THROUGH. The camera flies into Card R's glass (scale → 3, blur 0 → 30), and the glass fills the frame.
- SFX: f186 beam "zip" (sine sweep 400 → 2 kHz). f195 glass chime (two sines, a fifth apart). Hats open up. f234 whoosh plus a reverse cymbal.

### SCENE 5 — "ShakTalk Teams" + METRIC · 8.00–10.00 s (f240–299) · DARK / AZURE · TEAMS-LED
- **8.00 (f240):** Comes out of the zoom-through (scale 0.7 → 1, blur 30 → 0 in 8 f). **Low-angle glass skyline**, built in 2.5D: 7 tall slabs (`linear-gradient(#4C8DFF33 → #060A12)`) with thin window grids, arranged in CSS 3D `rotateX(-28deg)` from a vanishing point at the top centre, so it feels like looking up between skyscrapers. Some windows blink mint at random, synced to 1/8 notes. Camera: slow tilt-up (`rotateX -28 → -20`) plus a push.
- Floating over the skyline is the **Teams glass panel** (900x900, depth 1, centred at y=900, `rotateX(8deg) rotateY(-6deg)`): a web-suite window with a minimal browser bar (3 dots and a pill in muted). Panel title in Sora 700, 64 px: **"ShakTalk Teams"**, with "Talk" in mint.
  - A 2x2 grid of participant tiles (glass, radius 28). **There are no people.** Each tile has an abstract gradient orb (mint, azure, off-white or muted), a language chip (`EN`, `ES`, `AR`, `HI`; Inter 600, 40 px), and a small live waveform.
  - Under the grid, the **COUNTER**: big Sora 700 number, 150 px, off-white. It rolls `1 → 4` on beats (f246, f255, f270, f285), and the label next to it reads `languages`. Below it: `1 meeting.` (Sora 700, 88 px, mint). Each increment gets a tick SFX and the matching tile lights its mint rim.
- **9.00 (f270):** A caption fades up below the panel (y=1400), Inter 600, 48 px, off-white: "For your whole organization."
- **9.85–10.00 (f295–299):** HARD FLASH CUT. A one-frame white flash `#F3EEE6` at 100% into the light scene.
- Music: **bass enters at 8.00** (saw bass on the offbeat, 1/8 notes). Counter ticks are pitched up a step each time.

### SCENE 6 — "ShakTalk app" + the two-product pair · 10.00–12.00 s (f300–359) · OFF-WHITE
- **10.00 (f300):** Off-white bg with soft mint and azure blurred blobs (`blur(120px)`, 25%) drifting slowly. A **phone glass card** (420x860, radius 64, dark glass `#060A12` at 85% with a white rim) **flips in** with `rotateY(90deg) → (-14deg)` and translateZ 300 → 0 in 10 f, expo-out. A specular glint slides across it on landing.
  - Screen content: the real **logo icon** small (96 px, from `assets/logo_icon.png`) at the top, two chat bubbles (one mint-filled with dark text in Inter 600, 40 px: "Where is the station?"; one glass bubble: "¿Dónde está la estación?"), and a mint mic button with a pulsing ring.
- Kinetic type on the left/top (y=320), Sora 700, `#060A12`:
  - **10.00:** "ShakTalk" (140 px)
  - **10.50 (f315):** **"app"** in a mint pill (150 px)
  - **11.00 (f330):** "for you." (120 px)
- **11.00–12.00:** SPLIT RESOLVE. The phone slides right and shrinks (scale .7, x +180). A mini Teams panel (a scaled-down Scene 5 card, scale .45) slides in from the left with the same tilt. Under them, two labels set in a row (Inter 600, 44 px, `#060A12`): **"Teams · for organizations"** | **"App · for individuals"**, each with a thin mint underline drawing in. Camera does a slight pull-back (`scale 1.08 → 1`).
- **11.75–12.00 (f353–359):** The music drops out for half a beat and a quick riser builds. A dark iris closes from the edges (radial mask) into the end scene.
- SFX: f300 card-flip "swish" plus a soft thud. f315 pop. f330 pop. f353 riser (white noise high-passed, 0.25 s).

### SCENE 7 — BREAK THE BARRIER / END CARD · 12.00–15.00 s (f360–449) · DARK
- **12.00 (f360):** Night bg `#060A12` with an azure radial glow centred at y=820 (`#4C8DFF` 45% fading to transparent at r=700). This matches the official end frame (`assets/end1.png`). The **real logo icon** (`assets/logo_icon.png`, 360x360, rounded 80) sits centred at y=820. **A full-width frosted glass pane** (1080x1100, `backdrop-filter: blur(30px)`, faint white noise texture, 1.5 px rim) covers it, so only a soft glow of the icon is visible. The camera starts slowly pushing in.
- **12.25 (f367):** The final Clarity Sweep runs vertically, top to bottom, down the pane in 8 f. Where it passes, a hairline **crack** (white 2 px SVG polyline) follows.
- **12.50 (f375), THE BREAK on the downbeat:** The pane splits into ~22 Voronoi shards (precomputed `clip-path: polygon()` divs, each with the glass recipe). Each shard flies outward in 3D with `translate3d` (radial direction × 600–1400 px, z +200–900), `rotateX/Y/Z` ±40–120deg, and opacity fading out over 18–24 f with expo-out. Shards nearer the camera get `blur(4–10px)` (DOF). Mint edge glints flash on 5 shards. The logo underneath pops `scale .92 → 1` with a mint and azure bloom flare (`drop-shadow 0 0 80px #2FE0A4aa`, settling to 30px).
- **13.00 (f390):** Wordmark below the icon at y=1140: **"Shak"** in `#F3EEE6` + **"Talk"** in `#2FE0A4`, Sora 800, 150 px, tight tracking. It rises 40 px and unblurs 12 → 0 in 8 f. This is live text matching end1.png, with the icon as the real PNG.
- **13.50 (f405):** Tagline line 1, centred at y=1290, Inter 500, 52 px, muted `#A3B1AE`: "Help Understand Better."
- **14.00 (f420):** Line 2, y=1360, Sora 700, 64 px, off-white: "Break the Barrier." It reveals word by word (Break / the / Barrier.) on 1/8 notes.
- **14.25 (f427):** URL pill, y=1460, glass pill with mint rim, Inter 600, 46 px, off-white: "shaktalk.com"
- **14.25–15.00:** Hold. The camera keeps a very slow push (`scale 1 → 1.03`), dust particles drift, and the glow breathes. No exit animation. The last frame is a clean, screenshot-able end card.
- SFX/Music: f375 **glass shatter** (layered noise bursts plus 8 short random high sines for the tinkles) with a big sub impact and the **full chord hit** (pad opens fully, low-pass up to 8 kHz). Wordmark gets a soft whoosh. Tagline words get light clicks. At 14.4 the music resolves on a sustained chord. Audio fade from 14.70 to 15.00.

---

## 3. Music spec (self-synthesised, royalty-free) · 120 BPM, key A minor → resolves to C major on the end card
- **0–2 s:** pad (2 detuned saws, LP 600 Hz) plus 1/16 closed hats at -24 dB. No kick.
- **2–8 s:** add kick (four-on-the-floor), claps on 2 and 4, open hats on the offbeat.
- **8–12 s:** add offbeat saw bass (A1–C2–G1–F1 per bar). Counter ticks pitched up a step each.
- **11.75–12.5 s:** drop out, riser.
- **12.5 s:** impact plus shatter plus full chord. Hold to 15 s with a fade.
- **Mix:** -14 LUFS, peaks at -1 dBTP. No voice is needed. If a VO is added later, the brand is pronounced "Shek Talk".

## 4. Transition list (by time)
| t (s) | Type |
|---|---|
| 2.00 | zoom-blur out + white flash → hard cut to off-white |
| 4.00 | whip-pan (horizontal motion blur) |
| 6.00 | blur-wipe band reveals dark |
| 8.00 | zoom-through glass card |
| 10.00 | 1-frame flash, hard cut to off-white |
| 12.00 | iris close to dark |
| 12.50 | glass shatter reveal |

## 5. Still frames to export for checking
`frame_01.png` f30 (sweep mid-card) · `frame_02.png` f110 ("global." pill + city chips) · `frame_03.png` f170 ("First.") · `frame_04.png` f205 (two cards + beam) · `frame_05.png` f292 (Teams + counter at 4) · `frame_06.png` f380 (shatter mid-flight) · `frame_07.png` f445 (final end card).

## 6. Text inventory (spell-check list)
¿Hablamos? · Shall we talk? · ES → EN · Your · business · goes · global. · Dubai · São Paulo · Tokyo · Berlin · Your message · must land in · idioma · langue · भाषा · لغة · 言語 · Sprache · their language. · First. · You speak yours. · They hear theirs. · You · English · Them · Español · Let's launch on Friday. · Lanzamos el viernes. · ShakTalk Teams · EN ES AR HI · 4 languages · 1 meeting. · For your whole organization. · ShakTalk · app · for you. · Where is the station? · ¿Dónde está la estación? · Teams · for organizations · App · for individuals · ShakTalk · Help Understand Better. · Break the Barrier. · shaktalk.com

## 7. Brand guardrails check
No people or faces (orbs and waveforms stand in for participants). No failure states (blur is shown as "not yet clear", never as an error). No interpreters, competitors, pricing or model names. Mint is the only bright accent, and azure is only used as light. Real logo PNG is used in Scenes 6 and 7. **Verify before shipping:** that Teams supports 4+ languages in one meeting, and that the app UI as drawn (chat bubbles + mic) matches the real app closely enough.
