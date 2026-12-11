#!/usr/bin/env python3
"""Pipeline AED 3: transcrição (faster-whisper) + controle de qualidade do áudio e do texto.

Uso:
  python aed3_pipeline.py AUDIO [--model large-v3] [--ref texto_do_livro.txt] [--out SAIDA]
  python aed3_pipeline.py AUDIO --whisper-json saida_do_colab.json   # só QA, sem transcrever

Saídas em SAIDA/ (padrão: ./saida):
  transcricao-bruta/<nome>.txt|.srt|.json   saída da ferramenta, NUNCA editada
  qa/<nome>.md                              relatório de trechos ruins
"""
import argparse, json, math, os, re, subprocess, sys, difflib
from pathlib import Path

import numpy as np

# ---------------- limiares (ajustáveis) ----------------
WIN = 5.0                 # janela de análise em segundos
CLIP_LEVEL = 0.999        # amostra considerada saturada
CLIP_FRAC = 0.0005        # >0,05% das amostras saturadas na janela = clipping
LOW_RMS_DB = -38.0        # fala com RMS abaixo disso = volume baixo
NOISE_FLOOR_BAD = -50.0   # piso de ruído acima disso = ruído de fundo audível
NOISE_FLOOR_WARN = -60.0
LONG_SILENCE = 4.0        # silêncio maior que isso = pausa a cortar ou erro
LUFS_RANGE = (-23.0, -14.0)
SEG_LOGPROB = -0.8        # segmento com avg_logprob menor = baixa confiança
WORD_PROB = 0.45          # palavra com probabilidade menor = baixa confiança
COMP_RATIO = 2.4
UNTRANSCRIBED = 3.0       # buraco entre palavras com fala no áudio maior que isso = trecho omitido pela ferramenta          # compression_ratio maior = repetição/alucinação


def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600):d}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}"


def ffprobe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                          "-show_format", str(path)], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    a = next(s for s in j["streams"] if s["codec_type"] == "audio")
    return {"dur": float(j["format"]["duration"]), "sr": int(a["sample_rate"]), "ch": int(a.get("channels", 1)),
            "codec": a["codec_name"], "bitrate": int(j["format"].get("bit_rate", 0) or 0)}


