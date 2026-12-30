"""Builds muskelmodell.bin, the 3D body of the tab Statistik, from the anatomical data of BodyParts3D.

  python3 -I tools/muscles/prepare_model.py ATLAS_DIR STL_DIR [CACHE]

ATLAS_DIR  atlas.json and body-*.bin of https://github.com/ashemag/human-atlas (BodyParts3D 4.0)
STL_DIR    FMA13358.stl (latissimus dorsi) and FMA13377.stl (rectus abdominis) of
           https://github.com/Kevin-Mattheus-Moerman/BodyParts3D (BodyParts3D 3.0);
           both muscles are missing in version 4.0
CACHE      optional file that keeps the slow part of step 3, handy while tuning the look; delete it after changing MUSCLES or SKIP
Result     muskelmodell.bin (packed right half of the body, the app mirrors it)

The anatomy only decides where each muscle group lies. What the app shows is one soft body surface around it,
with the 16 groups as smooth fields and a groove between them, like the flat muscle map of the app.

Model data: BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution 4.0 International.
The copy of version 3.0 still names the earlier licence CC BY-SA 2.1 Japan for its two muscles; see README.md.
Needs numpy, scipy, scikit-image, trimesh, embreex, fast-simplification.
"""
import json, pathlib, pickle, re, sys, zlib
import numpy as np, trimesh, fast_simplification
from scipy import ndimage as ndi, sparse
import scipy.sparse.csgraph
from scipy.spatial import cKDTree
from skimage import measure
from trimesh.ray.ray_pyembree import RayMeshIntersector

ATLAS, STL = map(pathlib.Path, sys.argv[1:3])
OUT = pathlib.Path(__file__).resolve().parents[2] / 'muskelmodell.bin'
FAT = .0020                                  # metres of soft cover over the muscles
SOFT = .0042                                 # how far the surface is smoothed
GROOVE = .0036                               # depth of the groove between two groups
ABS = np.array([1.045, 1.100, 1.158])        # heights of the lines between the rows of the straight abdominal muscle
ROUNDS = 60                                  # smoothing of the outlines
NEUTRAL = .0060                              # bones and tendons lose this much ground to the neighbouring muscles
TRIANGLES = 48000                            # of the half body
CACHE = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else None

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

# ---------- 3. where each group reaches the surface ----------
def directions(n, a=-1, b=1): i = np.arange(n) + .5; y = a + (b - a)*i/n; t = np.pi*(1 + 5**.5)*i; r = np.sqrt(1 - y*y); return np.stack([r*np.cos(t), y, r*np.sin(t)], 1)
def both(meshes):
    V = []; F = []; k = 0
    for v, f in meshes:
        for s in (1, -1): V.append(v*[s, 1, 1]); F.append((f if s == 1 else f[:, ::-1]) + k); k += len(v)
    return np.vstack(V), np.vstack(F)
def samples(v, f, step):
    """points spread over the triangles, at most step apart"""
    a = v[f]; n = np.ceil(np.linalg.norm(np.stack([a[:, 1] - a[:, 0], a[:, 2] - a[:, 0], a[:, 2] - a[:, 1]]), axis=2).max(0)/step).astype(int).clip(1, 60); out = []; src = []
    for m in np.unique(n):
        j = np.where(n == m)[0]
        for i in range(m + 1):
            for k in range(m + 1 - i): out.append(a[j, 0]*(1 - (i + k)/m) + a[j, 1]*(i/m) + a[j, 2]*(k/m)); src.append(j)
    return np.vstack(out), np.concatenate(src)
