import sys,json,numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio
a=decode_audio(sys.argv[1]); sr=16000; MAXC=12; MINC=3
T0=float(sys.argv[3]); T1=min(float(sys.argv[4]),len(a)/sr); TH=int(sys.argv[5]); a=a[int(T0*sr):int(T1*sr)]
f=int(0.05*sr); n=len(a)//f
db=10*np.log10((a[:n*f].reshape(n,f)**2).mean(1)+1e-12)
sil=db<np.percentile(db,10)+8
bounds=[0.0]; s=0
while (n-s)*0.05>MAXC:
  lo,hi=s+int(MINC/0.05),s+int(MAXC/0.05); best=None;bl=0;run=0
  for i in range(lo,hi):
    run=run+1 if sil[i] else 0
    if run>=bl and run>0: best,bl=i-run//2,run
  cut=best if best is not None else hi; bounds.append(cut*0.05); s=cut
bounds.append(len(a)/sr)
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=TH)
out=[]
for c0,c1 in zip(bounds,bounds[1:]):
  segs,_=m.transcribe(a[int(c0*sr):int(c1*sr)],language='pt',beam_size=5,word_timestamps=True,condition_on_previous_text=False,vad_filter=False)
  for x in segs:
    d={'start':round(x.start+c0+T0,2),'end':round(x.end+c0+T0,2),'text':x.text.strip(),'chunk':[round(c0+T0,2),round(c1+T0,2)],
       'words':[[w.word,round(w.start+c0+T0,2),round(w.end+c0+T0,2),round(w.probability,2)] for w in (x.words or [])]}
    out.append(d); print(f"{c0+T0:7.1f}-{c1+T0:7.1f} {d['start']:7.1f} {d['text']}",flush=True)
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
