# AED 3 — Tertúlia Digital: audiobook acessível de *A ética dos hackers*

Trabalho da AED 3 de **Sistemas Operacionais I (CMP2351)**, PUC Goiás, 2026/2.
Autor: **Lucas Rikelmi** (trabalho individual).

> **Entrega da AED (03/12/2026):** tudo o que está na raiz deste repositório, descrito abaixo: prefácio e capítulos 1 a 3 (audiobook, transcrições, QA, e-book), pitch, slides e scripts. O link do repositório foi enviado antes das 18h de 03/12. Os arquivos subiram no mesmo dia, depois desse horário: o envio principal às 19h48, e às 21h32 e 21h57 entraram ajustes nos slides, no pitch animado, nos e-books e no `SHA256SUMS` (horários de Brasília, conferíveis no histórico de commits). Depois das 21h57 de 03/12, na raiz, só mudaram este `README.md` e a linha dele no `SHA256SUMS` (em 11 e 12/12, para apontar a versão final). Áudios, transcrições, e-books, pitch, slides e scripts entregues estão como no envio.
>
> **Complementado após o prazo (11/12/2026):** a pasta [`versao-final-pos-prazo-2026-12-11/`](versao-final-pos-prazo-2026-12-11/) traz a **versão final**: o livro inteiro regravado (abertura ao apêndice, 13 arquivos, 4 h 55 min), transcrições brutas (faster-whisper `large-v3-turbo`), QA de cada corte, e-books EPUB 3 nas edições bruta e corrigida (os dois com áudio, de 102 MB, estão na [Release](https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/releases/tag/versao-final-2026-12-11)). Detalhes no [README da pasta](versao-final-pos-prazo-2026-12-11/README.md).
>
> **Jogo temático:** *Rumo ao Domingo*, sobre os temas do livro. [Jogar](https://lucasrikelmi.github.io/rumo-ao-domingo/) · [repositório](https://github.com/LucasRikelmi/rumo-ao-domingo).

## Livro

*A ética dos hackers e o espírito da era da informação*, Pekka Himanen.
Prefácio de Linus Torvalds, posfácio de Manuel Castells. Edição brasileira: Rio de Janeiro, Editora Campus, 2001.

Trechos gravados na entrega do prazo: **prefácio e capítulos 1, 2 e 3** (cerca de 1 h 42 min de áudio). Livro completo (4 h 55 min) na [versão final pós-prazo](#versão-final-completa-adicionada-após-o-prazo).

## Objetivo

Produzir uma versão acessível (áudio + texto sincronizado) de parte do livro para pessoas com deficiência visual, baixa visão, dislexia ou que preferem ouvir. Nos países em desenvolvimento, menos de 1% dos livros publicados chega em formato acessível (estimativa da União Mundial de Cegos, citada pela OMPI). Fontes em [`pitch/roteiros/fontes-numeros.md`](pitch/roteiros/fontes-numeros.md).

## Versão final completa (adicionada após o prazo)

Depois da entrega de 03/12, o livro foi regravado inteiro e finalizado em 11/12/2026. Tudo está na pasta [`versao-final-pos-prazo-2026-12-11/`](versao-final-pos-prazo-2026-12-11/), separada dos arquivos entregues no prazo:

| O quê | Onde |
|---|---|
| Audiolivro completo (13 MP3, 4 h 55 min) | [`versao-final-pos-prazo-2026-12-11/audiobook/`](versao-final-pos-prazo-2026-12-11/audiobook/) |
| Transcrição completa (bruta, faster-whisper `large-v3-turbo`) | [`transcricao-completa.txt`](versao-final-pos-prazo-2026-12-11/transcricoes/transcricao-completa.txt) · [por arquivo](versao-final-pos-prazo-2026-12-11/transcricoes/) |
| E-books só texto (bruto e corrigido) | [`versao-final-pos-prazo-2026-12-11/ebook/`](versao-final-pos-prazo-2026-12-11/ebook/) |
| E-books com áudio sincronizado (102 MB cada) | [Release `versao-final-2026-12-11`](https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/releases/tag/versao-final-2026-12-11) |
| Relatórios de edição e conferência | [`versao-final-pos-prazo-2026-12-11/qa/`](versao-final-pos-prazo-2026-12-11/qa/) |
| Como foi feito (modelo, durações, revisão) | [README da pasta](versao-final-pos-prazo-2026-12-11/README.md) |
| **Jogo temático *Rumo ao Domingo*** | [▶ Jogar](https://lucasrikelmi.github.io/rumo-ao-domingo/) · [repositório](https://github.com/LucasRikelmi/rumo-ao-domingo) |

## Estrutura

<pre>
.
├── <a href="README.md">README.md</a>
├── <a href="SHA256SUMS">SHA256SUMS</a>                  # hashes dos arquivos entregues no prazo
├── <a href="versao-final-pos-prazo-2026-12-11">versao-final-pos-prazo-2026-12-11/</a>   # ★ ADICIONADA APÓS O PRAZO (11/12/2026): versão final, livro completo
│   ├── <a href="versao-final-pos-prazo-2026-12-11/README.md">README.md</a>                      # histórico, modelo de transcrição, durações, revisão
│   ├── <a href="versao-final-pos-prazo-2026-12-11/SHA256SUMS">SHA256SUMS</a>
│   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook">audiobook/</a>                     # 13 MP3 finais (mono, 128 kbps), 4:55:06 no total
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/01-agradecimentos-final.mp3">01-agradecimentos-final.mp3</a> #  1:55  abertura e agradecimentos
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/02-apresentacao-final.mp3">02-apresentacao-final.mp3</a>   #  8:19  apresentação
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/03-sumario-final.mp3">03-sumario-final.mp3</a>        #  2:00  sumário
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/04-prefacio-final.mp3">04-prefacio-final.mp3</a>       #  7:08  prefácio
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/05-capitulo-1-final.mp3">05-capitulo-1-final.mp3</a>     # 25:28
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/06-capitulo-2-final.mp3">06-capitulo-2-final.mp3</a>     # 34:39
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/07-capitulo-3-final.mp3">07-capitulo-3-final.mp3</a>     # 29:30
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/08-capitulo-4-final.mp3">08-capitulo-4-final.mp3</a>     # 29:03
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/09-capitulo-5-final.mp3">09-capitulo-5-final.mp3</a>     # 41:08
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/10-capitulo-6-final.mp3">10-capitulo-6-final.mp3</a>     # 38:08
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/11-capitulo-7-final.mp3">11-capitulo-7-final.mp3</a>     # 22:20
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/audiobook/12-posfacio-final.mp3">12-posfacio-final.mp3</a>       # 39:19  posfácio
│   │   └── <a href="versao-final-pos-prazo-2026-12-11/audiobook/13-apendice-final.mp3">13-apendice-final.mp3</a>       # 16:09  apêndice
│   ├── <a href="versao-final-pos-prazo-2026-12-11/ebook">ebook/</a>                         # EPUB 3 só texto, edições bruta e corrigida
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/ebook/a-etica-dos-hackers-bruto-texto.epub">a-etica-dos-hackers-bruto-texto.epub</a>      # transcrição pura
│   │   ├── <a href="versao-final-pos-prazo-2026-12-11/ebook/a-etica-dos-hackers-corrigido-texto.epub">a-etica-dos-hackers-corrigido-texto.epub</a>  # nomes próprios corrigidos
│   │   └── <a href="https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/releases/tag/versao-final-2026-12-11">com áudio sincronizado ↗</a>          # os 2 EPUBs com áudio (102 MB cada) estão na Release
│   ├── <a href="versao-final-pos-prazo-2026-12-11/transcricoes">transcricoes/</a>                  # saída BRUTA (faster-whisper large-v3-turbo), .txt/.srt/.json por arquivo
│   │   └── <a href="versao-final-pos-prazo-2026-12-11/transcricoes/transcricao-completa.txt">transcricao-completa.txt</a>       # as 13 transcrições juntas, na ordem do livro
│   ├── <a href="versao-final-pos-prazo-2026-12-11/qa">qa/</a>                            # cortes feitos, pontos duvidosos, varreduras e emendas
│   ├── <a href="versao-final-pos-prazo-2026-12-11/pipeline">pipeline/</a>                      # scripts das regravações e gerador dos EPUBs
│   └── <a href="versao-final-pos-prazo-2026-12-11/pitch">pitch/</a>                         # cópia do pitch + vídeo gravado reduzido
│
│   ── abaixo: arquivos ENTREGUES NO PRAZO (03/12/2026), sem alteração ──
│
├── <a href="pitch">pitch/</a>
│   ├── <a href="pitch/slides-pitch-aed3.pdf">slides-pitch-aed3.pdf</a>   # slides da apresentação
│   ├── <a href="pitch/pitch-animado.mp4">pitch-animado.mp4</a>       # pitch sintético, versão animada (4:55) · <a href="https://drive.google.com/file/d/1TYPOyfccAKw53E7IX93x7c5-2duos1st/view?usp=sharing">Drive ↗</a>
│   ├── <a href="https://drive.google.com/file/d/10TdWd24-iJwsIdKoaq06UpbkRJG1akTg/view?usp=sharing">pitch-gravado.mp4 ↗</a>     # vídeo gravado (4:38), hospedado no Google Drive
│   ├── <a href="pitch/pitch-gravado.srt">pitch-gravado.srt</a>       # legenda do vídeo gravado (Whisper, revisada)
│   ├── <a href="pitch/edicao">edicao/</a>                 # cortes do vídeo: trechos mantidos, motivos e script
│   └── <a href="pitch/roteiros">roteiros/</a>               # roteiros, fala com slides e fontes dos números
├── <a href="ebook">ebook/</a>                      # EPUB 3 acessível (prefácio e caps. 1 a 3)
│   ├── <a href="ebook/a-etica-dos-hackers-acessivel-com-audio.epub">a-etica-dos-hackers-acessivel-com-audio.epub</a>  # texto + áudio sincronizado frase a frase
│   └── <a href="ebook/a-etica-dos-hackers-acessivel-texto.epub">a-etica-dos-hackers-acessivel-texto.epub</a>      # só texto, leve
├── <a href="audiobook">audiobook/</a>                  # MP3 finais, mono, 44,1 kHz, 128 kbps
│   ├── <a href="audiobook/01-prefacio.mp3">01-prefacio.mp3</a>         #  7:36
│   ├── <a href="audiobook/02-capitulo-1.mp3">02-capitulo-1.mp3</a>       # 25:46
│   ├── <a href="audiobook/03-capitulo-2.mp3">03-capitulo-2.mp3</a>       # 34:43
│   └── <a href="audiobook/04-capitulo-3.mp3">04-capitulo-3.mp3</a>       # 33:44 (sem cortes)
├── <a href="transcricoes">transcricoes/</a>               # saída BRUTA da ferramenta, sem edição
│   ├── <a href="transcricoes/01-prefacio">01-prefacio/</a>            # .txt (texto), .srt (legenda), .json (com tempos por palavra)
│   ├── <a href="transcricoes/02-capitulo-1">02-capitulo-1/</a>
│   ├── <a href="transcricoes/03-capitulo-2">03-capitulo-2/</a>
│   └── <a href="transcricoes/04-capitulo-3">04-capitulo-3/</a>
│       └── <a href="transcricoes/04-capitulo-3/outra-ferramenta">outra-ferramenta/</a>   # legenda gerada por outra ferramenta de IA (ver abaixo)
├── <a href="qa">qa/</a>                         # relatórios de qualidade e lista de cortes por capítulo
├── <a href="pipeline">pipeline/</a>                   # scripts de transcrição e QA (Python)
└── <a href="extras">extras/</a>                     # teste inicial de gravação e versão 1 do pitch animado
</pre>

Cada `.srt` tem o mesmo nome do `.mp3` correspondente, então players como VLC carregam a legenda sozinhos: basta deixar os dois arquivos na mesma pasta.

## Baixar tudo

- Pelo site: botão verde **Code › Download ZIP**, ou direto: [main.zip](https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/archive/refs/heads/main.zip).
- Um arquivo só: abra o arquivo e clique no ícone de download (*Download raw file*).
- Pelo terminal: `git clone https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi.git`

## Vídeos da apresentação

| Vídeo | Duração | Assistir |
|---|---|---|
| **Pitch gravado** (apresentação do autor, com legenda) | 4:38 | [▶ Abrir no Google Drive](https://drive.google.com/file/d/10TdWd24-iJwsIdKoaq06UpbkRJG1akTg/view?usp=sharing) |
| **Pitch sintético** (versão animada, narrada) | 4:55 | [▶ Abrir no Google Drive](https://drive.google.com/file/d/1TYPOyfccAKw53E7IX93x7c5-2duos1st/view?usp=sharing) · [arquivo no repo](pitch/pitch-animado.mp4) |

O pitch gravado (54,8 MB) fica só no Drive. A legenda está em [`pitch/pitch-gravado.srt`](pitch/pitch-gravado.srt): baixe o vídeo, deixe os dois arquivos na mesma pasta e players como o VLC carregam a legenda sozinhos.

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

Este material foi produzido para avaliação na disciplina. A obra *A ética dos hackers* é protegida por direitos autorais dos autores e da editora. O áudio e as transcrições existem exclusivamente para fins acadêmicos e de acessibilidade, nos termos do Tratado de Marraqueche (promulgado no Brasil pelo Decreto 9.522/2018) e da Lei 9.610/1998, art. 46, I, "d". **Não redistribua este material.** A raiz traz só os trechos entregues no prazo (prefácio e capítulos 1 a 3). A pasta [`versao-final-pos-prazo-2026-12-11/`](versao-final-pos-prazo-2026-12-11/) traz o livro inteiro em áudio e as **transcrições completas** (abertura ao apêndice; sem notas, bibliografia e "Os autores"), geradas automaticamente a partir da leitura.