if CACHE and CACHE.exists() and pickle.loads(CACHE.read_bytes()).get('seen'): seen_pts, seen_grp = pickle.loads(CACHE.read_bytes())['seen']
else:
    scene = RayMeshIntersector(trimesh.Trimesh(*both([(v, f) for _, _, v, f in parts]), process=False)); views = directions(60, -.3, .5); seen_pts = []; seen_grp = []
    for i, key, v, f in parts:
        q, _ = samples(v, f, .004); vis = np.zeros(len(q), bool)
        for d in views:
            j = np.where(~vis)[0]
            if len(j): vis[j] |= ~scene.intersects_any(q[j] + d*.0012, np.tile(d, (len(j), 1)))
        seen_pts.append(q[vis]); seen_grp.append(np.full(vis.sum(), group_of[i]))
    seen_pts = np.vstack(seen_pts); seen_grp = np.concatenate(seen_grp)
    if CACHE: CACHE.write_bytes(pickle.dumps({'seen':(seen_pts, seen_grp)}))
# simplify: tendons below the knee and at the heel count as body, bones and tendons on trunk and thigh give way to the muscles around them
x, y, z = seen_pts.T; no = lambda g, low: (seen_grp == GROUPS.index(g) + 1) & (y < low); seen_grp = seen_grp.copy()
seen_grp[no('quads', .478) | no('hamstrings', .43) | no('adductors', .47) | no('calves', .205)] = 0
seen_grp[(seen_grp == 0) & (y > 1.14) & (y < 1.27) & (x > -.085) & (z > .02)] = GROUPS.index('abs') + 1
keep = ~((seen_grp == 0) & (y > .55) & (y < 1.405)); seen_pts = seen_pts[keep]; seen_grp = seen_grp[keep]

# ---------- 4. one soft surface around everything ----------
h = .0025; PAD = 24; lo = np.array([-.35, -.03, -.17]); dim = np.array([int(.35/h) + PAD, int(1.79/h), int(.35/h)])        # right half plus a strip beyond the middle
gx, gy, gz = [(np.arange(dim[k]) + .5)*h + lo[k] for k in range(3)]; X = gx[:, None, None]; Y = gy[None, :, None]; Z = gz[None, None, :]
def fill(meshes, close):
    """signed distance to the filled bodies: negative inside"""
    occ = np.zeros(dim, bool)
    for v, f in meshes:
        q, _ = samples(v, f, h*.8)
        for s in (1, -1): i = ((q*[s, 1, 1] - lo)/h).astype(int); i = i[((i >= 0) & (i < dim)).all(1)]; occ[tuple(i.T)] = True
    full = np.concatenate([occ, occ[2*(dim[0] - PAD) - np.arange(dim[0], 2*(dim[0] - PAD))]], 0)                              # whole width, or the slices would stay open at the middle
    c = ndi.distance_transform_edt(~full)*h < close; c = np.stack([ndi.binary_fill_holes(c[:, j]) for j in range(c.shape[1])], 1); c = ndi.distance_transform_edt(c)*h > close
    c = c | full; c = np.stack([ndi.binary_fill_holes(c[:, j]) for j in range(c.shape[1])], 1)
    n = int((-.17 - lo[0])/h); a = c[:n]                                                                                      # fingers lie across the slices: fill them from the side and from the front as well
    c[:n] = a | np.stack([ndi.binary_fill_holes(a[i]) for i in range(n)], 0) | np.stack([ndi.binary_fill_holes(a[:, :, k]) for k in range(a.shape[2])], 2)
    return ((ndi.distance_transform_edt(~c) - ndi.distance_transform_edt(c))*h)[:dim[0]].astype('f4')
