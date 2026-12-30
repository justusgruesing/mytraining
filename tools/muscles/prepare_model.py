"""Builds the muscle model of prototyp-muskeln.html from the anatomical data of BodyParts3D.

  python3 -I tools/muscles/prepare_model.py ATLAS_DIR STL_DIR

ATLAS_DIR  atlas.json and body-*.bin of https://github.com/ashemag/human-atlas (BodyParts3D 4.0)
STL_DIR    FMA13358.stl (latissimus dorsi) and FMA13377.stl (rectus abdominis) of
           https://github.com/Kevin-Mattheus-Moerman/BodyParts3D (BodyParts3D 3.0);
           both muscles are missing in version 4.0
Result     tools/muscles/model.txt (packed right half of the body, the page mirrors it)

Model data: BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution 4.0 International.
The copy of version 3.0 still names the earlier licence CC BY-SA 2.1 Japan for its two muscles; see README.md.
Needs numpy, scipy, scikit-image, trimesh, embreex, fast-simplification.
"""
import base64, json, pathlib, re, sys, zlib
import numpy as np, trimesh, fast_simplification
from scipy import ndimage as ndi
from skimage import measure
from trimesh.ray.ray_pyembree import RayMeshIntersector

ATLAS, STL = map(pathlib.Path, sys.argv[1:3])
OUT = pathlib.Path(__file__).resolve().parent / 'model.txt'
SHARE = .8                                  # how much of the original triangles a muscle keeps

# the 16 muscle groups of the app, in the order of the group numbers 1 to 16; 0 is not counted
GROUPS = ['traps', 'delts', 'chest', 'biceps', 'triceps', 'forearms', 'abs', 'obliques', 'lats', 'upperback', 'erectors', 'glutes', 'quads', 'hamstrings', 'adductors', 'calves']
# atlas name (right side) -> group and German name
MUSCLES = [
    ('traps', 'descending part of right trapezius', 'Trapezmuskel, oberer Teil'),
    ('upperback', 'transverse part of right trapezius', 'Trapezmuskel, mittlerer Teil'),
    ('upperback', 'ascending part of right trapezius', 'Trapezmuskel, unterer Teil'),
    ('upperback', 'right rhomboid major', 'großer Rautenmuskel'), ('upperback', 'right rhomboid minor', 'kleiner Rautenmuskel'),
    ('upperback', 'right infraspinatus muscle', 'Untergrätenmuskel'), ('upperback', 'right teres major', 'großer Rundmuskel'), ('upperback', 'right teres minor', 'kleiner Rundmuskel'),
    ('delts', 'clavicular part of right deltoid', 'vordere Schulter'), ('delts', 'acromial part of right deltoid', 'seitliche Schulter'), ('delts', 'spinal part of right deltoid', 'hintere Schulter'),
    ('chest', 'clavicular part of right pectoralis major', 'großer Brustmuskel, oberer Teil'), ('chest', 'sternocostal part of right pectoralis major', 'großer Brustmuskel, mittlerer Teil'), ('chest', 'abdominal part of right pectoralis major', 'großer Brustmuskel, unterer Teil'),
    ('biceps', 'long head of right biceps brachii', 'Bizeps, langer Kopf'), ('biceps', 'short head of right biceps brachii', 'Bizeps, kurzer Kopf'), ('biceps', 'right brachialis', 'Armbeuger (Brachialis)'), ('biceps', 'right coracobrachialis', 'Hakenarmmuskel'),
    ('triceps', 'long head of right triceps brachii', 'Trizeps, langer Kopf'), ('triceps', 'lateral head of right triceps brachii', 'Trizeps, äußerer Kopf'), ('triceps', 'medial head of right triceps brachii', 'Trizeps, innerer Kopf'), ('triceps', 'right anconeus', 'Knorrenmuskel'),
    ('forearms', 'right brachioradialis', 'Oberarmspeichenmuskel'),
    ('forearms', r'(humeral|ulnar) head of right pronator teres|right pronator quadratus|right supinator', 'Unterarmdreher'),
    ('forearms', r'right flexor (carpi radialis|digitorum superficialis|digitorum profundus|pollicis longus)|(humeral|ulnar) head of right flexor carpi ulnaris|right palmaris longus', 'Hand- und Fingerbeuger'),
    ('forearms', r'right extensor (carpi radialis longus|carpi radialis brevis|carpi ulnaris|digitorum|digiti minimi|indicis|pollicis longus|pollicis brevis)|right abductor pollicis longus', 'Hand- und Fingerstrecker'),
    ('abs', 'right rectus abdominis', 'gerader Bauchmuskel'), ('obliques', 'right external oblique', 'äußerer schräger Bauchmuskel'), ('lats', 'right latissimus dorsi', 'breiter Rückenmuskel'),
    ('erectors', r'right iliocostalis (lumborum|thoracis)|right longissimus thoracis|right spinalis thoracis|right semispinalis thoracis', 'Rückenstrecker'),
    ('glutes', 'right gluteus maximus', 'großer Gesäßmuskel'), ('glutes', 'right gluteus medius', 'mittlerer Gesäßmuskel'), ('glutes', 'right gluteus minimus', 'kleiner Gesäßmuskel'),
    ('quads', 'right rectus femoris', 'gerader Oberschenkelmuskel'), ('quads', 'right vastus lateralis', 'äußerer Oberschenkelmuskel'), ('quads', 'right vastus medialis', 'innerer Oberschenkelmuskel'), ('quads', 'right vastus intermedius', 'mittlerer Oberschenkelmuskel'), ('quads', 'right sartorius', 'Schneidermuskel'),
    ('hamstrings', r'(long|short) head of right biceps femoris', 'Beinbizeps'), ('hamstrings', 'right semitendinosus', 'Halbsehnenmuskel'), ('hamstrings', 'right semimembranosus', 'Plattsehnenmuskel'),
    ('adductors', r'right adductor (longus|brevis|magnus|minimus)', 'Schenkelanzieher'), ('adductors', 'right gracilis', 'Schlankmuskel'), ('adductors', 'right pectineus', 'Kammmuskel'),
    ('calves', r'(medial|lateral) head of right gastrocnemius', 'Zwillingswadenmuskel'), ('calves', 'right soleus', 'Schollenmuskel'), ('calves', 'right plantaris', 'Sohlenspanner'),
]
# muscles, bones and tendons that would only cost space or cover a muscle that should be seen
SKIP = re.compile(r'\bleft\b|rectus$|palpebr|arytenoid|cricoid|vocalis|uvul|palati|papill|ventricle|diaphragm|sphincter|coccyg|pubo|perineal|glossus|hyoid|platysma|superior oblique$|inferior oblique$|innermost|internal intercostal|of eye|tooth|incisor|molar|canine|gingiva|obturator|transversus thoracis|intertransver|interspinal|rotator|epiglott|pharyn|conus elasticus|corniculate|iliotibial|tensor fasc|serratus posterior|splenius cervicis|intervertebral', re.I)

