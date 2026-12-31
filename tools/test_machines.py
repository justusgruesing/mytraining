"""Test für den Reiter Geräte.

Prüft: Maschinen, Kabelturm, Kurzhantel, Langhantel und Landmine mit 3D-Figur im eigenen Reiter, den Filter dort, Gewicht in kg per Knopf und per Tastatur, eigenes Workout im Plan,
Eintrag im Kalender, Statistik, und dass Glocken-Einstellung, Sicherung und Import die Gerätegewichte nicht verändern.
Bricht mit Exit-Code 1 ab, wenn etwas nicht stimmt.

  python3 tools/test_machines.py
"""
import asyncio
import datetime
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import CALM, go_js, URL, launch_args, out
from playwright.async_api import async_playwright

fails = []
IDS = ['legpress', 'sllegpress', 'legext', 'legcurl', 'adductor', 'abductor', 'latpull', 'rowmachine', 'chestpress', 'butterfly', 'shoulderpress', 'pulloverm', 'backextm', 'abmachine', 'rotationm', 'hyperext', 'calfmachine']
CABLE = ['cablepush', 'cablecurl', 'cableface', 'cablefly', 'cablereverse', 'cablerow', 'cablepullover', 'cablelateral', 'cablechop', 'pallof', 'cablekick']
DB = ['dbbench', 'dbincline', 'dbfly', 'dbpress', 'dblateral', 'dbreverse', 'dbrow', 'dbcurl', 'dbskull', 'dbsplit', 'dbrdl']
BAR = ['bbsquat', 'bbdeadlift', 'bbrdl', 'bblunge', 'bbrow', 'bbbench', 'bbpress']
LM = ['lmpress', 'lmrow', 'lmsquat', 'lmlunge', 'lmrotation']


