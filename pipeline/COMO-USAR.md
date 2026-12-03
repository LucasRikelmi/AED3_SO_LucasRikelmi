# Pipeline AED 3: como usar

`aed3_pipeline.py` faz duas coisas com cada áudio:
1. **Transcrição bruta** com faster-whisper (salva em `saida/transcricao-bruta/`, nunca editada), ou lê um JSON do Whisper gerado no Colab.
2. **Relatório de QA** (`saida/qa/<nome>.md`): ruído de fundo, clipping, volume baixo, silêncios longos, loudness (LUFS), releituras (frase repetida após erro), palavras de baixa confiança e, se houver o texto do livro, trechos pulados ou lidos diferente.

## Caminho A: Colab com GPU (rápido, recomendado)

```
!pip install -U openai-whisper
!whisper "02-capitulo-1.mp3" --model large-v3 --language pt --word_timestamps True --output_format all
```
Envie no chat o MP3 e o `.json` gerado. O QA roda com:
```
python aed3_pipeline.py 02-capitulo-1.mp3 --whisper-json 02-capitulo-1.json [--ref trecho.txt]
```

## Caminho B: transcrição neste ambiente (CPU, mais lento)

Requer o ambiente "AED3 transcrição (Hugging Face)" selecionado em Project settings, porque o ambiente padrão bloqueia o download dos modelos.
```
python3 -m venv .venv && .venv/bin/pip install faster-whisper numpy
.venv/bin/python aed3_pipeline.py 02-capitulo-1.mp3 --model large-v3
```
Sem GPU (4 núcleos), large-v3 é lento; meça com 2 min de áudio antes e troque para `large-v3-turbo` ou `medium` se não couber no prazo.

## Limiares (topo do script)
Clipping > 0,05% das amostras numa janela de 5 s · fala abaixo de -38 dBFS · piso de ruído acima de -50 dBFS · silêncio > 4 s · loudness fora de -23 a -14 LUFS · segmento com avg_logprob < -0,8 · palavra com probabilidade < 0,45.

## Atualização 03/12 (testado neste ambiente)
- Modelo padrão agora é `large-v3-turbo` (CPU 4 núcleos: ~0,3x o tempo do áudio; 3 min de áudio em ~1 min).
- `condition_on_previous_text=False`: com True o Whisper OMITIA gaguejos e releituras, então a transcrição "bruta" não batia com o áudio.
- Nova seção no QA: "Som sem transcrição" (buraco ≥ 3 s entre palavras com fala no áudio).
- O ambiente precisa liberar também `us.aws.cdn.hf.co` (CDN dos arquivos do modelo). Com `av` 19 o faster-whisper 1.2.1 quebra: `pip install "av<16"`.
- Fluxo recomendado: gravar → cortar erros → normalizar (-18 LUFS) → transcrever a versão FINAL. A transcrição bruta entregue tem de ser do áudio entregue.