atlas = json.loads((ATLAS / 'atlas.json').read_text()); chunks = {}
def part(p):
    b = chunks.setdefault(p['chunk'], None) or (ATLAS / f"body-{p['chunk']}.bin").read_bytes(); chunks[p['chunk']] = b
    return np.frombuffer(b, '<f4', p['vertexCount']*3, p['positions']).reshape(-1, 3).astype(float), np.frombuffer(b, '<u4', p['indexCount'], p['indices']).reshape(-1, 3).astype(np.int64)
def stl(fma):
    """version 3.0 in the space of version 4.0: axes swapped, millimetres to metres, scale and offset fitted on 18 parts that both versions have"""
    b = (STL / f'FMA{fma}.stl').read_bytes(); n = int.from_bytes(b[80:84], 'little')
    a = np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), count=n, offset=84)['v'].reshape(-1, 3).astype(float)
    v, i = np.unique(np.round(a, 4), axis=0, return_inverse=True); f = i.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)/1000*[1.0117, .9822, .9899] + [-.0005, .0843, -.1], f
def fewer(v, f, n):
    if len(f) <= n: return v, f
    v, f = fast_simplification.simplify(v.astype('f4'), f.astype('i4'), target_count=int(n)); return v.astype(float), f.astype(np.int64)
def clip(v, f, s):
    """keep the part where the field s (one value per point) is not negative; triangles on the line are cut exactly"""
    s = np.where(np.abs(s) < 1e-6, 1e-6, s); V = list(map(tuple, v)); mem = {}; k = s[f] >= 0; n = k.sum(1); out = [tuple(t) for t in f[n == 3]]
    def mid(a, b):
        q = (min(a, b), max(a, b))
        if q not in mem: V.append(tuple(v[a] + (v[b] - v[a])*(s[a]/(s[a] - s[b])))); mem[q] = len(V) - 1
        return mem[q]
    e = (n == 1) | (n == 2)
    for t, kk in zip(f[e], k[e]):
        r = int(np.argmax(kk)) if kk.sum() == 1 else int(np.argmin(kk)); a, b, c = t[r], t[(r+1) % 3], t[(r+2) % 3]; p, q = mid(a, b), mid(a, c)
        out += [(a, p, q)] if kk.sum() == 1 else [(p, b, c), (p, c, q)]
    f = np.array(out, np.int64).reshape(-1, 3); u, i = np.unique(f, return_inverse=True); return np.array(V)[u], i.reshape(-1, 3)