def check(name, ok, info=''):
    print(('ok    ' if ok else 'FEHLER') + ' ' + name + (f'  ({info})' if info != '' else ''))
    if not ok:
        fails.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        ctx = await b.new_context(viewport={'width': 1024, 'height': 1366}, accept_downloads=True); await ctx.add_init_script(CALM)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL); await pg.wait_for_timeout(500)
        store = lambda k: pg.evaluate(f"JSON.parse(localStorage.getItem('{k}') || 'null')")
        PLAN, SESS = 'kb-homegym-plan-v1', 'mytraining-sessions-v1'
        today = datetime.date.today().isoformat()

        # 1) tab and cards
        await pg.evaluate(go_js('geraete')); await pg.wait_for_timeout(300)
        grp = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('#machlist .grp')].map(g => [g.dataset.grp, [...g.querySelectorAll('.ex')].map(e => e.id.slice(3))]))")
        check('Fünf Abschnitte in der richtigen Reihenfolge', list(grp) == ['geraet', 'kabel', 'kurzhantel', 'langhantel', 'landmine'] and grp == {'geraet': IDS, 'kabel': CABLE, 'kurzhantel': DB, 'langhantel': BAR, 'landmine': LM}, {k: len(v) for k, v in grp.items()})
        n = len(IDS + CABLE + DB + BAR + LM)
        dup = await pg.evaluate("(l => l.filter((x, i) => l.indexOf(x) !== i))(__KB.EX.map(e => e.id))")
        check('Jede Kennung nur einmal, 163 Übungen', not dup and await pg.evaluate('__KB.EX.length') == 163, dup or '')
        check('Zu jeder Übung gehört genau eine 3D-Figur', await pg.evaluate("__KB.EX.every(e => __P3D.A3[e.id]) && Object.keys(__P3D.A3).length === __KB.EX.length"))
        check('Alle mit 3D-Figur', await pg.locator('#machlist svg.f3').count() == n, n)
        check('Nicht in der Übungsliste', await pg.locator('#exlist [data-group=geraet], #exlist [data-group=langhantel], #exlist [data-group=landmine]').count() == 0)
        check('Kein Filterknopf dafür in Übungen', await pg.locator('#chips [data-g=geraet], #chips [data-g=langhantel], #chips [data-g=landmine]').count() == 0)
        await pg.click('#gymchips [data-g=landmine]')
        vis = await pg.evaluate("[...document.querySelectorAll('#machlist .ex')].filter(e => e.offsetParent).map(e => e.id.slice(3))")
        check('Filter zeigt nur Landmine', vis == LM, vis)
        await pg.click('#gymchips [data-g=all]')
        check('Schwimmer steht bei Mobility', await pg.locator('#moblist [data-grp=mobil] #ex-swimmer svg.f3').count() == 1)
        check('Langhantel zählt die Stange mit', 'mit Stange' in await pg.inner_text('#ex-bbsquat .wsel') and 'mit Stange' not in await pg.inner_text('#ex-latpull .wsel'))
        await pg.click('#ex-bbsquat .kgf button[data-d="1"]')
        lab = {e: await pg.inner_text(f'#ex-{e} .wsel-lab') for e in ('dbbench', 'dbrow', 'cablefly', 'cablerow')}
        check('Gewicht pro Hantel und pro Seite', lab == {'dbbench': 'Dein Gewicht pro Hantel', 'dbrow': 'Dein Gewicht', 'cablefly': 'Dein Gewicht pro Seite', 'cablerow': 'Dein Gewicht'}, lab)
        check('Langhantel in 2,5-kg-Schritten', await pg.input_value('#ex-bbsquat .kg-in') == '42,5')

        # 2) weight on the card: buttons, typing with a comma, nonsense, lower limit
        f = '#ex-latpull .kg-in'
        check('Startgewicht', await pg.input_value(f) == '40')
        await pg.click('#ex-latpull .kgf button[data-d="1"]')
        check('Plus geht 5 kg hoch', await pg.input_value(f) == '45' and (await store(PLAN))['weights']['latpull'] == [45])
        await pg.fill(f, '52,5'); await pg.keyboard.press('Enter')
        check('Eingabe mit Komma', (await store(PLAN))['weights']['latpull'] == [52.5] and await pg.input_value(f) == '52,5')
        await pg.fill(f, 'abc'); await pg.keyboard.press('Enter')
        check('Unsinn wird verworfen', await pg.input_value(f) == '52,5' and (await store(PLAN))['weights']['latpull'] == [52.5])
        await pg.fill('#ex-shoulderpress .kg-in', '2,5'); await pg.keyboard.press('Enter')
        check('Untergrenze sperrt Minus', await pg.get_attribute('#ex-shoulderpress .kgf button[data-d="-1"]', 'aria-disabled') == 'true')
        await pg.fill('#ex-shoulderpress .kg-in', '20'); await pg.keyboard.press('Enter')
        check('Startwert wird nicht extra gespeichert', 'shoulderpress' not in (await store(PLAN))['weights'])

        # 3) the bells leave machine weights alone
        await pg.click('.tabbar a[data-tab=infos]'); await pg.click('#bellSet [data-kg="12"]'); await pg.click('#bellSet [data-kg="24"]')
        w = (await store(PLAN))['weights'].get('latpull')
        check('Glocken ändern lässt Gerätegewicht stehen', w == [52.5], w)
        check('Geräte nicht unter den Glocken aufgeführt', 'Latzug' not in await pg.inner_text('#rackInfo'))
        await pg.click('#bellSet [data-kg="24"]'); await pg.click('#bellSet [data-kg="12"]')

        # 4) a workout with machines in the plan
        await pg.click('.tabbar a[data-tab=plan]'); await pg.click('[data-act=edit]'); await pg.click('[data-act=addw]'); await pg.wait_for_timeout(150)
        wi = await pg.evaluate("Math.max(...[...document.querySelectorAll('[data-act=add]')].map(s => +s.dataset.wi).filter(n => !isNaN(n)))")
        for x in ['latpull', 'legpress']:
            await pg.select_option(f'[data-act=add][data-wi="{wi}"]', x); await pg.wait_for_timeout(80)
        row = f'li[data-wi="{wi}"][data-i="0"]'
        check('Gewichtsfeld im Plan-Editor', await pg.input_value(row + ' .kg-in') == '52,5')
        await pg.fill(row + ' .kg-in', '55'); await pg.click('[data-act=edit]'); await pg.wait_for_timeout(150)
        key = (await store(PLAN))['workouts'][wi]['key']
        check('Nach dem Tippen reicht ein Klick auf Fertig', await pg.locator('#plan li.ed').count() == 0)
        gear = await pg.evaluate("[...document.querySelectorAll('#plan .gear[data-ex=latpull]')].map(g => g.textContent.trim())")
        check('Plan zeigt 55 kg', gear == ['55 kg'], gear)

        # 5) calendar entry
        await pg.click('.tabbar a[data-tab=kalender]'); await pg.click(f'.cd[data-date="{today}"]'); await pg.click(f'#daySheet .sh-opt[data-k="{key}"]')
        await pg.click('#daySheet button[data-act=lg-open][data-i="0"]')
        check('Eintrag übernimmt dein Gewicht', await pg.input_value('#daySheet .kg-in') == '55')
        await pg.fill('#daySheet .kg-in', '57,5')
        check('Zeile aktualisiert sich beim Tippen', '57,5' in await pg.inner_text('#daySheet .lg-row.open .lg-sum'))
        await pg.click('#daySheet [data-act=day-close]'); await pg.wait_for_timeout(100)
        check('Ein Klick auf Fertig genügt', not await pg.evaluate("document.getElementById('daySheet').open"))
        it = (await store(SESS))[today][key]['items']
        check('Gewicht im Eintrag gespeichert', it[0]['kg'] == [57.5] and it[1]['kg'] == [80], [x['kg'] for x in it])
        await pg.click(f'.cd[data-date="{today}"]'); await pg.click('#daySheet button[data-act=lg-open][data-i="1"]'); await pg.click('#daySheet .kgf button[data-d="1"]')
        check('Plus im Eintrag', (await store(SESS))[today][key]['items'][1]['kg'] == [85])
        await pg.click('#daySheet [data-act=day-close]')
        check('Vorgabe bleibt unverändert', (await store(PLAN))['weights'].get('legpress') is None)

        # 6) statistics
        await pg.click('.tabbar a[data-tab=statistik]'); await pg.select_option('select[data-act=st-ex]', 'latpull'); await pg.wait_for_timeout(150)
        tx = await pg.inner_text('#stProg')
        check('Fortschritt mit Gerätegewicht', 'Höchstes Gewicht: 57,5' in tx and 'Glocke' not in tx)
        nums = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('.mrow:not(.hrow)')].map(r => [r.querySelector('.mname').textContent, +r.querySelector('.mnum.m b').textContent]))")
        check('Muskeln zählen mit', nums['breiter Rückenmuskel'] == 3 and nums['Gesäß'] == 3, {k: v for k, v in nums.items() if v})

        # 7) backup and import on another device
        await pg.click('.tabbar a[data-tab=kalender]')
        async with pg.expect_download() as dl:
            await pg.evaluate(go_js('einstellungen')); await pg.click('#bakCard [data-act="export"]')
        bp = out('backup_mach.json'); await (await dl.value).save_as(bp)
        ctx2 = await b.new_context(viewport={'width': 390, 'height': 844}); await ctx2.add_init_script(CALM); p2 = await ctx2.new_page(); e2 = []
        p2.on('pageerror', lambda e: e2.append(str(e))); p2.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await p2.goto(URL); await p2.wait_for_timeout(400); await p2.set_input_files('#dataFile', bp); await p2.wait_for_timeout(400)
        w2 = await p2.evaluate(f"JSON.parse(localStorage.getItem('{PLAN}')).weights.latpull"); s2 = await p2.evaluate(f"JSON.parse(localStorage.getItem('{SESS}'))['{today}']['{key}'].items[0].kg")
        check('Import behält krumme Gerätegewichte', w2 == [55] and s2 == [57.5], [w2, s2])

        # 8) six tabs fit on small phones
        for w in (390, 375, 320):
            await p2.set_viewport_size({'width': w, 'height': 800}); await p2.wait_for_timeout(60)
            r = await p2.evaluate("""() => { const a = [...document.querySelectorAll('.tabbar a')]; const t = a.map(x => { const s = x.lastElementChild; const q = document.createRange(); q.selectNodeContents(s); const b = q.getBoundingClientRect(), c = x.getBoundingClientRect(); return [b.left - c.left, c.right - b.right]; });
              return {n: a.length, over: document.documentElement.scrollWidth - innerWidth, min: Math.min(...t.flat())}; }""")
            check(f'Sechs Reiter passen bei {w} px', r['n'] == 6 and r['over'] <= 0 and r['min'] >= 0, round(r['min'], 1))
        check('Keine Seitenfehler', not errs and not e2, errs + e2)
        await b.close()
    sys.exit(1 if fails else 0)

asyncio.run(main())
