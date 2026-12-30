"""Kontaktbogen der 3D-Figuren: jede Schlüsselposition der angegebenen Übungen aus mehreren Blickwinkeln, als ein Bild in tools/out/.

  python3 tools/sheet3d.py swing,goblet [Winkel, Standard 0,35,90,150] [Dateiname]
"""
import asyncio, sys, io
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args, out
IDS = sys.argv[1].split(',')
ANG = [float(a) for a in (sys.argv[2] if len(sys.argv) > 2 else '0,35,90,150').split(',')]
OUT = out(sys.argv[3] if len(sys.argv) > 3 else 'sheet3d.png')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(viewport={"width":1100,"height":900}, device_scale_factor=1)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#uebungen"); await pg.wait_for_timeout(700)
        rows = []
        for ex in IDS:
            n = await pg.evaluate(f"(() => {{ const p = window.__P3D.players().find(x => x.ex.id === '{ex}'); return p ? p.frames.length : -1; }})()")
            if n < 0: print('missing', ex); continue
            for i in range(n):
                imgs = []
                for a in ANG:
                    await pg.evaluate(f"(() => {{ const p = window.__P3D.players().find(x => x.ex.id === '{ex}'); p.theta = {a}; p.show({i}); }})()")
                    await pg.evaluate(f"(() => {{ const t = document.getElementById('ex-{ex}').closest('#plyolist') ? 'sprung' : 'uebungen'; const a = document.querySelector('.tabbar a[data-tab=\"' + t + '\"]'); if (a && a.getAttribute('aria-current') !== 'page') a.click(); }})()")
                    el = await pg.query_selector(f"#ex-{ex} svg.fig"); await el.scroll_into_view_if_needed()
                    imgs.append(Image.open(io.BytesIO(await el.screenshot())).convert('RGB'))
                rows.append((f'{ex} {i}', imgs))
        sc = .55
        rows = [(t, [im.resize((int(im.width*sc), int(im.height*sc))) for im in ims]) for t, ims in rows]
        W = max(sum(im.width for im in r[1]) + 6*len(r[1]) for r in rows); H = sum(r[1][0].height + 16 for r in rows)
        sheet = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(sheet); y = 0
        for t, imgs in rows:
            d.text((4, y + 2), t, fill='black'); x = 0
            for im in imgs: sheet.paste(im, (x, y + 14)); x += im.width + 6
            y += imgs[0].height + 16
        sheet.save(OUT); print('errors', errs, sheet.size)
        await b.close()
asyncio.run(main())
