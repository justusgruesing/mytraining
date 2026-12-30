"""Ruckel-Check: misst für die angegebenen Übungen, wie stark Ellbogen, Hände, Knie und Kopf von Bild zu Bild beschleunigen.
Werte über 2 werden mit Zeitpunkt aufgelistet; meist steckt dahinter ein Ziel außerhalb der Reichweite oder ein springender Ellbogen.

  python3 tools/check_smooth.py swing,press,halo
"""
import asyncio, sys
from playwright.async_api import async_playwright
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args, out
IDS = sys.argv[1].split(',')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(); await pg.goto(URL + "#uebungen"); await pg.wait_for_timeout(700)
        for ex in IDS:
            r = await pg.evaluate("""(id) => { const P3 = __P3D, pl = P3.players().find(p => p.ex.id === id && !p.root.closest('.xp')), st = {};
              const names = ['elR','elL','haR','haL','knR','knL','head']; let prev = null, prev2 = null, best = [0, 0, ''], top = [];
              for (let t = 0; t < pl.total*2; t += 1/60){ const J = P3.joints3(pl.poseAt(t).P, st), pts = names.map(n => J[n].slice());
                if (prev2 && t > pl.total) pts.forEach((q, i) => { const a = Math.hypot(q[0]-2*prev[i][0]+prev2[i][0], q[1]-2*prev[i][1]+prev2[i][1], q[2]-2*prev[i][2]+prev2[i][2]); if (a > 2) top.push([(t - pl.total).toFixed(2), names[i], a.toFixed(1)]); if (a > best[0]) best = [a, t - pl.total, names[i]]; });
                prev2 = prev; prev = pts; }
              return {best:[best[0].toFixed(2), best[1].toFixed(2), best[2]], n:top.length, top:top.slice(0, 8), total:pl.total}; }""", ex)
            print(ex, r)
        await b.close()
asyncio.run(main())
