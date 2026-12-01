# ShakTalk v2: "One Bubble, Whole World" (16.0 s vertical reel)

1080x1920 · 30 fps (480 f) · 120 BPM (1 beat = 0.5 s = 15 f; 1 bar = 2 s) · 32 beats · H.264 + AAC
Builds on v1 (`storyboard.md`, "Clarity Sweep"). v1 was a series of separate scenes joined by transitions. v2 is closer to **one continuous camera move**: a single mint speech bubble (the bubble from the real logo) changes shape from one object to the next across the whole reel. It ends by punching through a wall of type, in a hole shaped like the logo's bubble.

---

## 0. Concepts (pick A)

| | One-line idea | Why it fits | Hook (0–1 s) | Key visual | Risk |
|---|---|---|---|---|---|
| **A. One Bubble, Whole World (RECOMMENDED)** | A glass speech bubble changes into a globe, then a city of lights, then the Teams panel, then the phone. The camera then pulls back out to space, and the bubble punches a bubble-shaped hole through a wall that says BARRIER. | Each change of shape says the message: one voice reaches the whole world. The bubble is taken from the logo, so the reel *builds* the brand mark rather than just showing it at the end. Value only. | Extreme macro on a glass rim with a caustic light streak. The camera rips back to show a 3D glass speech bubble. | A glass bubble made with three.js transmission material. A dotted globe with mint arcs. A double-sided sentence slab that the camera orbits around. A membrane wall of type. | WebGL transmission in headless Chromium may render slowly. There are a lot of shape changes, so every one must ride a beat or it gets muddy. |
| B. Script Tunnel | The camera flies down a tunnel built from giant 3D letters in many scripts, which line up into one readable sentence. | Very kinetic, and the type is the world. | The camera is already flying at speed through glyphs. | Extruded letters in a z-tunnel. | Legibility suffers at speed. It could read as a language-count claim. The Teams panel and app feel bolted on. |
| C. Sound Terrain | The voiceover waveform becomes a 3D landscape that the camera skims over. The peaks rise into towers, which become the Teams UI. | Audio-led, and the VO is literally the world. | Mint waveform mountains rise in the dark. | Displaced plane mesh driven by the VO amplitude. | Too abstract, and "be understood in their language" never shows on screen. |

A takes B's best idea (type as architecture, in the BARRIER wall) and C's (a waveform that reacts to the VO, on the bubble and the slab).

---

## 1. Build architecture (must stay deterministic)

- **Stack:** one HTML page. three.js (vendored locally, r160+, ES module, **no CDN at render time**) handles the 3D world. A DOM/CSS overlay above the canvas handles crisp UI type, and type that must sit in 3D space uses `CSS3DRenderer` sharing the same camera. Text that has to be refracted or occluded by 3D objects is drawn as `CanvasTexture` planes (Sora and Inter loaded with `document.fonts.load` **before** the canvases are drawn).
- **Time:** `render(f)` sets `t = f/30` and drives everything from one timeline (GSAP timeline `.seek(t)`, or a plain keyframe table). No `requestAnimationFrame`, no `Math.random()`: use a seeded PRNG (mulberry32, seed 7). `preserveDrawingBuffer: true`. Capture frames with Playwright `page.screenshot` per frame, then encode with ffmpeg.
- **Motion blur:** render at 60 fps (960 f), then `-vf "tmix=frames=2,fps=30"`, as in v1. For the fast camera moves (5.0, 10.0–11.5, 12.5), also use accumulation: average 4 sub-frames at t, t+1/240, ... inside the page into a float render target.
- **Glass recipe (3D):** `MeshPhysicalMaterial({transmission:1, thickness:0.6, roughness:0.08, ior:1.45, attenuationColor:#2FE0A4, attenuationDistance:2.5, clearcoat:1, specularIntensity:1})`. Environment comes from `RoomEnvironment` through PMREM (no external HDR file). Each glass object also gets a mint emissive rim: a `TubeGeometry` along its outline, radius 0.012, emissive `#2FE0A4` intensity 2.5. **Fallback** if transmission renders too slowly or black on SwiftShader: fresnel shader (rim = pow(1-dot(N,V),3)) plus envMap reflection at 0.35 opacity. Test this on frame 30 before building everything else.
- **Glow:** `UnrealBloomPass` (strength 0.9, radius 0.6, threshold 0.82). Mint and white emissives bloom; text must not.
- **Grain + vignette:** final pass with a ShaderPass grain at 4% (re-seeded per frame) and a 30% radial vignette.
- **Palette:** night `#060A12` · mint `#2FE0A4` (the only bright accent) · azure `#4C8DFF` (light and glow only, never text) · off-white `#F3EEE6` · muted `#A3B1AE`. **Never put mint text on off-white.** The only off-white scene (the BARRIER wall) uses `#060A12` type.
- **Type:** Sora 700/800 for headlines (tracking -0.03em, line-height 0.95). Inter 600 for UI. Minimum size 40 px. Fallback fonts are Noto Sans Arabic, Devanagari and JP, embedded locally. Check there is no tofu.
- **Safe area:** text only between y=260–1480 and x=80–1000.
- **Bubble shape (signature):** use the **exact outline of the bubble in `assets/logo_icon.png`**: a rounded rectangle with its tail at bottom right. Trace it once into an SVG path, `bubblePath`, by thresholding the mint pixels inside the icon's bubble region, then simplifying. Every bubble in the reel uses this one path: the 3D bubble, the slab glow, the hole in the wall, and the final outline.
- **No numbers about the product, and no language counts.** The v1 counter is gone, and tiles snapping in on the beat replace the "metric moment". The language chips are illustrative only.

