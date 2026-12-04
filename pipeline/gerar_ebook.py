"""Gera EPUB 3 acessível (texto + áudio sincronizado via Media Overlays) a partir das transcrições."""
import json, re, sys, zipfile, uuid, html, datetime, collections
from pathlib import Path

REPO = Path(sys.argv[1])
AUDIO = Path(sys.argv[2])          # mp3 reencodados (mesma linha do tempo)
OUT_AUDIO = Path(sys.argv[3])      # epub com áudio
OUT_TEXT = Path(sys.argv[4])       # epub só texto

CAPS = [
    ("01-prefacio", "Prefácio — O que faz o coração de um hacker bater mais rápido (Lei de Linus)", "Linus Torvalds"),
    ("02-capitulo-1", "Capítulo 1 — A ética dos hackers no trabalho", None),
    ("03-capitulo-2", "Capítulo 2 — Tempo é dinheiro?", None),
    ("04-capitulo-3", "Capítulo 3 — O motivo é dinheiro", None),
]

FIX = [
    (r"Pekka Riemannem|Pekka Himinen", "Pekka Himanen"),
    (r"P\.E\.K\.A\.?", "Pekka"),
    (r"Lucas Riquelme|Lucas e Kelvin", "Lucas Rikelmi"),
    (r"Lady Linus", "Lei de Linus"),
    (r"Vinton Surf", "Vinton Cerf"),
    (r"Steve Wozik", "Steve Wozniak"),
    (r"Robson Crusoe, de Danif Deffold", "Robinson Crusoé, de Daniel Defoe"),
    (r"\bCrusoe\b", "Crusoé"),
    (r"Arlie Russell Rothschild", "Arlie Russell Hochschild"),
    (r"\bKestel\b", "Castells"),
    (r"\bVestocene\b", "Bechtolsheim"),
    (r"\b[Aa]bre aspas[,.]?\s*", "“"),
    (r"[,.]?\s*\b[Ff]echa aspas[,.]?", "”"),
    (r"\b[Aa]bre parênteses[,.]?\s*", "("),
    (r"[,.]?\s*\b[Ff]echa parênteses[,.]?", ")"),
]

def fix(t):
    for a, b in FIX:
        t = re.sub(a, b, t)
    t = re.sub(r"“\s+", "“", t)
    return t.strip()

# palavras que costumam aparecer minúsculas: para "descapitalizar" início de segmento que continua frase
allwords = collections.Counter()
for slug, *_ in CAPS:
    for line in (REPO / "transcricoes" / slug / f"{slug}.txt").read_text().split():
        allwords[line.strip(".,;:!?“”()")] += 1
def lower_ok(w):
    return allwords[w.lower()] > allwords[w]

def load(slug):
    j = json.loads((REPO / "transcricoes" / slug / f"{slug}.json").read_text())
    segs = [{"b": s["start"], "e": s["end"], "t": fix(s["text"])} for s in j["segments"]]
    segs = [s for s in segs if s["t"]]
    # funde segmentos que viraram só pontuação
    out = []
    for s in segs:
        if re.fullmatch(r"[“(]", s["t"]):
            s["open"] = True
        if out and out[-1].get("open"):
            p = out.pop(); s = {"b": p["b"], "e": s["e"], "t": p["t"] + s["t"]}
        elif out and re.fullmatch(r"[”)][.,]?", s["t"]):
            out[-1]["e"] = s["e"]; out[-1]["t"] += s["t"]; continue
        out.append(s)
    return out, j["duration"]

def split_header(slug, segs):
    """Separa a abertura falada (título do livro, créditos e título do capítulo)."""
    i = 0
    while i < min(4, len(segs)):
        t = segs[i]["t"]
        if re.match(r"(A Ética dos Hackers|Prefácio|Capítulo|O motivo é dinheiro)", t):
            i += 1
        else:
            break
    return segs[:i], segs[i:]

def paragraphs(segs):
    paras, cur = [], []
    for k, s in enumerate(segs):
        if cur:
            prev = cur[-1]
            ended = re.search(r"[.?!”)]$", prev["t"])
            if ended and (s["b"] - prev["e"] > 1.3 or len(cur) >= 7):
                paras.append(cur); cur = []
            elif not ended:
                w = s["t"].split()[0]
                if not w.strip("“(")[:1].isupper() or prev["t"].endswith(("“", "(")):
                    pass
                else:
                    prev["t"] = prev["t"].rstrip(",;:") + "."
                    if s["b"] - prev["e"] > 1.3:
                        paras.append(cur); cur = []
        cur.append(s)
    if cur: paras.append(cur)
    return paras

def ts(x):
    return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:06.3f}"

LANG = "pt-BR"
CSS = """body{font-family:serif;line-height:1.6;margin:0 1em}
h1{font-size:1.5em;line-height:1.3;margin:1.2em 0 .4em}
p{margin:0 0 .9em;text-indent:0}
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
    bookid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "aed3-etica-hackers-" + ("audio" if with_audio else "texto")))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    files, manifest, spine, nav, durs = {}, [], [], [], []

    intro = f"""<section epub:type="frontmatter" role="doc-introduction" aria-labelledby="t0">
