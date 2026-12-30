"""Gelenkcheck: spielt jede 3D-Animation zwei Durchgänge lang ab und misst in jedem Bild die Gelenkwinkel.

Geprüft wird gegen die Grenzen in ROM (tools/3d/engine3d.js): Ellbogen und Knie (Beugung, Überstreckung, Knick in die falsche Richtung),
Schulter, Hüfte, Sprunggelenk, Knie über den Zehen, Hand im Rumpf, Arm im Kopf. Gemeldet wird pro Übung der größte Wert, mit '!!' und
Zeitpunkt, wenn er über der Grenze liegt. Endet mit Code 1, wenn eine Grenze überschritten ist.

  python3 tools/check_joints.py [-v]
"""
import asyncio, json
from playwright.async_api import async_playwright
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args, out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#uebungen"); await pg.wait_for_timeout(700)
        r = await pg.evaluate("""(() => { const P3 = window.__P3D, V = P3.V, out = {}; const PL = P3.players().filter(p => p instanceof P3.Player3D && !p.root.closest('.xp'));
          const sd = (p, a, b) => { const ab = V.sub(b, a); let u = V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1); u = Math.max(0, Math.min(1, u)); return V.len(V.sub(p, V.add(a, ab, u))); };
          // mat exercises are held differently once a weight is chosen: check that variant too (name ends in +kg)
          const runs = PL.flatMap(pl => pl.poses && pl.poses.loaded ? [[pl, ''], [pl, '+kg']] : [[pl, '']]);
          for (const [pl, tag] of runs){
            if (pl.poses && pl.poses.loaded) pl.setKg(tag ? [8] : []);
            const st = {}, mx = {}, at = {}; let prev = null, prev2 = null, acc = 0, head = 99, headAt = 0;
            for (let t = 0; t < pl.total*2; t += 1/60){
              const J = P3.joints3(pl.poseAt(t).P, st), o = P3.romReport(J);
              for (const k in o){ const base = k.slice(0, -1); const v = o[k];
                if (!(base in mx) || v > mx[base]){ mx[base] = v; at[base] = (t % pl.total).toFixed(2) + k.slice(-1); }
                if (base === 'hipAbd'){ const kk = 'hipAdd'; const vv = -v; if (!(kk in mx) || vv > mx[kk]){ mx[kk] = vv; at[kk] = (t % pl.total).toFixed(2) + k.slice(-1); } }
                if (base === 'hipFlex'){ const kk = 'hipExt'; const vv = -v; if (!(kk in mx) || vv > mx[kk]){ mx[kk] = vv; at[kk] = (t % pl.total).toFixed(2) + k.slice(-1); } }
                if (base === 'dorsi'){ const kk = 'plantar'; const vv = -v; if (!(kk in mx) || vv > mx[kk]){ mx[kk] = vv; at[kk] = (t % pl.total).toFixed(2) + k.slice(-1); } }
              }
              const pts = [J.elR, J.elL, J.haR, J.haL, J.knR, J.knL];
              if (prev && prev2) pts.forEach((q, i) => { acc = Math.max(acc, Math.hypot(q[0]-2*prev[i][0]+prev2[i][0], q[1]-2*prev[i][1]+prev2[i][1], q[2]-2*prev[i][2]+prev2[i][2])); });
              prev2 = prev; prev = pts.map(q => q.slice());
              for (const s of ['R','L']){ const d = Math.min(sd(J.head, J['sh'+s], J['el'+s]), sd(J.head, J['el'+s], J['ha'+s])); if (d < head){ head = d; headAt = (t % pl.total).toFixed(2) + s; } }
            }
            const L = P3.ROM, lim = {kneeRev:0, handTorso:0, shOver:L.shOver, handHead:-14.4, elbow:L.elbow, knee:L.knee, shExt:L.shExt, shCross:L.shCross, hipFlex:L.hipFlex, hipExt:L.hipExt, hipAbd:L.hipAbd, hipAdd:L.hipAdd, dorsi:L.dorsi, plantar:L.plantar, kneeAlign:L.kneeAlign}; Object.assign(lim, (P3.A3[pl.ex.id] || {}).allow || {});
            const rep = {}; for (const k in lim) rep[k] = mx[k].toFixed(1) + '/' + lim[k] + (mx[k] > lim[k] + .5 ? ' !! @' + at[k] : '');
            rep.armToHead = head.toFixed(1) + (head < 14 ? ' !! @' + headAt : ''); rep.maxAccel = acc.toFixed(2);
            out[pl.ex.id + tag] = rep;
          } return out; })()""")
        bad = 0
        for k, v in r.items():
            over = {m: x for m, x in v.items() if '!!' in x}
            bad += len(over)
            print(f"{k:15s} {'ok' if not over else 'ÜBER DER GRENZE: ' + json.dumps(over, ensure_ascii=False)}   (Beschleunigung {v['maxAccel']}, Arm–Kopf {v['armToHead']})")
            if '-v' in sys.argv: print('   ', json.dumps(v, ensure_ascii=False))
        print('Seitenfehler:', errs or 'keine'); await b.close()
        return 1 if bad or errs else 0
sys.exit(asyncio.run(main()))