---

## 2. Beat-by-beat (visual + sound on every beat)

Legend: **VO** = voiceover line and its window. **Under-VO SFX rule:** while the VO is speaking, beat SFX are kept out of the 300 Hz–4.5 kHz voice band. They are either sub content (<150 Hz) or air content (>5 kHz), at no more than -20 dBFS peak. The full-range hits are placed in the VO gaps.

### SCENE 1: MACRO BUBBLE → GLOBE · 0.00–2.00 (b1–b4) · DARK
**VO1 0.30–1.30: "To grow globally,"**

| Beat | t / f | Visual | SFX (named) |
|---|---|---|---|
| b1 | 0.00 / f0 | Opens mid-motion with no fade. Extreme macro (camera 0.15 units from the surface) on the bubble's bevelled glass rim. A caustic streak (an animated `#ffffff` to mint specular band) races across the curve, and the mint rim fills the frame as one curved line of light. Background is the azure radial glow at 30%. | **GLASS PING HI** (3136 Hz + 4699 Hz + 7.1 kHz inharmonic, 0.45 s decay) + **SUB-OPEN** (sine 70→38 Hz, 0.6 s). Full level: the VO has not started yet. |
| b2 | 0.50 / f15 | **RIP-BACK:** the camera dollies from z 0.15 to 4.2 in 9 f (expo-out) and the whole 3D glass bubble is revealed (bubblePath extruded, depth 0.35, bevel 0.08), turning slowly in Y (-25° → +10°). Inside the glass, a mint waveform of 24 bars driven by the VO amplitude pulses as "grow" is spoken. | **AIR-PULL** (noise high-passed at 6 kHz, 0.3 s swell, panned centre→wide), -22 dBFS (under VO). |
| b3 | 1.00 / f30 | **MORPH 1 (bubble → sphere), 1.00–1.40:** both shapes are one sphere mesh (128x128) with a morph target. Target A is the bubble: a superellipsoid with exponent 4 plus a tail bump displaced toward bottom right. Target B is a sphere. The tail retracts, the corners swell round, and the glass stays clear throughout. | **MORPH-WUB** (60 Hz sine, pitch glides down a fifth, 0.35 s) + **TICK** (2 ms noise high-passed at 7 kHz). Under VO. |
| b4 | 1.50 / f45 | **The sphere dissolves into a dot globe:** the glass skin fades out as 6,000 Fibonacci-sphere points fade in (off-white at 35%, size 2.2 px). 7 mint city lights ignite at real lat/lon (Dubai, São Paulo, Tokyo, Berlin, Delhi, Lagos, New York), with no labels. **Type around the object:** a ring band reading **"GLOBALLY · GLOBALLY ·"** (Sora 800, cap height ~120 px on screen, off-white) wraps the globe on a tilted cylinder (18°, turning 40°/s). The back half passes *behind* the globe and is occluded by the depth buffer. The camera keeps pulling back (scale jump from macro to planet). | **GLASS PING LO** (1568 Hz + 2349 Hz, 0.6 s) + **SHIMMER** (6 detuned sines at 5–9 kHz, 0.8 s). Full level: the VO ended at 1.30. |

