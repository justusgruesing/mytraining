"""Test: ein eingetragenes Training im Kalender auf einen anderen Tag verschieben.

Prüft am Computer (Maus) und am iPhone-Format (Finger): halten und ziehen, die Details ziehen mit um, Rückgängig, zwei Trainings an einem Tag, derselbe Workout
schon am Zieltag, Abbrechen, kurzes Tippen öffnet weiter den Tag, Wischen scrollt weiter die Seite, und der Weg über „Auf anderen Tag verschieben“ in einen
anderen Monat. Bricht mit Exit-Code 1 ab, wenn etwas nicht stimmt.

  python3 tools/test_calendar_move.py
"""
import asyncio
import datetime
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import CALM, URL, launch_args, out
from playwright.async_api import async_playwright

fails = []
T = datetime.date.today()
D = lambda n: T.replace(day=n).isoformat()
LOG, SESS = 'mytraining-log-v1', 'mytraining-sessions-v1'
S = lambda r, kg: {'warm': True, 'items': [{'id': 'goblet', 's': 4, 'r': r, 'kg': [kg], 'done': True}, {'id': 'row', 's': 3, 'r': 9, 'kg': [16], 'done': False}]}
SEED = {LOG: {D(10): 'A', D(12): 'AD', D(17): 'A'}, SESS: {D(10): {'A': S(7, 24)}, D(12): {'A': S(8, 16), 'D': S(5, 8)}, D(17): {'A': S(11, 8)}}}


def check(name, ok, info=''):
    print(('ok    ' if ok else 'FEHLER') + ' ' + name + (f'  ({info})' if info != '' else ''))
    if not ok:
        fails.append(name)


