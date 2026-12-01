import soundfile as sf, numpy as np, sys, json, os
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
LINES=[('1',0.30,1.30,"To grow globally,"),('2a',2.05,3.00,"First, be understood"),('2b',3.05,3.90,"in their language."),
('3a',4.10,4.90,"You speak yours."),('3b',5.15,5.95,"They hear theirs."),('4',6.15,7.95,"Shek Talk Teams, for your organization."),
('5',8.60,9.90,"The Shek Talk app, for you."),('6a',12.80,13.30,"Shek Talk."),('6b',13.55,14.45,"Break the barrier.")]
speeds=[float(x) for x in sys.argv[1:]] or [1.0,1.1,1.2]
os.makedirs('vo',exist_ok=True)
res={}
for sp in speeds:
  for n,a,b,txt in LINES:
    x,sr=k.create(txt,voice='af_heart',speed=sp,lang='en-us')
    thr=0.02*np.abs(x).max()
    nz=np.where(np.abs(x)>thr)[0]; x=x[max(0,nz[0]-int(0.015*sr)):nz[-1]+int(0.06*sr)]
    sf.write(f'vo/raw_{n}_{sp}.wav',x,sr)
    print(f'sp{sp} {n:3} {len(x)/sr:5.2f}s window {b-a:4.2f}  ratio {len(x)/sr/(b-a):.2f}  {txt}')
