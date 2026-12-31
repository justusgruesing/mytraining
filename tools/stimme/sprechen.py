"""Vertont tools/stimme/texte.py mit vier Stimmen und schreibt stimme/<Stimme>/*.mp3 sowie tools/stimme/tabelle.json.

Die Stimmen sind computererzeugt: Supertonic 3, gerechnet mit sherpa-onnx, ohne Netz.
Jeder Satz wird bis zu dreimal gesprochen. gehoer.py schreibt Buchstabe für Buchstabe mit, was zu hören ist, und die sauberste Fassung bleibt.
Wörter, die das Modell immer falsch ausspricht, stehen mit einer lautgetreuen Schreibweise in LAUT und LAUT_JE (texte.py).

Einmalig nötig:
  pip install sherpa-onnx onnxruntime soundfile numpy scipy
  aus den Releases von github.com/k2-fsa/sherpa-onnx laden und entpacken:
    tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2
    asr-models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12.tar.bz2
  ffmpeg mit libmp3lame

Aufruf (im Ordner des Repositorys):
  python3 tools/stimme/sprechen.py ORDNER_MIT_DEN_MODELLEN ZWISCHENABLAGE sprechen rw    spricht alle Sätze einer Stimme (rw, rm, ew, em)
  python3 tools/stimme/sprechen.py ORDNER_MIT_DEN_MODELLEN ZWISCHENABLAGE liste [rw]     zeigt, welche Wörter nicht sauber klingen
  python3 tools/stimme/sprechen.py ORDNER_MIT_DEN_MODELLEN ZWISCHENABLAGE packen         schreibt die MP3-Dateien und die Tabelle
  python3 tools/build3d.py                                                               trägt die Tabelle in index.html ein
Fertige Sätze liegen in der Zwischenablage. Nach einer Textänderung wird nur der geänderte Satz neu gesprochen.
Mit VERSUCHE=1 davor wird jeder Satz nur einmal gesprochen, um erst einmal zu sehen, welche Wörter Mühe machen.
Zwei Stimmen lassen sich gleichzeitig sprechen, jede braucht einen Prozessorkern.
"""
import collections, hashlib, json, os, pathlib, re, subprocess, sys, tempfile

import numpy as np
import soundfile as sf

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import gehoer  # noqa: E402
import texte  # noqa: E402

MODELS = pathlib.Path(sys.argv[1])
TMP = pathlib.Path(sys.argv[2]) / 'stimme-clips'
OUT = ROOT / 'stimme'
# sid Nummer der Stimme in Supertonic (F1 bis F5 sind 0 bis 4, M1 bis M5 sind 5 bis 9), speed Sprechtempo, steps Rechenschritte,
# breath so lang ist die Pause zwischen zwei Sätzen einer Ansage mindestens, in s
VOICES = {
 'rw': dict(sid=4, speed=.82, steps=14, breath=.7),
 'rm': dict(sid=9, speed=.86, steps=10, breath=.7),
 'ew': dict(sid=1, speed=.95, steps=8, breath=.45),
 'em': dict(sid=5, speed=.95, steps=8, breath=.45),
}
TRIES = int(os.environ.get('VERSUCHE', 3))   # so oft wird ein Satz höchstens gesprochen
GOOD = .7                       # so weit darf ein Wort höchstens abweichen
RATE, GAP = 32000, 0.4          # Ausgabe in Hz, Stille zwischen zwei Sätzen in s
LEVEL, PEAK = 0.085, 0.84       # Lautheit (Effektivwert der gesprochenen Stellen) und höchste Spitze


def caption(t):
    return re.sub(r'\{([^~]*)~[^}]*\}', r'\1', t).replace('|', '')


def spoken(t, voice):
    """so bekommt es das Sprachmodell: Pausen als Komma, schwierige Wörter lautgetreu geschrieben"""
    t, own = re.sub(r'\{[^~]*~([^}]*)\}', r'\1', t).replace('|', ','), texte.LAUT_JE.get(voice, {})

    def swap(m):
        w = m[0]
        n = own.get(w.lower()) or texte.LAUT.get(w.lower())
        return w if not n else n[0].upper() + n[1:] if w[0].isupper() else n
    return re.sub(r'[A-Za-zÄÖÜäöüß]+', swap, t)


