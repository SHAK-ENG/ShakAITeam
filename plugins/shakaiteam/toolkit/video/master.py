#!/usr/bin/env python3
"""Mix voice over music/SFX with sidechain ducking, master to social loudness, mux with video.
Usage: python3 master.py video.mp4 music_sfx.wav vo_track.wav out.mp4 [--duck 8]
Target: -14 LUFS integrated, true peak <= -1.5 dBTP (safe after AAC)."""
import sys, subprocess, re
v, m, vo, out = sys.argv[1:5]
duck = float(sys.argv[sys.argv.index('--duck')+1]) if '--duck' in sys.argv else 8
ratio = max(2, duck)
fc = (f"[2:a]aresample=48000,asplit=2[vo][sc];[1:a]aresample=48000[m];"
      f"[m][sc]sidechaincompress=threshold=0.02:ratio={ratio}:attack=15:release=280:makeup=1[md];"
      f"[md][vo]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i',v,'-i',m,'-i',vo,'-filter_complex',fc,'-map','0:v','-map','[a]',
                '-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000',out], check=True)
meas = lambda f: subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-f','null','-'], capture_output=True, text=True).stderr
r = meas(out); I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
if I < -15.5:  # second pass: exact gain + true-peak limiter (loudnorm undershoots on short clips)
    tmp = out + '.tmp.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-i',out,'-af',f'volume={-14-I:.2f}dB,alimiter=limit=0.74:attack=1:release=50:level=disabled',
                    '-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000',tmp], check=True); import os; os.replace(tmp, out); r = meas(out)
print('LUFS', re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1:], 'TruePeak', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r)[-1:])
