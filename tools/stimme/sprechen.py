"""Vertont tools/stimme/texte.py und schreibt stimme/*.mp3 sowie tools/stimme/tabelle.json.

Die Stimme ist computererzeugt: Supertonic 3, Stimme F5 (Nummer 4), gerechnet mit sherpa-onnx, ohne Netz.
Jeder Satz wird mehrmals gesprochen. Eine Spracherkennung schreibt mit, was sie versteht, und die verständlichste Fassung bleibt.

Einmalig nötig:
  pip install sherpa-onnx soundfile numpy
  aus den Releases von github.com/k2-fsa/sherpa-onnx laden und entpacken:
    tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2
    asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2
  ffmpeg mit libmp3lame

Aufruf (im Ordner des Repositorys):
  python3 tools/stimme/sprechen.py ORDNER_MIT_DEN_MODELLEN [ZWISCHENABLAGE]
  python3 tools/build3d.py          trägt die Tabelle in index.html ein
Fertige Sätze liegen in der Zwischenablage. Nach einer Textänderung wird nur der geänderte Satz neu gesprochen.
"""
import hashlib, json, pathlib, re, subprocess, sys, tempfile

import numpy as np
import sherpa_onnx as so
import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import texte  # noqa: E402

MODELS = pathlib.Path(sys.argv[1])
TMP = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else tempfile.gettempdir()) / 'stimme-clips'
OUT = ROOT / 'stimme'
SID, SPEED, STEPS, TRIES = 4, 0.82, 14, 5
BREATH = 0.7                    # so lang ist die Pause zwischen zwei Sätzen einer Ansage mindestens, in s
RATE, GAP = 32000, 0.4          # Ausgabe in Hz, Stille zwischen zwei Sätzen in s
LEVEL, PEAK = 0.085, 0.84       # Lautheit (Effektivwert der gesprochenen Stellen) und höchste Spitze


def caption(t):
    return re.sub(r'\{([^~]*)~[^}]*\}', r'\1', t).replace('|', '')


def spoken(t):
    return re.sub(r'\{[^~]*~([^}]*)\}', r'\1', t).replace('|', ',')


NUM = {'100': 'hundert', '1': 'ein', '2': 'zwei', '3': 'drei', '5': 'fünf', '10': 'zehn', '6': 'sechs'}


def plain(t):
    t = re.sub(r'\d+', lambda m: NUM.get(m.group(0), m.group(0)), t.lower())
    return re.sub(r'[^a-zäöüß]', '', t).replace('ß', 'ss')


def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def load():
    d = str(MODELS / 'sherpa-onnx-supertonic-3-tts-int8-2026-05-11') + '/'
    tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(
        duration_predictor=d + 'duration_predictor.int8.onnx', text_encoder=d + 'text_encoder.int8.onnx',
        vector_estimator=d + 'vector_estimator.int8.onnx', vocoder=d + 'vocoder.int8.onnx', tts_json=d + 'tts.json',
        unicode_indexer=d + 'unicode_indexer.bin', voice_style=d + 'voice.bin'), num_threads=2)))
    d = str(MODELS / 'sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8') + '/'
    asr = so.OfflineRecognizer.from_transducer(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', joiner=d + 'joiner.int8.onnx',
                                               tokens=d + 'tokens.txt', num_threads=2, model_type='nemo_transducer')
    return tts, asr


def trim(x, sr):
    n = int(sr * .02)
    e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)])
    on = np.where(e > max(.004, e.max() * .02))[0]
    a, b = max(0, on[0] * n - int(sr * .04)), min(len(x), (on[-1] + 1) * n + int(sr * .16))
    x = x[a:b].copy()
    k = int(sr * .02)
    x[:k] *= np.linspace(0, 1, k)
    k = int(sr * .1)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def level(x, sr):
    n = int(sr * .03)
    e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)])
    rms = np.sqrt((e[e > e.max() * .15] ** 2).mean())
    g = LEVEL / rms
    y = x * g
    # Spitzen weich begrenzen statt den ganzen Satz leiser zu machen
    over = np.abs(y) > PEAK * .8
    y[over] = np.sign(y[over]) * (PEAK * .8 + PEAK * .2 * np.tanh((np.abs(y[over]) - PEAK * .8) / (PEAK * .2)))
    return y


