# A ética dos hackers — versão final, inserida após o prazo da AED 3 (SO I, PUC Goiás, 2026/2)

Leitura em voz alta, por Lucas Rikelmi, de *A ética dos hackers e o espírito da era da informação* (Pekka Himanen, prefácio de Linus Torvalds, posfácio de Manuel Castells; Editora Campus). **Livro completo**, da abertura ao apêndice, em 13 arquivos, um por item do livro.

## Histórico da entrega

- **No prazo da AED 3 (03/12/2026):** foram entregues o prefácio e os capítulos 1 a 3 (áudio, transcrição, QA e e-book desses trechos), o pitch e os slides. Esses arquivos estão na raiz do repositório e não foram alterados.
- **Depois do prazo (09 a 11/12/2026, pasta inserida em 11/12):** o livro inteiro foi regravado e finalizado: abertura, agradecimentos, apresentação, sumário, prefácio, capítulos 1 a 7, posfácio e apêndice. É o conteúdo desta pasta, que substitui os áudios de 03/12 como versão final.

## Jogo temático

*Rumo ao Domingo*, jogo web sobre os temas do livro, feito como complemento:

- Jogar: https://lucasrikelmi.github.io/rumo-ao-domingo/
- Código: https://github.com/LucasRikelmi/rumo-ao-domingo

## Transcrição: modelo usado

Todos os 13 arquivos foram transcritos com o **mesmo modelo**:

- **faster-whisper 1.2.1, modelo `large-v3-turbo`**, rodando em **CPU** (int8, beam 5) no ambiente de nuvem do Claude Code. Não foi usado o Colab nem o modelo `large-v3` em nenhuma parte desta versão.
- Áudio dividido nas pausas em blocos de 3 a 12 s, cada bloco transcrito sozinho (`pipeline/transcrever_blocos.py` e `transcrever_parte.py`). Motivo: o VAD do faster-whisper pulava trechos curtos (itens do sumário, títulos).
- A transcrição foi feita **sobre o áudio final de cada arquivo, já cortado**. O texto em `transcricoes/` e no e-book bruto é a **saída pura da ferramenta, sem nenhuma edição manual**. Só o áudio foi editado. Por isso há erros de reconhecimento, sobretudo em nomes próprios ("Pekka Riminen" é Pekka Himanen, "Kestels" é Manuel Castells, "VintonSurf" é Vinton Cerf), como é normal em audiolivro com texto gerado por reconhecimento de fala.
- O modelo e as opções ficam registrados no cabeçalho de cada `transcricoes/<arquivo>/<arquivo>-final.json` (`"model": "large-v3-turbo"`).

## Revisão

1. **Conferência automática, por transcrição e sinal**: transcrição da gravação crua em blocos de 12 s para achar releituras e falsos inícios, corte no ponto de menor energia entre palavras, transcrição de 5 s antes e depois de cada emenda (`qa/<parte>/emendas-5s.txt`) e varredura do áudio final inteiro em janelas de 3 s (`qa/<parte>/*-varredura-3s.txt`).
2. **Escuta humana**: depois da conferência automática, **Lucas Rikelmi ouviu manualmente a versão final para validar a edição** (11/12/2026).

Os pontos que a conferência automática marcou para escuta estão em cada `qa/<parte>/cortes-no-original.txt` (seção "Pontos duvidosos"), caso seja preciso revisar algum trecho. O mais delicado é a emenda no meio da frase em 4:48 do apêndice ("E o peixe que o pinguim devora... sob todos os sistemas da Terra").

## Estrutura

```
versao-final-pos-prazo-2026-12-11/
├── README.md
├── SHA256SUMS
├── audiobook/      # 13 MP3 finais (mono, 128 kbps, ~-19,4 LUFS) + playlist .m3u na ordem do livro
├── ebook/          # EPUB 3 só texto (bruto e corrigido); os 2 com áudio estão na Release (ver E-books)
├── transcricoes/   # por arquivo: .txt, .srt e .json (com tempo por palavra) + transcricao-completa.txt
├── qa/             # por gravação: cortes feitos, pontos duvidosos, varreduras, emendas (nomes da pasta de trabalho)
├── pipeline/       # scripts usados nas regravações e o gerador dos EPUBs (gerar_ebook_final.py)
└── pitch/          # slides, pitch animado, vídeo gravado reduzido, legenda, roteiros e edição
```

`transcricao-completa.txt` é a concatenação das 13 transcrições na ordem do livro, só com um cabeçalho entre os arquivos.

## Arquivos e durações