### SCENE 2: ARCS ACROSS THE GLOBE → DIVE · 2.00–4.00 (b5–b8) · DARK
**VO2a 2.05–3.00: "First, be understood" · VO2b 3.05–3.90: "in their language."**

| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b5 | 2.00 / f60 | The ring band flies off upward. **"First,"** SLAMS in front of the globe: Sora 800, 230 px, off-white, centred at y=520, scaling 1.5→1 in 4 f. The globe falls into depth-of-field blur behind it (bokeh pass, focus on the text plane). Kick enters. | **STAMP** (70 Hz punch + kick click, no clap) on 2.00, just before "First," at 2.05. Low band only. |
| b6 | 2.50 / f75 | "be understood" sets in under "First," (Sora 700, 120 px, off-white). A **mint great-circle arc** launches from Dubai and its travelling light head **draws the underline of "understood"** before curving back into the globe (type and object interacting). 2 more arcs launch. | **ZIP-AIR** ×3 (sines 5→9 kHz, 80 ms each, staggered 1/16), -22 dBFS. |
| b7 | 3.00 / f90 | The text clears upward. The arcs land, and at each landing a small glass chip pops up from the surface with a greeting: **Hola · Bonjour · नमस्ते · مرحبا · こんにちは · Olá** (Inter 600, 44 px, off-white on glass, billboarded to the camera). The headline becomes **"in their language."** with "their language." in mint (mint on navy is fine). | **GLASS TICK ROLL** (6 tiny pings at 6–8 kHz, one per chip landing, 1/16 apart), -24 dBFS. |
| b8 | 3.50 / f105 | **DIVE (scale jump, planet → city):** the camera rushes at the Dubai light (FOV 35→70, radial zoom blur 0→35 px). The chips streak past the lens. The city light swells to fill the frame. | **RISER-AIR** (noise high-passed, sweep 4→12 kHz, 0.5 s) ending in **SUCK** (reversed whoosh) at 3.98. Kept quiet until the VO ends at 3.90, then up to full. |

### SCENE 3: CITY OF LIGHT + DOUBLE-SIDED SLAB · 4.00–6.00 (b9–b12) · DARK · HERO
**VO3a 4.10–4.90: "You speak yours." · VO3b 5.15–5.95: "They hear theirs."**

| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b9 | 4.00 / f120 | **MATCH-CUT (light point → city):** the swollen light becomes a top-down street grid of light (procedural grid, mint and azure street lines, plus about 900 dark glass blocks as an `InstancedMesh` with lit-window emissive in off-white at 40%). The camera falls toward it in a 70° tilt and levels out at rooftop height by 4.4. A **glass slab** (bubblePath extruded thin, 3:1 wide) rises out of the street in front of the camera, reading **"You speak yours."** (Sora 700, 112 px, off-white, with "yours." in mint) and a mint VO-reactive waveform along its lower edge. | **IMPACT-LITE** (kick + 45 Hz sub tail, no noise) + **GLASS RISE** (inharmonic partials gliding up an octave above 5 kHz). |
| b10 | 4.50 / f135 | Window lights blink on 1/8 notes in a ripple out from the slab. Slow dolly-in on the slab. | **TICK ×2** (1/8 apart), air band. |
| b11 | 5.00 / f150 | **ORBIT FLIP:** the camera orbits 180° around the slab in 9 f (5.00–5.30, expo-in-out, sub-frame motion blur). The slab's back face reads **"They hear theirs."** ("theirs." in mint) with an azure rim and an azure waveform. One object, two sides: *your* side and *their* side. | **WHIP** (band-passed noise sweep, peaking at 5.00 and finished by 5.12, so it clears the VO at 5.15). Full range is allowed because it lands in the VO gap 4.90–5.15. |
| b12 | 5.50 / f165 | "theirs." settles with a 103% overshoot. Street lights pulse once in mint, outward from the slab. | **GLASS PING AIR** (7 kHz single ping, 0.3 s), -22 dBFS. |

