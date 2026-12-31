"""App-Test: Reiter Sprung, Workout E, mehrere Workouts an einem Tag im Kalender, Aufräumen alter Kalenderdaten.
Gibt die gefundenen Werte und Seitenfehler aus.

  python3 tools/test_calendar_plyo.py
"""
import asyncio, json
from playwright.async_api import async_playwright
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import CALM, go_js, URL, launch_args, out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        res = {}
        ctx = await b.new_context(**p.devices['iPhone 13']); await ctx.add_init_script(CALM); pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL + "#plan"); await pg.wait_for_timeout(600)
        res['tabs'] = await pg.evaluate("[...document.querySelectorAll('.tabbar a')].map(a => a.textContent)")
        res['cards'] = await pg.evaluate("[...document.querySelectorAll('#planTables .ch h3')].map(h => h.textContent)")
        res['status'] = await pg.evaluate("document.querySelector('.tstat').textContent")
        tb = await pg.query_selector('.tabbar'); await tb.screenshot(path=out('w_tabbar.png'))
        cards = await pg.query_selector_all('#planTables .card'); await cards[4].screenshot(path=out('w_cardE.png'))
        # sprung tab
        await pg.evaluate(go_js('sprung')); await pg.wait_for_timeout(400)
        res['plyoCards'] = await pg.evaluate("[...document.querySelectorAll('#plyolist .ex')].map(e => e.id)")
        res['plyoWsel'] = await pg.evaluate("document.querySelectorAll('#plyolist .wsel').length")
        await pg.screenshot(path=out('w_sprung1.png'))
        await pg.evaluate("window.scrollBy(0, 640)"); await pg.wait_for_timeout(200); await pg.screenshot(path=out('w_sprung2.png'))
        await pg.evaluate("document.getElementById('ex-cmj').scrollIntoView()"); await pg.wait_for_timeout(600); await pg.screenshot(path=out('w_cmj.png'))
        # uebungen: no plyo, chips
        await pg.evaluate(go_js('uebungen')); await pg.wait_for_timeout(300)
        res['chips'] = await pg.evaluate("[...document.querySelectorAll('.chip')].map(c => c.textContent)")
        res['exCount'] = await pg.evaluate("document.querySelectorAll('#exlist .ex').length")
        res['heading'] = await pg.evaluate("document.querySelector('#uebungen h2').textContent")
        await pg.click('.chip[data-g="beine"]'); await pg.wait_for_timeout(300)
        res['beine'] = await pg.evaluate("[...document.querySelectorAll('#exlist .ex')].filter(e => !e.hidden).map(e => e.id).join(',')")
        res['plyoStillVisible'] = await pg.evaluate("[...document.querySelectorAll('#plyolist .ex')].filter(e => e.hidden).length")
        res['nordicWsel'] = await pg.evaluate("!!document.querySelector('#ex-nordic .wsel')")
        res['gmWsel'] = await pg.evaluate("!!document.querySelector('#ex-goodmorning .wsel')")
        # calendar: a tap on an empty day saves the workout and shows its exercises; then add a second one
        await pg.click('.tabbar a[data-tab="kalender"]'); await pg.wait_for_timeout(300)
        await pg.evaluate("localStorage.setItem('mytraining-log-v1', '{}')")
        d = await pg.evaluate("document.querySelector('.cd[data-date]').dataset.date")
        await pg.click(f'.cd[data-date="{d}"]'); await pg.wait_for_timeout(200)
        await pg.click('.sh-opt[data-k="E"]'); await pg.wait_for_timeout(200)
        res['afterFirst'] = [await pg.evaluate("JSON.parse(localStorage.getItem('mytraining-log-v1'))"), await pg.evaluate("document.getElementById('daySheet').open")]
        await pg.click('[data-act="day-close"]'); await pg.wait_for_timeout(100)
        await pg.click(f'.cd[data-date="{d}"]'); await pg.wait_for_timeout(200)
        await pg.click('.sh-opt[data-k="A"]'); await pg.wait_for_timeout(200)
        res['afterSecond'] = [await pg.evaluate("JSON.parse(localStorage.getItem('mytraining-log-v1'))"), await pg.evaluate("document.getElementById('daySheet').open")]
        await pg.screenshot(path=out('w_sheet.png'))
        await pg.click('.sh-opt[data-k="D"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-act="day-close"]'); await pg.wait_for_timeout(200)
        res['three'] = await pg.evaluate("JSON.parse(localStorage.getItem('mytraining-log-v1'))")
        res['cell'] = await pg.evaluate(f"(() => {{ const c = document.querySelector('.cd[data-date=\"{d}\"]'); return [c.querySelector('.dk').textContent, c.getAttribute('aria-label'), getComputedStyle(c).backgroundImage.slice(0,60)]; }})()")
        res['stats'] = await pg.evaluate("[...document.querySelectorAll('#calStats p')].map(p => p.textContent)")
        await pg.evaluate("document.getElementById('cal').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=out('w_cal.png'))
        # toggle off two -> one, then off last -> deleted
        await pg.click(f'.cd[data-date="{d}"]'); await pg.wait_for_timeout(200)
        await pg.click('.sh-opt[data-k="A"]'); await pg.click('.sh-opt[data-k="D"]'); await pg.wait_for_timeout(100)
        res['toggledOff'] = await pg.evaluate("JSON.parse(localStorage.getItem('mytraining-log-v1'))")
        await pg.click('.sh-opt[data-k="E"]'); await pg.wait_for_timeout(100)
        res['allOff'] = [await pg.evaluate("JSON.parse(localStorage.getItem('mytraining-log-v1'))"), await pg.evaluate("document.querySelector('.sh-sub').textContent")]
        await pg.click('[data-act="day-close"]')
        # old single-letter log still accepted, junk dropped
        await pg.evaluate("localStorage.setItem('mytraining-log-v1', JSON.stringify({'2026-12-01':'A','2026-12-02':'DA','2026-12-03':'X','2026-12-04':'AA+'}))"); await pg.reload(); await pg.wait_for_timeout(400)
        res['cleaned'] = await pg.evaluate("Object.keys(window.__KB) && JSON.stringify((() => { const k = 'mytraining-log-v1'; return JSON.parse(localStorage.getItem(k)); })())")
        res['cleanedCells'] = await pg.evaluate("[...document.querySelectorAll('.cd.done .dk')].map(x => x.textContent)")
        res['errs1'] = errs; await ctx.close()
        # migration: custom plan with A-D only -> E appended once
        ctx = await b.new_context(**p.devices['iPhone 13']); await ctx.add_init_script(CALM); pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#plan")
        old = await pg.evaluate("(() => { const d = JSON.parse(document.getElementById('plan-data').textContent); d.workouts = d.workouts.slice(0,4); d.workouts[0].items[0].dose = '6 × 10'; return JSON.stringify(d); })()")
        await pg.evaluate(f"localStorage.clear(); localStorage.setItem('mytraining-mobility-v1','1'); localStorage.setItem('kb-homegym-plan-v1', {json.dumps(old)})"); await pg.reload(); await pg.wait_for_timeout(500)
        res['migE'] = await pg.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1')).workouts.map(w => w.key + ':' + w.title + ':' + w.items.length)")
        old2 = await pg.evaluate("(() => { const d = JSON.parse(document.getElementById('plan-data').textContent); d.workouts = d.workouts.slice(0,3); d.workouts[0].items[0].dose = '6 × 10'; return JSON.stringify(d); })()")
        await pg.evaluate(f"localStorage.clear(); localStorage.setItem('kb-homegym-plan-v1', {json.dumps(old2)})"); await pg.reload(); await pg.wait_for_timeout(500)
        res['migDE'] = await pg.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1')).workouts.map(w => w.key + ':' + w.title)")
        res['errs2'] = errs; await ctx.close()
        for k, v in res.items(): print(k, '=>', v)
        await b.close()
asyncio.run(main())
