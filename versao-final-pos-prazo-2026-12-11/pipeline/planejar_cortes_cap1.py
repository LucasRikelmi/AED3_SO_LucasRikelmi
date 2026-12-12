import json,sys,numpy as np
from faster_whisper.audio import decode_audio
a=decode_audio('in/orig16.wav'); sr=16000; F=0.02; f=int(F*sr); n=len(a)//f
db=10*np.log10((a[:n*f].reshape(n,f)**2).mean(1)+1e-12); DUR=n*F
THR=-48; Q=int(0.15/F)
def quiet(i): return db[i:i+Q].max()<THR if i+Q<=n else True
def offset(E):  # first sustained-quiet frame at/after E-0.1
  i=int((E-0.1)/F)
  while i<n and not quiet(i): i+=1
  return i*F
def onset(S):   # end of sustained quiet just before S+0.1
  i=int((S+0.1)/F)
  while i>Q and not quiet(i-Q): i-=1
  return i*F
content=[(43.3,63.1),(177.7,196.0),(226.6,237.1),(273.8,295.8),(323.9,338.3),(356.0,367.9),(386.5,392.4),(489.2,501.7),(524.4,600.2),(614.4,636.3),(661.1,676.0),(728.7,741.7),(772.1,778.3),(783.6,806.4),(816.7,841.9),(871.2,906.0),(943.0,977.5),(1027.4,1054.9),(1094.1,1105.8),(1154.3,1161.8),(1185.4,1209.0),(1214.0,1219.5),(1282.3,1286.8),(1356.8,1362.0),(1372.9,1378.2),(1432.9,1440.5),(1448.7,1453.7),(1528.8,1536.7),(1543.2,1547.6),(1561.3,1565.1),(1571.5,1577.6),(1671.6,1677.0),(1729.2,1744.3),(1821.7,1832.1),(1844.0,1875.3),(1913.2,1918.6),(1961.3,1993.7),(2062.6,2067.1),(2099.4,2113.4)]
cuts=[]
Wall=[w for s in json.load(open('orig.json')) for w in s['words']]
def amin(lo,hi):
  i0,i1=int(lo/F),max(int(lo/F)+1,int(hi/F)); return (i0+int(db[i0:i1].argmin()))*F+F/2
for E,S in content:
  nxt=min([w[1] for w in Wall if w[1]>E+0.05]+[E+0.7]); prv=max([w[2] for w in Wall if w[2]<S-0.05]+[S-0.7])
  o=amin(E+0.03,min(E+0.7,max(nxt,E+0.1))); s=amin(max(S-0.7,min(prv,S-0.1)),S-0.03)
  c=[round(o,2),round(s,2)]
  if c[1]<=c[0]: print('WARN',E,S,o,s)
  cuts.append(c+['erro'])
o=offset(2131.7); cuts.append([round(o+1.0,2),round(DUR,2),'fim'])
# pauses from whisper word gaps, refined by energy
d=json.load(open('orig.json')); HAL={'Vamos lá.','Obrigado.','Tchau.'}
W=[w for s in d if s['text'] not in HAL for w in s['words']]
loud=db>=THR
def incut(t): return any(c[0]-0.3<=t<=c[1]+0.3 for c in cuts)
for w1,w2 in zip(W,W[1:]):
  E,S=w1[2],w2[1]
  if S-E<1.8: continue
  p0,p1=min(offset(E),E+0.6),max(onset(S),S-0.6)
  if p1-p0<2.5: continue
  if incut(p0) or incut(p1): continue
  i0,i1=int(p0/F),int(p1/F); tr=[k*F for k in range(i0,i1) if loud[k]]
  L=1.0; R=1.0
  if tr:
    L=max(0.35,min(1.0,tr[0]-p0-0.08)); R=max(0.35,min(1.0,p1-tr[-1]-0.08-F))
  c=[round(p0+L,2),round(p1-R,2)]
  if c[1]-c[0]>0.2:
    cuts.append(c+['pausa' if not tr else 'pausa+ruido']); print(f"pausa {p0:7.1f}-{p1:7.1f} ({p1-p0:4.1f}s) ruido={len(tr)*F:.2f}s -> fica {L+R:.1f}s")
cuts.sort()
json.dump(cuts,open('cuts.json','w'))
print(len(cuts),'cortes; removido',round(sum(c[1]-c[0] for c in cuts),1),'s de',round(DUR,1))
# relatorio: ruido em pausas curtas (1.0-2.5 s) fora dos cortes
for w1,w2 in zip(W,W[1:]):
  E,S=w1[2],w2[1]
  if S-E<0.9: continue
  p0,p1=offset(E),onset(S)
  if p1-p0<0.8 or incut(p0) or incut(p1): continue
  i0,i1=int(p0/F),int(p1/F); tr=[k*F for k in range(i0,i1) if loud[k]]
  if len(tr)*F>=0.06: print(f"ruido-curto {p0:7.1f}-{p1:7.1f} ({p1-p0:.1f}s) loud={len(tr)*F:.2f}s em {tr[0]:.2f}-{tr[-1]:.2f} max={db[i0:i1].max():.0f}dB | {w1[0]} / {w2[0]}")