### SCENE 4: CITY BLOCKS LIFT INTO THE TEAMS PANEL · 6.00–8.50 (b13–b17) · DARK · TEAMS-LED
**VO4 6.15–7.95: "ShakTalk Teams, for your organization."** (TTS spelling "Shek Talk Teams")

| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b13 | 6.00 / f180 | **PULL-BACK REVEAL:** the camera dollies back and up, and the slab shrinks into place as **tile 1** of a glass web-suite panel (900x900 on screen, browser bar with 3 muted dots) hanging over the city. Header: **"ShakTalk Teams"** (Sora 700, 64 px; "Shak" off-white, "Talk" mint, "Teams" off-white). **Type refracted by an object:** a huge **"Teams"** (Sora 800, 320 px, off-white at 16%) is a CanvasTexture plane *behind* the panel, so the transmission glass visibly bends it. | **THUD-WIDE** (kick + sub + stereo noise tail, LP 150 Hz / HP 5 kHz split). Lands before the VO starts at 6.15. |
| b14 | 6.50 / f195 | **City → Teams morph:** a city block lifts out of the grid below, flips upright and **snaps** into tile 2: an abstract azure orb, the chip **ES**, and a live waveform. No people. | **SNAP** (2 ms click + 30 ms sine pop at 6 kHz), -20 dBFS. |
| b15 | 7.00 / f210 | Block → tile 3: off-white orb, chip **العربية**. | **SNAP** (a step higher). |
| b16 | 7.50 / f225 | Block → tile 4: muted orb, chip **हिन्दी**. Mint hairlines connect all 4 tiles (the network echoes the globe arcs). Caption fades up under the panel at y=1400: **"For your whole organization."** (Inter 600, 50 px, off-white). | **SNAP** + **GLASS TICK ROLL** (4 ticks along the lines). |
| b17 | 8.00 / f240 | Tiles 2–4 dim to 40%. Tile 1 lifts toward the camera (z +1.2) with a mint rim flare. | **REVERSE CYMBAL** (0.5 s swell ending 8.50). Full level: the VO ended at 7.95. |

### SCENE 5: TILE → PHONE → MACRO · 8.50–10.50 (b18–b21) · DARK
**VO5 8.60–9.90: "The ShakTalk app, for you."** (TTS "The Shek Talk app, for you.")

| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b18 | 8.50 / f255 | **MORPH (tile → phone):** tile 1 turns 90° to portrait while its rounded-rect proportions lerp from 1.6:1 to 1:2.05 and its radius grows. It becomes a dark glass phone (`#060A12` at 85%, white rim, specular glint). On screen: the **real logo icon** (`assets/logo_icon.png`, 96 px, clipped to a rounded rect at radius 22% to hide the cropped corners), and a mint mic button with a pulse ring. | **FLIP-SWISH** (short whoosh, peaks 8.50) + **GLASS PING LO**. Starts 0.1 s before the VO. |
| b19 | 9.00 / f270 | Beside the phone (upper left, y=360): **"app"** pops in a **mint pill** with dark `#060A12` text (Sora 800, 150 px), then **"for you."** (Sora 700, 120 px, off-white) 1/8 later. | **POP** (sine 900→300 Hz, 40 ms, low-passed at 1 kHz and kept at -24 dBFS so it sits under the voice) + **TICK**. |
| b20 | 9.50 / f285 | Chat bubbles slide in (each bubble is bubblePath scaled down): a mint bubble with dark text **"Where is the station?"** and a glass bubble with off-white text **"¿Dónde está la estación?"** (Inter 600, 40 px). | **BUBBLE BLIP ×2** (6.5 kHz and 8 kHz micro-pings). |
| b21 | 10.00 / f300 | **MACRO PUSH:** the camera rushes into the mic button. Its mint pulse ring expands until the circle fills the frame. | **SUCK** + **SUB-SWELL** (40 Hz rise, 0.5 s). Full level: the VO ended at 9.90. |

