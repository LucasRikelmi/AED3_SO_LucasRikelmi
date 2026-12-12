import json
cuts=json.load(open('plan/cuts.json')); keep=json.load(open('plan/keep.json'))
ts=lambda t:f"{int(t//60)}:{t%60:04.1f}"
dur_o=3099.0; dur_f=sum(b-a for a,b in keep)
L=[f"Cortes aplicados no áudio original (capitulo05-releitura.m4a, {ts(dur_o)}, gravado 10/12/2026) -> final {ts(dur_f)}",
"Tempos em m:ss.s do ORIGINAL. Erros achados na transcrição do original em blocos de até 12 s divididos nas pausas",
"(faster-whisper large-v3-turbo, beam 5), conferidos em janelas de 3 s no original, e numa varredura do áudio final inteiro",
"em janelas de 3 s, que não achou releitura restante.",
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
L+=["","Pontos duvidosos (para OUVIR; tempos do áudio FINAL, original entre parênteses):",
"  0:06-0:15 (0:12-0:25): \"Capítulo 5. Da netiqueta à ética da rede\" e, depois de uma pausa, \"Netiqueta e ética da rede\".",
"     Mantido como título + subtítulo (palavras diferentes). Se for o título lido 2x, cortar a 2ª.",
"  5:03-5:10 (6:01-6:09): \"Entre os cofundadores da EFF estava o ...\" nome inaudível para o Whisper (\"Onazic\"). Uma leitura só, mantida.",
"  8:24-8:31 (10:31-10:39): depois do subtítulo \"Liberdade de expressão: o caso de Kosovo\" há a frase \"Todos já têm muito o que fazer.\"",
"     Ouvida em todas as janelas, então é fala real. Mantida; confira no livro se é texto ou comentário fora da leitura.",
"  19:11-19:30 (23:37-23:57): título do estudo de Dorothy Denning lido em inglês e em português (\"Activism, Hacktivism and",
"     Cyberterrorism\" / \"Ativismo, hacktivismo e ciberterrorismo\"), com tropeço no meio. Mantido; não havia leitura limpa separada.",
"  31:37-31:45 (39:46-39:54): 5ª e última leitura de \"Grupos de hackers tiveram importante participação na flexibilização de tais",
"     restrições legais\": o Whisper ouve \"instituições\"/\"decisões\" nesta leitura. Era a única que chegou até o fim da frase.",
"  19:38 e 37:46 do final (24:03 e 47:07 do original): pausas de 13,5 s e 14,8 s (Whisper ouvia \"Vamos lá\"/\"Amém\") encurtadas para ~1,4-2 s.",
"  Removido no início: 3,4 s de silêncio. Removido no fim: silêncio depois de \"Fim do capítulo 5\" (não há fala depois)."]
open('qa/cortes-no-original.txt','w').write('\n'.join(L)+'\n')