def general(voice):
    return {**texte.G, **(texte.GE if voice[0] == 'e' else {})}


def clips(voice):
    """alle Dateien einer Stimme: {Name: [(Schlüssel, Text)]}"""
    out = {'allgemein': list(general(voice).items()), 'probe': [('probe', texte.PROBE[voice])]}
    for id, u in texte.U.items():
        out[id] = [('in', f"{u['name']}. {u['setup']}")] + [(f'h{i}', h) for i, h in enumerate(u['hints'])] + ([('side', u['side'])] if 'side' in u else [])
    return out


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


def calm(x, sr, breath):
    """Verlängert die Pausen zwischen den Sätzen einer Ansage, das klingt ruhiger als nur langsam zu sprechen."""
    n = int(sr * .01)
    quiet = [np.sqrt((x[i:i + n] ** 2).mean()) < .008 for i in range(0, len(x) - n, n)]
    out, last, i = [], 0, 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if .28 <= (j - i) * .01 < breath and i > 20 and j < len(quiet) - 20:
            mid = (i + j) // 2 * n
            out += [x[last:mid], np.zeros(int(sr * breath) - (j - i) * n)]
            last = mid
        i = max(j, i + 1)
    return np.concatenate(out + [x[last:]])


def where(voice, text):
    v = VOICES[voice]
    key = hashlib.sha1(f"{text}|{v['sid']}|{v['speed']}|{v['steps']}".encode()).hexdigest()[:16]
    return TMP / f'{key}.wav', TMP / f'{key}.json'


class Sprecher:
    def __init__(self):
        import sherpa_onnx as so
        self.so = so
        d = str(MODELS / 'sherpa-onnx-supertonic-3-tts-int8-2026-05-11') + '/'
        self.tts = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=so.OfflineTtsSupertonicModelConfig(
            duration_predictor=d + 'duration_predictor.int8.onnx', text_encoder=d + 'text_encoder.int8.onnx',
            vector_estimator=d + 'vector_estimator.int8.onnx', vocoder=d + 'vocoder.int8.onnx', tts_json=d + 'tts.json',
            unicode_indexer=d + 'unicode_indexer.bin', voice_style=d + 'voice.bin'), num_threads=1)))
        self.ear = gehoer.Ohr(MODELS)

    def judge(self, x, sr, ref):
        heard = self.ear(x, sr)
        w = gehoer.words(ref, heard)
        return heard, round(sum(c for *_, c in w), 2), max(c for *_, c in w)

    def speak(self, voice, raw):
        """spricht einen Satz, wenn es ihn noch nicht sauber gibt"""
        text, ref, v = spoken(raw, voice), caption(raw), VOICES[voice]
        wav, log = where(voice, text)
        best = None
        if wav.exists() and log.exists():
            info = json.loads(log.read_text())
            if 'tries' not in info:                    # Aufnahme von früher: erst einmal anhören
                x, sr = sf.read(wav)
                heard, sum_, worst = self.judge(x, sr, ref)
                info = dict(text=text, ref=ref, heard=heard, sum=sum_, worst=worst, sr=sr, tries=1)
                log.write_text(json.dumps(info, ensure_ascii=False))
            cost = [c for *_, c in gehoer.words(ref, info['heard'])]      # der Maßstab kann sich seitdem geändert haben
            best = info = {**info, 'sum': round(sum(cost), 2), 'worst': max(cost)}
            if info['worst'] <= GOOD or info['tries'] >= TRIES:
                return info
        n = best['tries'] if best else 0
        while n < TRIES:
            g = self.so.GenerationConfig()
            g.sid, g.speed, g.num_steps, g.extra = v['sid'], v['speed'], v['steps'], {'lang': 'de'}
            r = self.tts.generate(text, g)
            x, sr, n = np.array(r.samples), r.sample_rate, n + 1
            heard, sum_, worst = self.judge(x, sr, ref)
            info = dict(text=text, ref=ref, heard=heard, sum=sum_, worst=worst, sr=sr, tries=n)
            if best is None or (worst > GOOD, sum_) < (best['worst'] > GOOD, best['sum']):
                sf.write(wav, level(trim(x, sr), sr), sr)
                best = info
            best['tries'] = n
            log.write_text(json.dumps(best, ensure_ascii=False))
            if best['worst'] <= GOOD:
                break
        return best


