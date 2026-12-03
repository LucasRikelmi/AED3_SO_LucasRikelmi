import sys,json,numpy as np,subprocess
from faster_whisper.audio import decode_audio
a=decode_audio(sys.argv[1]); sr=16000
spec=json.loads(open(sys.argv[2]).read())
def snap(w):
  if isinstance(w,(int,float)): w=[w-0.15,w+0.15]
  lo,hi=max(0,w[0]),min(len(a)/sr,w[1])
  if hi-lo<0.03: return lo
  f=int(0.02*sr); seg=a[int(lo*sr):int(hi*sr)]; n=len(seg)//f
  e=(seg[:n*f].reshape(n,f)**2).mean(1); i=int(e.argmin())
  return round(lo+(i+0.5)*0.02,3)
cuts=[[snap(s),(99999 if (not isinstance(t,list) and t>9000) else snap(t))] for s,t in spec]
print(json.dumps(cuts))
