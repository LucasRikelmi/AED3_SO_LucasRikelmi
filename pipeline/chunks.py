import sys,subprocess,re
from faster_whisper import WhisperModel
f=sys.argv[1]; ranges=[tuple(map(float,r.split('-'))) for r in sys.argv[2:]]
out=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-40dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',out)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',out)]
sil=list(zip(st,en))
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
import numpy as np
from faster_whisper.audio import decode_audio
a=decode_audio(f)
for r0,r1 in ranges:
  # speech islands between silences in range
  cuts=[r0]+[ (s+e)/2 for s,e in sil if r0<s<r1 ]+[r1]
  print('==',r0,r1)
  for c0,c1 in zip(cuts,cuts[1:]):
    if c1-c0<0.3: continue
    seg=a[int(c0*16000):int(c1*16000)]
    s,_=m.transcribe(seg,language='pt',beam_size=5,condition_on_previous_text=False,no_speech_threshold=0.95,log_prob_threshold=None,without_timestamps=True)
    t=' '.join(x.text.strip() for x in s)
    print(f"  {c0:6.1f}-{c1:6.1f} {t}")
