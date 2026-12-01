#!/usr/bin/env python3
"""Measure a reference video so ShakAITeam can learn from it.
Usage: python3 -I analyze_video.py <video> <out_dir>
Writes <out_dir>/<slug>.json (numbers) and <slug>_sheet.jpg (16-frame contact sheet).
Needs ffmpeg, numpy, Pillow. Optional: faster-whisper (transcript)."""
import sys, os, re, json, subprocess, numpy as np
from PIL import Image

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True).stderr + subprocess.run(cmd, capture_output=True, text=True).stdout

def probe(f):
    o = subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height,r_frame_rate',
                        '-of','json',f], capture_output=True, text=True).stdout
    j = json.loads(o); v = [s for s in j['streams'] if s['codec_type']=='video'][0]
    n, d = v['r_frame_rate'].split('/')
    return float(j['format']['duration']), v['width'], v['height'], round(float(n)/float(d),2), any(s['codec_type']=='audio' for s in j['streams'])

def cuts(f, thr=0.32):
    e = subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf',f"select='gt(scene,{thr})',showinfo",'-f','null','-'],
                       capture_output=True, text=True).stderr
    return [round(float(x),2) for x in re.findall(r'pts_time:([\d.]+)', e)]

def audio(f, dur):
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    if a.size < 16000: return {}
    hop = 160; fr = a[:a.size//hop*hop].reshape(-1, hop)
    env = np.sqrt((fr**2).mean(1)) + 1e-9
    flux = np.maximum(np.diff(np.log(env)), 0)
    flux = np.convolve(flux, np.ones(3)/3, 'same')
    # tempo by autocorrelation of onset flux, 70-180 BPM
    x = flux - flux.mean(); ac = np.correlate(x, x, 'full')[x.size-1:]
    lags = np.arange(ac.size) * hop / 16000
    m = (lags > 60/180) & (lags < 60/70)
    bpm = round(60/lags[m][np.argmax(ac[m])], 1) if m.any() else None
    thr = flux.mean() + 2*flux.std(); peaks = np.where((flux[1:-1] > thr) & (flux[1:-1] >= flux[:-2]) & (flux[1:-1] >= flux[2:]))[0]
    onsets = np.round((peaks+1)*hop/16000, 2)
    on = []
    for t in onsets:
        if not on or t - on[-1] > 0.12: on.append(float(t))
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)
    return {'bpm_est': bpm, 'onsets_per_sec': round(len(on)/dur, 2), 'onsets': on[:80], 'lufs': float(lufs[-1]) if lufs else None}

def palette(frames, k=6):
    px = np.concatenate([np.asarray(im.resize((48,85))).reshape(-1,3) for im in frames]).astype(float)
    q = (px//32).astype(int); keys, cnt = np.unique(q[:,0]*64+q[:,1]*8+q[:,2], return_counts=True)
    out = []
    for kk in keys[np.argsort(-cnt)][:k]:
        sel = px[(q[:,0]*64+q[:,1]*8+q[:,2]) == kk].mean(0)
        out.append('#%02X%02X%02X' % tuple(int(c) for c in sel))
    return out

def sheet(f, dur, out, n=16):
    ims = []
    for i in range(n):
        t = dur*(i+0.5)/n
        raw = subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',f,'-frames:v','1','-vf','scale=216:384:force_original_aspect_ratio=decrease,pad=216:384:(ow-iw)/2:(oh-ih)/2','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        if raw:
            import io; ims.append(Image.open(io.BytesIO(raw)).convert('RGB'))
    g = Image.new('RGB', (216*8, 384*2))
    for i, im in enumerate(ims): g.paste(im, ((i%8)*216, (i//8)*384))
    g.save(out, quality=82); return ims

def transcript(f):
    try:
        from faster_whisper import WhisperModel
    except Exception: return None
    m = WhisperModel('base', compute_type='int8'); s, _ = m.transcribe(f)
    return [{'t': round(x.start,1), 'text': x.text.strip()} for x in s]

if __name__ == '__main__':
    f, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
    slug = re.sub(r'[^a-z0-9]+','-', os.path.splitext(os.path.basename(f))[0].lower()).strip('-')[:40]
    dur, w, h, fps, has_a = probe(f)
    c = cuts(f)
    ims = sheet(f, dur, f'{od}/{slug}_sheet.jpg')
    res = {'file': os.path.basename(f), 'duration_s': round(dur,2), 'size': f'{w}x{h}', 'fps': fps,
           'cuts': len(c), 'cuts_per_sec': round(len(c)/dur, 2),
           'avg_shot_s': round(dur/(len(c)+1), 2), 'cut_times': c[:60], 'palette': palette(ims)}
    if has_a: res['audio'] = audio(f, dur)
    if '--transcript' in sys.argv: res['transcript'] = transcript(f)
    json.dump(res, open(f'{od}/{slug}.json','w'), indent=1)
    print(slug, res['duration_s'], 's', res['cuts_per_sec'], 'cuts/s', res.get('audio',{}).get('bpm_est'), 'bpm', res.get('audio',{}).get('onsets_per_sec'), 'onsets/s')