### SCENE 6: POWERS OF TEN (MACRO → COSMIC) · 10.50–11.50 (b22–b23) · DARK · NO VO
| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b22 | 10.50 / f315 | **MATCH-CUT (circle → circle):** the mic ring's circle becomes the globe's silhouette, same size and same position. Then **beat-cut pull-back on 1/8 notes**: at 10.50, 10.75, 11.00 and 11.25 the globe snaps 30° per hit with motion-blur smears. Each hit fires a new burst of mint arcs until the globe is wrapped in a network of light. | **TICK-ROLL** (1/8 clicks, rising pitch) + **RISER** (noise + sine 200→1200 Hz, 1 s). |
| b23 | 11.00 / f330 | Every arc fires at once. 11.25–11.50: the camera pulls back so far that the globe shrinks to **one mint point** of light (scale jump to cosmic). | **ZIP CHORD** (3 layered zips) + the riser peaks. |

### SCENE 7: THE BARRIER WALL → PUNCH-THROUGH · 11.50–12.50 (b24–b25) · OFF-WHITE · SIGNATURE FINALE (not the shatter)
| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b24 | 11.50 / f345 | **HARD CUT to off-white `#F3EEE6`.** A wall of type fills the frame edge to edge: **"BARRIER"** in 6 stacked rows, Sora 800, ~250 px cap height, `#060A12`, line-height 0.86, rows alternately offset by half a word, slight 6° tilt toward the camera. It is one subdivided plane (240x420 segments) with a CanvasTexture. Static camera, with a tiny push. | **STAMP BIG** (wide clap + 60 Hz punch). Music drops to sub drone plus riser. |
| b25 | 12.00 / f360 | **MEMBRANE:** the wall **bulges toward the camera** in the exact bubblePath silhouette (vertex shader: z displacement = smoothstep on the bubble SDF × 0.6 × ease). The letters stretch over the bump, and a mint glow (light only, not text) bleeds through the thinning surface at the apex. 12.40–12.50: everything freezes for 3 frames. | **MEMBRANE CREAK** (50–70 Hz sine with FM wobble at 7 Hz) + **RISER TIGHT**, then **AIR GAP**: total silence 12.40–12.50. |

### SCENE 8: LOGO LOCK-IN + END CARD · 12.50–16.00 (b26–b32) · DARK
**VO6a 12.80–13.30: "ShakTalk."** (TTS "Shek Talk.") · **VO6b 13.55–14.45: "Break the barrier."**

| Beat | t / f | Visual | SFX |
|---|---|---|---|
| b26 | 12.50 / f375 | **PUNCH-THROUGH:** a bubble-shaped hole tears open at the bulge's apex (fragment `discard` where SDF < r(t), with r growing expo-out). Its edge **curls outward like petals** (vertex z and roll near the edge) and carries a 6 px mint rim glow. The camera **flies through the hole** (8 f) into night `#060A12` with an azure glow centred at y=820 (matching `end1.png`). | **IMPACT MAX** (kick + SUB-DROP 80→30 Hz over 0.8 s + **PAPER-TEAR** band noise) + **FULL CHORD HIT** (C major; the pad's low-pass opens to 8 kHz). Loudest moment of the reel. |
| b27 | 13.00 / f390 | **MATCH-CUT (hole → logo):** after the fly-through, the hole's mint outline stays in frame, large, and **shrinks and glides onto the bubble inside the real logo icon** (icon 360x360 centred at 540,820, clipped to a rounded rect). Measure the bubble's bbox from the PNG (approx. x 541–674, y 807–925 at this scale) and land the vector outline exactly on it. It then cross-dissolves into the PNG over 4 f. The icon pops 0.94→1 with a mint and azure bloom (80 px settling to 30 px). | **LOCK CHIME** (C-E-G glass sines, all partials above 2 kHz, soft attack), -20 dBFS, peaking at 12.97 just under "Shak". |
| b28 | 13.50 / f405 | Wordmark at y=1140: **"Shak"** off-white + **"Talk"** mint, Sora 800, 150 px. It rises 40 px and unblurs 12→0 in 8 f. | **AIR WHOOSH** (high-passed at 6 kHz), -22 dBFS. |
| b29 | 14.00 / f420 | **"Break the Barrier."** (Sora 700, 66 px, off-white, y=1300) reveals word by word in sync with the VO: Break at 13.55 · the at 13.80 · Barrier. at 14.00. | **TICK** on each word (air band). |
| b30 | 14.50 / f435 | **"Help Understand Better."** fades up above it (Inter 500, 48 px, muted, y=1235). | **SOFT PING** (high, 0.4 s). Full level is fine because the VO ended at 14.45. |
| b31 | 15.00 / f450 | URL pill at y=1420: **"shaktalk.com"** (glass pill, mint rim, Inter 600, 46 px, off-white). A mint pulse ring radiates once from the logo bubble. | **GLASS PING LO** + resolve chord (C major sustain). |
| b32 | 15.50 / f465 | Hold the clean end card with a slow push (1→1.02) and breathing glow. The last frame can be screenshotted. | **SHIMMER TAIL** (bell cluster ring-out). Master fades 15.50→16.00. |

