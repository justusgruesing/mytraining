"""Prüft die Pilates-Figuren: Nichts sinkt in die Matte, Ball und Ring stecken nicht im Körper, und die Füße bleiben am Band.

Spielt jede Pilates-Übung auf der Matte einmal ab (für den Reformer gibt es check_reformer.py) und misst in jedem Bild
  - wie tief Kopf, Rumpf, Knie, Füße, Ellbogen und Hände unter der Mattenoberfläche liegen (bis 4,5 erlaubt, weil Fußsohle und
    Fingerspitzen in der weichen Matte einsinken),
  - wie tief der Redondo-Ball in Rumpf und Beinen steckt (er ist weich: bis 4 erlaubt),
  - wie weit die Polster des Rings von Händen, Knien oder Knöcheln entfernt sind.
Endet mit Code 1, wenn etwas über der Grenze liegt.

  python3 tools/check_mat.py [-v]
"""
import sys
from common import URL, launch_args
from playwright.sync_api import sync_playwright

JS = """() => { const P3 = __P3D, V = P3.V, R = P3.RAD, out = {}, seg = (p, a, b, r0, r1) => { const ab = V.sub(b, a); let u = V.dot(V.sub(p, a), ab)/(V.dot(ab, ab) || 1); u = Math.max(0, Math.min(1, u)); return V.len(V.sub(p, V.add(a, ab, u))) - (r0 + (r1 - r0)*u); };
  for (const p of P3.players()){ if (!p.root.closest('#pillist') || p.def.wide) continue; const st = {}, res = {}, put = (k, v, t) => { if (!(k in res) || v > res[k][0]) res[k] = [+v.toFixed(1), t]; }, n = Math.ceil(p.total*30);
    for (let i = 0; i <= n; i++){ const T = +(i/n).toFixed(2), J = P3.joints3(p.poseAt(p.total*i/n).P, st), low = (k, q, r) => put('Matte: ' + k, q[1] + r - 182.5, T);
      low('Kopf', J.head, 11); J.spine.forEach((q, k) => low('Rumpf', q, [9.5, 8.5, 9.5, 9][k]));
      for (const s of ['R', 'L']){ low('Knie', J['kn'+s], 5.9); low('Knöchel', J['an'+s], 3.9); low('Zehen', J['to'+s], 2.6); low('Ferse', J['he'+s], 3.8); low('Ellbogen', J['el'+s], 4.2); low('Hand', J['ha'+s], 3.2); }
      for (const q of p.fig3.props){
        if (q.ball){ const c = typeof q.ball === 'function' ? q.ball(J) : q.ball, r = (typeof q.r === 'function' ? q.r(J) : q.r)*((q.sq || [1, 1])[1]); put('Matte: Ball', c[1] + r - 182.5, T);
          put('Ball im Rumpf', r - Math.min(...[0, 1, 2].map(k => seg(c, J.spine[k], J.spine[k + 1], 9.5, 9.5))), T); for (const s of ['R', 'L']) put('Ball im Bein', r - Math.min(seg(c, J['hp'+s], J['kn'+s], ...R.th), seg(c, J['kn'+s], J['an'+s], ...R.sh)), T); }
        if (q.ring && q.half > 0){ const {c, u} = q.ring(J); for (const k of [1, -1]){ const e = V.add(c, u, k); put('Ring frei', Math.min(...['R', 'L'].flatMap(s => [seg(e, J['ha'+s], J['fi'+s], ...R.hand), seg(e, J['hp'+s], J['kn'+s], ...R.th), seg(e, J['kn'+s], J['an'+s], ...R.sh)])), T); } } } }
    out[p.ex.id] = res; } return out; }"""
LIMIT = {'Matte': 4.5, 'Ball im': 4, 'Ring': 3}

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); pg = b.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL + '#pilates'); pg.wait_for_function('window.__KB'); r = pg.evaluate(JS); bad = 0
    for k, v in r.items():
        over = {m: x for m, x in v.items() if x[0] > next(l for a, l in LIMIT.items() if m.startswith(a))}; bad += bool(over)
        print(f"{k:14s} {'ÜBER DER GRENZE' if over else 'ok'}  " + ', '.join(f'{m} {x[0]} (bei {x[1]:.0%})' for m, x in sorted((v if '-v' in sys.argv else over).items(), key=lambda y: -y[1][0])))
    print(len(r), 'Übungen, Seitenfehler:', er or 'keine'); b.close(); sys.exit(bool(bad or er or not r))