| Arquivo | Conteúdo | Duração | Gravação de origem (pasta `qa/`) |
|---|---|---|---|
| `01-agradecimentos` | abertura (título e créditos da leitura) e agradecimentos | 1:55 | `00-agradecimentos-apresentacao-sumario-prefacio` |
| `02-apresentacao` | apresentação | 8:19 | idem |
| `03-sumario` | sumário | 2:00 | idem |
| `04-prefacio` | prefácio (Linus Torvalds) | 7:08 | idem |
| `05-capitulo-1` | Parte 1, capítulo 1 | 25:28 | `02-capitulo-1` |
| `06-capitulo-2` | capítulo 2 | 34:39 | `03-capitulo-2` |
| `07-capitulo-3` | Parte 2, capítulo 3 | 29:30 | `04-capitulo-3` |
| `08-capitulo-4` | capítulo 4 | 29:03 | `05-capitulo-4` |
| `09-capitulo-5` | Parte 3, capítulo 5 | 41:08 | `06-capitulo-5` |
| `10-capitulo-6` | capítulo 6 | 38:08 | `07-capitulo-6` |
| `11-capitulo-7` | Conclusão, capítulo 7 | 22:20 | `08-capitulo-7` |
| `12-posfacio` | posfácio (Manuel Castells) | 39:19 | `09-posfacio` |
| `13-apendice` | apêndice | 16:09 | `10-apendice` |
| | **Total** | **4:55:06** | |

Os quatro primeiros arquivos vêm de uma gravação só (a abertura, os agradecimentos, a apresentação, o sumário e o prefácio foram lidos numa sessão). Ela foi editada inteira e depois **dividida nas pausas entre os itens** (em 1:55,3, 10:13,9 e 12:14,1 do áudio editado), copiando os quadros MP3 sem reencodar, e cada pedaço foi transcrito de novo. Por isso os relatórios de `qa/00-.../` usam os tempos do arquivo único: para achar um ponto no arquivo novo, subtraia 115,3 s (apresentação), 613,9 s (sumário) ou 734,1 s (prefácio). A transcrição do arquivo único, de antes da divisão, ficou em `qa/00-.../transcricao-bruta-arquivo-unico/` só como registro.

Os relatórios de `qa/` mantêm os nomes da pasta de trabalho (`02-capitulo-1` etc.); a última coluna da tabela faz a correspondência. Os arquivos de `transcricoes/` foram renomeados para a numeração nova, sem mudar o conteúdo (o campo `"audio"` dentro do `.json` ainda cita o nome antigo do MP3).

## Edição: gravação original × versão final

| Gravação | Original | Final | Redução | Erros de leitura cortados |
|---|---|---|---|---|
| Abertura ao prefácio (arquivos 01 a 04) | 25:05 | 19:22 | 23% | 27 |
| Capítulo 1 | 35:47 | 25:28 | 29% | 39 |
| Capítulo 2 | 50:53 | 34:39 | 32% | 52 |
| Capítulo 3 | 43:23 | 29:30 | 32% | 46 |
| Capítulo 4 | 41:50 | 29:03 | 31% | 39 |
| Capítulo 5 | 51:39 | 41:08 | 20% | 42 |
| Capítulo 6 | 55:34 | 38:08 | 31% | 70 |
| Capítulo 7 | 31:03 | 22:20 | 28% | 30 |
| Posfácio | 50:25 | 39:19 | 22% | 46 |
| Apêndice | 19:52 | 16:09 | 19% | 20 |
| **Total** | **6:45:31** | **4:55:06** | **27%** | **411** |

Além dos erros de leitura, a redução vem de pausas longas encurtadas para ~1,4-2 s (com som de página virando, no começo do livro), silêncio e ruído no início e no fim de cada gravação e falas fora do texto ("Pronto", "Obrigado", um anúncio de carro de som no capítulo 1). Cada corte, com o tempo no original e o motivo, está em `qa/<parte>/cortes-no-original.txt`.

## E-books (`ebook/`)

Gerados por `pipeline/gerar_ebook_final.py` (adaptação do `gerar_ebook.py` da entrega de 03/12) a partir das transcrições desta pasta.

São **duas edições**, cada uma com e sem áudio. Os dois EPUBs com áudio têm 102 MB cada, acima do limite de 100 MB por arquivo do GitHub, por isso **estão anexados à Release [versao-final-2026-12-11](https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/releases/tag/versao-final-2026-12-11)** e não nesta pasta. São os mesmos arquivos (os hashes estão em `SHA256SUMS`).


