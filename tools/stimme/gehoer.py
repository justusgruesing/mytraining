"""Hört nach, wie ein Satz wirklich klingt.

Das Modell schreibt Buchstabe für Buchstabe mit, was es hört, und rät kaum nach Sinn: Aus einem zu kurz gesprochenen „Leg“ wird „leck“, aus
„schräg“ wird „schreck“. So fallen falsch ausgesprochene Wörter auf, die eine gewöhnliche Spracherkennung stillschweigend richtigstellt.
Zu jedem Buchstaben ist auch die Zeit bekannt. Daran sieht flow(), ob die Stimme mitten im Satz stockt.
"""
import re
from math import gcd

import numpy as np
import onnxruntime as ort
from scipy.signal import resample_poly

NAME = 'sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-int8-2025-11-12'
NUM = {'100': 'hundert', '1': 'ein', '2': 'zwei', '3': 'drei', '4': 'vier', '5': 'fünf', '10': 'zehn', '6': 'sechs'}
# so schreibt das Modell diese Wörter, wenn sie richtig klingen
KLANG = {'manschette': 'mannschätte', 'trainer': 'träner', 'trainerin': 'tränerin', 'teaser': 'tieser', 'taille': 'tallje', 'hältst': 'hälst',
         'wackelig': 'wackelich', 'umarmen': 'umahmen'}


class Ohr:
    def __init__(self, folder, threads=1):
        o = ort.SessionOptions()
        o.intra_op_num_threads = threads
        self.net = ort.InferenceSession(str(folder / NAME / 'model.int8.onnx'), o, providers=['CPUExecutionProvider'])
        self.tok = [line.rstrip('\n').rsplit(' ', 1)[0] for line in open(folder / NAME / 'tokens.txt', encoding='utf-8')]

    def __call__(self, x, sr):
        g = gcd(sr, 16000)
        y = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
        y = (y - y.mean()) / np.sqrt(y.var() + 1e-7)
        best, out, last = self.net.run(None, {'x': y[None]})[0][0].argmax(-1), [], -1
        step = len(y) / 16000 / max(1, len(best))
        self.when = []                                  # Zeit jedes Zeichens in s, passend zum zurückgegebenen Text
        for i, k in enumerate(best):
            if k != last and k > 3:
                out.append(self.tok[k])
                self.when += [i * step] * len(self.tok[k])
            last = k
        return ''.join(out)


def norm(t):
    t = re.sub(r'\d+', lambda m: NUM.get(m[0], m[0]), t.lower()).replace('daß', 'dass').replace('ph', 'f').replace('ß', 'ss')
    return re.sub(r'[^a-zäöü ]', '', t.replace('-', ' ')).split()


SAME = {frozenset(p): c for p, c in (('bp', .3), ('dt', .3), ('gk', .3), ('äe', .4), ('zc', .1), ('vf', .1), ('vw', .3), ('iy', .2), ('üy', .2), ('kc', .1), ('sz', .3), ('gc', .4), ('jy', .2))}


def swap(a, b):
    return 0 if a == b else SAME.get(frozenset((a, b)), 1)


def insert(h, j):
    """ein Buchstabe zu viel: ein verdoppelter Mitlaut nach einem Selbstlaut heißt, dass der Laut zu kurz war"""
    c, prev = h[j], h[j - 1] if j else ''
    if c == 'h' or c in 'aeiou' and c == prev:
        return .2
    # ein t nach einem Verschlusslaut am Wortende („legt“ für „leg“) ist nur das Lösen des Verschlusses
    return .8 if c == prev or c == 'k' and prev == 'c' else .2 if c == 't' and prev and prev in 'sdgbkpfhz' else 1


def drop(r, i):
    c = r[i]
    return .2 if c == 'h' or i and c == r[i - 1] or i + 1 < len(r) and c == r[i + 1] else .4 if c == 'e' else 1


def timed(heard, when):
    """die Zeiten zu den Buchstaben von ''.join(norm(heard))"""
    out, i, t = [], 0, heard.lower()
    while i < len(t):
        m = re.match(r'\d+', t[i:])
        if m:
            out += [when[i]] * len(re.sub('[^a-zäöü]', '', NUM.get(m[0], '')))
            i += len(m[0])
        elif t[i:i + 2] == 'ph':
            out.append(when[i])
            i += 2
        else:
            out += [when[i]] * (2 if t[i] == 'ß' else 1 if re.match('[a-zäöü]', t[i]) else 0)
            i += 1
    return out


def words(ref, heard):
    """[(Wort, was dafür gehört wurde, Abstand)]"""
    return align(ref, heard)[0]


def flow(ref, heard, when):
    """die Stellen zwischen zwei Wörtern: [(von, bis, Zeichen)], das Zeichen ist '.', ',' oder leer"""
    span, t, out, k = align(ref, heard)[1], timed(heard, when), [], 0
    marks = {}
    for token in ref.split():
        n = len(norm(token))
        k += n
        if n:
            marks[k - 1] = '.' if token[-1] in '.!?:' else ',' if token[-1] in ',;' else ''
    for i in range(len(span) - 1):
        a, b = span[i], span[i + 1]
        if a[1] > a[0] and b[1] > b[0] and b[1] <= len(t):
            out.append((round(t[a[1] - 1], 2), round(t[b[0]], 2), marks.get(i, '')))
    return out


def align(ref, heard):
    """([(Wort, was dafür gehört wurde, Abstand)], [(erster, letzter + 1 gehörter Buchstabe)])"""
    R, h = norm(ref), ''.join(norm(heard))
    soll = [KLANG.get(w, w) for w in R]
    r, own = ''.join(soll), [i for i, w in enumerate(soll) for _ in w]
    n, m = len(r), len(h)
    d = np.zeros((n + 1, m + 1))
    for i in range(1, n + 1):
        d[i, 0] = d[i - 1, 0] + drop(r, i - 1)
    for j in range(1, m + 1):
        d[0, j] = d[0, j - 1] + insert(h, j - 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + drop(r, i - 1), d[i, j - 1] + insert(h, j - 1), d[i - 1, j - 1] + swap(r[i - 1], h[j - 1]))
    got, cost, i, j = [''] * len(R), [0.] * len(R), n, m
    span = [[m, 0] for _ in R]
    while i or j:
        k = own[max(0, i - 1)]
        if i and j and abs(d[i, j] - d[i - 1, j - 1] - swap(r[i - 1], h[j - 1])) < 1e-9:
            got[k], cost[k] = h[j - 1] + got[k], cost[k] + swap(r[i - 1], h[j - 1])
            span[k] = [min(span[k][0], j - 1), max(span[k][1], j)]
            i, j = i - 1, j - 1
        elif j and abs(d[i, j] - d[i, j - 1] - insert(h, j - 1)) < 1e-9:
            got[k], cost[k] = h[j - 1] + got[k], cost[k] + insert(h, j - 1)
            span[k] = [min(span[k][0], j - 1), max(span[k][1], j)]
            j -= 1
        else:
            cost[k] += drop(r, i - 1)
            i -= 1
    return [(w, g, round(c, 2)) for w, g, c in zip(R, got, cost)], span