sv, sf = part(next(p for p in atlas['parts'] if p['name'] == 'Skin')); step = lambda x, a, b: (lambda t: t*t*(3 - 2*t))(np.clip((x - a)/(b - a), 0, 1))
meat = [(v, f) for _, _, v, f in parts]; flesh = fill(meat, .010); groin = (Y > .868) & (Y < 1.03) & (Z > -.02) & (X > -.17)
flesh = np.where(groin, np.minimum(flesh, fill(meat, .026)), flesh) - FAT                    # the crease of the groin is open in the data: close it more
skin = fill([(sv, sf)], .006); fingers = fill([(sv, sf)], .0026)
# the skin shapes head, hands and feet; towards the trunk it dives under the muscles, so there is no edge
hand = np.array([-.42, -.9, .05]); hand /= np.linalg.norm(hand); along = (X + .268)*hand[0] + (Y - .872)*hand[1] + (Z + .02)*hand[2]
inset = np.minimum(np.minimum(1 - np.maximum(step(Y - (.055 - Z)*.42, 1.46, 1.53), step(Y - (.055 - Z)*.42, 1.375, 1.43)*(1 - step(-X, .050, .085))), step(Y, .09, .20)), np.where(X < -.17, 1 - step(along, -.09, .0), 1))
skin = np.where(np.broadcast_to(X < -.17, skin.shape) & (along > -.03), fingers, skin); body = np.minimum(flesh, skin + .045*inset)
wh = step(Y - (.055 - Z)*.42, 1.40, 1.50); wf = np.where(X < -.17, step(along, -.05, .02), 0)
field = ndi.gaussian_filter(body, SOFT/h)*(1 - wh)*(1 - wf) + ndi.gaussian_filter(body, .010/h)*wh + ndi.gaussian_filter(body, .0018/h)*wf*(1 - wh)
def surface(field, n=0):
    v, f, _, _ = measure.marching_cubes(field, 0); a = v[f[::50]]; q = a.mean(1); fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9
    if (ndi.map_coordinates(field, (q + fn).T, order=1) - ndi.map_coordinates(field, (q - fn).T, order=1)).mean() < 0: f = f[:, ::-1]      # triangles must face outwards
    v = v*h + lo + h/2
    m = max(trimesh.Trimesh(v, f).split(only_watertight=False), key=lambda m: m.area); v, f = half(*fewer(np.asarray(m.vertices), np.asarray(m.faces), n or len(m.faces))); m = trimesh.Trimesh(v, f, process=True); return np.asarray(m.vertices), np.asarray(m.faces)

# ---------- 5. the 16 groups as smooth fields on that surface ----------
trees = [cKDTree(seen_pts[seen_grp == g]) for g in range(17)]
def spread(v, f, n):
    """mean with the neighbours, n times; the middle of the body is mirrored, so nothing bends there"""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = sparse.coo_matrix((np.ones(2*len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))).tocsr(); A.data[:] = 1
    A = sparse.diags(1/np.maximum(1, np.asarray(A.sum(1)).ravel())) @ A; return lambda W: [W := .5*W + .5*(A @ W) for _ in range(n)][-1]
def weights(v, f, rounds):
    D = np.stack([t.query(v)[0] for t in trees], 1); D[:, 0] += NEUTRAL; D = np.exp(-(D/.009)**2/2) + 1e-9/(1 + D*100)
    calm = head_or_hand(v); D[calm, 1:] = 0; D[calm, 0] = 1; return spread(v, f, rounds)(D/D.sum(1, keepdims=True))
def head_or_hand(v): a = (v - [-.268, .872, -.02]) @ hand; return (v[:, 1] - (.055 - v[:, 2])*.42 > 1.525) | (v[:, 1] < .10) | ((v[:, 0] < -.17) & (a > -.01))
def tidy(v, f, W):
    """patches smaller than 12 square centimetres go to the group around them"""
    lab = W.argmax(1); e = np.vstack([f[:, [0, 1]], f[:, [1, 2]]]); e = e[lab[e[:, 0]] == lab[e[:, 1]]]; n, c = sparse.csgraph.connected_components(sparse.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False)
    a = v[f]; area = np.bincount(c[f[:, 0]], np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1)/2, n); small = area[c] < .0012; W = W.copy()
    for _ in range(40):
        if not small.any(): break
        W[small, lab[small]] = 0; W[small] += 1e-6*spread(v, f, 1)(W)[small]; W[small, lab[small]] = 0; W[small] /= W[small].sum(1, keepdims=True) + 1e-12
        W = np.where(small[:, None], spread(v, f, 2)(W), W); W[small, lab[small]] = 0
    return spread(v, f, 6)(W)
