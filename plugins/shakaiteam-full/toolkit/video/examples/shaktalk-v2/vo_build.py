# Generate each VO line separately with local Kokoro, trim, upsample to 48k, process, place.
import soundfile as sf, numpy as np, json, os, subprocess
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro-v1.0.onnx','/home/claude/tts/voices-v1.0.bin')
# id, start, tts text, speed
LINES=[('1',0.28,"To grow globally,",1.15),('2a',2.01,"First, be understood",1.15),('2b',3.08,"in their language.",1.15),
('3a',4.08,"You speak yours.",1.15),('3b',5.14,"They hear theirs.",1.15),('4',6.12,"Shek Talk Teams for your organization.",1.15),
('5',8.60,"The Shek Talk app, for you.",1.1),('6a',12.74,"Shek Talk.",1.1),('6b',13.55,"Break the barrier.",1.05)]
SR=48000; DUR=16.0
os.makedirs('vo',exist_ok=True)
track=np.zeros(int(DUR*SR)); place=[]
CHAIN=("aresample=48000:resampler=soxr:precision=28,"
 "highpass=f=90:poles=2,"
 "equalizer=f=300:t=q:w=1.2:g=-3,"
 "equalizer=f=3600:t=q:w=0.9:g=3.5,"
 "highshelf=f=10000:g=2,"
 "deesser=i=0.5:m=0.4:f=0.55,"
 "acompressor=threshold=0.045:ratio=3:attack=5:release=80:makeup=2.6:knee=2,"
 "alimiter=limit=0.794:attack=2:release=40:level=disabled")
for n,t0,txt,sp in LINES:
    x,sr=k.create(txt,voice='af_heart',speed=sp,lang='en-us')
    x=np.asarray(x,dtype=np.float64)
    pk=np.abs(x).max(); 
    # envelope-based trim (-42 dB rel peak on 10 ms RMS)
    w=int(0.01*sr); e=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))
    nz=np.where(e>pk*10**(-42/20))[0]; a=max(0,nz[0]-int(0.012*sr)); b=min(len(x),nz[-1]+int(0.05*sr))
    x=x[a:b]
    f=np.ones(len(x)); fi=int(0.005*sr); fo=int(0.04*sr); f[:fi]=np.linspace(0,1,fi); f[-fo:]=np.linspace(1,0,fo)
    x=x*f/np.abs(x).max()*10**(-3/20)
    sf.write(f'vo/l{n}_24k.wav',x,sr,subtype='FLOAT')
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'vo/l{n}_24k.wav','-af',CHAIN,'-ar','48000','-c:a','pcm_f32le',f'vo/l{n}_48k.wav'],check=True)
    y,_=sf.read(f'vo/l{n}_48k.wav')
    i=int(round(t0*SR)); track[i:i+len(y)]+=y
    place.append({'id':n,'text':txt,'start':t0,'end':round(t0+len(y)/SR,3)})
    print(f'{n:3} {t0:5.2f}-{t0+len(y)/SR:5.2f} ({len(y)/SR:.2f}s) {txt}')
sf.write('vo_track.wav',track,SR,subtype='FLOAT')
json.dump(place,open('vo_place.json','w'),indent=1)
# per-frame envelope at 60 fps for visuals (0..1)
hop=SR//60; env=[float(np.sqrt(np.mean(track[i:i+hop]**2))) for i in range(0,len(track),hop)]
m=max(env); json.dump([round(min(1,v/m*1.3),3) for v in env],open('vo_env.json','w'))
