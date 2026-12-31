"""Checks the cardio trainings: entering on a phone, voluntary values, calendar, moving, backup, statistics, the heart in the 3D body,
streak and awards, profiles. Sync and friends have their own tests.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_cardio.py
"""
import datetime, json, math, sys
from common import CALM, go_js, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)

T = datetime.date.today(); D = lambda n: str(T - datetime.timedelta(days=n)); KEY = 'mytraining-kardio-v1'; NB = '\u00a0'
SPORTS = {'run':'Laufen', 'bike':'Radfahren', 'swim':'Schwimmen', 'beach':'Beachvolleyball', 'volley':'Volleyball', 'basket':'Basketball', 'foot':'Fußball', 'other':'Sonstiges'}
DATA = {D(0):[{'s':'run', 'min':30, 'km':5, 'e':2}], D(2):[{'s':'beach', 'min':60, 'set':4, 'won':3, 'e':3}], D(9):[{'s':'bike', 'min':90, 'km':30, 'hm':200}, {'s':'swim', 'min':30, 'm':1500}], D(40):[{'s':'foot', 'goal':2, 'ass':0}]}

with sync_playwright() as p:
    a = launch_args(); a['args'] = a['args'] + ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']; b = p.chromium.launch(**a); er = []
    def page(data=None, w=390, h=844, calm=True, **kw):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000, accept_downloads=True, **kw); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e)))
        if calm: c.add_init_script(CALM)
        q.goto(URL); q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__CA'); q.wait_for_timeout(120); return q
    tab = lambda q, t: q.evaluate(go_js(t)); ls = lambda q, k=KEY: q.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k)
    def cell(q, d):
        tab(q, 'kalender'); q.click('[data-act=cal-today]')
        for _ in range(4):
            if q.locator(f'.cd[data-date="{d}"]').count(): break
            q.click('[data-act=cal-prev]')
        return q.locator(f'.cd[data-date="{d}"]')

    # 1) the numbers behind it
    q = page(); R = lambda f, t: q.evaluate('([f, t]) => __CA.read(f, t)', [f, t])
    ok('typed numbers', [R('min', x) for x in ('45', ' 45,5 ', '1:30', '32:15', '1:05:30', '', 'abc', '-3', '0', '5000', '9:5')] == [45, 45.5, 90, 32.25, 65.5, '', None, None, None, None, 545], [R('min', x) for x in ('45', ' 45,5 ', '1:30', '32:15', '1:05:30', '', 'abc', '-3', '0', '5000', '9:5')])
    ok('distance, goals and pulse', [R('km', '5,25'), R('km', '1.234'), R('goal', '0'), R('goal', '2,4'), R('bpm', '300'), R('m', '1500')] == [5.25, 1.23, 0, 2, None, 1500])
    ok('sums with pace', q.evaluate("[{s:'run', min:32, km:5.2, bpm:150, e:2}, {s:'bike', min:75, km:28.5, hm:1320}, {s:'swim', min:30, m:1500}, {s:'volley', set:1}, {s:'beach', min:60, set:4, won:1}, {s:'foot', goal:1, ass:2}, {s:'basket', pts:0}, {s:'run'}].map(__CA.sum)") ==
       [f'32{NB}min · 5,2{NB}km · 6:09{NB}min/km · Puls 150 · mittel', f'1{NB}h 15{NB}min · 28,5{NB}km · 22,8{NB}km/h · 1.320 Höhenmeter', f'30{NB}min · 1.500{NB}m · 2:00{NB}min/100{NB}m', '1 Satz', f'1{NB}h · 4 Sätze, 1 gewonnen', '1 Tor · 2 Vorlagen', '0 Punkte', ''], q.evaluate("[{s:'run', min:32, km:5.2, bpm:150, e:2}, {s:'bike', min:75, km:28.5, hm:1320}, {s:'swim', min:30, m:1500}].map(__CA.sum)"))
    ok('only what makes sense is kept', q.evaluate("""() => { const c = __CA.clean, J = JSON.stringify; return J(c({'2026-01-02':[{s:'run', min:'9', km:-1, goal:3, e:9, x:1}, {s:'toString'}, {s:'other', txt:'  Rudern  ', km:2.345}, null], '2026-1-2':[{s:'run'}], '2026-01-03':'x', '2026-01-04':[]})) === J({'2026-01-02':[{s:'run'}, {s:'other', txt:'Rudern', km:2.35}]}) && J(c(null)) === '{}' && c({'2026-01-02':Array(20).fill({s:'run'})})['2026-01-02'].length === 6; }"""))
    ok('every sport has its own icon', q.evaluate("(() => { const L = Object.keys(__CA.SPORTS).map(__CA.icon); return L.length === 8 && new Set(L).size === 8 && !L.some(x => /undefined|NaN/.test(x)); })()"))

    # 2) entering on a phone
    tab(q, 'kalender'); q.click('#cardToday'); ok('one tap leads to the choice of the sport', q.is_visible('#daySheet') and q.locator('.k-grid button').all_inner_texts() == list(SPORTS.values()), q.locator('.k-grid button').all_inner_texts()); ok('nothing is stored by looking', ls(q) is None)
    q.click('.k-grid [data-s=run]'); ok('chosen means entered', ls(q) == {D(0):[{'s':'run'}]} and not q.locator('.k-grid').count() and 'freiwillig' in q.inner_text('.k-sum')); ok('the fields fit the sport', q.locator('.k-in > span:first-child').all_inner_texts() == ['Laufzeit', 'Strecke', 'Puls im Schnitt'])
    F = lambda f, i=0: q.locator(f'.k-sec[data-i="{i}"] input[data-f={f}]'); F('min').fill('32'); F('km').fill('5,2'); ok('saved while typing', ls(q)[D(0)][0] == {'s':'run', 'min':32, 'km':5.2} and '6:09' in q.inner_text('.k-sum'), ls(q))
    F('km').fill('5,2x'); ok('a mistake is marked and does not overwrite', F('km').get_attribute('aria-invalid') == 'true' and ls(q)[D(0)][0]['km'] == 5.2); F('km').fill('6'); ok('corrected', F('km').get_attribute('aria-invalid') == 'false' and ls(q)[D(0)][0]['km'] == 6); F('km').fill(''); ok('emptied means no value', 'km' not in ls(q)[D(0)][0]); F('km').fill('6')
    q.click('[data-act=card-e][data-e="3"]'); ok('effort', ls(q)[D(0)][0]['e'] == 3 and F('min').input_value() == '32'); q.click('[data-act=card-e][data-e="3"]'); ok('and off again', 'e' not in ls(q)[D(0)][0]); q.click('[data-act=card-e][data-e="2"]')
    q.click('#daySheet [data-act=card-pick]'); q.click('.k-grid [data-s=other]'); F('txt', 1).fill('Rudern'); ok('a second one on the same day, with its own name', ls(q)[D(0)][1] == {'s':'other', 'txt':'Rudern'}); q.click('#daySheet .sh-opt[data-k=A]'); ok('beside a workout', q.locator('.lg-sec').count() == 3 and ls(q, 'mytraining-log-v1') == {D(0):'A'} and len(ls(q)[D(0)]) == 2)
    q.screenshot(path=out('cardio_sheet.png')); q.click('[data-act=day-close]'); c = cell(q, D(0)); ok('the day shows letter and icon', c.locator('.dk').inner_text() == 'A' and c.locator('.ci').count() == 1 and 'gradient' in c.get_attribute('style')); ok('and reads it out', c.get_attribute('aria-label').endswith('Workout A: Hüfte und Drücken, Laufen und Rudern'), c.get_attribute('aria-label'))
    t = q.inner_text('#calStats'); ok('month and week in words', '3 Trainings an einem Tag' in t and f'2×{NB}Kardio' in t, t); ok('legend', 'Kardio' in q.inner_text('.cal-legend'))
    c.click(); q.click('.k-sec[data-i="1"] [data-act=card-del]'); ok('one is removed, the other stays', [x['s'] for x in ls(q)[D(0)]] == ['run']); q.click('#daySheet .sh-opt[data-k=A]'); ok('the workout is removed, cardio stays', ls(q, 'mytraining-log-v1') == {} and len(ls(q)[D(0)]) == 1); q.click('[data-act=day-close]'); c = cell(q, D(0)); ok('cardio alone colours the day', 'done' in c.get_attribute('class') and c.locator('.dk').inner_text() == '' and c.locator('.ci').count() == 1)
    q.reload(); q.wait_for_function('window.__CA'); c = cell(q, D(0)); c.click(); ok('still there after a restart', F('km').input_value() == '6' and q.get_attribute('[data-act=card-e][data-e="2"]', 'aria-pressed') == 'true')
    for s in ('bike', 'swim', 'beach', 'volley', 'basket'): q.click('#daySheet [data-act=card-pick]'); q.click(f'.k-grid [data-s={s}]')
    ok('six a day are enough', len(ls(q)[D(0)]) == 6 and q.is_disabled('#daySheet [data-act=card-pick]')); ok('focus stays in the sheet', q.evaluate("!!document.activeElement.closest('#daySheet')")); q.click('[data-act=day-clear]'); ok('the whole day is cleared', ls(q) == {} and 'done' not in cell(q, D(0)).get_attribute('class'))

    # 3) moving
    d1, d2 = (D(1), D(0)) if T.day > 1 else (D(0), str(T + datetime.timedelta(days=1)))
    q = page({KEY:{d1:[{'s':'run', 'km':5}, {'s':'foot'}]}, 'mytraining-log-v1':{d1:'B'}}); cell(q, d1).click(); q.click('.k-sec[data-i="1"] [data-act=card-move]'); q.click('[data-act=card-moveto]'); ok('the same day is no other day', 'bisherige' in q.inner_text('.k-sec .err')); q.fill('.k-sec .lg-date', d2); q.click('[data-act=card-moveto]')
    ok('a single one moves', ls(q) == {d1:[{'s':'run', 'km':5}], d2:[{'s':'foot'}]} and ls(q, 'mytraining-log-v1') == {d1:'B'} and 'Fußball verschoben' in q.inner_text('#calMove'), [ls(q), q.inner_text('#calMove')]); q.click('[data-act=move-undo]'); ok('and back', ls(q) == {d1:[{'s':'run', 'km':5}, {'s':'foot'}]}, ls(q))
    m = page({KEY:{d1:[{'s':'run', 'km':5}], d2:[{'s':'swim'}]}, 'mytraining-log-v1':{d1:'B'}}, 1100, 1000); A, B = (cell(m, d).bounding_box() for d in (d1, d2)); m.mouse.move(A['x'] + 20, A['y'] + 20); m.mouse.down(); m.mouse.move(A['x'] + 40, A['y'] + 30, steps=4); m.mouse.move(B['x'] + 20, B['y'] + 20, steps=6); m.mouse.up(); m.wait_for_timeout(500)
    ok('dragging a day takes everything along', ls(m) == {d2:[{'s':'swim'}, {'s':'run', 'km':5}]} and ls(m, 'mytraining-log-v1') == {d2:'B'} and 'Workout B und Laufen verschoben' in m.inner_text('#calMove'), [ls(m), ls(m, 'mytraining-log-v1'), m.inner_text('#calMove')]); m.click('[data-act=move-undo]'); ok('undone as a whole', ls(m) == {d1:[{'s':'run', 'km':5}], d2:[{'s':'swim'}]} and ls(m, 'mytraining-log-v1') == {d1:'B'}, ls(m)); m.context.close()
    m = page({KEY:{d1:[{'s':'run'}], d2:[{'s':'swim'}] * 6}}); cell(m, d1).click(); m.click('[data-act=card-move]'); m.fill('.k-sec .lg-date', d2); m.click('[data-act=card-moveto]'); ok('a full day takes no more', 'passen nicht' in m.inner_text('.k-sec .err') and len(ls(m)[d1]) == 1); m.context.close()

    # 4) statistics and the heart
    q = page({KEY:DATA}); tab(q, 'statistik'); q.wait_for_function("__B3.state.name === 'ready'", timeout=60000); q.wait_for_timeout(1500); t = q.inner_text('#statistik-body'); ok('cardio counts as training', '4' in q.inner_text('.st-tiles') and 'Kardio' in q.inner_text('#stFreq .st-legend'))
    week = [x for d, L in DATA.items() for x in L if datetime.date.fromisoformat(d) >= T - datetime.timedelta(T.weekday())]; mins = sum(x.get('min', 0) * (2 if x.get('e') == 3 else 1) for x in week); ok('minutes of the week, hard ones twice', f'Diese Woche: {mins} von 150 Minuten' in t, mins)
    K = q.inner_text('#stCardio'); ok('by sport', 'Radfahren' in K and '200 Höhenmeter' in K and f'1,5{NB}km' in K and '3 gewonnene Sätze' in K and 'Fußball' not in K, K); q.click('[data-act=st-range][data-r="3m"]'); ok('older ones in a longer period', 'Fußball' in q.inner_text('#stCardio') and '2 Tore' in q.inner_text('#stCardio'))
    H = "(() => { const s = getComputedStyle(document.querySelector('.hrow > i')).getPropertyValue('--c').trim(); return [s, document.querySelector('.hrow .mwk').firstChild.data, document.querySelector('.hrow b').textContent]; })()"; steps = q.evaluate("__CA.HSTEPS.map(x => [x[0] === Infinity ? 1e9 : x[0], x[1]])"); hx = [x[1] for x in steps]
    lin = lambda h: [(lambda c: c/12.92 if c <= .04045 else ((c + .055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (1, 3, 5)]
    for r, days in (('7', 7), ('14', 14), ('28', 28), ('all', 41)):
        q.click(f'[data-act=st-mrange][data-r="{r}"]'); q.wait_for_timeout(700); n = sum(len(L) for d, L in DATA.items() if (T - datetime.date.fromisoformat(d)).days < days); per = n/(days/7); want = next(c for lim, c in steps if per <= lim + 1e-9); s, wk, cnt = q.evaluate(H); col = q.evaluate('__B3.state.heart')
        ok(f'period {r}: colour of the heart by cardio per week', s == want and int(cnt) == n and abs(float(wk.replace(',', '.')) - per) < .06 and max(abs(x - y) for x, y in zip(col, lin(want))) < .01, [s, want, cnt, n, wk, per, col])
    lum = [sum(w*c for w, c in zip((.2126, .7152, .0722), lin(h))) for h in hx]; ok('one red, darker and darker', lum == sorted(lum, reverse=True) and all(lin(h)[0] > 2*lin(h)[1] for h in hx[2:]), lum)
    ok('it beats after cardio in the last week', q.evaluate('__B3.state.beat') == 950 and 'schlägt' in q.inner_text('.b3-pulse')); v = q.evaluate("new Promise(f => { const L = new Set(); const t0 = performance.now(); (function g(){ L.add(__B3.state.hk.toFixed(2)); performance.now() - t0 < 2500 ? requestAnimationFrame(g) : f([...L]); })(); })"); ok('its size changes', len(v) > 3 and '1.00' in v, v)
    q.evaluate("document.querySelector('.b3').scrollIntoView({block:'start', behavior:'instant'})"); q.click('.b3 [data-v="0"]'); q.wait_for_timeout(900); box = q.locator('.b3 canvas').bounding_box(); PX = box['height']/1.86; Y = lambda y: box['y'] + box['height']/2 - (y - .865)*PX; cx = box['x'] + box['width']/2
    q.touchscreen.tap(cx + .026*PX, Y(1.262)); q.wait_for_timeout(300); ok('a tap on the heart shows its values', 'Herz' in q.inner_text('.st-minfo') and 'Zuletzt heute: Laufen' in q.inner_text('.st-minfo') and 'Herz' in q.inner_text('.b3-tag'), q.inner_text('.st-minfo')); q.screenshot(path=out('cardio_heart.png'))
    q.touchscreen.tap(cx + .026*PX, Y(1.262)); q.wait_for_timeout(200); ok('a second one closes them', q.evaluate('__B3.state.sel') is None); q.touchscreen.tap(cx - .09*PX, Y(1.34)); q.wait_for_timeout(200); ok('the chest beside it can still be tapped', 'Brust' in q.inner_text('.st-minfo'), q.inner_text('.st-minfo')); q.click('.mrow[data-m=chest]')
    q.click('.b3 [data-v="180"]'); q.wait_for_timeout(900); ok('from behind a tap means the back', not q.evaluate(f'__B3.onHeart({cx - .026*PX}, {Y(1.262)})')); q.click('.hrow'); q.wait_for_timeout(900); ok('the row turns the body to the front', q.evaluate('__B3.state.sel') == 'heart' and abs(q.evaluate('__B3.state.ang')) < .02); q.context.close()
    q = page({KEY:{D(12):[{'s':'run'}]}}); tab(q, 'statistik'); q.wait_for_function("__B3.state.name === 'ready'", timeout=60000); ok('older than a week: it stands still', q.evaluate('__B3.state.beat') == 0 and 'still' in q.inner_text('.b3-pulse') and 'vor 12 Tagen' in q.inner_text('.b3-pulse')); q.context.close()
    q = page({KEY:{D(0):[{'s':'run'}]}}, reduced_motion='reduce'); tab(q, 'statistik'); q.wait_for_function("__B3.state.name === 'ready'", timeout=60000); q.wait_for_timeout(400); ok('reduced motion: no beat, but the text', q.evaluate('__B3.state.hk') == 1 and 'Zuletzt heute' in q.inner_text('.b3-pulse') and 'schlägt' not in q.inner_text('.b3-pulse')); q.context.close()
    q = page({'mytraining-log-v1':{D(1):'A'}}); tab(q, 'statistik'); q.wait_for_function("__B3.state.name === 'ready'", timeout=60000); ok('no cardio: grey heart and a way in', q.evaluate(H)[0] == '#D8DCD6' and 'Noch kein Kardio' in q.inner_text('.b3-pulse') and q.is_visible('#stCardio [data-act=card-today]')); q.click('#stCardio [data-act=card-today]'); ok('which leads to the calendar', q.is_visible('.k-grid') and q.evaluate("document.querySelector('#app').dataset.tab") == 'kalender'); q.context.close()
    c = b.new_context(viewport={'width':390, 'height':844}); c.add_init_script("HTMLCanvasElement.prototype.getContext = (o => function(t, ...a){ return /webgl/.test(t) ? null : o.call(this, t, ...a); })(HTMLCanvasElement.prototype.getContext);"); q = c.new_page(); q.goto(URL); q.evaluate('d => localStorage.setItem("mytraining-kardio-v1", d)', json.dumps(DATA)); q.reload(); tab(q, 'statistik'); q.wait_for_function("__B3.state.name === 'flat'"); ok('without 3D the flat body has a heart', any(h in q.inner_html('.b3-alt') for h in hx[1:])); c.close()

    # 5) streak and awards
    mon = T - datetime.timedelta(T.weekday()); W = lambda n, d=0: str(mon - datetime.timedelta(7*n - d)); M = lambda q: q.evaluate("(() => { const m = __AW.test.measure(); return {V:m.V, at:m.at, goals:m.goals, n:__AW.test.streak().n}; })()")
    q = page({KEY:{W(3):[{'s':'run', 'min':50, 'km':20}], W(2):[{'s':'bike', 'min':40, 'km':10, 'e':3}], W(2, 3):[{'s':'swim', 'min':75, 'm':2000}], W(1):[{'s':'foot'}]}}, calm=False); q.wait_for_timeout(500); m = M(q)
    ok('cardio alone keeps the streak', m['n'] == 3 and m['V']['tr'] == 4, m); ok('awards for cardio', m['V']['ca'] == 4 and m['V']['km'] == 32 and m['at']['km25'] == W(2) and m['at']['wm150'] == W(2, 3) and m['at']['sp4'] == W(1), m); ok('but no full week by the plan and no muscles', not m['goals'] and not m['V'].get('mu') and not m['V'].get('ex'), m); ok('older ones without a flood of messages', not q.evaluate("document.querySelector('#cheer').open"))
    q2 = page(calm=False); tab(q2, 'kalender'); q2.click('#cardToday'); q2.click('.k-grid [data-s=bike]'); q2.click('[data-act=day-close]'); q2.wait_for_timeout(800); ok('the first one is celebrated', q2.evaluate("document.querySelector('#cheer').open") and 'Erstes Kardio' in q2.inner_text('#cheer') and 'Erstes Training' in q2.inner_text('#cheer')); q2.click('[data-act=aw-go]'); q2.click('.aw-all summary'); ok('own group of awards', 'Ausdauer' in q2.inner_text('.aw-all') and '1 von 10' in q2.inner_text('.aw-all')); q2.context.close(); q.context.close()

    # 6) backup, profiles, view only
    q = page({KEY:DATA}); tab(q, 'einstellungen')
    with q.expect_download() as d: q.click('[data-act=export]')
    fn = out('backup_cardio.json'); d.value.save_as(fn); j = json.load(open(fn)); ok('backup holds the cardio trainings', j['cardio'] == DATA)
    r = page({KEY:{D(0):[{'s':'swim'}], D(3):[{'s':'volley'}]}}); r.once('dialog', lambda x: x.accept()); r.set_input_files('#dataFile', fn); r.wait_for_timeout(400); ok('and brings them back, beside what is there', ls(r) == {**{D(3):[{'s':'volley'}]}, **DATA}, ls(r)); r.context.close()
    P = {'cur':'p1', 'list':[{'id':'p1', 'name':'Mia', 'c':0}, {'id':'p2', 'name':'Jo', 'c':1}]}; q = page({KEY:DATA, 'mytraining-profiles-v1':P, KEY + '@p2':{D(1):[{'s':'basket'}]}}); ok('every profile has its own', q.evaluate('Object.keys(__CA.data).length') == 4); q.evaluate("localStorage.setItem('mytraining-profiles-v1', JSON.stringify({...JSON.parse(localStorage.getItem('mytraining-profiles-v1')), cur:'p2'}))"); q.reload(); q.wait_for_function('window.__CA'); ok('also after changing', q.evaluate('Object.values(__CA.data).flat().map(x => x.s).join()') == 'basket'); q.context.close()

    # 7) every width
    log = {D(n):'ABCDEFG'[n % 7] + ('D' if n % 3 == 0 and n % 7 != 3 else '') for n in range(0, 20, 2)}; many = {D(n):[{'s':s, 'min':75, 'km':12.5}, {'s':'beach'}][:1 + n % 2] for n, s in enumerate(['run', 'bike', 'swim', 'beach', 'volley', 'basket', 'foot', 'other'] * 2) }
    for w, h in ((320, 568), (390, 844), (820, 1180), (1280, 800)):
        q = page({KEY:many, 'mytraining-log-v1':{k:''.join(sorted(v)) for k, v in log.items()}}, w, h); tab(q, 'kalender'); wide = lambda: q.evaluate('document.documentElement.scrollWidth - innerWidth'); a1 = wide(); inn = q.evaluate("[...document.querySelectorAll('.cd.done')].filter(c => { const r = c.getBoundingClientRect(); return [...c.querySelectorAll('.ci')].some(i => { const x = i.getBoundingClientRect(); return x.left < r.left - 1 || x.right > r.right + 1 || x.bottom > r.bottom + 1; }); }).length"); q.screenshot(path=out(f'cardio_cal_{w}.png'), full_page=True)
        q.click('#cardToday'); a2 = q.evaluate("(s => s.scrollWidth - s.clientWidth)(document.querySelector('#daySheet'))"); g = q.evaluate("[...document.querySelectorAll('.k-grid button')].filter(b => b.scrollWidth > b.clientWidth + 1).length"); v = q.evaluate("(() => { const g = document.querySelector('.k-grid').getBoundingClientRect(), s = document.querySelector('#daySheet').getBoundingClientRect(), f = document.querySelector('.sh-foot').getBoundingClientRect(); return g.top >= s.top && (g.bottom <= f.top || g.top - s.top < 14); })()"); q.screenshot(path=out(f'cardio_pick_{w}.png')); q.click('[data-act=day-close]'); tab(q, 'statistik'); q.wait_for_timeout(500); a3 = wide(); q.locator('#stCardio').screenshot(path=out(f'cardio_stat_{w}.png'))
        ok(f'{w} px: nothing sticks out', a1 <= 0 and a2 <= 0 and a3 <= 0 and inn == 0 and g == 0, [a1, a2, a3, inn, g]); ok(f'{w} px: the sports are in view', v); q.context.close()
    ok('no errors', not er, er[:4]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
