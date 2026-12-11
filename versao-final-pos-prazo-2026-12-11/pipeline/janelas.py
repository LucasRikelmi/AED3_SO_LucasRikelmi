import sys
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
a=decode_audio(sys.argv[1]); sr=16000
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
for r in sys.argv[2:]:
  t0,t1=map(float,r.split('-')); t=t0
  while t<t1:
    s,_=m.transcribe(a[int(t*sr):int((t+3)*sr)],language='pt',beam_size=5,condition_on_previous_text=False,without_timestamps=True)
    print(f"{t:7.1f} {' '.join(x.text.strip() for x in s)}",flush=True); t+=1.5
  print('--')
