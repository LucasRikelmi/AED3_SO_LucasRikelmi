import json,sys
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
a=decode_audio(sys.argv[1]); sr=16000
keep=json.load(open('keep.json')); cuts=json.load(open('cuts.json'))
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
t=0; joins=[]
for k0,k1 in keep[:-1]:
  t+=k1-k0; joins.append((t,k1))
only=[float(x) for x in sys.argv[2:]]
for jt,orig in joins:
  kind=[c[2] for c in cuts if abs(c[0]-orig)<0.05]
  if kind and kind[0]!='erro': continue
  if only and not any(abs(orig-o)<1 for o in only): continue
  seg=a[int(max(0,jt-5)*sr):int((jt+5)*sr)]
  s,_=m.transcribe(seg,language='pt',beam_size=5,condition_on_previous_text=False,word_timestamps=True)
  ws=[w for x in s for w in x.words]
  txt=' '.join(('|| ' if (w.start+max(0,jt-5)>=jt and (i==0 or ws[i-1].start+max(0,jt-5)<jt)) else '')+w.word.strip() for i,w in enumerate(ws))
  print(f"{int(jt//60)}:{jt%60:04.1f} (orig {orig:.1f}) {txt}",flush=True)
