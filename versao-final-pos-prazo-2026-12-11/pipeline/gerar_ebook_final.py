"""Gera os dois EPUB 3 da versão final (texto + áudio sincronizado via Media Overlays, e só texto).

Adaptado de aed3/repo/pipeline/gerar_ebook.py (entrega de 03/12) para as partes regravadas em dez/2026.
Fonte do texto: transcricao-bruta/<parte>-final.json (faster-whisper large-v3-turbo), sem edição;
o e-book corrige só nomes próprios que a ferramenta errou e as aspas/parênteses ditados (lista FIX).

Uso: python3 gerar_ebook_final.py [--bruto] <pasta transcricoes> <pasta mp3 48k> <saida-com-audio.epub> <saida-texto.epub>
  <pasta transcricoes>/<parte>/<parte>-final.json
  <pasta mp3 48k>/<parte>.mp3 (ex.: 05-capitulo-1.mp3)   (mesma linha do tempo do mp3 final; só reencodado)
"""
import json, re, sys, zipfile, uuid, html, datetime
from pathlib import Path

BRUTO = "--bruto" in sys.argv
if BRUTO:
    sys.argv.remove("--bruto")
TRANS = Path(sys.argv[1])
AUDIO = Path(sys.argv[2])
OUT_AUDIO = Path(sys.argv[3])
OUT_TEXT = Path(sys.argv[4])

# (id, arquivo de áudio/transcrição, seg. inicial, seg. final exclusivo, nº de segmentos de "parte",
#  nº de segmentos de título, título, grupo no sumário, nota de autoria, modo)
# seg. inicial/final: índice, None (início/fim) ou regex do primeiro segmento da seção seguinte.
AGR = "01-agradecimentos"
SECOES = [
    ("abertura", AGR, None, r"^Agradecimentos", 0, 0, "Abertura", None, None, "linhas"),
    ("agradecimentos", AGR, r"^Agradecimentos", None, 0, 1, "Agradecimentos", None, None, "prosa"),
    ("apresentacao", "02-apresentacao", None, None, 0, 1, "Apresentação", None, None, "prosa"),
    ("sumario", "03-sumario", None, None, 0, 1, "Sumário (como lido)", None, None, "linhas"),
    ("prefacio", "04-prefacio", None, None, 0, 2,
     "Prefácio — O que faz o coração de um hacker bater mais rápido, também conhecido como Lei de Linus", None, "Linus Torvalds", "prosa"),
    ("capitulo-1", "05-capitulo-1", None, None, 1, 1, "Capítulo 1 — A ética dos hackers no trabalho", "Parte 1 — A ética no trabalho", None, "prosa"),
    ("capitulo-2", "06-capitulo-2", None, None, 0, 2, "Capítulo 2 — Tempo é dinheiro?", "Parte 1 — A ética no trabalho", None, "prosa"),
    ("capitulo-3", "07-capitulo-3", None, None, 1, 2, "Capítulo 3 — O motivo é dinheiro?", "Parte 2 — A ética do dinheiro", None, "prosa"),
    ("capitulo-4", "08-capitulo-4", None, None, 0, 2, "Capítulo 4 — A academia e o mosteiro", "Parte 2 — A ética do dinheiro", None, "prosa"),
    ("capitulo-5", "09-capitulo-5", None, None, 1, 3, "Capítulo 5 — Da netiqueta à ética da rede", "Parte 3 — A ética da rede", None, "prosa"),
    ("capitulo-6", "10-capitulo-6", None, None, 0, 1, "Capítulo 6 — O espírito do informacionalismo", "Parte 3 — A ética da rede", None, "prosa"),
    ("capitulo-7", "11-capitulo-7", None, None, 1, 2, "Capítulo 7 — Descanso", "Conclusão", None, "prosa"),
    ("posfacio", "12-posfacio", None, None, 0, 3, "Posfácio — O informacionalismo e a sociedade em rede", None, "Manuel Castells", "prosa"),
    ("apendice", "13-apendice", None, None, 0, 2, "Apêndice — Uma breve história do hackerismo na computação", None, None, "prosa"),
]