half = lambda v, f: clip(v, f, .0004 - v[:, 0]) if v[:, 0].max() > .0006 else (v, f)

# ---------- 1. collect the parts of the right half ----------
names = ['']; group_of = [0]; parts = []        # parts: [number of the name, key, vertices, faces]
def add(key, v, f, n=6000):
    lab = next(((g, de) for g, rx, de in MUSCLES if re.fullmatch(rx, key)), None); i = 0
    if lab:
        if lab[1] not in names: names.append(lab[1]); group_of.append(GROUPS.index(lab[0]) + 1)
        i = names.index(lab[1])
    m = trimesh.Trimesh(v, f, process=False); m.merge_vertices(merge_tex=True, merge_norm=True); v, f = half(*fewer(np.asarray(m.vertices), np.asarray(m.faces), n)); parts.append([i, key, v, f])
seen = set()
for p in atlas['parts']:
    key = p['name'].strip().lower(); b = np.array(p['bounds']); m = b.mean(0)
    if p['system'] not in ('muscular', 'skeletal', 'connective') or SKIP.search(key) or b[0][0] > .0005: continue
    if not any(re.fullmatch(rx, key) for _, rx, _ in MUSCLES):
        if b[0][1] > 1.49 or b[1][1] < .075 or (b[1][1] < .88 and abs(m[0]) > .22): continue      # head, feet and hands come from the skin
        if 'vertebra' in key and 1.19 < m[1] < 1.42: continue                                       # would poke through the trapezius
    elif key in seen and 'right extensor' not in key and 'right flexor' not in key: continue
    seen.add(key); add(key, *part(p))
add('right latissimus dorsi', *stl(13358), 9000); add('right rectus abdominis', *stl(13377), 9000)
P = {p[1]: p for p in parts}
missing = [rx for _, rx, _ in MUSCLES if not any(re.fullmatch(rx, k) for k in P)]; assert not missing, missing

# ---------- 2. open the sheets of tendon that cover a trained muscle ----------
R = P['right rectus abdominis'][2]; ys = np.arange(.86, 1.31, .01)
edge = np.array([R[np.abs(R[:, 1] - y) < .012][:, 0].min() if (np.abs(R[:, 1] - y) < .012).any() else np.nan for y in ys]); ok = ~np.isnan(edge)
edge = ndi.gaussian_filter1d(np.interp(ys, ys[ok], edge[ok]), 3); edge = np.where(ys > 1.2, np.minimum(edge, 0) + np.clip((ys - 1.2)*.55, 0, .05), edge)
o = P['right external oblique']; v = o[2]; o[2], o[3] = clip(v, o[3], np.where(v[:, 2] < -.01, .05, np.interp(v[:, 1], ys, edge) + .004 - v[:, 0]))
l = P['right latissimus dorsi']; v = l[2]; l[2], l[3] = clip(v, l[3], -np.interp(v[:, 1], [.93, 1.02, 1.09, 1.17, 1.235, 1.3], [.078, .068, .05, .026, 0, -.03]) - v[:, 0])
a = P['abdominal part of right pectoralis major']; a[2], a[3] = clip(a[2], a[3], a[2][:, 1] - 1.228)

# ---------- 3. head, hands and feet from the skin ----------
sv, sf = part(next(p for p in atlas['parts'] if p['name'] == 'Skin')); x, y, z = sv.T
def skin(key, s, outermost=False):
    v, f = half(*clip(sv, sf, s))
    if outermost: c = min(trimesh.Trimesh(v, f, process=True).split(only_watertight=False), key=lambda c: c.vertices[:, 0].min()); v, f = np.asarray(c.vertices), np.asarray(c.faces)
    parts.append([0, key, v, f])
skin('head', y - (1.50 + (.055 - z)*.42)); skin('foot', .088 - y)
ax = np.array([-.42, -.9, .05]); ax /= np.linalg.norm(ax); skin('hand', np.where(x < -.15, (sv - [-.268, .872, -.02]) @ ax, -1), True)

