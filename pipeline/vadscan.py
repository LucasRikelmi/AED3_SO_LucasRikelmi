import sys
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
s,_=m.transcribe(sys.argv[1],language='pt',beam_size=1,condition_on_previous_text=False,word_timestamps=True,vad_filter=True,
  vad_parameters={'min_silence_duration_ms':300,'max_speech_duration_s':10,'speech_pad_ms':100})
for x in s:
  print(f"{x.start:7.1f}-{x.end:7.1f} | "+' '.join(f"{w.word.strip()}[{w.start:.1f}]" for w in x.words),flush=True)