def borders(v, f, W):
    """for every group the points of its outline (including the middle of the body), 0.4 mm apart"""
    out = []
    for g in range(17):
        s = W[:, g] - np.delete(W, g, 1).max(1); t = s[f]; k = (t >= 0).sum(1); j = (k == 1) | (k == 2); a = v[f[j]]; t = t[j]; P = []
        for p, q in ((0, 1), (1, 2), (2, 0)): c = (t[:, p] >= 0) != (t[:, q] >= 0); r = np.where(c, t[:, p]/np.where(c, t[:, p] - t[:, q], 1), np.nan)[:, None]; P.append(a[:, p] + (a[:, q] - a[:, p])*r)
        P = np.stack(P, 1); ok = ~np.isnan(P[:, :, 0]); pts = [np.zeros((0, 3))]
        for p, q in ((0, 1), (1, 2), (2, 0)): c = ok[:, p] & ok[:, q]; pts += [P[c, p]*(1 - u) + P[c, q]*u for u in np.linspace(0, 1, 13)]
        if g: mid = v[(np.abs(v[:, 0]) < .0008) & (s > 0)]; pts += [mid + [0, d, 0] for d in np.linspace(-.002, .002, 5)]
        out.append((s, np.vstack(pts)))
    return out
v, f = surface(field); fine = v; Wf = tidy(v, f, weights(v, f, ROUNDS))          # on the even, fine mesh, so all outlines get equally smooth
rows = v[(np.abs(v[:, 1:2] - ABS).min(1) < .0015) & (Wf.argmax(1) == GROUPS.index('abs') + 1)]; line = np.vstack([p for _, p in borders(v, f, Wf)[1:]] + [rows]); I = np.stack(np.meshgrid(*[np.arange(n) for n in dim], indexing='ij'), -1)
near = np.abs(field) < .02; d = np.full(field.shape, 1., 'f4'); d[near] = cKDTree(line).query((I[near] + .5)*h + lo, distance_upper_bound=.03)[0].clip(0, 1)
field = field + GROOVE*np.exp(-(d/.0052)**2)                    # a soft groove along every outline
field = ndi.gaussian_filter(field, .8)
def carry(v): d, i = cKDTree(fine).query(v, k=4); d = 1/(d + 1e-4); return (Wf[i]*(d/d.sum(1, keepdims=True))[:, :, None]).sum(1)      # weights of the fine mesh at other points
v, f = surface(field); L = [p for _, p in borders(v, f, spread(v, f, 6)(carry(v)))]      # the outlines, measured on the fine grooved surface
v, f = surface(field, TRIANGLES*1.25)
for y in ABS:                                                   # rows of the straight abdominal muscle: points exactly on the line between two rows
    v1, f1 = clip(v, f, v[:, 1] - y); v2, f2 = clip(v, f, y - v[:, 1]); m = trimesh.Trimesh(np.vstack([v1, v2]), np.vstack([f1, f2 + len(v1)]), process=True); m.merge_vertices(digits_vertex=6); v, f = np.asarray(m.vertices), np.asarray(m.faces)
W = carry(v)
def distances(v, W):
    d = np.stack([np.where(W[:, g] >= np.delete(W, g, 1).max(1), 1, -1)*cKDTree(p).query(v)[0] for g, p in enumerate(L)], 1)
    d[:, 1:] = np.minimum(d[:, 1:], np.abs(v[:, :1]))           # left and right are two fields, with a gap in the middle of the body
    k = GROUPS.index('abs') + 1; d[:, k] = np.minimum(d[:, k], np.abs(v[:, 1:2] - ABS).min(1)); return d