| Arquivo | Tamanho | Texto |
|---|---|---|
| [`a-etica-dos-hackers-bruto-com-audio.epub`](https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/releases/tag/versao-final-2026-12-11) (Release) | 102 MB | transcrição pura + áudio sincronizado |
| `a-etica-dos-hackers-bruto-texto.epub` | 116 KB | transcrição pura, só texto |
| [`a-etica-dos-hackers-corrigido-com-audio.epub`](https://github.com/LucasRikelmi/AED3_SO_LucasRikelmi/releases/tag/versao-final-2026-12-11) (Release) | 102 MB | transcrição com nomes corrigidos + áudio sincronizado |
| `a-etica-dos-hackers-corrigido-texto.epub` | 116 KB | transcrição com nomes corrigidos, só texto |

- **Bruto**: o texto é a **transcrição pura**, idêntica à de `transcricoes/` (conferido: o texto concatenado do EPUB é igual ao das 13 transcrições), sem correção de nomes, aspas ou pontuação. Os segmentos da ferramenta só são agrupados em parágrafos e, no corpo, o título de cada seção é o que a ferramenta transcreveu.
- **Corrigido**: corrige **só nomes próprios** que a ferramenta errou (Himanen, Castells, Torvalds, Vinton Cerf, Wozniak, Stallman, Kapor, Barlow, Bechtolsheim, Hochschild, Tanenbaum, Rifkin, Minsky, Arpanet etc.; lista `FIX` no script), as aspas e parênteses ditados e a pontuação no fim de trechos que continuam a frase; os títulos no corpo foram escritos à mão. Nomes que não deu para identificar com segurança ficaram como a ferramenta escreveu.
- Nos dois, os títulos do sumário de navegação foram escritos à mão.
- Com áudio: MP3 48 kbps mono, 22 kHz, cada frase ligada ao trecho do áudio (EPUB 3 Media Overlays), em leitores como Thorium Reader e Apple Books. A melhor qualidade (128 kbps) está em `audiobook/`.
- Ordem: Sobre esta edição, Abertura, Agradecimentos, Apresentação, Sumário (como lido), Prefácio, Parte 1 (cap. 1 e 2), Parte 2 (cap. 3 e 4), Parte 3 (cap. 5 e 6), Conclusão (cap. 7), Posfácio, Apêndice. Cada seção aponta para o seu próprio MP3 (Abertura e Agradecimentos dividem o `01`).
- Sumário navegável com as partes do livro, idioma `pt-BR`, metadados de acessibilidade (`schema:accessMode`, `accessibilityFeature`, `accessibilitySummary`).
- As notas, a bibliografia e "Os autores" do livro impresso não foram lidos e não estão no e-book.
- Validação (11/12/2026): EPUBCheck 5.1.0, **0 erros e 0 avisos** nos quatro arquivos; ordem da espinha conferida; os 13 MP3 embutidos decodificam inteiros; sincronia conferida em 28 frases sorteadas (2 por seção), transcrevendo o trecho do áudio embutido com um modelo menor (Whisper `small`) e comparando com o texto: semelhança média 0,97, mínima 0,76 (essa por erro de reconhecimento do modelo pequeno, não por desalinhamento). Não foi testado num leitor real (Thorium ou Apple Books).

Para regerar:

```bash
# MP3 48 kbps com a mesma linha do tempo dos finais
mkdir audio48; for f in audiobook/*-final.mp3; do b=$(basename "$f" -final.mp3); \
  ffmpeg -i "$f" -map 0:a -map_metadata -1 -ac 1 -ar 22050 -c:a libmp3lame -b:a 48k "audio48/$b.mp3"; done
python3 pipeline/gerar_ebook_final.py transcricoes audio48 ebook/a-etica-dos-hackers-corrigido-com-audio.epub ebook/a-etica-dos-hackers-corrigido-texto.epub
python3 pipeline/gerar_ebook_final.py --bruto transcricoes audio48 ebook/a-etica-dos-hackers-bruto-com-audio.epub ebook/a-etica-dos-hackers-bruto-texto.epub
```

## Pipeline (`pipeline/`)

Scripts usados nas regravações: `aed3_pipeline.py` (QA e transcrição; com `--vad` divide nas pausas), `transcrever_blocos.py`/`transcrever_parte.py` (blocos de 3 a 12 s; o segundo transcreve um trecho, para rodar em paralelo), `exportar_transcricao.py` (gera json/srt/txt sem mexer no texto), `erros_*.py` (lista de erros por parte), `planejar_cortes_*.py`, `montar_*.py` (corte + loudnorm -19 LUFS + limitador), `conferir_emendas.py`, `varrer3s*.py`/`janelas.py` (janelas de 3 s), `relatorio_cortes_*.py`, `gerar_ebook_final.py`. Ambiente: `pip install faster-whisper==1.2.1 "av<16"` (av 19 quebra a decodificação).

## Pitch (`pitch/`)

Mesmo material da entrega de 03/12: `slides-pitch-aed3.pdf`, `pitch-animado.mp4` (4:55), `pitch-gravado.srt`, `roteiros/` e `edicao/`. `pitch-gravado-10mb.mp4` é uma **cópia reduzida** do vídeo gravado (4:38); o arquivo original (54,8 MB) está no Google Drive, link no README do repositório.

## Integridade

`SHA256SUMS` cobre todos os arquivos, inclusive os dois EPUBs da Release. Dentro desta pasta: `sha256sum -c --ignore-missing SHA256SUMS` (ou baixe os EPUBs da Release para `ebook/` e use `sha256sum -c SHA256SUMS`). Observação: o armazenamento de arquivos do projeto pode inserir um manifesto de procedência (ID3/C2PA) nos MP3; se o hash de um MP3 não bater depois de baixado, compare a duração e o áudio decodificado antes de concluir que o arquivo mudou.

## Uso acadêmico e direitos autorais

Material produzido para avaliação na disciplina. A obra é protegida por direitos autorais dos autores e da editora. O áudio, as transcrições e os e-books existem exclusivamente para fins acadêmicos e de acessibilidade, nos termos do Tratado de Marraqueche (Decreto 9.522/2018) e da Lei 9.610/1998, art. 46, I, "d". **Não redistribua.**
