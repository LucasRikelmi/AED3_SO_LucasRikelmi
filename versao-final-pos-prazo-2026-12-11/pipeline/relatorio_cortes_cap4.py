import json
cuts=json.load(open('plan/cuts.json')); keep=json.load(open('plan/keep.json'))
ts=lambda t:f"{int(t//60)}:{t%60:04.1f}"
dur_o=2510.4; dur_f=sum(b-a for a,b in keep)
L=[f"Cortes aplicados no áudio original (capítulo 04-refeito.m4a, {ts(dur_o)}, gravado 10/12/2026) -> final {ts(dur_f)}",
"Tempos em m:ss.s do ORIGINAL. Erros achados na transcrição do original em blocos de até 12 s divididos nas pausas",
"(faster-whisper large-v3-turbo, beam 5) e numa varredura do áudio final inteiro em janelas de 3 s, que não achou releitura restante.",
"Ponto de corte: mínimo de energia entre o fim de uma palavra e o início da seguinte. Cada emenda de erro conferida transcrevendo 5 s antes e depois.",
"Conferência só por transcrição e sinal (energia), sem audição humana.","",
"Erros de leitura (versão errada removida, versão correta mantida):"]
for a,b,k,d in cuts:
  if k=='erro': L.append(f"  {ts(a):>7} -> {ts(b):<7} {d}")
L+=["","Pausas longas encurtadas (ficam ~1,4 a 2 s; menos quando há ruído na pausa). Nas pausas o Whisper inventa",
"\"Vamos lá.\", \"Obrigado.\", \"Tchau.\", \"Tchau, tchau.\", \"Se inscreva no canal.\" e \"E aí\": não há fala nelas, só silêncio ou ruído baixo."]
for a,b,k,d in cuts:
  if k.startswith('pausa'): L.append(f"  {ts(a):>7} -> {ts(b):<7} {k} ({d})")
L+=["","Início e fim do arquivo:"]
for a,b,k,d in cuts:
  if k in('inicio','fim'): L.append(f"  {ts(a):>7} -> {'fim' if k=='fim' else ts(b):<7} {d}")
ne=sum(c[2]=='erro' for c in cuts); np_=sum(c[2].startswith('pausa') for c in cuts)
L+=["",f"Total: {ne} trechos de erro cortados, {np_} pausas encurtadas, 1 corte no início e 1 no final."]
open('qa/cortes-no-original.txt','w').write('\n'.join(L)+'\n')

L2=["","Pontos duvidosos (para ouvir):",
"  10:57-11:03 do original (cortado): fala baixa depois de \"desde o princípio\" que o Whisper ouve como \"Amo muito simples\" /",
"     \"Amor, você se vê\". Cortado por não ser texto do livro; confira no original se não era uma frase do livro.",
"  27:06-27:11 do final (39:34 do original): \"...mas as do modelo acadêmico em si. [pausa de 4 s] O modelo social.\" Mantido;",
"     parece subtítulo de seção (o texto seguinte fala em transformar o modelo dos hackers num modelo social). Confira no livro.",
"  21:12-21:16 do final: \"companheiros na aprendizagem (synetheis)\": a palavra grega entre parênteses foi lida e fica.",
"  21:05 do final: a 1ª leitura de \"Mais uma vez, esse modelo... (synetheis)\" (30:28-30:46 do original) era completa; ficou a 2ª.",
"  23:15 do final: a 1ª leitura de \"Parece insólito... desenvolvido por todos\" (33:54-34:41 do original) era completa; ficou a 2ª.",
"  Lidos assim numa leitura só ou em todas as leituras (não havia versão limpa para manter, nada cortado):",
"     3:09 \"foi lançada disponibilizada na rede\"; 15:48 \"a comunidade os atrapassa\" (ultrapassa); 24:15 \"fazer juiz\" (jus);",
"     18:18 \"o PC que ele comprou em 1990/1991\" (o Whisper ouve 1990 no áudio final e 1991 no original; confira).",
"  Removido no início: 5,3 s de silêncio com ruído baixo (o Whisper inventa \"A CIDADE NO BRASIL\" nesse trecho).",
"  Removido no fim: silêncio depois de \"Fim do capítulo 4\" (não há \"tchau\" nem outra fala depois)."]
open('qa/cortes-no-original.txt','a').write('\n'.join(L2)+'\n')
