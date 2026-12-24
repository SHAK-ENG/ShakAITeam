# Recipe: ad-video
v2 · 2026-12-01 · learned from the two ShakTalk reels (v1 flat → v2 3D fly-through with a voice cue on every beat)

1. If there are reference videos, run `/shakaiteam:study` first, or reuse their row in `library/references/INDEX.md`.
2. Creative director: pick 1 main device + ≤2 techniques (`library/techniques.md`, ★ first). Write a beat-by-beat storyboard at 120 BPM with a sound named on every beat and VO lines ≤34 words with start times. Only make claims the product can prove: no numbers or counts you can't back up.
3. Get the brand assets: the real logo PNG (ask for the file if it's missing; a crop from a frame is a fallback, flagged), palette, fonts. Never mint (accent) text on a light background.
4. Video producer: build from `toolkit/video` (render_frames, voice, master, examples). Test any WebGL/glass effect on ONE frame first.
5. Voice: `voice.py` (free, crisp chain), brand name written phonetically. Under voice, beat SFX only below 150 Hz or above 5 kHz at -20 dBFS or quieter; big hits in the gaps.
6. Check: ffprobe (size, length, audio), -14 LUFS and TP ≤ -1 dB, stills from *settled* frames, transcript of every VO line, scorecard ≥ the pass bar.
7. Deliver the video + a cover (9:16, plus a 4:5 grid-safe crop) + platform captions in one message.
Pitfalls: no voiceover in the first cut (the user asked for it every time); unbacked product numbers; Gemini/Veo refuses photoreal people speaking scripted lines.
