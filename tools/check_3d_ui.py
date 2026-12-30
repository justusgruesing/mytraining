"""Bedienung der 3D-Figuren in der App: Blickwinkel-Knöpfe, Ziehen zum Drehen, Abspielen, Positionsknöpfe, Hinweise,
3D im aufgeklappten Trainingsplan, Layout auf dem Handy (Bilder in tools/out/).

  python3 tools/check_3d_ui.py
"""
import asyncio, json
from playwright.async_api import async_playwright
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import URL, launch_args, out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(viewport={"width":1200,"height":900})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#uebungen"); await pg.wait_for_timeout(700)
        r = {}
        r['3d cards'] = await pg.evaluate("[...document.querySelectorAll('#exlist svg.f3, #plyolist svg.f3, #machlist svg.f3, #pillist svg.f3')].map(s => s.closest('.ex').id.slice(3))")
        r['steps'] = await pg.evaluate("Object.fromEntries(['swing','tgu','clean','halo','press'].map(id => [id, document.querySelectorAll('#ex-' + id + ' .step').length]))")
        await pg.click('#ex-swing .vw[data-th="90"]'); await pg.wait_for_timeout(800)
        r['after Vorn'] = await pg.evaluate("(() => { const p = __P3D.players().find(x => x.ex.id === 'swing' && !x.root.closest('.xp')); return [Math.round(p.theta), document.querySelector('#ex-swing .vw[data-th=\"90\"]').getAttribute('aria-pressed')]; })()")
        box = await (await pg.query_selector('#ex-swing svg.fig')).bounding_box()
        await pg.mouse.move(box['x'] + box['width']/2, box['y'] + box['height']/2); await pg.mouse.down()
        await pg.mouse.move(box['x'] + box['width']/2 - 60, box['y'] + box['height']/2, steps=6); await pg.mouse.up()
        r['after drag'] = await pg.evaluate("Math.round(__P3D.players().find(x => x.ex.id === 'swing').theta)")
        t0 = await pg.evaluate("__P3D.players().find(x => x.ex.id === 'swing').time"); await pg.wait_for_timeout(600)
        t1 = await pg.evaluate("__P3D.players().find(x => x.ex.id === 'swing').time")
        r['playing'] = round(t1 - t0, 2)
        await pg.click('#ex-tgu .step:nth-child(4)'); await pg.wait_for_timeout(100)
        r['tgu step 4'] = await pg.evaluate("[document.querySelector('#ex-tgu .phase').textContent, document.querySelector('#ex-tgu .play').textContent]")
        r['notes'] = await pg.evaluate("Object.fromEntries(['tgu','gorillaswing','crosslunge','swing'].map(id => [id, (document.querySelector('#ex-' + id + ' .note-view') || {}).textContent || '']))")
        r['aria'] = await pg.evaluate("document.querySelector('#ex-swing svg.fig').getAttribute('aria-label') + ' / ' + document.querySelector('#ex-press svg.fig').getAttribute('aria-label')")
        # plan panel
        await pg.goto(URL + "#plan"); await pg.wait_for_timeout(600)
        ids = await pg.evaluate("[...document.querySelectorAll('details.pi')].map(d => d.dataset.ex)")
        target = next((i for i in ids if i in ('swing','goblet','halo','deadlift','clean','thruster')), None)
        r['plan target'] = target
        if target:
            await pg.evaluate(f"(() => {{ const d = document.querySelector('details.pi[data-ex=\"{target}\"]'); d.open = true; d.dispatchEvent(new Event('toggle')); }})()"); await pg.wait_for_timeout(500)
            r['panel'] = await pg.evaluate(f"(() => {{ const d = document.querySelector('details.pi[data-ex=\"{target}\"]'); return [!!d.querySelector('svg.f3'), d.querySelectorAll('.vw').length, d.querySelectorAll('.fig path').length > 20]; }})()")
        # mobile layout
        mp = await b.new_page(viewport={"width":390,"height":844}, device_scale_factor=2, has_touch=True, is_mobile=True)
        await mp.goto(URL + "#uebungen"); await mp.wait_for_timeout(700)
        el = await mp.query_selector('#ex-tgu'); await el.scroll_into_view_if_needed(); await el.screenshot(path=out('a3_mobile.png'))
        r['touch-action'] = await mp.evaluate("getComputedStyle(document.querySelector('#ex-tgu svg.fig')).touchAction")
        pc = await b.new_page(viewport={"width":1200,"height":900})
        await pc.goto(URL + "#uebungen"); await pc.wait_for_timeout(700)
        el = await pc.query_selector('#ex-swing'); await el.scroll_into_view_if_needed(); await el.screenshot(path=out('a3_desktop.png'))
        for k, v in r.items(): print(k, '=>', v)
        print('errors', errs); await b.close()
asyncio.run(main())
