"""Vertont tools/stimme/texte.py mit vier Stimmen und schreibt stimme/<Stimme>/*.mp3 sowie tools/stimme/tabelle.json.

Die Stimmen sind computererzeugt: Supertonic 3, gerechnet mit sherpa-onnx, ohne Netz.
Jeder Satz wird bis zu viermal gesprochen. gehoer.py schreibt Buchstabe für Buchstabe mit, was zu hören ist, und merkt, wo die Stimme mitten im
Satz stockt. Es bleibt die Fassung, die am saubersten und flüssigsten klingt, bei den energiegeladenen Stimmen auch die lebhafteste.
Kleine Stockungen werden beim Packen herausgeschnitten, Pausen gibt es nur an Satzzeichen.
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
# breath so lang ist die Pause zwischen zwei Sätzen einer Ansage, comma höchstens die Pause an einem Komma, in s
# live: von mindestens zwei Fassungen die mit der lebhafteren Sprachmelodie nehmen
# sid 10 ist aus zwei Stimmen gerechnet: M1, noch etwas weiter weg von der ruhigen M5, das klingt wacher (MIX)
VOICES = {
 'rw': dict(sid=4, speed=.82, steps=14, breath=.7, comma=.32),
 'rm': dict(sid=9, speed=.86, steps=10, breath=.7, comma=.32),
 'ew': dict(sid=1, speed=1.05, steps=8, breath=.4, comma=.2, live=True),
 'em': dict(sid=10, speed=1.05, steps=8, breath=.4, comma=.2, live=True),
}
MIX = [(5, 9, .15)]             # (Stimme, Gegenstück, wie weit davon weg)
TRIES = int(os.environ.get('VERSUCHE', 4))   # so oft wird ein Satz höchstens gesprochen
GOOD, HALT = .7, .15            # so weit darf ein Wort höchstens abweichen; ab dieser Länge ist eine Pause ohne Satzzeichen ein Stocken, in s
RATE, GAP = 32000, 0.4          # Ausgabe in Hz, Stille zwischen zwei Sätzen in s
LEVEL, PEAK = 0.085, 0.84       # Lautheit (Effektivwert der gesprochenen Stellen) und höchste Spitze


def caption(t):
    return re.sub(r'\{([^~]*)~[^}]*\}', r'\1', t)


def spoken(t, voice):
    """so bekommt es das Sprachmodell: schwierige Wörter lautgetreu geschrieben"""
    t, own = re.sub(r'\{[^~]*~([^}]*)\}', r'\1', t), texte.LAUT_JE.get(voice, {})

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
    out['zirkel'] = list({**texte.ZG, **(texte.ZGE if voice[0] == 'e' else {})}.items())
    for id, u in {**texte.U, **texte.Z}.items():
        out[id] = [('in', f"{u['name']}. {u['setup']}")] + ([('n', f"{u['name']}.")] if id in texte.Z else []) + [(f'h{i}', h) for i, h in enumerate(u['hints'])] + ([('side', u['side'])] if 'side' in u else [])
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


def silences(x, sr):
    n = int(sr * .01)
    quiet = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) < .012
    out, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j > i and i and j < len(quiet):
            out.append((i * .01, j * .01))
        i = max(j, i + 1)
    return out


def breaks(x, sr, gaps):
    """jede Stille zwischen zwei Wörtern: [(von, bis, Satzzeichen)]; ein Satzzeichen gehört nur zur längsten Stille an seiner Stelle"""
    out, top = [], {}
    for a, b in silences(x, sr):
        size, at = max(((min(b, q + .08) - max(a, p - .08), i) for i, (p, q, _) in enumerate(gaps)), default=(0, 0))
        if size > 0:
            if at not in top or b - a > out[top[at]][1] - out[top[at]][0]:
                top[at] = len(out)
            out.append((a, b, at))
    return [(a, b, gaps[at][2] if top[at] == i else '') for i, (a, b, at) in enumerate(out)]


def fluent(x, sr, gaps, v):
    """macht aus den Pausen einen gleichmäßigen Fluss: am Satzende so lang wie breath, am Komma höchstens comma, sonst keine"""
    out, last = [], 0
    for a, b, mark in breaks(x, sr, gaps):
        d = b - a
        want = max(v['breath'], min(d, v['breath'] + .1)) if mark == '.' and d > .1 else min(d, v['comma']) if mark == ',' else min(d, .07)
        cut, mid = want - d, int((a + b) / 2 * sr)
        if cut > .005:
            out += [x[last:mid], np.zeros(int(cut * sr))]
            last = mid
        elif cut < -.005:
            out.append(x[last:mid - int(-cut * sr / 2)])
            last = mid + int(-cut * sr / 2)
    return np.concatenate(out + [x[last:]])


def melody(x, sr):
    """wie weit die Stimme auf und ab geht, in Halbtönen (ohne die äußersten 10 %)"""
    q = max(1, sr // 11000)
    y, r, out = x[::q], sr / q, []
    w = int(r * .04)
    for i in range(0, len(y) - w, w // 2):
        z = y[i:i + w] - y[i:i + w].mean()
        if np.sqrt((z ** 2).mean()) < .03:
            continue
        c = np.correlate(z, z, 'full')[w - 1:]
        k = int(r / 420) + c[int(r / 420):int(r / 70)].argmax()
        if c[k] > .5 * c[0]:
            out.append(12 * np.log2(r / k))
    return float(np.subtract(*np.percentile(out, [90, 10]))) if len(out) > 8 else 0.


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
            unicode_indexer=d + 'unicode_indexer.bin', voice_style=self.styles(d + 'voice.bin')), num_threads=1)))
        self.ear = gehoer.Ohr(MODELS)

    @staticmethod
    def styles(file):
        """die zehn Stimmen des Modells und dahinter die gerechneten aus MIX"""
        raw = pathlib.Path(file).read_bytes()
        head, x = np.frombuffer(raw[:48], np.int64).copy(), np.frombuffer(raw[48:], np.float32)
        a, b = x[:10 * 12800].reshape(10, 12800), x[10 * 12800:].reshape(10, 128)
        a = np.vstack([a] + [a[i:i + 1] + k * (a[i:i + 1] - a[j:j + 1]) for i, j, k in MIX])
        b = np.vstack([b] + [b[i:i + 1] for i, *_ in MIX])
        head[0] = head[3] = len(a)
        out = TMP / 'stimmen.bin'
        out.write_bytes(head.tobytes() + a.astype(np.float32).tobytes() + b.astype(np.float32).tobytes())
        return str(out)

    def judge(self, x, sr, ref, text, live, n):
        """x ist geschnitten und auf gleiche Lautheit gebracht"""
        heard = self.ear(x, sr)
        w, gaps = gehoer.words(ref, heard), gehoer.flow(ref, heard, self.ear.when)
        halt = round(sum(b - a - .1 for a, b, m in breaks(x, sr, gaps) if not m and b - a >= HALT), 2)
        info = dict(text=text, ref=ref, heard=heard, sum=round(sum(c for *_, c in w), 2), worst=max(c for *_, c in w), gaps=gaps, halt=halt, sr=sr, tries=n)
        info['score'] = round(info['sum'] + 5 * halt - (.15 * melody(x, sr) if live else 0), 2)
        return info

    def speak(self, voice, raw):
        """spricht einen Satz, wenn es ihn noch nicht sauber und flüssig gibt"""
        text, ref, v = spoken(raw, voice), caption(raw), VOICES[voice]
        wav, log = where(voice, text)
        best, live = None, v.get('live', False)
        if wav.exists() and log.exists():
            best = json.loads(log.read_text())
            if 'gaps' not in best:                     # Aufnahme von früher: erst einmal anhören
                best = self.judge(*sf.read(wav), ref, text, live, 1)
                log.write_text(json.dumps(best, ensure_ascii=False))
            cost = [c for *_, c in gehoer.words(ref, best['heard'])]      # der Maßstab kann sich seitdem geändert haben
            best = {**best, 'sum': round(sum(cost), 2), 'worst': max(cost)}
        n = best['tries'] if best else 0
        while n < (TRIES if not best or best['worst'] > GOOD or best['halt'] else min(TRIES, 2) if live else 0):
            g = self.so.GenerationConfig()
            g.sid, g.speed, g.num_steps, g.extra = v['sid'], v['speed'], v['steps'], {'lang': 'de'}
            r = self.tts.generate(text, g)
            sr, n = r.sample_rate, n + 1
            x = level(trim(np.array(r.samples), sr), sr)
            info = self.judge(x, sr, ref, text, live, n)
            if best is None or (info['worst'] > GOOD, info['score']) < (best['worst'] > GOOD, best['score']):
                sf.write(wav, x, sr)
                best = info
            best['tries'] = n
            log.write_text(json.dumps(best, ensure_ascii=False))
        return best


def record(voice):
    s, all_, bad, halt = Sprecher(), [(f, k, t) for f, c in clips(voice).items() for k, t in c], 0, 0
    for i, (f, k, t) in enumerate(all_):
        info = s.speak(voice, t)
        bad += info['worst'] > GOOD
        halt += info['halt'] > 0
        print(f"{voice} {i + 1}/{len(all_)} {f}/{k} {info['sum']} Versuche {info['tries']}, bisher unsauber {bad}, stockend {halt}", flush=True)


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


def words_only():
    """alle Texte für die Tabelle, ohne Zeiten"""
    texts = {'allgemein': {k: caption(t) for k, t in texte.G.items()}, 'energisch': {k: caption(t) for k, t in texte.GE.items()}}
    texts.update(zirkel={k: caption(t) for k, t in texte.ZG.items()}, zirkel_e={k: caption(t) for k, t in texte.ZGE.items()})
    for id, u in {**texte.U, **texte.Z}.items():
        row = dict(pos=u['pos'], name=caption(u['name']), setup=caption(u['setup']), h=[caption(h) for h in u['hints']])
        if 'side' in u:
            row.update(side=caption(u['side']), a=u['a'], b=u['b'])
        row.update({k: u[k] for k in ('rev', 'sp', 'two') if k in u}, **({'z': 1} if id in texte.Z else {}))
        texts[id] = row
    return texts


def pack():
    """aus den Sätzen je Übung eine MP3-Datei machen; die Tabelle sagt, wo jeder Satz anfängt und wie lang er ist"""
    texts = words_only()
    times = {}
    for voice, v in VOICES.items():
        (OUT / voice).mkdir(parents=True, exist_ok=True)
        times[voice], total = {}, 0
        for name, c in clips(voice).items():
            parts, pos, at = [], 0, []
            for _, t in c:
                wav, log = where(voice, spoken(t, voice))
                x, sr = sf.read(wav)
                x, lead = fluent(x, sr, json.loads(log.read_text())['gaps'], v), np.zeros(int(sr * GAP))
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
