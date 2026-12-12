import sys
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
a=decode_audio(sys.argv[1]); sr=16000; t=0
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
while t<len(a)/sr:
  s,_=m.transcribe(a[int(t*sr):int((t+3)*sr)],language='pt',beam_size=1,condition_on_previous_text=False,without_timestamps=True)
  print(f"{int(t//60)}:{t%60:04.1f} {' '.join(x.text.strip() for x in s)}",flush=True); t+=3
