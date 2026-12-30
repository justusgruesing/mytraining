"""Nahaufnahme einer 3D-Übung: ausgewählte Positionen und Blickwinkel in voller Größe.

  python3 tools/closeup3d.py nordic 0,2 0,35,90 nordic.png
"""
import asyncio, sys, io
from playwright.async_api import async_playwright
from PIL import Image
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args, out
ex, frames, angs, name = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], [float(x) for x in sys.argv[3].split(',')], sys.argv[4]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(viewport={"width":1100,"height":900}, device_scale_factor=1.5)
        await pg.goto(URL + "#uebungen"); await pg.wait_for_timeout(700)
        ims = []
        for i in frames:
            for a in angs:
                await pg.evaluate(f"(() => {{ const p = __P3D.players().find(x => x.ex.id === '{ex}'); p.theta = {a}; p.show({i}); }})()")
                await pg.evaluate(f"(() => {{ const t = document.getElementById('ex-{ex}').closest('#plyolist') ? 'sprung' : 'uebungen'; const a = document.querySelector('.tabbar a[data-tab=\"' + t + '\"]'); if (a && a.getAttribute('aria-current') !== 'page') a.click(); }})()")
                el = await pg.query_selector(f"#ex-{ex} svg.fig"); await el.scroll_into_view_if_needed()
                ims.append(Image.open(io.BytesIO(await el.screenshot())).convert('RGB'))
        w, h = ims[0].size; n = len(angs)
        sheet = Image.new('RGB', (w*n, h*len(frames)), 'white')
        for k, im in enumerate(ims): sheet.paste(im, ((k % n)*w, (k//n)*h))
        sheet.save(out(name)); await b.close()
asyncio.run(main())