def calm(x, sr):
    """Verlängert die Pausen zwischen den Sätzen einer Ansage, das klingt ruhiger als nur langsam zu sprechen."""
    n = int(sr * .01)
    quiet = [np.sqrt((x[i:i + n] ** 2).mean()) < .008 for i in range(0, len(x) - n, n)]
    out, last, i = [], 0, 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if .28 <= (j - i) * .01 < BREATH and i > 20 and j < len(quiet) - 20:
            mid = (i + j) // 2 * n
            out += [x[last:mid], np.zeros(int(sr * BREATH) - (j - i) * n)]
            last = mid
        i = max(j, i + 1)
    return np.concatenate(out + [x[last:]])


def speak(models, text):
    key = hashlib.sha1(f'{text}|{SID}|{SPEED}|{STEPS}'.encode()).hexdigest()[:16]
    wav, log = TMP / f'{key}.wav', TMP / f'{key}.json'
    if wav.exists() and log.exists():
        return sf.read(wav)[0], json.loads(log.read_text())
    if not models:
        models.extend(load())
    tts, asr = models
    best = None
    for _ in range(TRIES):
        g = so.GenerationConfig()
        g.sid, g.speed, g.num_steps, g.extra = SID, SPEED, STEPS, {'lang': 'de'}
        r = tts.generate(text, g)
        x, sr = np.array(r.samples), r.sample_rate
        s = asr.create_stream()
        s.accept_waveform(sr, x.astype(np.float32))
        asr.decode_stream(s)
        heard = s.result.text
        err = distance(plain(text), plain(heard)) / len(plain(text))
        rate = len(x) / sr / len(text)
        if best is None or err < best[0] - 1e-9:
            best = (err, x, sr, heard, rate)
        if err == 0:
            break
    err, x, sr, heard, _ = best
    x = level(trim(x, sr), sr)
    sf.write(wav, x, sr)
    info = dict(text=text, heard=heard, err=round(err, 3), sr=sr)
    log.write_text(json.dumps(info, ensure_ascii=False))
    return x, info


def main():
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    models, table, bad = [], {}, []

    def pack(name, clips):
        """clips: [(Schlüssel, Text)] -> eine MP3-Datei, dazu Anfang und Dauer jedes Satzes"""
        parts, pos, at = [], 0, {}
        for key, t in clips:
            x, info = speak(models, spoken(t))
            if info['err'] > .03:
                bad.append((name, key, info))
            sr = info['sr']
            x = calm(x, sr)
            lead = np.zeros(int(sr * GAP))
            parts += [lead, x]
            pos += len(lead)
            at[key] = [round(pos / sr, 2), round(len(x) / sr, 2), caption(t)]
            pos += len(x)
        parts.append(np.zeros(int(sr * GAP)))
        with tempfile.NamedTemporaryFile(suffix='.wav') as f:
            sf.write(f.name, np.concatenate(parts), sr)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-ac', '1', '-ar', str(RATE), '-c:a', 'libmp3lame', '-b:a', '56k',
                            '-map_metadata', '-1', '-fflags', '+bitexact', str(OUT / f'{name}.mp3')], check=True)
        print(name, round(pos / sr, 1), 's', (OUT / f'{name}.mp3').stat().st_size // 1024, 'kB', flush=True)
        return at, hashlib.sha1((OUT / f'{name}.mp3').read_bytes()).hexdigest()[:8]

    at, v = pack('allgemein', list(texte.G.items()))
    table['allgemein'] = dict(v=v, c=at)
    for id, u in texte.U.items():
        clips = [('in', f"{u['name']}. {u['setup']}")] + [(f'h{i}', h) for i, h in enumerate(u['hints'])]
        if 'side' in u:
            clips.append(('side', u['side']))
        at, v = pack(id, clips)
        row = dict(v=v, pos=u['pos'], name=caption(u['name']), at=at['in'], h=[at[f'h{i}'] for i in range(len(u['hints']))])
        if 'side' in u:
            row.update(side=at['side'], a=u['a'], b=u['b'])
        if 'rev' in u:
            row['rev'] = u['rev']
        if 'sp' in u:
            row['sp'] = u['sp']
        table[id] = row
    (HERE / 'tabelle.json').write_text(json.dumps(table, ensure_ascii=False, indent=1), encoding='utf-8')
    for f in OUT.glob('*.mp3'):
        if f.stem not in table:
            f.unlink()
    print(sum(f.stat().st_size for f in OUT.glob('*.mp3')) // 1024, 'kB gesamt')
    for name, key, i in bad:
        print(f"prüfen: {name}/{key} {i['err']}\n   soll: {i['text']}\n   ist:  {i['heard']}")


if __name__ == '__main__':
    main()
