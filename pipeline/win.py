import sys,numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
a=decode_audio(sys.argv[1]); sr=16000
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
for r in sys.argv[2:]:
  r0,r1=map(float,r.split('-')); print('==',r0,r1,flush=True); t=r0
  while t<r1:
    seg=a[int(t*sr):int(min(t+3,r1)*sr)]
    f=int(0.25*sr); e=10*np.log10((seg[:len(seg)//f*f].reshape(-1,f)**2).mean(1)+1e-12)
    s,_=m.transcribe(seg,language='pt',beam_size=1,condition_on_previous_text=False,without_timestamps=True)
    print(f" {t:.0f} [{' '.join(f'{x:.0f}' for x in e)}] {' '.join(x.text.strip() for x in s)}",flush=True); t+=3