<h1 id="t0">Sobre esta edição acessível</h1>
<p>Este e-book reúne o texto do <strong>prefácio e dos capítulos 1, 2 e 3</strong> de <em>A ética dos hackers e o espírito da era da informação</em>, de Pekka Himanen (prefácio de Linus Torvalds; edição brasileira da Editora Campus), na leitura em voz alta de Lucas Rikelmi.</p>
<p>O texto <strong>não</strong> é o da edição impressa: ele foi obtido pela transcrição automática da leitura (faster-whisper, modelo large-v3-turbo), com correção apenas de nomes próprios que a ferramenta errou (por exemplo, Himanen, Vinton Cerf, Steve Wozniak, Robinson Crusoé, Castells, Hochschild, Bechtolsheim) e das aspas e parênteses ditados. Podem restar erros de reconhecimento de fala. As transcrições brutas, sem nenhuma correção, estão no repositório, na pasta <code>transcricoes/</code>.</p>
{"<p>Em leitores com suporte a EPUB 3 Media Overlays (por exemplo Thorium Reader, Apple Books), use a função de leitura em voz alta: o áudio gravado toca e cada frase é destacada enquanto é lida.</p>" if with_audio else "<p>Esta é a versão só com texto, leve, para qualquer leitor de e-book ou leitor de tela. Existe uma versão com o áudio gravado sincronizado ao texto.</p>"}
<p class="nota">Material produzido exclusivamente para fins acadêmicos e de acessibilidade (AED 3, Sistemas Operacionais I, PUC Goiás, 2026/2), nos termos do Tratado de Marraqueche (Decreto 9.522/2018) e da Lei 9.610/1998, art. 46, I, "d". Não redistribua.</p>
</section>"""
    files["OEBPS/00-sobre.xhtml"] = xhtml("Sobre esta edição acessível", intro)
    manifest.append('<item id="sobre" href="00-sobre.xhtml" media-type="application/xhtml+xml"/>')
    spine.append('<itemref idref="sobre"/>')
    nav.append('<li><a href="00-sobre.xhtml">Sobre esta edição acessível</a></li>')

    total = 0.0
    for n, (slug, title, author) in enumerate(CAPS, 1):
        segs, dur = load(slug)
        head, body = split_header(slug, segs)
        paras = paragraphs(body)
        sid = 0; smil = []
        def span(s):
            nonlocal sid
            sid += 1
            if with_audio:
                smil.append((f"s{sid}", s["b"], s["e"]))
                return f'<span id="s{sid}">{html.escape(s["t"])}</span>'
            return html.escape(s["t"])
        hdr = f'<h1 id="t{n}">{span({"b": head[0]["b"], "e": head[-1]["e"], "t": title}) if head else html.escape(title)}</h1>'
        if author:
            hdr += f'\n<p class="nota">Por {html.escape(author)}.</p>'
        ps = "\n".join("<p>" + " ".join(span(s) for s in p) + "</p>" for p in paras)
        doc = f'<section epub:type="chapter" role="doc-chapter" aria-labelledby="t{n}">\n{hdr}\n{ps}\n</section>'
        name = f"{slug}.xhtml"
        files["OEBPS/" + name] = xhtml(title, doc)
        mo = f' media-overlay="mo{n}"' if with_audio else ""
        manifest.append(f'<item id="c{n}" href="{name}" media-type="application/xhtml+xml"{mo}/>')
        spine.append(f'<itemref idref="c{n}"/>')
        nav.append(f'<li><a href="{name}">{html.escape(title)}</a></li>')
        if with_audio:
            pars = "\n".join(f'<par id="p{i}"><text src="{name}#{a}"/><audio src="audio/{slug}.mp3" clipBegin="{b:.3f}s" clipEnd="{e:.3f}s"/></par>'
                             for i, (a, b, e) in enumerate(smil, 1))
            files[f"OEBPS/{slug}.smil"] = f"""<?xml version="1.0" encoding="UTF-8"?>
<smil xmlns="http://www.w3.org/ns/SMIL" xmlns:epub="http://www.idpf.org/2007/ops" version="3.0">
<body><seq id="seq{n}" epub:textref="{name}" epub:type="chapter">
{pars}
</seq></body></smil>"""
            manifest.append(f'<item id="mo{n}" href="{slug}.smil" media-type="application/smil+xml"/>')
            manifest.append(f'<item id="a{n}" href="audio/{slug}.mp3" media-type="audio/mpeg"/>')
            files[f"OEBPS/audio/{slug}.mp3"] = (AUDIO / f"{slug}.mp3").read_bytes()
            d = smil[-1][2]
            durs.append(f'<meta property="media:duration" refines="#mo{n}">{ts(d)}</meta>')
            total += d

    navdoc = xhtml("Sumário", f'<nav epub:type="toc" role="doc-toc" id="toc"><h1>Sumário</h1><ol>{"".join(nav)}</ol></nav>')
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
<dc:title>A ética dos hackers — edição acessível{" com áudio" if with_audio else ""} (prefácio e capítulos 1 a 3)</dc:title>
<dc:creator id="autor">Pekka Himanen</dc:creator>
<dc:contributor id="narr">Lucas Rikelmi</dc:contributor>
<meta refines="#narr" property="role" scheme="marc:relators">nrt</meta>
<dc:language>{LANG}</dc:language>
<dc:description>Transcrição da leitura em voz alta de trechos do livro, para fins acadêmicos e de acessibilidade (AED 3, SO I, PUC Goiás).</dc:description>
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

build(True, OUT_AUDIO)
build(False, OUT_TEXT)
print("ok")
