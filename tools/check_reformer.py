"""Prüft die Übungen auf dem Reformer: Der Körper liegt auf dem Schlitten oder der Box und steckt nicht darin, Hände und Füße bleiben an
der Fußstange, Füße und Schultern gehen nicht durch die Schulterstützen, der Schlitten bleibt auf den Schienen, und die Seile werden
nicht länger oder kürzer.

Spielt jede Übung einmal ab und misst in jedem Bild (Einheiten der Figur, etwa Zentimeter):
  - Tiefe im Schlitten oder in der Box: bis 4,5 erlaubt, weil Haut und Polster nachgeben,
  - Abstand zur Stange: Hand oder Fuß, die an der Stange sein sollen, bis 4 entfernt,
  - Tiefe in den Schulterstützen: bis 4,5,
  - Weg des Schlittens: 5 bis 72, Seillänge: Schwankung bis 7.
Endet mit Code 1, wenn etwas über der Grenze liegt.

  python3 tools/check_reformer.py [-v]
"""
import sys
from common import URL, launch_args
from playwright.sync_api import sync_playwright

JS = """() => { const P3 = __P3D, V = P3.V, out = {}, BAR = [214, 122], seg = (p, a, b) => { const ab = V.sub(b, a); let u = V.dot(V.sub(p, a), ab)/(V.dot(ab, ab) || 1); u = Math.max(0, Math.min(1, u)); return V.len(V.sub(p, V.add(a, ab, u))); };
  const FEET = ['pirffoot', 'pirfrun', 'pirfbridge'], HANDS = ['pirfknee', 'pirfelephant', 'pirflong', 'pirfscooter', 'pirflunge'], FLIP = ['pirfchest', 'pirfpull'], FLOOR = {pirfscooter:'R', pirflunge:'R'}, HELD = {pirfhundred:'ha', pirfhug:'ha', pirfchest:'ha', pirfpull:'ha', pirffrog:'an', pirfcircle:'an'};
  for (const p of P3.players()){ if (!p.def.wide) continue; const id = p.ex.id, st = {}, res = {}, put = (k, v, t) => { if (!(k in res) || v > res[k][0]) res[k] = [+v.toFixed(1), t]; }, n = Math.ceil(p.total*30), X = FLIP.includes(id) ? x => 240 - x : x => x, rope = [];
    for (let i = 0; i <= n; i++){ const T = +(i/n).toFixed(2), J = P3.joints3(p.poseAt(p.total*i/n).P, st), c = J.car, box = id === 'pirfpull';
      // depth inside a block given by x, top, half width
      const inside = (q, r, x0, x1, y0, y1, z0, z1) => { const x = X(q[0]), dx = Math.min(x - x0, x1 - x) + r, dz = Math.min(q[2] - z0, z1 - q[2]) + r, dy = q[1] + r - y0; return x < x0 - r || x > x1 + r || q[2] < z0 - r || q[2] > z1 + r || q[1] - r > y1 ? -9 : Math.min(dx, dz, dy); };
      const parts = [['Kopf', J.head, 11], ...J.spine.map((q, k) => ['Rumpf', q, [9.5, 8.5, 9.5, 9][k]])]; for (const s of ['R', 'L']) if (FLOOR[id] !== s) parts.push(['Knie', J['kn'+s], 5.9], ['Knöchel', J['an'+s], 3.9], ['Zehen', J['to'+s], 2.6]); for (const s of ['R', 'L']) parts.push(['Ellbogen', J['el'+s], 4.2], ['Hand', J['ha'+s], 3.2]);
      for (const [k, q, r] of parts){ put('Schlitten: ' + k, inside(q, r, c, c + 96, 150, 158, -25, 25), T); if (box) put('Box: ' + k, inside(q, r, c + 26, c + 96, 122, 150, -18, 18), T); for (const z of [9, -24]) put('Schulterstütze: ' + k, inside(q, r*.7, c + 17, c + 24, 135, 150, z, z + 15), T); }
      for (const s of ['R', 'L']){ const bar = (a, b, r) => { let m = 99; for (let u = 0; u <= 1; u += .1){ const q = V.lerp(a, b, u); m = Math.min(m, Math.hypot(X(q[0]) - BAR[0], q[1] - BAR[1]) - r - 2.6); } return m; };
        if (FEET.includes(id)){ const d = bar(J['an'+s], J['to'+s], 3); put('Fuß von der Stange', Math.abs(d), T); } if (HANDS.includes(id) || id === 'pirfmermaid' && s === 'L') put('Hand von der Stange', Math.abs(bar(J['ha'+s], J['fi'+s], 3)), T);
        if (FLOOR[id] === s) put('Standfuß unter dem Boden', J['an'+s][1] + 3.9 - 187, T); }
      put('Schlitten zu weit draußen', 5 - c, T); put('Schlitten hinter dem Anschlag', c - 72, T);
      if (HELD[id]) rope.push(c - 12 + ['R', 'L'].reduce((a, s) => { const q = J[HELD[id] + s]; return a + Math.hypot(X(q[0]) - 12, q[1] - 126, Math.abs(q[2]) - 22)/2; }, 0)); }
    if (rope.length) put('Seillänge schwankt', Math.max(...rope) - Math.min(...rope), 0);
    res.weg = [0, 0]; out[id] = res; } return out; }"""
LIMIT = {'Schlitten:': 4.5, 'Box:': 4.5, 'Schulterstütze:': 4.5, 'Fuß': 4, 'Hand': 4, 'Standfuß': 1.5, 'Schlitten zu': 0, 'Schlitten hinter': 0.1, 'Seil': 7, 'weg': 0}

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); pg = b.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL + '#pilates'); pg.wait_for_function('window.__KB'); r = pg.evaluate(JS); bad = 0
    for k, v in r.items():
        over = {m: x for m, x in v.items() if x[0] > next(l for a, l in LIMIT.items() if m.startswith(a))}; bad += bool(over)
        print(f"{k:14s} {'ÜBER DER GRENZE' if over else 'ok'}  " + ', '.join(f'{m} {x[0]} (bei {x[1]:.0%})' for m, x in sorted((v if '-v' in sys.argv else over).items(), key=lambda y: -y[1][0]) if x[0] > -9))
    print(len(r), 'Übungen, Seitenfehler:', er or 'keine'); b.close(); sys.exit(bool(bad or er or not r))
