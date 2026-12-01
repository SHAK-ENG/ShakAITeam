# ShakAITeam toolkit: reusable building blocks

Every finished job leaves behind code the next job can start from. Agents MUST look here before writing a
pipeline from scratch, and the front desk promotes new reusable pieces here after each job (see `/shak` step 7).

## analyze/
- `analyze_video.py <video> <out_dir> [--transcript]`: measures a reference video (length, hard cuts, sound
  onsets/s, BPM, palette, loudness, optional transcript) and makes a 16-frame contact sheet. Used by `/shakaiteam:study`.

## video/ (HTML motion graphics → MP4, no paid APIs)
| File | What it does |
|---|---|
| `render_frames.py page.html out.mp4 --dur 15 [--serve] [--stills 1,5]` | Renders any page exposing `window.render(t)` frame by frame in headless Chrome (WebGL works via SwiftShader), then encodes H.264 |
| `voice.py lines.json out_dir --duration 16` | Free local TTS (Kokoro, voice `af_heart`) + broadcast chain (HPF 90, -3 dB @300, +3.5 dB @3.6k, air shelf, de-ess, compress). Warns on overlapping lines. Writes `vo_track.wav`, `vo_place.json`, `vo_env.json` (60 fps envelope to drive visuals) |
| `master.py video.mp4 music_sfx.wav vo_track.wav out.mp4` | Sidechain-ducks the music under the voice, masters to -14 LUFS. Short clips get a second gain pass; check that the true peak is ≤ -1 dB |
| `examples/shaktalk-v1/` | 15 s 2D/CSS reel: glass cards, word roll, light sweep, shatter end card + synth music/SFX (`audio.py`) |
| `examples/shaktalk-v2/` | 16 s three.js continuous-camera reel: transmission glass, morphs, BARRIER wall tear, 32-beat SFX map (`audio_v2.py`), voice pipeline |

Setup once per machine: `pip install --break-system-packages playwright kokoro-onnx soundfile numpy pillow`,
`npm i @fontsource/sora @fontsource/inter three` in the job folder, and have Chrome or `playwright install chromium`.
The examples use absolute paths from the machine they were built on: change paths at the top of each file before re-using them.

## Promotion rule
A piece of code used in 2+ jobs, or one that took >30 min to get right, gets generalised into `video/` (or a new
folder) with a one-line usage header, and gets a row in this table.