# Duas edições (decisão do Lucas, 11/12/2026):
# - corrigida (padrão): corrige só nomes próprios que a ferramenta errou, aspas/parênteses ditados e
#   pontuação no fim de segmentos que continuam a frase; títulos no corpo escritos à mão.
# - bruta (--bruto): texto = transcrição pura, sem nenhuma correção; segmentos só agrupados em parágrafos.
FIX = [
    (r"Pekka Riemannem|Pekka Himinen|Pekka Riminen", "Pekka Himanen"),
    (r"\bRiminen\b", "Himanen"),
    (r"P\.E\.K\.A\.?|\bPeca\b", "Pekka"),
    (r"Lucas Riquelme|Lucas e Kelvin", "Lucas Rikelmi"),
    (r"Lady Linus", "Lei de Linus"),
    (r"Vinton Surf|VintonSurf|Vintorsurf", "Vinton Cerf"),
    (r"Steve Wozik|Steve Wanazic", "Steve Wozniak"),
    (r"\b(Wanazik|Wanazic|Onazic|Woznik|Anzic)\b", "Wozniak"),
    (r"Robson Crusoe, de Danif Deffold", "Robinson Crusoé, de Daniel Defoe"),
    (r"\bRobson Crusoe\b", "Robinson Crusoé"),
    (r"\bCrusoe\b", "Crusoé"),
    (r"Arlie Russell Rothschild|\bRothschild\b", "Hochschild"),
    (r"\b(Kestels|Kestel|Kestos|Castos|Castles)\b", "Castells"),
    (r"\bVestocene\b|\bBettenstein\b|\bBachelstein\b|Bachel Stein", "Bechtolsheim"),
    (r"\b(Torvots|Torvold|Torbos)\b", "Torvalds"),
    (r"\bTorvo\b", "Torvalds"),
    (r"\b(Stalman|Staumann)\b", "Stallman"),
    (r"\b(Kepor|Kerpor|Kerpo|Karpur|Carpour|Carport|Carple|Karpel)\b", "Kapor"),
    (r"\b(Berlow|Barrow)\b", "Barlow"),
    (r"\bBarry e Kapor\b", "Barlow e Kapor"),
    (r"Tim Berlis Li", "Tim Berners-Lee"),
    (r"\bMiloCivic\b", "Milosevic"),
    (r"\b(Airpanet|AirPanet)\b", "Arpanet"),
    (r"Microsistens", "Microsystems"),
    (r"Cisco Seistens", "Cisco Systems"),
    (r"\bTannenbaum\b", "Tanenbaum"),
    (r"Jeremy (Hickfim|Hickfen)", "Jeremy Rifkin"),
    (r"\b(Tawin|Turin)\b", "Turing"),
    (r"\b(Minskin|Miskin)\b", "Minsky"),
    (r"Dr\. Ligfoot", "Dr. Lightfoot"),
    (r"\bSissifo\b", "Sísifo"),
    (r"\bMayframe\b", "mainframe"),
    (r"\bDodge\b", "DoD"),
    (r"Pós-[Ff]ácil", "Posfácio"),
    (r"pós-[Ff]ácil", "posfácio"),
    (r"\b[Aa]bre aspas[,.]?\s*", "“"),
    (r"[,.]?\s*\b[Ff]echa aspas[,.]?", "”"),
    (r"\b[Aa]bre parênteses[,.]?\s*", "("),
    (r"[,.]?\s*\b[Ff]echa parênteses[,.]?", ")"),
]


def fix(t):
    if BRUTO:
        return t.strip()
    for a, b in FIX:
        t = re.sub(a, b, t)
    t = re.sub(r"“\s+", "“", t)
    return t.strip()


_cache = {}
def load(slug):
    if slug not in _cache:
        j = json.loads((TRANS / slug / f"{slug}-final.json").read_text())
        _cache[slug] = j
    return _cache[slug]


def idx(slug, x):
    if x is None or isinstance(x, int):
        return x
    segs = load(slug)["segments"]
    return next(i for i, s in enumerate(segs) if re.search(x, s["text"].strip()))


def segs_of(slug, a, b):
    j = load(slug)
    raw = j["segments"][idx(slug, a):idx(slug, b)]
    segs = [{"b": s["start"], "e": s["end"], "t": fix(s["text"])} for s in raw]
    segs = [s for s in segs if s["t"]]
    if BRUTO:
        return segs
    out = []
    for s in segs:
        if re.fullmatch(r"[“(]", s["t"]):
            s["open"] = True
        if out and out[-1].get("open"):
            p = out.pop(); s = {"b": p["b"], "e": s["e"], "t": p["t"] + s["t"]}
        elif out and re.fullmatch(r"[”)][.,]?", s["t"]):
            out[-1]["e"] = s["e"]; out[-1]["t"] += s["t"]; continue
        out.append(s)
    return out


