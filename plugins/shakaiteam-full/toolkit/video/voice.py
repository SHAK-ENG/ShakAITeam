#!/usr/bin/env python3
"""Crisp, free voiceover. Local Kokoro TTS (no paid API) + a broadcast voice chain.
Usage: python3 voice.py lines.json out_dir [--duration 16]
lines.json: [{"id":"1","start":0.28,"text":"To grow globally,","speed":1.12}, ...]
Writes out_dir/vo_track.wav (48 kHz), vo_place.json (actual start/end) and vo_env.json (60 fps envelope for visuals).
Tips: write brand names phonetically ("Shek Talk"); one short line per beat window; leave gaps for big hits."""
import sys, os, json, subprocess, urllib.request, numpy as np, soundfile as sf
KDIR = os.environ.get('KOKORO_DIR', os.path.expanduser('~/.cache/shakaiteam/kokoro'))
URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
VOICE = os.environ.get('VOICE', 'af_heart')
CHAIN = ("aresample=48000:resampler=soxr:precision=28,highpass=f=90:poles=2,"
         "equalizer=f=300:t=q:w=1.2:g=-3,equalizer=f=3600:t=q:w=0.9:g=3.5,highshelf=f=10000:g=2,"
         "deesser=i=0.5:m=0.4:f=0.55,acompressor=threshold=0.045:ratio=3:attack=5:release=80:makeup=2.6:knee=2,"
         "alimiter=limit=0.794:attack=2:release=40:level=disabled")

def models():
    os.makedirs(KDIR, exist_ok=True)
    for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
        p = os.path.join(KDIR, f)
        if not os.path.exists(p): urllib.request.urlretrieve(URL + f, p)
    return os.path.join(KDIR, 'kokoro-v1.0.onnx'), os.path.join(KDIR, 'voices-v1.0.bin')

def main():
    lines = json.load(open(sys.argv[1])); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
    dur = float(sys.argv[sys.argv.index('--duration')+1]) if '--duration' in sys.argv else max(l['start'] for l in lines) + 4
    from kokoro_onnx import Kokoro
    k = Kokoro(*models()); SR = 48000; track = np.zeros(int(dur*SR)); place = []
    for l in lines:
        x, sr = k.create(l['text'], voice=l.get('voice', VOICE), speed=l.get('speed', 1.1), lang=l.get('lang', 'en-us'))
        x = np.asarray(x, np.float64); pk = np.abs(x).max(); w = int(0.01*sr)
        e = np.sqrt(np.convolve(x**2, np.ones(w)/w, 'same')); nz = np.where(e > pk*10**(-42/20))[0]
        x = x[max(0, nz[0]-int(.012*sr)):min(len(x), nz[-1]+int(.05*sr))]
        f = np.ones(len(x)); f[:int(.005*sr)] = np.linspace(0, 1, int(.005*sr)); f[-int(.04*sr):] = np.linspace(1, 0, int(.04*sr))
        x = x*f/np.abs(x).max()*10**(-3/20)
        a, b = f"{od}/l{l['id']}_raw.wav", f"{od}/l{l['id']}.wav"
        sf.write(a, x, sr, subtype='FLOAT')
        subprocess.run(['ffmpeg','-y','-v','error','-i',a,'-af',CHAIN,'-ar','48000','-c:a','pcm_f32le',b], check=True)
        y, _ = sf.read(b); i = int(round(l['start']*SR)); y = y[:len(track)-i]; track[i:i+len(y)] += y
        place.append({'id': l['id'], 'text': l['text'], 'start': l['start'], 'end': round(l['start']+len(y)/SR, 3)})
        print(f"{l['id']:>4} {l['start']:6.2f}-{place[-1]['end']:6.2f}  {l['text']}")
    for p, q in zip(place, place[1:]):
        if p['end'] > q['start']: print(f"WARNING overlap: line {p['id']} ends {p['end']} after {q['id']} starts {q['start']}")
    sf.write(f'{od}/vo_track.wav', track, SR, subtype='FLOAT'); json.dump(place, open(f'{od}/vo_place.json','w'), indent=1)
    hop = SR//60; env = [float(np.sqrt(np.mean(track[i:i+hop]**2))) for i in range(0, len(track), hop)]; m = max(env) or 1
    json.dump([round(min(1, v/m*1.3), 3) for v in env], open(f'{od}/vo_env.json','w'))

if __name__ == '__main__': main()