---

## 3. Voiceover (29 words, all value)

| # | Start–end (s) | On-screen text echo | Script (as written on screen) | TTS input text |
|---|---|---|---|---|
| 1 | 0.30–1.30 | GLOBALLY ring | To grow globally, | To grow globally, |
| 2a | 2.05–3.00 | First, be understood | First, be understood | First, be understood |
| 2b | 3.05–3.90 | in their language. | in their language. | in their language. |
| 3a | 4.10–4.90 | You speak yours. | You speak yours. | You speak yours. |
| 3b | 5.15–5.95 | They hear theirs. | They hear theirs. | They hear theirs. |
| 4 | 6.15–7.95 | ShakTalk Teams | ShakTalk Teams, for your organization. | Shek Talk Teams, for your organization. |
| 5 | 8.60–9.90 | app / for you. | The ShakTalk app, for you. | The Shek Talk app, for you. |
| 6a | 12.80–13.30 | logo lock-in | ShakTalk. | Shek Talk. |
| 6b | 13.55–14.45 | Break the Barrier. | Break the barrier. | Break the barrier. |

**Clean space (no VO; full-range hits go here):** 0.00–0.30 · 1.30–2.05 · 3.90–4.10 · 4.90–5.15 · 7.95–8.60 · 9.90–12.80 (music swells, the wall, the punch) · 13.30–13.55 · 14.45–16.00.

**Voice direction:** a confident, warm, close-mic read. Brisk but not rushed, and every word lands. Dry: no reverb and no music under the consonants.
**Generation:** render each line as its own file (48 kHz, 24-bit) and place it at its start time. If a line runs long, use `atempo` up to 1.08 at most, otherwise regenerate it. Never squeeze more than that. If the TTS is a paid API, state the cost and get the user's OK before generating.

**Voice chain (crystal clear):** HPF 90 Hz → -3 dB at 250 Hz (Q 1.2, removes mud) → +2.5 dB at 3.5 kHz (presence) → +1.5 dB shelf at 10 kHz (air) → de-esser at 6.5 kHz (-4 dB max) → compressor 3:1, attack 5 ms, release 80 ms, ~5 dB of gain reduction → limiter at -2 dBFS. The VO's short-term loudness should sit 6–8 dB above the bed.

**Ducking:** the music is self-synthesised, so write the gain automation directly instead of using a sidechain. During each VO window (with 60 ms ramps in and out): the music bed is -9 dB, pads and hats also get a -4 dB dip at 1.5–4.5 kHz, and beat SFX follow the under-VO rule (sub <150 Hz or air >5 kHz, ≤ -20 dBFS). The kick can stay at full level under the VO because it sits in the low band.

---

