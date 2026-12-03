# AED 3 — Tertúlia Digital: audiobook acessível de *A ética dos hackers*

Trabalho da AED 3 de **Sistemas Operacionais I (CMP2351)**, PUC Goiás, 2026/2.
Autor: **Lucas Rikelmi** (trabalho individual).

## Livro

*A ética dos hackers e o espírito da era da informação*, Pekka Himanen.
Prefácio de Linus Torvalds, posfácio de Manuel Castells. Edição brasileira: Editora Campus. <!-- confira no exemplar: ano e tradutor(a) -->

Trechos gravados: **prefácio e capítulos 1, 2 e 3** (cerca de 1 h 42 min de áudio).

## Objetivo

Produzir uma versão acessível (áudio + texto sincronizado) de parte do livro para pessoas com deficiência visual, baixa visão, dislexia ou que preferem ouvir. Nos países em desenvolvimento, menos de 1% dos livros publicados chega em formato acessível (estimativa da União Mundial de Cegos, citada pela OMPI). Fontes em [`pitch/roteiros/fontes-numeros.md`](pitch/roteiros/fontes-numeros.md).

## Estrutura

```
.
├── README.md
├── SHA256SUMS                  # hashes de todos os arquivos
├── pitch/
│   ├── slides-pitch-aed3.pdf   # slides da apresentação
│   ├── pitch-animado.mp4       # versão animada (4:50)
│   ├── pitch-gravado.srt       # legenda do vídeo gravado (Whisper, revisada)
│   ├── edicao/                 # cortes do vídeo: trechos mantidos, motivos e script
│   └── roteiros/               # roteiros, fala com slides e fontes dos números
├── ebook/                      # EPUB 3 acessível (prefácio e caps. 1 a 3)
│   ├── a-etica-dos-hackers-acessivel-com-audio.epub  # texto + áudio sincronizado frase a frase
│   └── a-etica-dos-hackers-acessivel-texto.epub      # só texto, leve
├── audiobook/                  # MP3 finais, mono, 44,1 kHz, 128 kbps
│   ├── 01-prefacio.mp3         #  7:36
│   ├── 02-capitulo-1.mp3       # 25:46
│   ├── 03-capitulo-2.mp3       # 34:43
│   └── 04-capitulo-3.mp3       # 33:44 (sem cortes)
├── transcricoes/               # saída BRUTA da ferramenta, sem edição
│   ├── 01-prefacio/            # .txt (texto), .srt (legenda), .json (com tempos por palavra)
│   ├── 02-capitulo-1/
│   ├── 03-capitulo-2/
│   └── 04-capitulo-3/
│       └── outra-ferramenta/   # legenda gerada por outra ferramenta de IA (ver abaixo)
├── qa/                         # relatórios de qualidade e lista de cortes por capítulo
├── pipeline/                   # scripts de transcrição e QA (Python)
└── extras/                     # teste inicial de gravação e versão 1 do pitch animado
```

Cada `.srt` tem o mesmo nome do `.mp3` correspondente, então players como VLC carregam a legenda sozinhos: basta deixar os dois arquivos na mesma pasta.

## Vídeo da apresentação

