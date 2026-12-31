"""Checks the 3D body in the tab Statistik in a real browser: numbers, colours, turning, tapping, own period, offline and without 3D.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_muscles3d.py
"""
import datetime, io, json, math, sys
from common import URL, launch_args, out
from PIL import Image
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond or info else '')
    if not cond: errors.append(name)

today = datetime.date.today(); day = lambda n: str(today - datetime.timedelta(days=n))
item = lambda i, s: {'id':i, 's':s, 'r':8, 'kg':[], 'done':True}
# trainings with details, so the test can count for itself: today, 5, 20 and 60 days ago
SESS = {day(0):{'+':{'warm':None, 'items':[item('goblet', 4), item('row', 3), item('pushup', 3)]}}, day(5):{'+':{'warm':None, 'items':[item('swing', 5), item('curl', 3), item('catcow', 9)]}},
        day(20):{'+':{'warm':None, 'items':[item('press', 10), item('halo', 10), item('uprightrow', 10), item('latraise', 10), item('sideplank', 6)]}}, day(60):{'+':{'warm':None, 'items':[item('calfraise', 4), item('floorpress', 9)]}}}
LOG = {d:'+' for d in SESS}
STEPS = [(0, '#D8DCD6'), (5, '#CDBFF4'), (10, '#A58EE8'), (20, '#7F5CD7'), (30, '#5B34C9'), (1e9, '#381A8E')]
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5)); READY = "window.__B3 && __B3.state.name === 'ready'"