def loudness(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    if not m:
        return None
    j = json.loads(m.group(0))
    return {"lufs": float(j["input_i"]), "true_peak": float(j["input_tp"]), "lra": float(j["input_lra"])}


def analyze_audio(path, sr):
    """Lê o áudio em streaming (mono, taxa original) e calcula métricas por janela."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-f", "f32le", "-acodec", "pcm_f32le", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    win_n = int(sr * WIN)
    frame_n = int(sr * 0.05)
    frames_db = []
    wins = []
    buf = np.zeros(0, dtype=np.float32)
    idx = 0
    while True:
        raw = proc.stdout.read(win_n * 4)
        if not raw:
            break
        x = np.frombuffer(raw, dtype=np.float32)
        nf = len(x) // frame_n
        if nf:
            f = x[: nf * frame_n].reshape(nf, frame_n)
            frames_db.extend((20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9)).tolist())
        clip = int((np.abs(x) >= CLIP_LEVEL).sum())
        rms = 20 * math.log10(float(np.sqrt((x ** 2).mean())) + 1e-9)
        peak = 20 * math.log10(float(np.abs(x).max()) + 1e-9)
        wins.append({"t0": idx * WIN, "t1": idx * WIN + len(x) / sr, "rms": rms, "peak": peak,
                     "clip": clip, "clip_frac": clip / len(x)})
        idx += 1
    proc.wait()
    fdb = np.array(frames_db)
    noise_floor = float(np.percentile(fdb, 10)) if len(fdb) else -120.0
    speech_thr = max(noise_floor + 15, -55.0)
    speech = fdb > speech_thr
    # RMS da fala por janela (só quadros de fala)
    per_win = int(WIN / 0.05)
    for i, w in enumerate(wins):
        seg = fdb[i * per_win:(i + 1) * per_win]
        sp = seg[seg > speech_thr]
        w["speech_frac"] = len(sp) / max(1, len(seg))
        w["speech_rms"] = float(10 * np.log10(np.mean(10 ** (sp / 10)))) if len(sp) else None
    # silêncios longos
    silences = []
    run = 0
    for i, s in enumerate(speech):
        if not s:
            run += 1
        else:
            if run * 0.05 >= LONG_SILENCE:
                silences.append(((i - run) * 0.05, i * 0.05))
            run = 0
    if run * 0.05 >= LONG_SILENCE:
        silences.append(((len(speech) - run) * 0.05, len(speech) * 0.05))
    sp_all = fdb[speech]
    speech_level = float(10 * np.log10(np.mean(10 ** (sp_all / 10)))) if len(sp_all) else None
    return {"wins": wins, "noise_floor": noise_floor, "speech_level": speech_level,
            "silences": silences, "speech_mask": speech, "snr": (speech_level - noise_floor) if speech_level is not None else None}


def merge_ranges(items, gap=WIN):
    out = []
    for t0, t1, info in sorted(items, key=lambda r: r[0]):
        if out and t0 - out[-1][1] <= gap:
            out[-1][1] = max(out[-1][1], t1)
            out[-1][2].append(info)
        else:
            out.append([t0, t1, [info]])
    return out


# Transcrição em blocos (09/12): o modo VAD do faster-whisper junta os trechos de fala e,
# em listas com pausas longas (sumário), pulou 23-45 s de itens curtos ("Página 155", "Notas").
# Aqui o áudio é dividido nas pausas em blocos de até 25 s e cada bloco é transcrito sozinho.
MAX_CHUNK, MIN_CHUNK = 25.0, 8.0


def chunk_bounds(audio, sr=16000):
    import numpy as np
    f = int(0.05 * sr); n = len(audio) // f
    db = 10 * np.log10((audio[:n * f].reshape(n, f) ** 2).mean(1) + 1e-12)
    sil = db < np.percentile(db, 10) + 8
    bounds, s = [0.0], 0
    while (n - s) * 0.05 > MAX_CHUNK:
        lo, hi = s + int(MIN_CHUNK / 0.05), s + int(MAX_CHUNK / 0.05)
        best, bl, run = None, 0, 0
        for i in range(lo, hi):
            run = run + 1 if sil[i] else 0
            if run >= bl and run > 0: best, bl = i - run // 2, run
        cut = best if best is not None else hi
        bounds.append(cut * 0.05); s = cut
    bounds.append(len(audio) / sr)
    return bounds


def transcribe(path, model_name, outdir, stem, vad=False):
    from faster_whisper import WhisperModel
    from faster_whisper.audio import decode_audio
    import faster_whisper
    model = WhisperModel(model_name, device="cpu", compute_type="int8",
                         cpu_threads=os.cpu_count() or 4,
                         download_root=os.environ.get("WHISPER_MODELS"))
    audio = decode_audio(str(path)); sr = 16000
    bounds = chunk_bounds(audio) if vad else [0.0, len(audio) / sr]

    class _S:  # segmento com tempos deslocados para o áudio inteiro
        def __init__(self, s, off, i):
            self.id, self.start, self.end, self.text = i, s.start + off, s.end + off, s.text
            self.avg_logprob, self.no_speech_prob, self.compression_ratio = s.avg_logprob, s.no_speech_prob, s.compression_ratio
            self.words = [type("W", (), {"start": w.start + off, "end": w.end + off, "word": w.word,
                                         "probability": w.probability}) for w in (s.words or [])]

    def gen():
        i = 0
        for a, b in zip(bounds, bounds[1:]):
            segs_c, _ = model.transcribe(audio[int(a * sr):int(b * sr)], language="pt", beam_size=5,
                                         word_timestamps=True, vad_filter=False,
                                         condition_on_previous_text=False)
            for s in segs_c:
                i += 1; yield _S(s, a, i)

    class _I: language, language_probability, duration = "pt", 1.0, len(audio) / sr
    segments, info = gen(), _I
    segs = []
    for s in segments:
        segs.append({"id": s.id, "start": s.start, "end": s.end, "text": s.text,
                     "avg_logprob": s.avg_logprob, "no_speech_prob": s.no_speech_prob,
                     "compression_ratio": s.compression_ratio,
                     "words": [{"start": w.start, "end": w.end, "word": w.word, "probability": w.probability}
                               for w in (s.words or [])]})
        print(f"  [{ts(s.start)}] {s.text.strip()[:90]}", flush=True)
    result = {"tool": "faster-whisper", "tool_version": faster_whisper.__version__, "model": model_name,
              "language": info.language, "language_probability": info.language_probability,
              "duration": info.duration, "options": {"beam_size": 5, "word_timestamps": True,
                                                     "vad_filter": False, "blocos_nas_pausas": bool(vad), "bloco_max_s": MAX_CHUNK, "num_blocos": len(bounds) - 1, "condition_on_previous_text": False,
                                                     "compute_type": "int8"},
              "segments": segs}
    raw = outdir / "transcricao-bruta"
    raw.mkdir(parents=True, exist_ok=True)
    (raw / f"{stem}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    (raw / f"{stem}.txt").write_text("\n".join(s["text"].strip() for s in segs) + "\n", encoding="utf-8")
    srt = []
    for i, s in enumerate(segs, 1):
        f = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"
        srt.append(f"{i}\n{f(s['start'])} --> {f(s['end'])}\n{s['text'].strip()}\n")
    (raw / f"{stem}.srt").write_text("\n".join(srt), encoding="utf-8")
    return result


def norm_words(text):
    text = text.lower()
    text = re.sub(r"[^\w\sà-ÿ]", " ", text)
    return text.split()


def text_checks(result):
    issues = []
    for s in result["segments"]:
        why = []
        if s.get("avg_logprob", 0) < SEG_LOGPROB:
            why.append(f"confiança baixa (logprob {s['avg_logprob']:.2f})")
        if s.get("compression_ratio", 0) > COMP_RATIO:
            why.append("texto repetitivo (possível alucinação ou releitura)")
        if s.get("no_speech_prob", 0) > 0.6 and s["text"].strip():
            why.append("provável trecho sem fala transcrito como texto")
        low = [w for w in s.get("words", []) if w.get("probability", 1) < WORD_PROB]
        if low:
            why.append("palavras incertas: " + ", ".join(f"“{w['word'].strip()}” ({w['probability']:.2f})" for w in low[:8]))
        if why:
            issues.append((s["start"], s["end"], {"text": s["text"].strip(), "why": why}))
    # releituras: mesma sequência de 4+ palavras dita duas vezes em até 30 s
    words = [w for s in result["segments"] for w in s.get("words", [])]
    toks = [(re.sub(r"[^\wà-ÿ]", "", w["word"].lower()), w["start"], w["end"]) for w in words]
    toks = [t for t in toks if t[0]]
    rereads = []
    n = 4
    seen = {}
    for i in range(len(toks) - n + 1):
        key = tuple(t[0] for t in toks[i:i + n])
        if key in seen:
            j = seen[key]
            if 0 < toks[i][1] - toks[j][1] <= 30 and i - j >= n:
                if not rereads or toks[j][1] - rereads[-1][1] > 3:
                    rereads.append((toks[j][1], toks[i + n - 1][2], " ".join(key)))
        seen[key] = i
    return issues, rereads


def compare_ref(result, ref_text):
    hyp = []
    for s in result["segments"]:
        for w in s.get("words", []) or [{"word": x, "start": s["start"], "end": s["end"]} for x in s["text"].split()]:
            for t in norm_words(w["word"]):
                hyp.append((t, w["start"], w["end"]))
    ref = norm_words(ref_text)
    sm = difflib.SequenceMatcher(a=ref, b=[h[0] for h in hyp], autojunk=False)
    diffs = []
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            continue
        if max(a1 - a0, b1 - b0) < 2 and op == "replace":
            continue  # troca de uma palavra: quase sempre erro da ferramenta, não da leitura
        t0 = hyp[b0][1] if b0 < len(hyp) else (hyp[-1][2] if hyp else 0)
        t1 = hyp[b1 - 1][2] if b1 > b0 else t0
        diffs.append((t0, t1, op, " ".join(ref[a0:a1])[:120], " ".join(h[0] for h in hyp[b0:b1])[:120]))
    ratio = sm.ratio()
    return ratio, diffs


def report(path, meta, loud, aud, result, ref_cmp, outdir, stem):
    L = [f"# QA — {path.name}", ""]
    verdict = []
    L.append(f"Duração {ts(meta['dur'])} · {meta['codec']} · {meta['sr']} Hz · {meta['ch']} canal(is) · "
             f"{meta['bitrate'] // 1000} kbps")
    L.append("")
    L.append("## Áudio (geral)")
    nf = aud["noise_floor"]
    nf_s = "ruim" if nf > NOISE_FLOOR_BAD else ("aceitável" if nf > NOISE_FLOOR_WARN else "bom")
    if nf > NOISE_FLOOR_BAD:
        verdict.append("ruído de fundo alto em todo o arquivo")
    L.append(f"- Piso de ruído: {nf:.1f} dBFS ({nf_s}; ideal abaixo de {NOISE_FLOOR_WARN:.0f})")
    if aud["snr"] is not None:
        L.append(f"- Nível médio da fala: {aud['speech_level']:.1f} dBFS · relação fala/ruído: {aud['snr']:.1f} dB "
                 f"({'boa' if aud['snr'] >= 30 else 'baixa' if aud['snr'] < 20 else 'razoável'})")
    if loud:
        ok = LUFS_RANGE[0] <= loud["lufs"] <= LUFS_RANGE[1]
        L.append(f"- Loudness integrado: {loud['lufs']:.1f} LUFS ({'ok' if ok else 'fora da faixa'}; alvo -18 ± 4) · "
                 f"pico real: {loud['true_peak']:.1f} dBTP{' (acima de -1: risco de distorção)' if loud['true_peak'] > -1 else ''}")
        if not ok:
            verdict.append("volume geral fora da faixa (corrigível com normalização)")
    if meta["ch"] > 1:
        L.append("- Arquivo estéreo: exporte em mono (metade do tamanho, sem perda para voz).")

    problems = []
    for w in aud["wins"]:
        if w["clip_frac"] > CLIP_FRAC:
            problems.append((w["t0"], w["t1"], f"distorção/clipping ({w['clip']} amostras saturadas)"))
        if w["speech_rms"] is not None and w["speech_frac"] > 0.3 and w["speech_rms"] < LOW_RMS_DB:
            problems.append((w["t0"], w["t1"], f"volume baixo (fala a {w['speech_rms']:.0f} dBFS)"))
    for a, b in aud["silences"]:
        problems.append((a, b, f"silêncio de {b - a:.0f} s (pausa longa ou marca de erro a cortar)"))
    L.append("")
    L.append("## Trechos com problema de áudio")
    merged = []
    for kind in ("distorção", "volume baixo", "silêncio"):
        merged += merge_ranges([p for p in problems if p[2].startswith(kind)], gap=0.5)
    merged.sort(key=lambda r: r[0])
    if merged:
        for t0, t1, infos in merged:
            label = infos[0].split(" (")[0] if len(infos) > 1 else infos[0]
            L.append(f"- **{ts(t0)} → {ts(t1)}**: {label}")
        if any("clipping" in i for _, _, ii in merged for i in ii):
            verdict.append("há distorção: regravar esses trechos (normalizar não conserta clipping)")
    else:
        L.append("- Nenhum.")

    if result:
        issues, rereads = text_checks(result)
        L.append("")
        L.append(f"## Transcrição ({result['tool']} {result.get('tool_version', '')}, modelo {result.get('model', '?')})")
        L.append("")
        L.append("### Releituras detectadas (você repetiu a frase: corte a primeira versão)")
        if rereads:
            for a, b, k in rereads:
                L.append(f"- **{ts(a)} → {ts(b)}**: “{k}…”")
        else:
            L.append("- Nenhuma.")
        L.append("")
        L.append("### Trechos de baixa confiança (ouça e veja se a pronúncia está clara)")
        if issues:
            for t0, t1, info in issues[:60]:
                L.append(f"- **{ts(t0)} → {ts(t1)}**: {'; '.join(info['why'])}  \n  > {info['text'][:200]}")
            if len(issues) > 60:
                L.append(f"- … e mais {len(issues) - 60} trechos (ver JSON).")
        else:
            L.append("- Nenhum.")
        # som sem texto: o Whisper costuma omitir gaguejos e releituras imediatas
        words = [w for s in result["segments"] for w in s.get("words", [])]
        mask = aud.get("speech_mask")
        gaps = []
        prev = 0.0
        for w in words + [{"start": meta["dur"], "end": meta["dur"]}]:
            g0, g1 = prev, w["start"]
            if g1 - g0 >= UNTRANSCRIBED and mask is not None:
                fr = mask[int(g0 / 0.05):int(g1 / 0.05)]
                if len(fr) and fr.mean() > 0.4:
                    gaps.append((g0, g1, fr.mean()))
            prev = max(prev, w["end"])
        L.append("")
        L.append("### Som sem transcrição (gaguejo, releitura ou ruído que a ferramenta omitiu: OUÇA e corte)")
        if gaps:
            for g0, g1, f in gaps:
                L.append(f"- **{ts(g0)} → {ts(g1)}**: {g1 - g0:.0f} s com som ({f:.0%} do tempo acima do ruído) e nenhuma palavra transcrita")
            verdict.append(f"{len(gaps)} trecho(s) com som mas sem texto: provável erro de leitura a cortar")
        else:
            L.append("- Nenhum.")
        if rereads:
            verdict.append(f"{len(rereads)} possível(is) releitura(s): ouvir e cortar a versão errada (título citado no texto dá falso positivo)")
        lowshare = len(issues) / max(1, len(result["segments"]))
        if lowshare > 0.25:
            verdict.append(f"{lowshare:.0%} dos segmentos com baixa confiança: dicção ou ruído atrapalhando")
    if ref_cmp:
        ratio, diffs = ref_cmp
        L.append("")
        L.append(f"## Comparação com o texto do livro (semelhança {ratio:.0%})")
        L.append("Trocas de uma palavra são ignoradas (quase sempre erro da ferramenta). Abaixo, pulos e trechos lidos diferente:")
        for t0, t1, op, r, h in diffs[:60]:
            kind = {"delete": "PULADO na leitura", "insert": "a mais na leitura", "replace": "lido diferente"}[op]
            L.append(f"- **{ts(t0)}** {kind}: livro “{r}” · áudio “{h}”")
        if ratio < 0.85:
            verdict.append("leitura diverge bastante do livro: conferir trechos pulados")
    L.insert(2, "**Veredito:** " + ("; ".join(verdict) if verdict else "ok para entrega") + "\n")
    qa = outdir / "qa"
    qa.mkdir(parents=True, exist_ok=True)
    (qa / f"{stem}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return qa / f"{stem}.md"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--model", default="large-v3-turbo")
    ap.add_argument("--whisper-json", help="usar JSON já gerado (ex.: Colab) em vez de transcrever")
    ap.add_argument("--ref", help="texto do livro correspondente ao áudio (.txt)")
    ap.add_argument("--out", default="saida")
    ap.add_argument("--no-transcribe", action="store_true")
    ap.add_argument("--vad", action="store_true", help="filtro VAD do faster-whisper: evita trechos pulados em áudio longo/ruidoso")
    a = ap.parse_args()
    path = Path(a.audio)
    outdir = Path(a.out)
    stem = path.stem
    meta = ffprobe(path)
    print(f"{path.name}: {ts(meta['dur'])}", flush=True)
    loud = loudness(path)
    aud = analyze_audio(path, meta["sr"])
    result = None
    if a.whisper_json:
        result = json.loads(Path(a.whisper_json).read_text(encoding="utf-8"))
        result.setdefault("tool", "openai-whisper")
    elif not a.no_transcribe:
        result = transcribe(path, a.model, outdir, stem, a.vad)
    ref_cmp = compare_ref(result, Path(a.ref).read_text(encoding="utf-8")) if (a.ref and result) else None
    rp = report(path, meta, loud, aud, result, ref_cmp, outdir, stem)
    print(f"relatório: {rp}")


if __name__ == "__main__":
    main()