for _ in range(2):                                              # a triangle with all three corners on outlines needs a point inside, or it would vanish in the gap
    dist = distances(v, W); m = v[f].mean(1); Wm = W[f].mean(1); g = Wm.argmax(1); j = np.where((dist[f, g[:, None]].max(1) < .002) & (distances(m, Wm)[np.arange(len(f)), g] > .002) & (g > 0))[0]
    if not len(j): break
    n = len(v) + np.arange(len(j)); a, b, c = f[j].T; f = np.vstack([np.delete(f, j, 0), np.c_[a, b, n], np.c_[b, c, n], np.c_[c, a, n]]); v = np.vstack([v, m[j]]); W = np.vstack([W, Wm[j]])
dist = distances(v, W); grp = W[f].mean(1).argmax(1)

# a point can lie on the outline of several groups: each triangle belongs to one group, each point knows its distance to the outline of that group
at = ((v - lo)/h - .5).T; soft = ndi.gaussian_filter(field, .7); N = np.stack([ndi.map_coordinates(g, at, order=1) for g in np.gradient(soft)], 1)      # normals from the smooth field, not from the triangles
N[np.abs(v[:, 0]) < .0008, 0] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
scene = RayMeshIntersector(trimesh.Trimesh(*both([(v, f)]), process=False)); acc = np.zeros(len(v)); tot = np.zeros(len(v))
for d in directions(300):
    c = N @ d; j = np.where(c > .05)[0]; acc[j] += c[j]*~scene.intersects_any(v[j] + N[j]*.002, np.tile(d, (len(j), 1))); tot[j] += c[j]
assert np.median(acc/np.maximum(tot, 1e-6)) > .5, 'surface faces inwards'
ao = spread(v, f, 3)((acc/np.maximum(tot, 1e-6))[:, None])[:, 0]
out = []
for g in range(17):
    t = f[(grp == g) | (dist[:, g][f] > 0).any(1)]      # a triangle on an outline is stored for both groups, the app shows of each only its own side
    if len(t): u, ix = np.unique(t, return_inverse=True); out.append((g, v[u], ix.reshape(-1, 3), N[u], ao[u], dist[u, g]))

# ---------- 6. pack: whole numbers, differences to the previous value, deflate ----------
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
pos = []; nor = []; aos = []; pid = []; idx = []; rim = []; k = 0
for g, v, f, N, ao, e in out:
    f, o = ordered(f, len(v)); pos.append(v[o]); nor.append(N[o]); aos.append(ao[o]); pid += [g]*len(v); rim.append(e[o]); idx.append(f + k); k += len(v)
pos = np.vstack(pos); nor = np.vstack(nor); aos = np.concatenate(aos); idx = np.vstack(idx); rim = np.round((np.concatenate(rim)*8000 + 64).clip(0, 255)).astype(int)      # 1/8 mm steps from 8 mm outside to 24 mm inside
assert k < 65536, k
Q = 10000                                        # steps per metre: 0.1 mm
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
raw = b''.join([varint(delta(q[:, c])) for c in range(3)] + [varint(delta(oct_[:, c])) for c in range(2)] + [varint(delta(np.round(aos*255).astype(int))), varint(delta(np.array(pid))), varint(delta(rim)), varint(hi + 1 - idx.ravel())])
c = zlib.compressobj(9, zlib.DEFLATED, -15); z = c.compress(raw) + c.flush()
head = json.dumps({'n':k, 't':len(idx), 'q':Q, 'keys':GROUPS}).encode()
OUT.write_bytes(len(head).to_bytes(4, 'little') + head + z)          # length of the header, header as JSON, then deflate
print(f'{len(idx)} triangles and {k} points in the half body, {len(raw)} bytes raw, {OUT.stat().st_size} bytes packed')
for g, _, f, _, _, _ in out: print(['not counted', *GROUPS][g].ljust(12), len(f))
