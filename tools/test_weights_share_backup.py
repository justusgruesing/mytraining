"""App-Test: Gewichte pro Übung, „Meine Glocken“, Plan teilen, Daten sichern, Import bei einem Freund und Wiederherstellen.
Gibt die gefundenen Werte und Seitenfehler aus.

  python3 tools/test_weights_share_backup.py
"""
import asyncio, json, datetime
from playwright.async_api import async_playwright
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import CALM, go_js, URL, launch_args, out
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        ctx = await b.new_context(**p.devices['iPhone 13'], accept_downloads=True); await ctx.add_init_script(CALM)
        pg = await ctx.new_page(); errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        g = lambda id: pg.eval_on_selector_all(f'details[data-ex="{id}"] .gear', 'g=>g.map(x=>x.textContent)')
        print('default: swing', await g('swing'), 'press', await g('press'), 'gorillarow', await g('gorillarow'), '| status', await pg.text_content('.tstat'))
        await pg.click('.tabbar a[data-tab="infos"]'); await pg.wait_for_timeout(300)
        print('rack roles', await pg.eval_on_selector_all('#rackInfo h3', 'e=>e.map(x=>x.textContent)'), '| total', (await pg.text_content('#bellTotal'))[:40])
        await pg.screenshot(path=out('b_infos_std.png'))
        # a friend with 12 and 20 kg
        for kg in (8,16,24,12,20):
            await pg.click(f'#bellSet .wbtn[data-kg="{kg}"]'); await pg.wait_for_timeout(80)
        print('bells', await pg.evaluate("localStorage.getItem('mytraining-bells-v1')"), '| msg', await pg.text_content('.bs-msg'))
        await pg.screenshot(path=out('b_infos_12_20.png'), full_page=False)
        await pg.click('.tabbar a[data-tab="plan"]'); await pg.wait_for_timeout(300)
        print('12/20: swing', await g('swing'), 'press', await g('press'), 'gorillarow', await g('gorillarow'), 'halo', await g('halo'), '| status', await pg.text_content('.tstat'))
        await pg.evaluate(go_js('uebungen')); await pg.wait_for_timeout(300)
        print('card choices swing', await pg.eval_on_selector_all('#ex-swing .wsel .wbtn', 'b=>b.map(x=>x.dataset.kg+":"+x.getAttribute("aria-pressed"))'))
        # log a training, then share plan only
        await pg.click('.tabbar a[data-tab="kalender"]'); await pg.wait_for_timeout(200)
        t = datetime.date.today().isoformat()
        await pg.click(f'.cd[data-date="{t}"]'); await pg.click('.sh-opt[data-k="A"]'); await pg.wait_for_timeout(200)
        await pg.click('[data-act="day-close"]'); await pg.wait_for_timeout(100)
        await pg.click('.tabbar a[data-tab="plan"]'); await pg.wait_for_timeout(200)
        async with pg.expect_download() as dl:
            await pg.click('#planTools [data-act="share"]'); await pg.click('#profSheet [data-act="share-file"]')
        d = await dl.value; sp=out('share.json'); await d.save_as(sp); j=json.load(open(sp))
        print('share file', d.suggested_filename, sorted(j.keys()), 'has log', 'log' in j)
        async with pg.expect_download() as dl:
            await pg.evaluate(go_js('einstellungen')); await pg.click('#bakCard [data-act="export"]')
        d = await dl.value; bp=out('backup.json'); await d.save_as(bp); j=json.load(open(bp))
        print('backup file', d.suggested_filename, sorted(j.keys()), j['bells'], j['log'])
        # friend 2 (fresh device): import shared plan -> calendar stays empty, bells stay default
        ctx2 = await b.new_context(**p.devices['iPhone 13']); await ctx2.add_init_script(CALM); p2 = await ctx2.new_page(); e2=[]
        p2.on("pageerror", lambda e: e2.append(str(e))); p2.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await p2.goto(URL); await p2.wait_for_timeout(700)
        await p2.set_input_files('#dataFile', sp); await p2.wait_for_timeout(500)
        print('friend import:', await p2.text_content('.tstat'), '| log', await p2.evaluate("localStorage.getItem('mytraining-log-v1')"), '| bells', await p2.evaluate("localStorage.getItem('mytraining-bells-v1')"))
        print('friend swing', await p2.eval_on_selector_all('details[data-ex="swing"] .gear','g=>g.map(x=>x.textContent)'))
        # restore backup on fresh device
        ctx3 = await b.new_context(**p.devices['iPhone 13']); await ctx3.add_init_script(CALM); p3 = await ctx3.new_page()
        p3.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await p3.goto(URL); await p3.wait_for_timeout(700)
        await p3.set_input_files('#dataFile', bp); await p3.wait_for_timeout(500)
        print('restore:', await p3.text_content('.tstat'), '| bells', await p3.evaluate("localStorage.getItem('mytraining-bells-v1')"), '| log', await p3.evaluate("localStorage.getItem('mytraining-log-v1')"))
        print('errors', errs, e2); await b.close()
asyncio.run(main())
