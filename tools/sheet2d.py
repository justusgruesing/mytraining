"""Kontaktbogen der flachen 2D-Figuren: alle Positionen der angegebenen Übungen nebeneinander, als Bild in tools/out/.

  python3 tools/sheet2d.py catcow,pry [Reiter, Standard uebungen]
"""
import asyncio, sys, io
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args, out
IDS = sys.argv[1].split(',') if len(sys.argv) > 1 else ['catcow','threadneedle','wgs','hip9090','hipflexor','ankle','pry','passthrough']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(viewport={"width":1100,"height":900}, device_scale_factor=1.5)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#" + (sys.argv[2] if len(sys.argv) > 2 else "uebungen")); await pg.wait_for_timeout(600)
        rows = []
        for ex in IDS:
            n = await pg.evaluate(f"(() => {{ const p = window.__KB.players.find(x => x.ex.id === '{ex}'); return p ? p.frames.length : 0; }})()")
            imgs = []
            for i in range(n):
                await pg.evaluate(f"(() => {{ const p = window.__KB.players.find(x => x.ex.id === '{ex}'); p.show({i}); }})()")
                el = await pg.query_selector(f"#ex-{ex} svg.fig")
                await el.scroll_into_view_if_needed()
                imgs.append(Image.open(io.BytesIO(await el.screenshot())))
            rows.append((ex, imgs))
        W = max(sum(im.width for im in r[1]) + 10*len(r[1]) for r in rows); H = sum(r[1][0].height + 26 for r in rows)
        sheet = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(sheet); y = 0
        for ex, imgs in rows:
            d.text((6, y + 4), ex, fill='black'); x = 0
            for im in imgs: sheet.paste(im, (x, y + 22)); x += im.width + 10
            y += imgs[0].height + 26
        sheet.save(out('sheet2d.png')); print('errors', errs)
        await b.close()
asyncio.run(main())