def paragraphs(segs):
    paras, cur = [], []
    for s in segs:
        if cur:
            prev = cur[-1]
            ended = re.search(r"[.?!”)]$", prev["t"])
            if ended and (s["b"] - prev["e"] > 1.3 or len(cur) >= 7):
                paras.append(cur); cur = []
            elif not ended and BRUTO:
                if s["t"][:1].isupper() and s["b"] - prev["e"] > 1.3:
                    paras.append(cur); cur = []
            elif not ended:
                w = s["t"].split()[0]
                if w.strip("“(")[:1].isupper() and not prev["t"].endswith(("“", "(")):
                    prev["t"] = prev["t"].rstrip(",;:") + "."
                    if s["b"] - prev["e"] > 1.3:
                        paras.append(cur); cur = []
        cur.append(s)
    if cur:
        paras.append(cur)
    return paras


def ts(x):
    return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:06.3f}"


LANG = "pt-BR"
CSS = """body{font-family:serif;line-height:1.6;margin:0 1em}
h1{font-size:1.5em;line-height:1.3;margin:1.2em 0 .4em}
p{margin:0 0 .9em;text-indent:0}
p.parte{font-variant:small-caps;letter-spacing:.05em;margin-top:1.5em}
p.linha{margin:0 0 .3em}
.nota{font-size:.9em;font-style:italic;color:#444;border-left:3px solid #999;padding-left:.8em}
.lendo{background:#ffe58a;color:#000}
@media (prefers-color-scheme:dark){.nota{color:#ccc}}"""