# ---------- 4. an inner body, so that no gap between the muscles lets you look through the trunk ----------
h = .004; lo = np.array([-.36, -.02, -.17]); dim = np.array([int(.72/h), int(1.78/h), int(.36/h)]); occ = np.zeros(dim, bool)
for _, _, v, f in parts:
    t = v[f]
    for u in np.linspace(0, 1, 7):
        for w in np.linspace(0, 1 - u, max(2, int(7*(1 - u)))):
            q = t[:, 0]*(1 - u - w) + t[:, 1]*u + t[:, 2]*w
            for s in (1, -1): occ[tuple(np.clip(((q*[s, 1, 1] - lo)/h).astype(int), 0, dim - 1).T)] = True
d = ndi.distance_transform_edt(~occ)*h
def closing(r): c = d < r; c = np.stack([ndi.binary_fill_holes(c[:, j]) for j in range(c.shape[1])], 1); return ndi.distance_transform_edt(c)*h > r
X = np.abs(np.arange(dim[0])*h + lo[0])[:, None, None]; Y = (np.arange(dim[1])*h + lo[1])[None, :, None]
c = closing(.007) | (closing(.03) & (X < .13) & (Y > .875) & (Y < 1.02)); c &= (X < .2 - .07*np.clip((Y - 1.3)/.1, 0, 1)) & (Y > .86) & (Y < 1.5)
field = ndi.gaussian_filter(np.where(c, ndi.distance_transform_edt(c)*h, -ndi.distance_transform_edt(~c)*h), 1.6) - .011
def surface(key, field, n):
    v, f, _, _ = measure.marching_cubes(field, 0); m = trimesh.util.concatenate([q for q in trimesh.Trimesh(v*h + lo + h/2, f[:, ::-1]).split(only_watertight=False) if q.area > .01])
    parts.append([0, key, *half(*fewer(np.asarray(m.vertices), np.asarray(m.faces), n))])
surface('core', field, 16000)
# the skin of the head is open at the eyes and at the neck: a second, slightly smaller head closes it from within
occ = np.zeros(dim, bool); v = sv[sf]
for u in np.linspace(0, 1, 9):
    for w in np.linspace(0, 1 - u, max(2, int(9*(1 - u)))): occ[tuple(np.clip(((v[:, 0]*(1 - u - w) + v[:, 1]*u + v[:, 2]*w - lo)/h).astype(int), 0, dim - 1).T)] = True
d = ndi.distance_transform_edt(~occ)*h; c = d < .010; c = np.stack([ndi.binary_fill_holes(c[:, j]) for j in range(c.shape[1])], 1); c = ndi.distance_transform_edt(c)*h > .010
Zc = (np.arange(dim[2])*h + lo[2])[None, None, :]; c &= Y > 1.50 + (.055 - Zc)*.42 + .002
surface('head core', ndi.gaussian_filter(np.where(c, ndi.distance_transform_edt(c)*h, -ndi.distance_transform_edt(~c)*h), 1) - .0035, 9000)

# ---------- 5. fewer triangles, smooth normals, drop what nobody can see, soft shadows ----------
def directions(n, a=-1, b=1): i = np.arange(n) + .5; y = a + (b - a)*i/n; t = np.pi*(1 + 5**.5)*i; r = np.sqrt(1 - y*y); return np.stack([r*np.cos(t), y, r*np.sin(t)], 1)
S = []
for i, key, v, f in parts:
    v, f = fewer(v, f, {'head':5200, 'hand':3400, 'foot':2400, 'core':3000, 'head core':2400}.get(key, max(80, SHARE*len(f))))
    m = trimesh.Trimesh(v, f, process=True); m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); v, f = np.asarray(m.vertices), np.asarray(m.faces)
    a = v[f]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); N = np.zeros_like(v)
    for k in range(3): np.add.at(N, f[:, k], fn)
    N[np.abs(v[:, 0]) < .0008, 0] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; S.append((i, key, v, f, N))      # no seam in the middle of the body
V = []; F = []; k = 0
for _, _, v, f, _ in S:
    for s in (1, -1): V.append(v*[s, 1, 1]); F.append((f if s == 1 else f[:, ::-1]) + k); k += len(v)