## 4. Music (self-synthesised, royalty-free) · 120 BPM · A minor → C major at the punch
- **0–2 s:** pad (2 detuned saws, low-pass 600 Hz) + sub drone, 1/16 closed hats at -26 dB.
- **2–6 s:** four-on-the-floor kick (55 Hz sine with a click), offbeat open hats.
- **6–10.5 s:** offbeat saw bass (A1–F1–C2–G1, one note per bar), claps on beats 2 and 4. The pad low-pass opens up to 2 kHz.
- **10.5–11.5 s:** build: 1/8 snare roll going to 1/16, the riser, pitch up.
- **11.5–12.4 s:** drop to sub drone + riser only (for the wall). **12.40–12.50: complete silence (air gap).**
- **12.5 s:** C major chord hit + kick + sub-drop. The pad low-pass opens to 8 kHz, then settles into a soft pad and a light kick on beats 1 and 3 only (so the VO stays clean).
- **15.0–16.0 s:** sustained resolve chord. Fade 15.5→16.0.
- **Master:** -14 LUFS integrated, -1 dBTP. Check on phone speakers: "Shek Talk" and "theirs" must be intelligible with the music at full level.

## 5. SFX library (all synthesised; one function each, called by beat time)
GLASS PING HI / LO / AIR · SUB-OPEN · SUB-DROP · SUB-SWELL · AIR-PULL · AIR WHOOSH · MORPH-WUB · TICK · TICK-ROLL · GLASS TICK ROLL · STAMP · STAMP BIG · ZIP-AIR · ZIP CHORD · RISER / RISER-AIR / RISER TIGHT · SUCK · IMPACT-LITE · IMPACT MAX · GLASS RISE · WHIP · THUD-WIDE · SNAP · REVERSE CYMBAL · FLIP-SWISH · POP · BUBBLE BLIP · MEMBRANE CREAK · PAPER-TEAR · LOCK CHIME · SOFT PING · SHIMMER / SHIMMER TAIL.
Every SFX starts exactly on its beat frame (±0 samples relative to `beat × 0.5 s`). Whooshes and sucks are the exception: they are placed so that their **peak** lands on the cut.

## 6. Shape changes and match-cuts (this list is the creative spine)
bubble → sphere (1.0) · sphere → dot globe (1.5) · city light → street grid (4.0) · slab front → slab back (5.0) · slab → Teams tile (6.0) · city blocks → tiles (6.5–7.5) · tile → phone (8.5) · mic ring → globe circle (10.5) · globe → point of light (11.25) · wall bulge → bubble-shaped hole (12.0–12.5) · hole outline → logo bubble (13.0).

## 7. Stills to export for checking
`v2_frame_01.png` f20 (glass bubble revealed) · `v2_frame_02.png` f55 (globe with occluded GLOBALLY ring) · `v2_frame_03.png` f100 (chips plus "in their language.") · `v2_frame_04.png` f160 (slab mid-orbit / "They hear theirs.") · `v2_frame_05.png` f230 (Teams panel with refracted "Teams") · `v2_frame_06.png` f290 (phone + app pill) · `v2_frame_07.png` f370 (wall bulging) · `v2_frame_08.png` f380 (punch-through, petals) · `v2_frame_09.png` f475 (final end card).

## 8. Text inventory (spell-check list)
GLOBALLY · First, · be understood · in their language. · Hola · Bonjour · नमस्ते · مرحبا · こんにちは · Olá · You speak yours. · They hear theirs. · ShakTalk Teams · Teams · ES · العربية · हिन्दी · For your whole organization. · app · for you. · Where is the station? · ¿Dónde está la estación? · BARRIER · ShakTalk · Break the Barrier. · Help Understand Better. · shaktalk.com
(Tile 1 has no chip because it carries the "You" waveform.)

## 9. Brand guardrails
No people, faces or photoreal footage: the orbs, waveforms and abstract city stand in for them. No failure states (the BARRIER wall is broken, not suffered). No interpreters, competitors, pricing, model names, language counts or product numbers. Mint is the only bright accent, and azure is only ever light. No mint text on off-white anywhere (the wall uses dark type, and the mint on the wall is glow, not text). The real logo PNG appears in Scenes 5 and 8, and the end card has logo + wordmark + tagline + URL. **Check before shipping:** that the app UI as drawn (chat bubbles + mic) is close enough to the real app.
