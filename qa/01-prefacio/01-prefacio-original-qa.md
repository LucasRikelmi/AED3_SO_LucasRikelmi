# QA — 01-prefacio.m4a

**Veredito:** 2 trecho(s) com som mas sem texto: provável erro de leitura a cortar; 4 possível(is) releitura(s): ouvir e cortar a versão errada (título citado no texto dá falso positivo)

Duração 0:09:38.7 · aac · 48000 Hz · 2 canal(is) · 129 kbps

## Áudio (geral)
- Piso de ruído: -54.3 dBFS (aceitável; ideal abaixo de -60)
- Nível médio da fala: -21.6 dBFS · relação fala/ruído: 32.7 dB (boa)
- Loudness integrado: -20.8 LUFS (ok; alvo -18 ± 4) · pico real: -0.7 dBTP (acima de -1: risco de distorção)
- Arquivo estéreo: exporte em mono (metade do tamanho, sem perda para voz).

## Trechos com problema de áudio
- **0:02:09.8 → 0:02:14.1**: silêncio de 4 s (pausa longa ou marca de erro a cortar)
- **0:09:33.1 → 0:09:38.2**: silêncio de 5 s (pausa longa ou marca de erro a cortar)

## Transcrição (faster-whisper 1.2.1, modelo large-v3-turbo)

### Releituras detectadas (você repetiu a frase: corte a primeira versão)
- **0:01:10.9 → 0:01:28.6**: “sociólogos falando sobre tecnologia…”
- **0:02:51.9 → 0:02:55.3**: “a lei de linus…”
- **0:05:17.1 → 0:05:24.2**: “e com certeza a…”
- **0:07:26.3 → 0:07:31.6**: “de certo começou com…”

### Trechos de baixa confiança (ouça e veja se a pronúncia está clara)
- **0:03:51.8 → 0:03:56.4**: palavras incertas: “Mas” (0.21)  
  > Mas as outras duas, tendo presumido que a sobrevivência é tida como principal força motriz,
- **0:05:53.2 → 0:06:10.0**: palavras incertas: “Bom,” (0.06)  
  > Bom, dinheiro, sem dúvida alguma, é útil, mas muitas pessoas concordam com dinheiro por si só, não é essencialmente o que move as pessoas, dinheiro dá motivação por aquilo que ele proporciona, em últi
- **0:06:51.0 → 0:06:58.7**: palavras incertas: “Mas” (0.41)  
  > Mas que a evolução depende da passagem da fase da sobrevivência para a vida social, e desta para a diversão.
- **0:08:18.1 → 0:08:25.1**: palavras incertas: “Eu” (0.44)  
  > Eu ganho o pão de cada dia como programador, fecha parênteses, e partiu para as outras duas etapas.
- **0:08:47.2 → 0:08:49.2**: palavras incertas: “O” (0.02)  
  > O importante não é ganhar dinheiro
- **0:09:08.9 → 0:09:10.6**: palavras incertas: “Só” (0.42)  
  > Só porque gostam do que fazem

### Som sem transcrição (gaguejo, releitura ou ruído que a ferramenta omitiu: OUÇA e corte)
- **0:01:38.6 → 0:02:13.6**: 35 s com som (62% do tempo acima do ruído) e nenhuma palavra transcrita
- **0:03:23.4 → 0:03:51.8**: 28 s com som (61% do tempo acima do ruído) e nenhuma palavra transcrita
