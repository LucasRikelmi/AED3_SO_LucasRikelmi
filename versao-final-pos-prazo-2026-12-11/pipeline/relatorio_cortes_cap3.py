import json
cuts=json.load(open('plan/cuts.json')); keep=json.load(open('plan/keep.json'))
ts=lambda t:f"{int(t//60)}:{t%60:04.1f}"
dur_o=2603.0; dur_f=sum(b-a for a,b in keep)
L=[f"Cortes aplicados no áudio original (capítulo 03- nova gravação.m4a, {ts(dur_o)}, gravado 09/12/2026) -> final {ts(dur_f)}",
"Tempos em m:ss.s do ORIGINAL. Erros achados na transcrição do original em blocos de até 12 s divididos nas pausas",
"(faster-whisper large-v3-turbo, beam 5) e numa varredura do áudio final em janelas de 3 s, que não achou releitura restante.",
"Ponto de corte: mínimo de energia entre o fim de uma palavra e o início da seguinte. Cada emenda de erro conferida transcrevendo 5 s antes e depois.",
"Conferência só por transcrição e sinal (energia), sem audição humana.","",
"Erros de leitura (versão errada removida, versão correta mantida):"]
for a,b,k,d in cuts:
  if k=='erro': L.append(f"  {ts(a):>7} -> {ts(b):<7} {d}")
L+=["","Pausas longas encurtadas (ficam ~1,4 a 2 s; menos quando há ruído na pausa). Nas pausas o Whisper inventa",
"\"Vamos lá.\", \"Obrigado.\", \"Tchau.\", \"Tchau, tchau.\" e \"E aí\": não há fala nelas, só silêncio ou ruído baixo."]
for a,b,k,d in cuts:
  if k.startswith('pausa'): L.append(f"  {ts(a):>7} -> {ts(b):<7} {k} ({d})")
L+=["","Início e fim do arquivo:"]
for a,b,k,d in cuts:
  if k in('inicio','fim'): L.append(f"  {ts(a):>7} -> {'fim' if k=='fim' else ts(b):<7} {d}")
ne=sum(c[2]=='erro' for c in cuts); np_=sum(c[2].startswith('pausa') for c in cuts)
L+=["",f"Total: {ne} trechos de erro cortados, {np_} pausas encurtadas, 1 corte no início e 1 no final."]
open('qa/cortes-no-original.txt','w').write('\n'.join(L)+'\n')

L2=["","Pontos duvidosos MANTIDOS (para ouvir):",
"  0:00-0:13 do final: \"Parte 2 / A ética do dinheiro / Capítulo 3 / O motivo é dinheiro / A ética do dinheiro\": \"A ética do dinheiro\"",
"     aparece 2 vezes. Mantido porque a gravação antiga do cap. 3 também lê o subtítulo depois do título do capítulo.",
"  6:42 do final (12:50 do original): \"Dinheiro é um motivo\" é subtítulo de seção (na gravação antiga: \"Dinheiro é motivo\").",
"  5:18 do final: a primeira leitura de \"Assim, nos mosteiros ... Academia de Platão\" (10:14-11:07 do original) era completa até",
"     \"primeira comunidade científica\"; foi cortada porque foi relida inteira em seguida. Se preferir a primeira, ela está no original.",
"  23:57-24:09 do final: estrofe da canção lida 2 vezes no original; ficou só a 2ª. A gravação antiga lê a estrofe 1 vez.",
"  29:24-29:27 do final: pausa antes de \"Fim do capítulo 3\" ficou curta (0,7 s) porque havia ruído nela.",
"  Removido no final: \"E assim ficou pronto\" (fala baixa depois de \"Fim do capítulo 3\")."]
open('qa/cortes-no-original.txt','a').write('\n'.join(L2)+'\n')