with sync_playwright() as p:
    a = launch_args(); a['args'] = a['args'] + ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']; b = p.chromium.launch(**a)
    c = b.new_context(viewport={'width':1100, 'height':1250}, reduced_motion='reduce'); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
    stat = lambda q: (q.click('.tabbar a[data-tab=statistik]'), q.wait_for_function(READY))

    # 1) nothing entered yet: grey body that can be turned
    pg.goto(URL); ok('model is loaded only when needed', pg.evaluate('__B3.state.name') == 'new'); stat(pg)
    ok('empty: body without list', pg.is_visible('.b3 canvas') and pg.locator('.mrow').count() == 0); ok('model is complete', pg.evaluate('__B3.state.tris') > 40000)

    # 2) numbers: counted here from the exercise list, independent of the app's code
    pg.evaluate("([l, s]) => { localStorage.setItem('mytraining-log-v1', l); localStorage.setItem('mytraining-sessions-v1', s); }", [json.dumps(LOG), json.dumps(SESS)]); pg.reload(); stat(pg)
    ex = {e['id']:e for e in pg.evaluate('__KB.EX.map(e => ({id:e.id, prim:e.prim, sec:e.sec, group:e.group}))')}
    def expect(days):
        m = {}
        for d, t in SESS.items():
            if (today - datetime.date.fromisoformat(d)).days >= days: continue
            for x in t['+']['items']:
                e = ex[x['id']]
                if e['group'] == 'mobil': continue
                for k in e['prim']: m.setdefault(k, [0, 0])[0] += x['s']
                for k in e['sec']:
                    if k not in e['prim']: m.setdefault(k, [0, 0])[1] += x['s']
        return m
    ROWS = "[...document.querySelectorAll('.mrow:not(.hrow)')].map(r => ({m:r.dataset.m, main:+r.querySelector('.mnum.m b').textContent, sup:+r.querySelector('.mnum.s b').textContent, wk:parseFloat(r.querySelector('.mwk').firstChild.data.replace(',', '.')), c:getComputedStyle(r.querySelector('i')).backgroundColor}))"
    for key, days, weeks in (('7', 7, 1), ('14', 14, 2), ('28', 28, 4), ('91', 61, 61/7), ('all', 61, 61/7)):
        pg.click(f'[data-act=st-mrange][data-r="{key}"]'); R = pg.evaluate(ROWS); E = expect(days); val = {k:(v[0] + v[1]/2)/weeks for k, v in E.items()}
        good = len(R) == 16 and all([r['main'], r['sup']] == E.get(r['m'], [0, 0]) and abs(r['wk'] - val.get(r['m'], 0)) <= (.06 if val.get(r['m'], 0) < 10 else .51) for r in R)
        cols = all(r['c'] == 'rgb(%d, %d, %d)' % rgb(next(h for lim, h in STEPS if val.get(r['m'], 0) <= lim + 1e-9)) for r in R)
        ok(f'period {key}: sets, weeks and colours', good and cols, '' if good and cols else str([(r, E.get(r['m'])) for r in R][:4])); ok(f'period {key}: from seldom to often', [val.get(r['m'], 0) for r in R] == sorted(val.get(r['m'], 0) for r in R))
    pg.click('[data-act=st-mrange][data-r="28"]'); ok('period of the muscles is independent of the one above', pg.get_attribute('[data-act=st-range][data-r="4w"]', 'aria-pressed') == 'true')
    pg.click('[data-act=st-range][data-r="3m"]'); ok('body survives redrawing the tab', pg.is_visible('.b3 canvas') and pg.evaluate('__B3.state.name') == 'ready' and pg.get_attribute('[data-act=st-mrange][data-r="28"]', 'aria-pressed') == 'true')

    # 3) turning with mouse, buttons and keys
    pg.evaluate("document.querySelector('#stMusCard').scrollIntoView({block:'start', behavior:'instant'})"); pg.wait_for_timeout(200)
    box = pg.locator('.b3 canvas').bounding_box(); cx, H = box['x'] + box['width']/2, box['height']; PX = H/1.86; Y = lambda y: box['y'] + H/2 - (y - .865)*PX; ang = lambda: pg.evaluate('__B3.state.ang')
    pg.click('.b3 [data-v="0"]'); pg.wait_for_timeout(300); pg.mouse.move(cx, Y(1)); pg.mouse.down(); [pg.mouse.move(cx + i*10, Y(1)) for i in range(1, 13)]; pg.mouse.up(); pg.wait_for_timeout(200)
    ok('dragging to the right turns the body to the right', .4 < ang() < 1.6, f'{math.degrees(ang()):.0f} degrees'); ok('dragging selects nothing', pg.evaluate('__B3.state.sel') is None)
    pg.click('.b3 [data-v="180"]'); pg.wait_for_timeout(700); ok('button Hinten', abs(abs(ang()) - math.pi) < .01 and pg.get_attribute('.b3 [data-v="180"]', 'aria-pressed') == 'true')
    pg.focus('.b3 canvas'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(700); ok('arrow key turns', abs(abs(ang()) - math.pi*7/8) < .01)

    # 4) each place on the body belongs to the right group and has the colour of the list
    spots = [(0, .07, 1.33, 'chest'), (0, .035, 1.13, 'abs'), (0, .11, 1.10, 'obliques'), (0, .19, 1.36, 'delts'), (0, .10, .70, 'quads'), (0, .035, .74, 'adductors'), (0, .19, 1.22, 'biceps'), (0, .22, 1.05, 'forearms'),
             (180, .09, 1.15, 'lats'), (180, .03, 1.35, 'upperback'), (180, .02, 1.48, 'traps'), (180, .08, .90, 'glutes'), (180, .09, .62, 'hamstrings'), (180, .09, .38, 'calves'), (180, .035, 1.03, 'erectors'), (180, .185, 1.22, 'triceps'), (0, 0, 1.62, None), (0, .1, .25, None)]
    wrong = []; far = []; col = {r['m']:tuple(int(v) for v in r['c'][4:-1].split(',')) for r in pg.evaluate(ROWS)}
    for deg, x, y, want in spots:
        pg.evaluate(f'__B3.set({math.radians(deg)})')
        if any((g or {}).get('group', 'x') != want for g in [pg.evaluate('([x, y]) => __B3.pick(x, y)', [cx + s*x*PX, Y(y)]) for s in (1, -1)]): wrong.append((want, deg))
        if want and want not in ('adductors', 'erectors'):
            px = Image.open(io.BytesIO(pg.screenshot())).convert('RGB').getpixel((int(cx + x*PX), int(Y(y))))
            if max(abs(i - j) for i, j in zip(px, col[want])) > 34: far.append((want, px, col[want]))
    ok('all 16 groups are where they belong, left and right', not wrong, str(wrong)); ok('colour on the body matches list and legend', not far, str(far)); ok('beside the body is nothing', pg.evaluate('([x, y]) => __B3.pick(x, y)', [cx + .5*PX, Y(1.6)]) is None)

    # 5) tapping: body, list and text belong together
    pg.evaluate('__B3.set(0)'); pg.mouse.click(cx + .07*PX, Y(1.33)); ok('tap on the body shows the muscle', 'Brust' in pg.inner_text('.st-minfo') and 'Brust' in pg.inner_text('.b3-tag') and pg.get_attribute('.mrow[data-m=chest]', 'aria-pressed') == 'true' and pg.locator('.b3-steps .on').count() == 1, pg.inner_text('.st-minfo').replace('\n', ' / '))
    pg.locator('#stMusCard').screenshot(path=out('muscles3d_tap.png')); pg.mouse.click(cx, Y(1.62)); ok('tap on the head: not counted', 'Nicht gezählt' in pg.inner_text('.st-minfo') and not pg.is_visible('.b3-tag'))
    pg.click('.mrow[data-m=calves]'); pg.wait_for_timeout(800); ok('list turns the body to the muscle', abs(abs(ang()) - math.pi) < .01 and pg.evaluate('__B3.state.sel') == 'calves'); ok('focus stays in the list', pg.evaluate('document.activeElement.dataset.m') == 'calves')
    pg.click('.mrow[data-m=calves]'); ok('second tap clears the choice', pg.evaluate('__B3.state.sel') is None); ok('no errors', not er, str(er))

    # 6) offline: the model is part of the saved app
    pg.evaluate('navigator.serviceWorker.ready.then(() => 1)'); pg.wait_for_timeout(800); c.set_offline(True); pg.reload(); stat(pg); ok('works offline', pg.evaluate('__B3.state.tris') > 40000); c.close()

    # 7) phone with touch: sideways turns, up and down scrolls the page
    c = b.new_context(viewport={'width':390, 'height':700}, device_scale_factor=2, has_touch=True, is_mobile=True, reduced_motion='reduce'); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL)
    pg.evaluate("([l, s]) => { localStorage.setItem('mytraining-log-v1', l); localStorage.setItem('mytraining-sessions-v1', s); }", [json.dumps(LOG), json.dumps(SESS)]); pg.reload(); stat(pg); ok('phone: nothing wider than the screen', pg.evaluate('document.documentElement.scrollWidth') <= 390)
    pg.evaluate("document.querySelector('.b3').scrollIntoView({block:'start', behavior:'instant'})"); pg.wait_for_timeout(200); cdp = c.new_cdp_session(pg); bx = pg.locator('.b3 canvas').bounding_box(); x0, y0 = 195, bx['y'] + 220
    def swipe(dx, dy):
        cdp.send('Input.dispatchTouchEvent', {'type':'touchStart', 'touchPoints':[{'x':x0, 'y':y0}]})
        for i in range(1, 11): cdp.send('Input.dispatchTouchEvent', {'type':'touchMove', 'touchPoints':[{'x':x0 + dx*i/10, 'y':y0 + dy*i/10}]}); pg.wait_for_timeout(16)
        cdp.send('Input.dispatchTouchEvent', {'type':'touchEnd', 'touchPoints':[]}); pg.wait_for_timeout(300)
    y1 = pg.evaluate('scrollY'); swipe(110, 6); ok('phone: sideways turns, page stays', pg.evaluate('__B3.state.ang') > .5 and pg.evaluate('scrollY') == y1)
    before = pg.evaluate('__B3.state.ang'); swipe(4, -140); ok('phone: up scrolls, body stays', pg.evaluate('scrollY') > y1 + 60 and abs(pg.evaluate('__B3.state.ang') - before) < .05)
    pg.tap('.mrow[data-m=lats]'); pg.wait_for_timeout(500); ok('phone: a tap in the list brings the body into view', pg.evaluate('(() => { const r = document.querySelector(".b3 canvas").getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()') and 'Rückenmuskel' in pg.inner_text('.b3-tag')); pg.screenshot(path=out('muscles3d_phone.png'))
    ok('phone: no errors', not er, str(er)); c.close()

    # 8) without the model or without WebGL the flat map steps in, with the same colours
    for name, prep in (('model missing', lambda q: q.route('**/muskelmodell.bin', lambda r: r.abort())), ('no WebGL', lambda q: q.add_init_script("HTMLCanvasElement.prototype.getContext = () => null"))):
        c = b.new_context(viewport={'width':1000, 'height':900}, service_workers='block'); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); prep(pg); pg.goto(URL)
        pg.evaluate("([l, s]) => { localStorage.setItem('mytraining-log-v1', l); localStorage.setItem('mytraining-sessions-v1', s); }", [json.dumps(LOG), json.dumps(SESS)]); pg.reload(); pg.click('.tabbar a[data-tab=statistik]'); pg.wait_for_function("__B3.state.name === 'flat'")
        fills = pg.evaluate("[...new Set([...document.querySelectorAll('.b3-alt svg [fill]')].map(e => e.getAttribute('fill').toUpperCase()))]"); ok(f'{name}: flat map in the same colours', '#CDBFF4' in fills and not pg.is_visible('.b3 canvas') and not er, str(fills)); c.close()
    b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