def record(voice):
    s, all_, bad = Sprecher(), [(f, k, t) for f, c in clips(voice).items() for k, t in c], 0
    for i, (f, k, t) in enumerate(all_):
        info = s.speak(voice, t)
        bad += info['worst'] > GOOD
        print(f"{voice} {i + 1}/{len(all_)} {f}/{k} {info['sum']} Versuche {info['tries']}, unsauber bisher {bad}", flush=True)


def report(voices):
    for voice in voices:
        words, seen, n = collections.defaultdict(list), 0, 0
        for f, c in clips(voice).items():
            for k, t in c:
                n += 1
                log = where(voice, spoken(t, voice))[1]
                info = json.loads(log.read_text()) if log.exists() else {}
                if 'heard' in info and 'tries' in info:
                    seen += 1
                    for w, g, cost in gehoer.words(caption(t), info['heard']):
                        words[w].append((cost, g, f'{f}/{k}'))
        print(f'== {voice}: {seen} von {n} Sätzen')
        rows = [(sum(c for c, *_ in l) / len(l), w, l) for w, l in words.items() if max(c for c, *_ in l) > GOOD]
        for mean, w, l in sorted(rows, key=lambda r: -r[0] * len(r[2])):
            hits = [x for x in l if x[0] > GOOD]
            print(f"{w:20} {len(hits)} von {len(l)}  " + '  '.join(f'{g or "-"} ({at})' for _, g, at in hits[:5]))


def pack():
    """aus den Sätzen je Übung eine MP3-Datei machen; die Tabelle sagt, wo jeder Satz anfängt und wie lang er ist"""
    texts = {'allgemein': {k: caption(t) for k, t in texte.G.items()}, 'energisch': {k: caption(t) for k, t in texte.GE.items()}}
    for id, u in texte.U.items():
        row = dict(pos=u['pos'], name=caption(u['name']), setup=caption(u['setup']), h=[caption(h) for h in u['hints']])
        if 'side' in u:
            row.update(side=caption(u['side']), a=u['a'], b=u['b'])
        row.update({k: u[k] for k in ('rev', 'sp') if k in u})
        texts[id] = row
    times = {}
    for voice, v in VOICES.items():
        (OUT / voice).mkdir(parents=True, exist_ok=True)
        times[voice], total = {}, 0
        for name, c in clips(voice).items():
            parts, pos, at = [], 0, []
            for _, t in c:
                x, sr = sf.read(where(voice, spoken(t, voice))[0])
                x, lead = calm(x, sr, v['breath']), np.zeros(int(sr * GAP))
                parts += [lead, x]
                pos += len(lead)
                at.append([round(pos / sr, 2), round(len(x) / sr, 2)])
                pos += len(x)
            parts.append(np.zeros(int(sr * GAP)))
            file = OUT / voice / f'{name}.mp3'
            with tempfile.NamedTemporaryFile(suffix='.wav') as f:
                sf.write(f.name, np.concatenate(parts), sr)
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-ac', '1', '-ar', str(RATE), '-c:a', 'libmp3lame', '-b:a', '56k',
                                '-map_metadata', '-1', '-fflags', '+bitexact', str(file)], check=True)
            times[voice][name] = [hashlib.sha1(file.read_bytes()).hexdigest()[:8], *at]
            total += pos / sr
        print(voice, round(total / 60, 1), 'min', sum(f.stat().st_size for f in (OUT / voice).glob('*.mp3')) // 1024, 'kB', flush=True)
    keep = {OUT / v / f'{n}.mp3' for v in times for n in times[v]}
    for f in OUT.rglob('*.mp3'):
        if f not in keep:
            f.unlink()
    (HERE / 'tabelle.json').write_text(json.dumps(dict(texte=texts, stimmen=times), ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    TMP.mkdir(parents=True, exist_ok=True)
    todo, rest = sys.argv[3], sys.argv[4:]
    if todo == 'sprechen':
        record(rest[0])
    elif todo == 'liste':
        report(rest or list(VOICES))
    elif todo == 'packen':
        pack()