scene = RayMeshIntersector(trimesh.Trimesh(np.vstack(V), np.vstack(F), process=False)); views = directions(110, -.42, .75); sky = directions(200); out = []
for i, key, v, f, N in S:
    a = v[f]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; vis = np.zeros(len(f), bool)
    for w in ((1/3, 1/3, 1/3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
        q = np.tensordot(np.array(w), a, axes=(0, 1))
        for d in views:
            j = np.where((fn @ d > .03) & ~vis)[0]
            if len(j): vis[j] |= ~scene.intersects_any(q[j] + fn[j]*2e-4 + d*2e-4, np.tile(d, (len(j), 1)))
    f = f[vis]
    if len(f) < 4: continue
    u, ix = np.unique(f, return_inverse=True); v = v[u]; N = N[u]; f = ix.reshape(-1, 3); acc = np.zeros(len(v)); tot = np.zeros(len(v))
    for d in sky:
        c = N @ d; j = np.where(c > .05)[0]
        if len(j): acc[j] += c[j]*~scene.intersects_any(v[j] + N[j]*.0016, np.tile(d, (len(j), 1))); tot[j] += c[j]
    ao = acc/np.maximum(tot, 1e-6); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = ao.copy(); c = np.ones(len(v))
    for p, q in ((0, 1), (1, 0)): np.add.at(s, e[:, p], ao[e[:, q]]); np.add.at(c, e[:, p], 1)
    out.append((i, key, v, f, N, s/c))

# ---------- 6. pack: whole numbers, differences to the previous value, deflate, base64 ----------
def ordered(f, n):
    """points in the order of their first use, triangles by neighbourhood: makes the differences small"""
    nb = [[] for _ in range(n)]
    for t, tri in enumerate(f):
        for p in tri: nb[p].append(t)
    done = np.zeros(len(f), bool); res = []
    for s in range(len(f)):
        if done[s]: continue
        st = [s]; done[s] = True
        while st:
            t = st.pop(); res.append(t)
            for p in f[t][::-1]:
                for q in nb[p]:
                    if not done[q]: done[q] = True; st.append(q)
    f = f[res]; u, first = np.unique(f.ravel(), return_index=True); order = u[np.argsort(first)]; inv = np.empty(n, int); inv[order] = np.arange(n); return inv[f], order
pos = []; nor = []; aos = []; pid = []; idx = []; k = 0
for i, key, v, f, N, ao in out:
    f, o = ordered(f, len(v)); pos.append(v[o]); nor.append(N[o]); aos.append(ao[o]); pid += [i]*len(v); idx.append(f + k); k += len(v)
pos = np.vstack(pos); nor = np.vstack(nor); aos = np.concatenate(aos); idx = np.vstack(idx); assert k < 65536, k
Q = 18000                                        # steps per metre; 1.72 m must stay below 32768
assert np.abs(pos).max()*Q < 32767
nor[np.abs(nor).sum(1) < 1e-6] = [0, 1, 0]        # a few points where the normals of the neighbours cancel out
q = np.round(pos*Q).astype(int); s = np.abs(nor).sum(1, keepdims=True); u = nor/s; oct_ = np.where(u[:, 1:2] >= 0, u[:, [0, 2]], (1 - np.abs(u[:, [2, 0]]))*np.where(u[:, [0, 2]] >= 0, 1, -1)); oct_ = np.round(oct_*127).astype(int)
zig = lambda a: np.where(a >= 0, 2*a, -2*a - 1)
def varint(a):
    r = bytearray()
    for n in a.tolist():
        while n > 127: r.append(n & 127 | 128); n >>= 7
        r.append(n)
    return bytes(r)
delta = lambda a: zig(np.diff(a, prepend=0))
hi = np.maximum.accumulate(np.r_[-1, idx.ravel()])[:-1]
raw = b''.join([varint(delta(q[:, c])) for c in range(3)] + [varint(delta(oct_[:, c])) for c in range(2)] + [varint(delta(np.round(aos*255).astype(int))), varint(delta(np.array(pid))), varint(hi + 1 - idx.ravel())])
c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush()
OUT.write_text(json.dumps({'n':k, 't':len(idx), 'q':Q, 'names':names, 'groups':group_of, 'keys':GROUPS}, ensure_ascii=False) + '\n' + base64.b64encode(z).decode() + '\n')
print(f'{len(out)} parts, {len(idx)} triangles and {k} points in the half body, {len(raw)} bytes raw, {OUT.stat().st_size} bytes packed'); 
for g in range(17): print(['not counted', *GROUPS][g].ljust(12), sum(len(f) for i, _, _, f, _, _ in out if group_of[i] == g))
