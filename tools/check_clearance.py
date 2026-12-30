"""Prüft, ob Stangen durch den Körper gehen.

Geht jede Übung mit Langhantel, Landmine, Kabelturm oder Kurzhantel und die Butterflymaschine in kleinen Schritten durch und misst den Abstand der Stangen,
Griffe und Kabel zu Rumpf, Kopf, Hals, Oberschenkeln, Schienbeinen,
Füßen, Armen und den Abstand der Scheiben und Kurzhanteln zu Beinen, Armen, Rumpf und Kopf. Die Hände dürfen die Stange berühren. Werte unter 0 heißen: Die Stange steckt so viele Zentimeter im Körper.
Bricht mit Exit-Code 1 ab, wenn etwas tiefer als 0,6 steckt.

  python3 tools/check_clearance.py            alle Übungen
  python3 tools/check_clearance.py bbsquat -v einzelne Übung, alle Körperteile
"""
import asyncio
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args
from playwright.async_api import async_playwright

ALLOW = 0.6
JS = """ids => { const P3 = __P3D, V = P3.V, R = P3.RAD, out = {}, lerp = (a, b, t) => a + (b - a)*t;
  // smallest distance between two segments, each with a radius that changes along it
  const gap = (a, b, r, c, d, r0, r1) => { let m = 1e9; for (let i = 0; i <= 24; i++){ const p = V.lerp(a, b, i/24), cd = V.sub(d, c); let u = V.dot(V.sub(p, c), cd)/(V.dot(cd, cd) || 1); u = Math.max(0, Math.min(1, u));
    m = Math.min(m, V.len(V.sub(p, V.lerp(c, d, u))) - r - lerp(r0, r1, u)); } return m; };
  const W = [[12.5, 9.5], [11, 8.5], [16, 10.5], [18.5, 9.5]];   // the trunk's cross-sections, as in engine3d.js
  const trunk = (J, a, b, r) => { let m = 1e9; for (let i = 0; i <= 40; i++){ const p = V.lerp(a, b, i/40);
    for (let k = 0; k < 3; k++){ const s0 = J.spine[k], ax = V.sub(J.spine[k + 1], s0), L = V.len(ax), u = V.dot(V.sub(p, s0), ax)/(L*L); if (u < (k ? 0 : -.2) || u > (k === 2 ? 1.2 : 1)) continue;
      const q = V.sub(V.sub(p, s0), V.scale(ax, u)), l = V.dot(q, J.B.Ls), f = V.dot(q, J.B.Fw), uu = Math.max(0, Math.min(1, u)), w = lerp(W[k][0], W[k + 1][0], uu), d = lerp(W[k][1], W[k + 1][1], uu), e = Math.hypot(l/w, f/d), n = Math.hypot(l, f);
      m = Math.min(m, (e < 1e-6 ? -d : n*(1 - 1/e)) - r); } } return m; };
  for (const p of P3.players()){ if (!ids.includes(p.ex.id) || p.root.closest('.xp')) continue;
    const st = {}, res = {}, put = (k, v, t) => { if (!(k in res) || v < res[k][0]) res[k] = [v, t]; }, kg = p.fig3.kg ? p.fig3.kg[p.fig3.kg.length - 1] : 60;
    const e = (f, J) => typeof f === 'function' ? f(J, kg) : typeof f === 'string' ? J[f] : f, n = Math.ceil(p.total*30);
    for (let i = 0; i <= n; i++){ const t = p.total*i/n, J = P3.joints3(p.poseAt(t).P, st), T = +(i/n).toFixed(2);
      for (const q of p.fig3.props){ if (q.on && !q.on(kg)) continue;
        if (q.a && !q.over && (q.cls === 'm-mv' || q.cls === 'm-cab' && q.bar)){ const a = e(q.a, J), b = e(q.b, J), r = q.r; put('Rumpf', trunk(J, a, b, r), T); put('Kopf', gap(a, b, r, J.head, J.head, 11, 11), T); put('Hals', gap(a, b, r, J.sc, J.head, 4.3, 4.3), T);
          for (const s of ['R', 'L']){ put('Oberschenkel', gap(a, b, r, J['hp'+s], J['kn'+s], ...R.th), T); put('Schienbein', gap(a, b, r, J['kn'+s], J['an'+s], ...R.sh), T); put('Fuß', gap(a, b, r, J['he'+s], J['to'+s], ...R.ft), T);
            put('Oberarm', gap(a, b, r, J['sh'+s], J['el'+s], ...R.ua), T); put('Unterarm', gap(a, b, r, J['el'+s], V.lerp(J['el'+s], J['ha'+s], .7), ...R.fa), T);
            if (q.grip) put('Hand neben der Stange', 4 - Math.max(0, gap(a, b, 0, J['ha'+s], J['fi'+s], 0, 0)), T); } }
        if (q.cyl && q.tint){ const a = e(q.cyl[0], J), b = e(q.cyl[1], J), rr = typeof q.r === 'function' ? q.r(kg) : q.r, ax = V.norm(V.sub(b, a)), L = V.len(V.sub(b, a));
          const pts = [['Oberschenkel', 'hp', 'kn', R.th], ['Schienbein', 'kn', 'an', R.sh], ['Fuß', 'he', 'to', R.ft], ['Oberarm', 'sh', 'el', R.ua], ['Unterarm', 'el', 'ha', R.fa]];
          const cyl = (c, r) => { const d = V.sub(c, a), h = V.dot(d, ax), rad = V.len(V.sub(d, V.scale(ax, h))), dh = Math.max(-h, h - L), dr = rad - rr; return (dh > 0 && dr > 0 ? Math.hypot(dh, dr) : Math.max(dh, dr)) - r; };
          put('Scheibe–Kopf', cyl(J.head, 11), T);
          const u = V.norm(V.cross(ax, Math.abs(ax[1]) < .9 ? [0, 1, 0] : [1, 0, 0])), w = V.cross(ax, u);
          for (const c of [a, b]) for (let k = 0; k < 12; k++){ const f = k/6*Math.PI, pt = V.add(V.add(c, u, rr*Math.cos(f)), w, rr*Math.sin(f)); put('Scheibe–Rumpf', trunk(J, pt, pt, 0), T); }
          for (const s of ['R', 'L']) for (const [nm, x, y, rd] of pts) for (let k = 0; k <= 12; k++) put('Scheibe–' + nm, cyl(V.lerp(J[x+s], J[y+s], k/12), lerp(rd[0], rd[1], k/12)), T); } } }
    out[p.ex.id] = res; }
  return out; }"""


async def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(500)
        ids = args or await pg.evaluate("[...document.querySelectorAll('[data-group=langhantel], [data-group=landmine], [data-group=kabel], [data-group=kurzhantel], [data-group=pihantel], #ex-butterfly')].map(e => e.id.slice(3)).filter(Boolean)")
        r = await pg.evaluate(JS, ids); bad = 0
        for k, v in r.items():
            over = {m: x for m, x in v.items() if x[0] < -ALLOW}
            bad += bool(over)
            txt = ', '.join(f'{m} {x[0]:.1f} (bei {x[1]:.0%})' for m, x in sorted((v if '-v' in sys.argv else over).items(), key=lambda y: y[1][0]))
            print(f"{k:14s} {'STECKT IM KÖRPER' if over else 'frei'}  {txt}")
        print('Seitenfehler:', errs or 'keine'); await b.close()
        return 1 if bad or errs or not r else 0

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
