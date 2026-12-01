import sys
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[2] if len(sys.argv)>2 else 'small.en',device='cpu',compute_type='int8')
import subprocess,numpy as np
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
aud=np.frombuffer(raw,np.float32)
segs,_=m.transcribe(aud,beam_size=5,word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
for s in segs:
    print(f'{s.start:5.2f}-{s.end:5.2f} {s.text}')
    print('   ',' '.join(f'{w.word.strip()}({w.probability:.2f})' for w in s.words))