def xhtml(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="{LANG}" xml:lang="{LANG}">
<head><meta charset="UTF-8"/><title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="estilo.css"/></head>
<body>
{body}
</body>
</html>"""


def build(with_audio, out):
    bookid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "aed3-etica-hackers-final-2026-12-" + ("bruto-" if BRUTO else "") + ("audio" if with_audio else "texto")))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    files, manifest, spine, nav, durs = {}, [], [], [], []

    if BRUTO:
        TEXTO_SOBRE = ('<p>Esta é a <strong>edição bruta</strong>: o texto é a <strong>transcrição automática pura</strong> da leitura (faster-whisper 1.2.1, modelo large-v3-turbo), '
            'sem nenhuma correção manual, como é comum em audiolivros com texto gerado por reconhecimento de fala. Por isso há erros de reconhecimento, sobretudo em nomes '
            'próprios (por exemplo, "Pekka Riminen" é Pekka Himanen e "Kestels" é Manuel Castells). Só os títulos do sumário de navegação foram escritos à mão; '
            'o corpo do texto é o da ferramenta, apenas agrupado em parágrafos. Existe também uma edição corrigida.</p>')
    else:
        TEXTO_SOBRE = ('<p>Esta é a <strong>edição corrigida</strong>. O texto <strong>não</strong> é o da edição impressa: vem da transcrição automática da leitura '
            '(faster-whisper 1.2.1, modelo large-v3-turbo), com correção apenas de nomes próprios que a ferramenta errou (por exemplo, Himanen, Castells, Torvalds, '
            'Vinton Cerf, Steve Wozniak, Stallman, Mitch Kapor, John Perry Barlow, Bechtolsheim, Hochschild), das aspas e parênteses ditados e da pontuação no fim de '
            'trechos. Podem restar erros de reconhecimento de fala. Existe também uma edição bruta, com a transcrição pura.</p>')
    TEXTO_SOBRE += '<p>As notas, a bibliografia e a seção "Os autores" do livro impresso não foram lidas.</p>'
    intro = f"""<section epub:type="frontmatter" role="doc-introduction" aria-labelledby="t0">
<h1 id="t0">Sobre esta edição acessível</h1>
<p>Este e-book reúne o texto do livro <em>A ética dos hackers e o espírito da era da informação</em>, de Pekka Himanen (prefácio de Linus Torvalds e posfácio de Manuel Castells; edição brasileira da Editora Campus), <strong>completo, da abertura ao apêndice</strong>, na leitura em voz alta de Lucas Rikelmi gravada em dezembro de 2026.</p>
{TEXTO_SOBRE}
{"<p>Em leitores com suporte a EPUB 3 Media Overlays (por exemplo Thorium Reader, Apple Books), use a função de leitura em voz alta: o áudio gravado toca e cada frase é destacada enquanto é lida. O áudio deste arquivo foi reduzido para 48 kbps mono; a versão de melhor qualidade (128 kbps) está na pasta <code>audiobook/</code>.</p>" if with_audio else "<p>Esta é a versão só com texto, leve, para qualquer leitor de e-book ou leitor de tela. Existe uma versão com o áudio gravado sincronizado ao texto.</p>"}
<p class="nota">Material produzido exclusivamente para fins acadêmicos e de acessibilidade (AED 3, Sistemas Operacionais I, PUC Goiás, 2026/2), nos termos do Tratado de Marraqueche (Decreto 9.522/2018) e da Lei 9.610/1998, art. 46, I, "d". Não redistribua.</p>
</section>"""
    files["OEBPS/00-sobre.xhtml"] = xhtml("Sobre esta edição acessível", intro)
    manifest.append('<item id="sobre" href="00-sobre.xhtml" media-type="application/xhtml+xml"/>')
    spine.append('<itemref idref="sobre"/>')
    nav_items = [("", '<li><a href="00-sobre.xhtml">Sobre esta edição acessível</a></li>')]

    audios_added = set()
    total = 0.0
    for n, (sec, slug, a, b, n_parte, n_tit, title, grupo, author, modo) in enumerate(SECOES, 1):
        segs = segs_of(slug, a, b)
        parte, head, body = segs[:n_parte], segs[n_parte:n_parte + n_tit], segs[n_parte + n_tit:]
        sid = 0; smil = []
        def span(s):
            nonlocal sid
            sid += 1
            if with_audio:
                smil.append((f"s{sid}", s["b"], s["e"]))
                return f'<span id="s{sid}">{html.escape(s["t"])}</span>'
            return html.escape(s["t"])
        def joined(lst, text):
            return {"b": lst[0]["b"], "e": lst[-1]["e"], "t": text}
        hdr = ""
        # títulos no corpo = texto transcrito dos segmentos de título (o título "limpo" só vai para o sumário)
        if parte:
            txt = " ".join(s["t"] for s in parte) if BRUTO else grupo
            hdr += f'<p class="parte">{span(joined(parte, txt))}</p>\n'
        if head:
            txt = " ".join(s["t"] for s in head) if BRUTO else title
            hdr += f'<h1 id="t{n}">{span(joined(head, txt))}</h1>'
        else:
            hdr += f'<h1 id="t{n}">{html.escape(title)}</h1>'
        if author and not BRUTO:
            hdr += f'\n<p class="nota">Por {html.escape(author)}.</p>'
        if modo == "linhas":
            ps = "\n".join(f'<p class="linha">{span(s)}</p>' for s in body)
        else:
            ps = "\n".join("<p>" + " ".join(span(s) for s in p) + "</p>" for p in paragraphs(body))
        etype = {"abertura": "titlepage", "agradecimentos": "acknowledgments", "apresentacao": "introduction",
                 "sumario": "frontmatter", "prefacio": "preface", "posfacio": "afterword", "apendice": "appendix"}.get(sec, "chapter")
        role = {"acknowledgments": "doc-acknowledgments", "introduction": "doc-introduction", "preface": "doc-preface",
                "afterword": "doc-afterword", "appendix": "doc-appendix", "chapter": "doc-chapter"}.get(etype, "region")
        doc = f'<section epub:type="{etype}" role="{role}" aria-labelledby="t{n}">\n{hdr}\n{ps}\n</section>'
        name = f"{n:02d}-{sec}.xhtml"
        files["OEBPS/" + name] = xhtml(title, doc)
        mo = f' media-overlay="mo{n}"' if with_audio else ""
        manifest.append(f'<item id="c{n}" href="{name}" media-type="application/xhtml+xml"{mo}/>')
        spine.append(f'<itemref idref="c{n}"/>')
        nav_items.append((grupo or "", f'<li><a href="{name}">{html.escape(title)}</a></li>'))
        if with_audio:
            pars = "\n".join(f'<par id="p{i}"><text src="{name}#{x}"/><audio src="audio/{slug}.mp3" clipBegin="{bb:.3f}s" clipEnd="{ee:.3f}s"/></par>'
                             for i, (x, bb, ee) in enumerate(smil, 1))
            files[f"OEBPS/{n:02d}-{sec}.smil"] = f"""<?xml version="1.0" encoding="UTF-8"?>
<smil xmlns="http://www.w3.org/ns/SMIL" xmlns:epub="http://www.idpf.org/2007/ops" version="3.0">
<body><seq id="seq{n}" epub:textref="{name}">
{pars}
</seq></body></smil>"""
            manifest.append(f'<item id="mo{n}" href="{n:02d}-{sec}.smil" media-type="application/smil+xml"/>')
            if slug not in audios_added:
                audios_added.add(slug)
                manifest.append(f'<item id="a-{slug}" href="audio/{slug}.mp3" media-type="audio/mpeg"/>')
                files[f"OEBPS/audio/{slug}.mp3"] = (AUDIO / f"{slug}.mp3").read_bytes()
            d = sum(ee - bb for _, bb, ee in smil)
            durs.append(f'<meta property="media:duration" refines="#mo{n}">{ts(d)}</meta>')
            total += d

    # sumário com as partes do livro como níveis
    out_nav, i = [], 0
    while i < len(nav_items):
        g, li = nav_items[i]
        if not g:
            out_nav.append(li); i += 1; continue
        group = []
        while i < len(nav_items) and nav_items[i][0] == g:
            group.append(nav_items[i][1]); i += 1
        out_nav.append(f'<li><span>{html.escape(g)}</span><ol>{"".join(group)}</ol></li>')
    navdoc = xhtml("Sumário", f'<nav epub:type="toc" role="doc-toc" id="toc"><h1>Sumário</h1><ol>{"".join(out_nav)}</ol></nav>')
    files["OEBPS/nav.xhtml"] = navdoc
    files["OEBPS/estilo.css"] = CSS
    manifest += ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                 '<item id="css" href="estilo.css" media-type="text/css"/>']

    modes = ['<meta property="schema:accessMode">textual</meta>']
    suff = ['<meta property="schema:accessModeSufficient">textual</meta>']
    feats = ["readingOrder", "structuralNavigation", "tableOfContents"]
    if with_audio:
        modes.append('<meta property="schema:accessMode">auditory</meta>')
        suff.append('<meta property="schema:accessModeSufficient">auditory</meta>')
        feats.append("synchronizedAudioText")
    summary = ("Texto com estrutura de títulos, sumário navegável e ordem de leitura linear, legível por leitores de tela. "
               + ("Inclui o áudio da leitura humana sincronizado frase a frase (EPUB 3 Media Overlays). " if with_audio else "")
               + "O texto vem de transcrição automática e pode conter erros de reconhecimento.")
    mo_meta = ""
    if with_audio:
        mo_meta = "\n".join(durs) + f'\n<meta property="media:duration">{ts(total)}</meta>\n<meta property="media:active-class">lendo</meta>\n<meta property="media:narrator">Lucas Rikelmi</meta>'
    opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="{LANG}" prefix="schema: http://schema.org/">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{bookid}</dc:identifier>
<dc:title>A ética dos hackers — edição acessível{" com áudio" if with_audio else ""} (versão final, livro completo{", edição bruta" if BRUTO else ", edição corrigida"})</dc:title>
<dc:creator id="autor">Pekka Himanen</dc:creator>
<dc:contributor id="narr">Lucas Rikelmi</dc:contributor>
<meta refines="#narr" property="role" scheme="marc:relators">nrt</meta>
<dc:language>{LANG}</dc:language>
<dc:description>Transcrição da leitura em voz alta do livro completo (abertura ao apêndice), para fins acadêmicos e de acessibilidade (AED 3, SO I, PUC Goiás).</dc:description>
<dc:rights>Uso acadêmico e de acessibilidade (Tratado de Marraqueche; Lei 9.610/1998, art. 46, I, d). Não redistribuir.</dc:rights>
<meta property="dcterms:modified">{now}</meta>
{chr(10).join(modes)}
{chr(10).join(suff)}
{chr(10).join(f'<meta property="schema:accessibilityFeature">{f}</meta>' for f in feats)}
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">{summary}</meta>
<link rel="dcterms:conformsTo" href="http://www.idpf.org/epub/a11y/accessibility-20170105.html#wcag-aa"/>
{mo_meta}
</metadata>
<manifest>
{chr(10).join(manifest)}
</manifest>
<spine>
{chr(10).join(spine)}
</spine>
</package>"""
    files["OEBPS/content.opf"] = opf
    container = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>"""
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, compress_type=zipfile.ZIP_DEFLATED)
        for k, v in files.items():
            z.writestr(k, v, compress_type=zipfile.ZIP_STORED if k.endswith(".mp3") else zipfile.ZIP_DEFLATED)
    return total


t = build(True, OUT_AUDIO)
build(False, OUT_TEXT)
print("ok", ts(t))
