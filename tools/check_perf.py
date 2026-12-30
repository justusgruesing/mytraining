"""Leistungs-Check: misst auf einem iPad-großen Fenster, wie viel Rechenzeit die Figuren beim Scrollen kosten.

Scrollt drei Sekunden lang gleichmäßig durch den Reiter Übungen (wie ein Finger auf dem iPad) und zählt dabei,
wie oft Figuren gezeichnet werden, wie lange das dauert und wie viele Figuren gerade als sichtbar gelten.
Ein iPad mit ProMotion ruft die Animation bis zu 120-mal pro Sekunde auf; die Zeitangaben hier stammen von
einem Desktop-Prozessor, ein iPad braucht für dieselbe Arbeit grob das Zwei- bis Vierfache.

  python3 tools/check_perf.py
"""
import asyncio
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args
from playwright.async_api import async_playwright

MEASURE = """async () => {
  const P = __P3D.Player3D.prototype, orig = P.render;
  let n = 0, ms = 0, seen = new Set();
  P.render = function(){ const t0 = performance.now(); orig.call(this); ms += performance.now() - t0; n++; seen.add(this.ex.id); };
  // long frames: anything over 16 ms of main-thread work between two animation frames
  let frames = 0, long = 0, last = performance.now();
  const start = performance.now();
  await new Promise(done => {
    const step = now => {
      const gap = now - last; last = now; frames++; if (gap > 20) long++;
      window.scrollBy(0, 9);
      if (now - start < 3000) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  });
  P.render = orig;
  const vis = __P3D.players().filter(p => p.visible && p.playing).length;
  return {renders: n, rendersPerSecond: Math.round(n / 3), msPerRender: +(ms / Math.max(1, n)).toFixed(2),
          scriptMsPerSecond: Math.round(ms / 3), figuresAnimated: seen.size, visibleAtEnd: vis, frames, slowFrames: long};
}"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(viewport={'width': 1024, 'height': 1366})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(URL + '#uebungen')
        await pg.wait_for_timeout(800)
        r = await pg.evaluate(MEASURE)
        print(json.dumps(r, ensure_ascii=False))
        print('Seitenfehler:', errs or 'keine')
        await b.close()

asyncio.run(main())
