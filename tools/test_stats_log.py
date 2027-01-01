"""Test für Trainingsdetails und Statistik.

Prüft: Sätze × Wdh. pro Übung einstellen, ein Training im Kalender mit Details eintragen (abhaken, Werte ändern,
Übung tauschen und hinzufügen), alte Einträge ohne Details, den Reiter Statistik, und dass Sicherung und Import die
Details mitnehmen. Bricht mit Exit-Code 1 ab, wenn etwas nicht stimmt.

  python3 tools/test_stats_log.py
"""
import asyncio
import datetime
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import CALM, go_js, URL, launch_args, out, achoose, month_js
from playwright.async_api import async_playwright

fails = []


def check(name, ok, info=''):
    print(('ok    ' if ok else 'FEHLER') + ' ' + name + (f'  ({info})' if info else ''))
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
        today = datetime.date.today()
        t = today.isoformat()

        # 1) sets × reps on the exercise card
        await pg.evaluate(go_js('uebungen')); await pg.wait_for_timeout(200)
        txt = lambda: pg.inner_text('#ex-goblet .dsel')
        check('Vorgabe aus der Empfehlung (3 × 8–12 → 3 × 8)', '3' in await txt() and '8' in await txt(), (await txt()).replace('\n', ' '))
        for _ in range(2):
            await pg.click('#ex-goblet .dsel button[data-f=r][data-d="1"]')
        await pg.click('#ex-goblet .dsel button[data-f=s][data-d="1"]')
        doses = await pg.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1')).doses")
        check('Vorgabe gespeichert', doses.get('goblet') == {'s': 4, 'r': 10}, doses)
        carry = await pg.inner_text('#ex-carry .dsel')
        check('Einheit Meter beim Suitcase Carry', 'm pro Seite' in carry, carry.replace('\n', ' '))
        for _ in range(3):
            await pg.click('#ex-goblet .dsel button[data-f=s][data-d="-1"]')
        await pg.click('#ex-goblet .dsel button[data-f=s][data-d="-1"]', force=True)   # at the lower limit nothing happens
        lo = await pg.evaluate("document.querySelector('#ex-goblet .dsel button[data-f=s][data-d=\"-1\"]').getAttribute('aria-disabled')")
        check('Untergrenze 1 Satz', lo == 'true' and '1' in await txt(), (await txt()).replace('\n', ' '))
        for _ in range(2):
            await pg.click('#ex-goblet .dsel button[data-f=s][data-d="1"]')  # back to 3 × 10

        # 2) enter a training with details
        await pg.click('.tabbar a[data-tab=kalender]'); await pg.wait_for_timeout(200)
        await pg.click(f'.cd[data-date="{t}"]'); await pg.click('#daySheet .sh-opt[data-k=A]'); await pg.wait_for_timeout(150)
        check('Blatt bleibt offen und zeigt die Übungen', await pg.evaluate("document.getElementById('daySheet').open") and await pg.locator('#daySheet .lg-row').count() > 3)
        plan_a = await pg.evaluate("JSON.parse(document.getElementById('plan-data').textContent).workouts.find(w => w.key === 'A').items.map(x => x.id)")
        gi = plan_a.index('goblet')
        s = await pg.evaluate(f"JSON.parse(localStorage.getItem('mytraining-sessions-v1'))['{t}'].A.items[{gi}]")
        check('Vorgabe als Standardwert im Eintrag', s['s'] == 3 and s['r'] == 10 and s['done'], s)
        await pg.click(f'#daySheet button[data-act=lg-done][data-i="{gi}"]')
        await pg.click('#daySheet button[data-act=lg-open][data-i="0"]')
        await pg.click('#daySheet button[data-act=lg-step][data-i="0"][data-f=r][data-d="1"]')
        await pg.click('#daySheet button[data-act=lg-kg][data-i="0"][data-kg="16"]')
        await pg.click('#daySheet [data-act=lg-swap][data-i="0"]'); await achoose(pg, 'deadlift')
        await pg.click('#daySheet button[data-act=lg-add][data-k=A]')
        await achoose(pg, 'curl')
        await pg.click('#daySheet [data-act=day-close]')
        A = await pg.evaluate(f"JSON.parse(localStorage.getItem('mytraining-sessions-v1'))['{t}'].A")
        it0, itg, last = A['items'][0], A['items'][gi], A['items'][-1]
        check('Übung getauscht, Original gemerkt', it0['id'] == 'deadlift' and it0.get('for') == plan_a[0], it0)
        check('Abgewählte Übung gespeichert', itg['done'] is False, itg)
        check('Zusätzliche Übung gespeichert', last['id'] == 'curl' and last.get('add') is True, last)
        check('Aufwärmen abgehakt', A['warm'] is True)

        # weight picks: one bell for single-bell exercises
        await pg.click(f'.cd[data-date="{t}"]')
        ri = plan_a.index('row') if 'row' in plan_a else 1
        await pg.click(f'#daySheet button[data-act=lg-open][data-i="{ri}"]')
        await pg.click(f'#daySheet button[data-act=lg-kg][data-i="{ri}"][data-kg="8"]')
        row = await pg.evaluate(f"JSON.parse(localStorage.getItem('mytraining-sessions-v1'))['{t}'].A.items[{ri}]")
        check('Ein Tipp wählt genau eine Glocke', row['kg'] == [8], row)
        await pg.click('#daySheet [data-act=day-close]')

        # 3) an old entry without details, and a removed workout
        y = (today - datetime.timedelta(days=2)).isoformat()
        await pg.evaluate(f"(() => {{ const l = JSON.parse(localStorage.getItem('mytraining-log-v1')); l['{y}'] = 'B'; localStorage.setItem('mytraining-log-v1', JSON.stringify(l)); }})()")
        await pg.reload(); await pg.wait_for_timeout(300)
        await pg.click('.tabbar a[data-tab=kalender]'); await pg.evaluate(month_js(y)); await pg.click(f'.cd[data-date="{y}"]'); await pg.wait_for_timeout(150)
        check('Alter Eintrag zeigt Hinweis', 'bevor es Details gab' in await pg.inner_text('#daySheet'))
        check('Ansehen legt keine Details an', await pg.evaluate(f"!(JSON.parse(localStorage.getItem('mytraining-sessions-v1'))['{y}'])"))
        await pg.click('#daySheet button[data-act=lg-done][data-i="0"]')
        check('Änderung legt Details an', await pg.evaluate(f"JSON.parse(localStorage.getItem('mytraining-sessions-v1'))['{y}'].B.items[0].done === false"))
        await pg.click('#daySheet .sh-opt[data-k="+"]'); await pg.click('#daySheet .sh-opt[data-k="+"]')
        check('Entferntes Training verliert seine Details', await pg.evaluate(f"!JSON.parse(localStorage.getItem('mytraining-sessions-v1'))['{y}']['+']"))
        await pg.click('#daySheet [data-act=day-close]')

        # 4) statistics
        await pg.click('.tabbar a[data-tab=statistik]'); await pg.wait_for_timeout(300)
        tiles = await pg.inner_text('.st-tiles')
        check('Kacheln zeigen 2 Trainings', tiles.split('\n')[1].strip() == '2', tiles.replace('\n', ' | '))
        check('Häufigkeit gezeichnet', await pg.locator('#stFreq svg path, #stFreq svg rect:not(.hit)').count() > 0)
        mus = await pg.inner_text('#stMus .mlist:not(.hlist)')
        check('Muskelgruppen gelistet', 'Gesäß' in mus and 'heute' in mus)
        opts = await pg.evaluate("[...document.querySelectorAll('select[data-act=st-ex] option')].map(o => o.value)")
        check('Fortschritt nur aus Einträgen mit Details', 'deadlift' in opts and 'curl' in opts, opts[:6])
        await pg.select_option('select[data-act=st-ex]', 'deadlift'); await pg.wait_for_timeout(150)
        check('Linie für Gewicht und Wiederholungen', await pg.locator('#stProg .ln').count() == 2)
        check('Blasse Säulen hinter der Linie', await pg.locator('#stProg .bg path').count() == 2)
        check('Hinweis bei nur einem Training', 'zweiten Training' in await pg.inner_text('#stProg'))
        # both numbers per muscle group match the table below the list
        nums = await pg.evaluate("[...document.querySelectorAll('.mrow:not(.hrow)')].map(r => [r.querySelector('.mname').textContent, r.querySelector('.mnum.m b').textContent, r.querySelector('.mnum.s b').textContent])")
        tab = await pg.evaluate("[...document.querySelectorAll('#stMus tbody tr')].map(r => [r.cells[0].textContent, r.cells[1].textContent, r.cells[2].textContent])")
        check('Beide Zahlen je Muskelgruppe', nums == tab and any(n[1] != '0' and n[2] != '0' for n in nums), nums[0])

        # the progress section has its own period and keeps the chosen exercise
        old = [(today - datetime.timedelta(days=n)).isoformat() for n in (10, 60, 200, 500)]
        await pg.evaluate("(ds) => { const l = JSON.parse(localStorage.getItem('mytraining-log-v1')), s = JSON.parse(localStorage.getItem('mytraining-sessions-v1')); ds.forEach((d, i) => { l[d] = '+'; s[d] = {'+': {warm: null, items: [{id: 'pullover', s: 3, r: 8 - i, kg: [i < 2 ? 16 : 8], done: true, add: true}].concat(i === 3 ? [{id: 'halo', s: 2, r: 5, kg: [8], done: true, add: true}] : [])}}; }); localStorage.setItem('mytraining-log-v1', JSON.stringify(l)); localStorage.setItem('mytraining-sessions-v1', JSON.stringify(s)); }", old)
        await pg.reload(); await pg.wait_for_timeout(300)
        await pg.select_option('select[data-act=st-ex]', 'pullover')
        got = {}
        for r in ['1m', '3m', '12m', 'all']:
            await pg.click(f'[data-act=st-prange][data-r="{r}"]'); await pg.wait_for_timeout(60)
            got[r] = await pg.locator('#stProg .st-chart').first.locator('.hp').count()
        check('Zeitraum im Fortschritt: 1 / 2 / 3 / 4 Trainings', list(got.values()) == [1, 2, 3, 4], got)
        await pg.select_option('select[data-act=st-ex]', 'halo')
        await pg.click('[data-act=st-prange][data-r="1m"]'); await pg.wait_for_timeout(60)
        check('Übung bleibt gewählt, auch ohne Eintrag im Zeitraum', await pg.input_value('select[data-act=st-ex]') == 'halo' and 'keinen Eintrag' in await pg.inner_text('#stProg'))
        check('Oberer Zeitraum unabhängig vom Fortschritt', await pg.get_attribute('[data-act=st-range][data-r="4w"]', 'aria-pressed') == 'true')
        await pg.click('[data-act=st-range][data-r="12m"]'); await pg.wait_for_timeout(150)
        check('Zeitraum 12 Monate in Monaten', await pg.locator('#stFreq .hit').count() == 12)
        await pg.hover('#stFreq .hit >> nth=-1'); await pg.wait_for_timeout(100)
        tip = await pg.evaluate("(() => { const t = document.querySelector('.st-tip'); return t && !t.hidden ? t.textContent : ''; })()")
        check('Tooltip beim Zeigen', 'Training' in tip, tip)
        await pg.screenshot(path=out('test_stats.png'), full_page=True)

        # 5) backup includes the details, import on a fresh device restores them
        await pg.click('.tabbar a[data-tab=kalender]')
        async with pg.expect_download() as dl:
            await pg.evaluate(go_js('einstellungen')); await pg.click('#bakCard [data-act="export"]')
        d = await dl.value; bp = out('backup_stats.json'); await d.save_as(bp); j = json.load(open(bp))
        check('Sicherung enthält Trainingsdetails', t in j.get('sessions', {}) and j['v'] == 4)
        ctx2 = await b.new_context(viewport={'width': 390, 'height': 844}); await ctx2.add_init_script(CALM); p2 = await ctx2.new_page(); e2 = []
        p2.on('pageerror', lambda e: e2.append(str(e))); p2.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await p2.goto(URL); await p2.wait_for_timeout(400)
        await p2.set_input_files('#dataFile', bp); await p2.wait_for_timeout(400)
        got = await p2.evaluate(f"JSON.parse(localStorage.getItem('mytraining-sessions-v1') || '{{}}')['{t}']")
        check('Import stellt Details wieder her', bool(got) and got['A']['items'][0]['id'] == 'deadlift')
        await p2.click('.tabbar a[data-tab=statistik]'); await p2.wait_for_timeout(300)
        check('Statistik auf dem Handy ohne Fehler', not e2, e2)
        await p2.screenshot(path=out('test_stats_phone.png'), full_page=True)
        check('Keine Seitenfehler', not errs, errs)
        await b.close()
    sys.exit(1 if fails else 0)

asyncio.run(main())