async def run(p, b, touch):
    who = 'Finger: ' if touch else 'Maus: '
    ctx = await b.new_context(**(p.devices['iPhone 13'] if touch else {'viewport': {'width': 1100, 'height': 900}})); await ctx.add_init_script(CALM)
    pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    await pg.goto(URL); await pg.evaluate("s => Object.entries(s).forEach(([k, v]) => localStorage.setItem(k, JSON.stringify(v)))", SEED)
    await pg.goto(URL + '?m#kalender'); await pg.reload(); await pg.wait_for_timeout(500)
    cdp = await ctx.new_cdp_session(pg)
    store = lambda k: pg.evaluate(f"JSON.parse(localStorage.getItem('{k}'))")
    msg = lambda: pg.inner_text('#calMove')
    is_open = lambda: pg.evaluate("document.getElementById('daySheet').open")

    async def pos(d):
        r = await pg.evaluate(f"""(() => {{ const r = document.querySelector('.cd[data-date="{d}"]').getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; }})()""")
        return r

    async def down(x, y):
        if touch: await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        else: await pg.mouse.move(x, y); await pg.mouse.down()

    async def move(x, y):
        if touch: await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]})
        else: await pg.mouse.move(x, y)

    async def up():
        if touch: await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        else: await pg.mouse.up()

    async def drag(a, z, hold=450, drop=True, shot=None):
        await pg.evaluate("document.getElementById('cal').scrollIntoView({block:'center', behavior:'instant'})"); await pg.wait_for_timeout(150)
        (x0, y0), (x1, y1) = await pos(a), await pos(z)
        await down(x0, y0); await pg.wait_for_timeout(hold)
        for i in range(1, 9):
            await move(x0 + (x1 - x0)*i/8, y0 + (y1 - y0)*i/8); await pg.wait_for_timeout(16)
        if shot: await pg.screenshot(path=out(shot))
        if drop: await up(); await pg.wait_for_timeout(120)

    # 1) hold and drag: letter and details move
    await drag(D(10), D(11), shot='move_%s.png' % ('touch' if touch else 'mouse'))
    l, s = await store(LOG), await store(SESS)
    check(who + 'Training liegt am neuen Tag', D(10) not in l and l[D(11)] == 'A', await msg())
    check(who + 'Sätze, Gewicht und Haken sind mitgezogen', D(10) not in s and s[D(11)]['A'] == SEED[SESS][D(10)]['A'])
    check(who + 'Tag öffnet sich dabei nicht', not await is_open())
    check(who + 'Nichts bleibt hängen', await pg.locator('.cd-ghost, .lifted, .drop, .nodrop, .cal.moving').count() == 0)
    await pg.click('[data-act=move-undo]')
    check(who + 'Rückgängig stellt alles wieder her', await store(LOG) == SEED[LOG] and await store(SESS) == SEED[SESS], await msg())

    # 2) onto a day that has the same workout: nothing changes
    await drag(D(10), D(17), shot='clash_%s.png' % ('touch' if touch else 'mouse'))
    check(who + 'Gleiches Workout am Zieltag: Eintrag bleibt', await store(LOG) == SEED[LOG] and 'schon eingetragen' in await msg(), await msg())

    # 3) a day with two trainings moves as a whole
    await drag(D(12), D(20)); l, s = await store(LOG), await store(SESS)
    check(who + 'Zwei Trainings ziehen zusammen um', l.get(D(20)) == 'AD' and D(12) not in l and s[D(20)] == SEED[SESS][D(12)], await msg())
    await pg.click('[data-act=move-undo]')

    # 4) held without moving, dropped outside, short tap
    x, y = await pos(D(10)); await down(x, y); await pg.wait_for_timeout(450); await up(); await pg.wait_for_timeout(100)
    check(who + 'Nur gehalten: nichts passiert, Hinweis erscheint', await store(LOG) == SEED[LOG] and not await is_open() and 'Zieh' in await msg())
    await pg.wait_for_timeout(450)
    if touch: await pg.touchscreen.tap(*(await pos(D(10))))
    else: await pg.mouse.click(*(await pos(D(10))))
    await pg.wait_for_timeout(200); check(who + 'Kurzes Tippen öffnet den Tag', await is_open())

    # 5) the way through the day sheet, into another month, one of two trainings
    await pg.click('[data-act=day-close]'); await pg.click(f'.cd[data-date="{D(12)}"]'); await pg.wait_for_timeout(150)
    await pg.click('[data-act=lg-move][data-k=D]')
    await pg.click('[data-act=lg-moveto][data-k=D]')
    check(who + 'Gleicher Tag wird abgelehnt', 'bisherige Tag' in await pg.inner_text('#daySheet .lg-mv .err'))
    await pg.fill('.lg-date[data-k=D]', '2026-03-05'); await pg.screenshot(path=out('move_sheet_%s.png' % ('touch' if touch else 'mouse')))
    await pg.click('[data-act=lg-moveto][data-k=D]'); await pg.wait_for_timeout(150)
    l, s = await store(LOG), await store(SESS)
    check(who + 'Nur Workout D in den März verschoben', l['2026-03-05'] == 'D' and l[D(12)] == 'A' and s['2026-03-05']['D'] == SEED[SESS][D(12)]['D'] and 'D' not in s[D(12)] and not await is_open(), await msg())
    check(who + 'Kalender zeigt den März', 'März 2026' in await pg.inner_text('.cal-head h3'))
    await pg.reload(); await pg.wait_for_timeout(400)
    check(who + 'Nach dem Neuladen gespeichert', (await store(LOG)).get('2026-03-05') == 'D' and await store(SESS) == s)

    # 6) swiping still scrolls the page (touch), Escape cancels (mouse)
    if touch:
        await pg.evaluate("document.getElementById('cal').scrollIntoView({block:'center', behavior:'instant'})"); await pg.wait_for_timeout(150)
        x, y = await pos(D(10)); before = await pg.evaluate('scrollY'); await down(x, y)
        for i in range(1, 11):
            await move(x, y + 18*i); await pg.wait_for_timeout(16)
        lifted = await pg.locator('.cd-ghost').count(); await up(); await pg.wait_for_timeout(400); after = await pg.evaluate('scrollY')
        check(who + 'Wischen über einen Trainingstag scrollt die Seite', before - after > 80 and not lifted and (await store(LOG))[D(10)] == 'A', [before, after])
    else:
        l = await store(LOG); await drag(D(10), D(11), drop=False); await pg.keyboard.press('Escape'); await pg.mouse.up(); await pg.wait_for_timeout(100)
        check(who + 'Escape bricht ab', await store(LOG) == l and await pg.locator('.cd-ghost').count() == 0)
        await drag(D(10), D(11), hold=0); check(who + 'Ziehen ohne langes Halten', (await store(LOG)).get(D(11)) == 'A')
    check(who + 'keine Seitenfehler', not errs, errs or '')
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        for touch in (False, True):
            await run(p, b, touch)
        await b.close()
    print('\n' + ('Alles in Ordnung.' if not fails else f'{len(fails)} Fehler: ' + ', '.join(fails)))
    return 1 if fails else 0

sys.exit(asyncio.run(main()))
