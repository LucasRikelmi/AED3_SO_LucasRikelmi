import json
cuts=json.load(open('plan/cuts.json')); keep=json.load(open('plan/keep.json'))
ts=lambda t:f"{int(t//60)}:{t%60:04.1f}"
dur_o=1862.74; dur_f=sum(b-a for a,b in keep)
L=[f"Cortes aplicados no áudio original (capitulo07-refeito.m4a, {ts(dur_o)}, gravado 11/12/2026) -> final {ts(dur_f)}",
"Tempos em m:ss.s do ORIGINAL. Erros achados na transcrição do original em blocos de até 12 s divididos nas pausas",
"(faster-whisper large-v3-turbo, beam 5), conferidos em janelas de 3 s no original, e numa varredura do áudio final inteiro",
"em janelas de 3 s. A revisão da transcrição final achou 1 falso início a mais (orig. 28:06, \"do ponto de vista de um ativo\"), já cortado;",
"depois disso a varredura não achou releitura restante.",
"Ponto de corte: mínimo de energia entre o fim de uma palavra e o início da seguinte. Cada emenda de erro conferida transcrevendo 5 s antes e depois (qa/emendas-5s.txt).",
"Conferência só por transcrição e sinal (energia), SEM audição humana.","",
"Erros de leitura (versão errada removida, versão correta mantida):"]
for a,b,k,d in cuts:
  if k=='erro': L.append(f"  {ts(a):>7} -> {ts(b):<7} {d}")
L+=["","Pausas longas encurtadas (ficam ~1,4 a 2 s; menos quando há ruído na pausa). Nas pausas o Whisper inventa",
"\"Vamos lá.\", \"Obrigado.\", \"Tchau.\", \"Amém.\", \"Aleluia.\" e \"E aí\": não há fala nelas, só silêncio ou ruído baixo."]
for a,b,k,d in cuts:
  if k.startswith('pausa'): L.append(f"  {ts(a):>7} -> {ts(b):<7} {k} ({d})")
L+=["","Início e fim do arquivo:"]
for a,b,k,d in cuts:
  if k in('inicio','fim'): L.append(f"  {ts(a):>7} -> {'fim' if k=='fim' else ts(b):<7} {d}")
ne=sum(c[2]=='erro' for c in cuts); np_=sum(c[2].startswith('pausa') for c in cuts)
L+=["",f"Total: {ne} trechos de erro cortados, {np_} pausas encurtadas, 1 corte no início e 1 no final."]
L+=open('plan/duvidosos.txt').read().rstrip('\n').split('\n')
open('qa/cortes-no-original.txt','w').write('\n'.join(L)+'\n')