**[▶ Assistir ao pitch gravado (4:38) no Google Drive](https://drive.google.com/file/d/10TdWd24-iJwsIdKoaq06UpbkRJG1akTg/view?usp=drivesdk)**

O vídeo (54,8 MB) fica no Drive, não no repositório. A legenda está em [`pitch/pitch-gravado.srt`](pitch/pitch-gravado.srt): baixe o vídeo, deixe os dois arquivos na mesma pasta e players como o VLC carregam a legenda sozinhos.

A gravação original tinha 9:04. Para caber no limite de 5 min, foi editada a partir da transcrição: saíram o silêncio inicial, repetições e três frases com números imprecisos. O áudio foi normalizado para −16 LUFS. Os trechos mantidos, o motivo de cada corte e o script `ffmpeg` usado estão em `pitch/edicao/`.

## Como o material foi produzido

1. **Gravação** da leitura em voz alta, um arquivo por capítulo. Erros de leitura foram marcados com pausa e releitura.
2. **Edição**: corte dos trechos lidos errado (lista em `qa/<capítulo>/cortes-no-original.txt`) e normalização de volume (alvo -18 LUFS). O capítulo 3 foi entregue **sem cortes**.
3. **Transcrição** com [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 1.2.1, modelo `large-v3-turbo`, idioma `pt`, `beam_size=5`, `word_timestamps=True`, `condition_on_previous_text=False`, em CPU (`int8`). O VAD (filtro de silêncio) ficou ligado nos capítulos 1 a 3 e desligado no prefácio. Os parâmetros exatos de cada arquivo estão no próprio `.json`.
   A transcrição foi feita **sobre o MP3 final**, então o texto corresponde ao áudio entregue.
4. **QA automatizado** (`pipeline/aed3_pipeline.py`): ruído, clipping, volume, silêncios, loudness, releituras e trechos com som sem texto. Os relatórios estão em `qa/`.

### E-book acessível

`ebook/` traz o mesmo conteúdo em **EPUB 3**, gerado por `pipeline/gerar_ebook.py` a partir das transcrições:

- **com áudio**: cada frase do texto está ligada ao trecho correspondente da gravação (EPUB 3 *Media Overlays*). Em leitores compatíveis (Thorium Reader, Apple Books) o áudio toca e a frase lida fica destacada. Áudio reduzido para 48 kbps mono para caber no repositório (~37 MB).
- **só texto**: ~40 KB, abre em qualquer leitor de e-book e funciona com leitores de tela.

Os dois têm sumário navegável, títulos estruturados, idioma `pt-BR` e metadados de acessibilidade (`schema:accessMode`, `accessibilityFeature`, `accessibilitySummary`). O texto do e-book corrige só nomes próprios que a ferramenta errou e as aspas/parênteses ditados; os arquivos em `transcricoes/` continuam brutos.

### Sobre as transcrições

Os arquivos em `transcricoes/` estão **exatamente como a ferramenta gerou**, sem correção manual (apenas renomeados para casar com os MP3; os hashes estão em `SHA256SUMS`). Por isso há erros típicos de reconhecimento de fala, sobretudo em nomes próprios (por exemplo, "Vinton Surf" no lugar de Vinton Cerf). A máquina ajuda, mas não substitui a revisão humana.

`transcricoes/04-capitulo-3/outra-ferramenta/legenda-de-ia-capitulo3.txt` foi gerada por **outra ferramenta de IA**, a partir da gravação original do capítulo 3. Está separada só para comparação; a transcrição oficial do capítulo 3 é a do Whisper.

## Reproduzir a transcrição

```bash
python3 -m venv .venv
.venv/bin/pip install faster-whisper numpy "av<16"
.venv/bin/python pipeline/aed3_pipeline.py audiobook/01-prefacio.mp3 --model large-v3-turbo
# e-book (precisa dos MP3 reencodados em 48 kbps numa pasta, com os mesmos nomes):
python3 pipeline/gerar_ebook.py . pasta-mp3-48k ebook/com-audio.epub ebook/texto.epub
```

Detalhes em [`pipeline/COMO-USAR.md`](pipeline/COMO-USAR.md).

## Uso acadêmico e direitos autorais

Este repositório é **privado** e foi compartilhado apenas com a professora da disciplina, para avaliação. A obra *A ética dos hackers* é protegida por direitos autorais dos autores e da editora. O áudio e as transcrições reproduzem só os trechos lidos e existem exclusivamente para fins acadêmicos e de acessibilidade, nos termos do Tratado de Marraqueche (promulgado no Brasil pelo Decreto 9.522/2018) e da Lei 9.610/1998, art. 46, I, "d". **Não redistribua este material.** O texto integral do livro não está incluído.
