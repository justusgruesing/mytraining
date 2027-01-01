"""App-Test: Mobility-Übungen, Filter, Workout D im Standardplan, Übernahme in eigene Pläne, Kalenderfarben.
Gibt die gefundenen Werte und Seitenfehler aus.

  python3 tools/test_mobility_plan.py
"""
import asyncio, json
from playwright.async_api import async_playwright
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import CALM, go_js, URL, launch_args, out, month_js
LOG = {"2026-12-01":"A","2026-12-03":"B","2026-12-05":"C","2026-12-06":"D","2026-12-08":"A","2026-12-10":"B","2026-12-12":"+",
       "2026-12-14":"A","2026-12-16":"B","2026-12-18":"C","2026-12-20":"D","2026-12-21":"A","2026-12-23":"B","2026-12-27":"D","2026-12-28":"A","2026-12-29":"D"}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        res = {}
        # 1) fresh device: default plan has D, colours, legend
        ctx = await b.new_context(**p.devices['iPhone 13']); await ctx.add_init_script(CALM); pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#plan"); await pg.evaluate(f"localStorage.setItem('mytraining-log-v1', '{json.dumps(LOG)}')"); await pg.reload(); await pg.wait_for_timeout(600)
        res['cards'] = await pg.evaluate("[...document.querySelectorAll('#planTables .ch h3')].map(h => h.textContent)")
        res['status'] = await pg.evaluate("document.querySelector('.tstat').textContent")
        res['dayColor'] = await pg.evaluate("getComputedStyle(document.querySelector('.day.on')).backgroundColor")
        await pg.screenshot(path=out('v_plan_top.png'))
        await pg.click('#planTables .card:nth-child(4) .wk-t'); await pg.evaluate("document.querySelector('#planTables .card:nth-child(4)').scrollIntoView()"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=out('v_plan_D.png'))
        # open an item in D
        await pg.evaluate("document.querySelector('#planTables .card:nth-child(4) details.pi').open = true"); await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('#planTables .card:nth-child(4) details.pi').scrollIntoView()"); await pg.wait_for_timeout(300)
        await pg.screenshot(path=out('v_plan_D_open.png'))
        res['wselInD'] = await pg.evaluate("!!document.querySelector('#planTables .card:nth-child(4) details.pi .wsel')")
        # calendar
        await pg.click('.tabbar a[data-tab="kalender"]'); await pg.wait_for_timeout(300); await pg.evaluate(month_js('2026-12-30'))
        res['doneColors'] = await pg.evaluate("[...document.querySelectorAll('.cd.done')].slice(0,5).map(c => c.querySelector('.dk').textContent + ' ' + getComputedStyle(c).backgroundColor)")
        res['week'] = await pg.evaluate("document.querySelectorAll('#calStats p')[1].textContent")
        res['month'] = await pg.evaluate("document.querySelectorAll('#calStats p')[0].textContent")
        await pg.evaluate("document.getElementById('cal').scrollIntoView()"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=out('v_cal1.png'))
        await pg.evaluate("window.scrollBy(0, 420)"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=out('v_cal2.png'))
        await pg.click('.cd[data-date="2026-12-30"]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=out('v_sheet.png'))
        res['sheetOpts'] = await pg.evaluate("[...document.querySelectorAll('.sh-opt')].map(o => o.textContent.trim())")
        await pg.click('.sh-opt[data-k="D"]'); await pg.wait_for_timeout(200)
        res['logged30'] = await pg.evaluate("JSON.parse(localStorage.getItem('mytraining-log-v1'))['2026-12-30']")
        await pg.click('[data-act="day-close"]'); await pg.wait_for_timeout(100)
        # the area Mobility; the exercises for home leave it out
        await pg.evaluate(go_js('mobility')); await pg.wait_for_timeout(400)
        res['visible'] = await pg.evaluate("[...document.querySelectorAll('.ex')].filter(e => e.offsetHeight).map(e => e.id)")
        await pg.evaluate(go_js('heim')); await pg.click('.chip[data-g="beine"]'); await pg.wait_for_timeout(300)
        res['beineHasMob'] = await pg.evaluate("[...document.querySelectorAll('#exlist .ex')].filter(e => !e.hidden && e.dataset.group === 'mobil').length")
        await pg.evaluate(go_js('mobility')); await pg.wait_for_timeout(300)
        await pg.evaluate("document.getElementById('ex-catcow').scrollIntoView()"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=out('v_ex_catcow.png'))
        await pg.evaluate("document.getElementById('ex-pry').scrollIntoView()"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=out('v_ex_pry.png'))
        res['heading'] = await pg.evaluate("document.querySelector('#uebungen h2').textContent")
        res['errs1'] = errs; await ctx.close()
        # 2) existing custom plan without mobility -> D added once
        ctx = await b.new_context(**p.devices['iPhone 13']); await ctx.add_init_script(CALM); pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL + "#plan")
        old = await pg.evaluate("(() => { const d = JSON.parse(document.getElementById('plan-data').textContent); d.workouts = d.workouts.slice(0,3); d.workouts[0].items[0].dose = '6 × 10'; return JSON.stringify(d); })()")
        await pg.evaluate(f"localStorage.clear(); localStorage.setItem('kb-homegym-plan-v1', {json.dumps(old)})"); await pg.reload(); await pg.wait_for_timeout(500)
        res['migrated'] = await pg.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1')).workouts.map(w => w.key + ':' + w.title + ':' + w.items.length)")
        res['keptDose'] = await pg.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1')).workouts[0].items[0].dose")
        # delete D, reload: must not come back
        await pg.evaluate("(() => { const p = JSON.parse(localStorage.getItem('kb-homegym-plan-v1')); p.workouts.pop(); localStorage.setItem('kb-homegym-plan-v1', JSON.stringify(p)); })()")
        await pg.reload(); await pg.wait_for_timeout(400)
        res['afterDelete'] = await pg.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1')).workouts.length")
        res['errs2'] = errs; await ctx.close()
        for k, v in res.items(): print(k, '=>', v)
        await b.close()
asyncio.run(main())
