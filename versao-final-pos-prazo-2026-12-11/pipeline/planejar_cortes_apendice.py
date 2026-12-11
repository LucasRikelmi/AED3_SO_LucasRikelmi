# Planejamento dos cortes do apendice. Mesmo criterio dos caps. 1 a 3, limiar de silencio adaptativo.
# (o piso de ruido da gravacao varia de -42 a -65 dBFS entre trechos).
import json,numpy as np
from faster_whisper.audio import decode_audio
a=decode_audio('in/orig16.wav'); sr=16000; F=0.02; f=int(F*sr); n=len(a)//f
db=10*np.log10((a[:n*f].reshape(n,f)**2).mean(1)+1e-12); DUR=n*F
K=int(30/F); floor=np.array([np.percentile(db[max(0,i-K):i+K],5) for i in range(0,n,50)]).repeat(50)[:n]
THR=floor+10; loud=db>=THR; Q=int(0.15/F)
def quiet(i): return (~loud[i:i+Q]).all() if i+Q<=n else True
def offset(E):
  i=int((E-0.1)/F)
  while i<n and not quiet(i): i+=1
  return i*F
def onset(S):
  i=int((S+0.1)/F)
  while i>Q and not quiet(i-Q): i-=1
  return i*F
def amin(lo,hi):
  i0,i1=int(lo/F),max(int(lo/F)+1,int(hi/F)); return (i0+int(db[i0:i1].argmin()))*F+F/2
d=json.load(open('orig.json')); HAL={'Amém.','Então, vamos lá.','Jesus.','Aleluia.','E aí','Vamos lá.','Obrigado.','Tchau.','Tchau, tchau.','Vamos lá, vamos lá.','Se inscreva no canal.','A CIDADE NO BRASIL','E a dois minutos.','Amo muito simples.','Moda.','O que é o que é o que é o que é?','Espeja.','Tchau.','E...','O que é isso?'}
W=[w for s in d if s['text'] not in HAL for w in s['words']]
spec=json.load(open('plan/erros.json'))   # [[B,S,descricao],...] B=inicio da leitura errada, S=inicio da leitura limpa
cuts=[]
for B,S,desc in spec:
  E=max([w[2] for w in W if w[2]<=B+0.05]+[0])
  nxt=min([w[1] for w in W if w[1]>E+0.05]+[E+0.7]); prv=max([w[2] for w in W if w[2]<S-0.05]+[S-0.7])
  o=amin(E+0.03,min(E+0.7,max(nxt,E+0.1))); s=amin(max(S-0.7,min(prv,S-0.1)),S-0.03)
  if B==346.17: o,s=346.25,353.05  # escolhido testando 5 pares de pontos com transcricao; emenda dentro da frase: corta entre "nada" e "sobe" (sem pausa entre as palavras)
  if s<=o: print('WARN',B,S,o,s)
  cuts.append([round(o,2),round(s,2),'erro',desc])
fim=max([w[2] for w in W if w[1]>=1185.0])  # fim de "Fim do apêndice."
cuts.append([round(offset(fim)+1.0,2),round(DUR,2),'fim','silêncio/ruído após "Fim do apêndice"'])
w0=[w for w in W if w[0].strip()=="Apêndice"][0][1]
ini=round(max(0,amin(onset(w0)-0.5,onset(w0)-0.02)),2)
if ini>0.3: cuts.append([0.0,ini,'inicio','silêncio antes de "Apêndice"'])
def incut(t): return any(c[0]-0.3<=t<=c[1]+0.3 for c in cuts)
for w1,w2 in zip(W,W[1:]):
  E,S=w1[2],w2[1]
  if S-E<1.8: continue
  p0,p1=min(offset(E),E+0.6),max(onset(S),S-0.6)
  if p1-p0<2.5 or incut(p0) or incut(p1): continue
  i0,i1=int(p0/F),int(p1/F); tr=[k*F for k in range(i0,i1) if loud[k]]
  L=1.0;R=1.0
  if tr: L=max(0.35,min(1.0,tr[0]-p0-0.08)); R=max(0.35,min(1.0,p1-tr[-1]-0.08-F))
  c=[round(p0+L,2),round(p1-R,2)]
  if c[1]-c[0]>0.2: cuts.append(c+['pausa' if not tr else 'pausa+ruido',f'{p1-p0:.1f}s -> {L+R:.1f}s'])
cuts.sort()
json.dump(cuts,open('plan/cuts.json','w'),ensure_ascii=False)
print(len(cuts),'cortes; removido',round(sum(c[1]-c[0] for c in cuts),1),'s de',round(DUR,1))
for c in cuts: print(f"{int(c[0]//60)}:{c[0]%60:04.1f} -> {int(c[1]//60)}:{c[1]%60:04.1f} {c[2]} {c[3]}")
