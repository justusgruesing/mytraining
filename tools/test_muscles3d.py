"""Checks the 3D body (prototyp-muskeln.html) in a real browser: numbers equal to the statistics tab, turning, tapping, periods.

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

today = datetime.date.today(); log = {}
for i in range(0, 40):
    d = today - datetime.timedelta(days=i); k = {0:'A', 2:'B', 5:'C'}.get(d.weekday())
    if k: log[str(d)] = k

with sync_playwright() as p:
    a = launch_args(); a['args'] = a['args'] + ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']; b = p.chromium.launch(**a)

    # 1) without own data: example, clearly marked
    c = b.new_context(viewport={'width':1100, 'height':1250}, reduced_motion='reduce'); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
    pg.goto(URL + 'prototyp-muskeln.html'); pg.wait_for_function('window.__MK && __MK.state.ready')
    ok('example data is marked', 'Beispieldaten' in pg.inner_text('#ex')); ok('16 rows', pg.locator('#rows button').count() == 16)
    ok('model is complete', pg.evaluate('__MK.state.tris') > 40000)

    # 2) the way from the app: same numbers as the statistics tab
    pg.goto(URL); pg.evaluate("l => { localStorage.clear(); localStorage.setItem('mytraining-log-v1', l); }", json.dumps(log)); pg.reload(); pg.click('.tabbar a[data-tab=statistik]'); pg.wait_for_selector('#stMus table', state='attached')
    ok('text in the tab Übungen matches the list', pg.evaluate("document.getElementById('exTotal').textContent == __KB.EX.filter(e => !e.mach && e.group !== 'plyo').length"), pg.evaluate("document.getElementById('exTotal').textContent + '/' + document.getElementById('exStrength').textContent + '/' + document.getElementById('exMob').textContent"))
    app = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#stMus table tbody tr')].map(r => [r.cells[0].textContent, [+r.cells[1].textContent, +r.cells[3].textContent]]))")
    first = pg.evaluate("(() => { const t = new Date(), m = new Date(t.getFullYear(), t.getMonth(), t.getDate() - (t.getDay() + 6) % 7 - 21); return m.getTime(); })()")
    pg.click('a.st-3d'); pg.wait_for_function('window.__MK && __MK.state.ready'); ok('link opens the 3D body', 'prototyp-muskeln' in pg.url); ok('own data, no example note', not pg.is_visible('#ex'))
    # the app counts from a Monday, the 3D body the last n days: compare on the same days
    mine = pg.evaluate("""from => { const S = JSON.parse(localStorage.getItem('mytraining-muskeln-v1')).s, o = {}; for (const [d, m] of S) if (new Date(d + 'T12:00') >= from) for (const k in m){ const x = o[k] || (o[k] = [0, 0]); x[0] += m[k][0]; x[1] += m[k][1]; } return o; }""", first)
    names = {b_['m']:b_['n'] for b_ in pg.evaluate("[...document.querySelectorAll('#rows button')].map(b => ({m:b.dataset.m, n:b.children[1].textContent}))")}
    ok('same sets as in the statistics tab', all(app[n] == mine.get(m, [0, 0]) for m, n in names.items()), str([(n, app[n], mine.get(m)) for m, n in names.items() if app[n] != mine.get(m, [0, 0])][:3]))
    S = pg.evaluate('__MK.state.S'); val = {m:S[m]['v'] for m in names}
    ok('sets per week = main + half of supporting', all(abs(val[m] - (S[m]['main'] + S[m]['sup']/2)/4) < 1e-9 for m in names))
    order = pg.evaluate("[...document.querySelectorAll('#rows button')].map(b => b.dataset.m)"); ok('list runs from seldom to often', [val[m] for m in order] == sorted(val.values()))

    # 3) periods
    week = pg.evaluate('__MK.state.S.n'); pg.click('#range button >> nth=0'); ok('7 days counts fewer trainings', 0 < pg.evaluate('__MK.state.S.n') < week); pg.click('#range button >> nth=2')
    pg.click('#src button >> nth=1'); ok('example can be shown', pg.is_visible('#ex')); pg.click('#src button >> nth=0')

    # 4) turning with the mouse, buttons and keys
    pg.evaluate("window.scrollTo({top:0, behavior:'instant'})"); box = pg.locator('#cv').bounding_box(); cx, cy = box['x'] + box['width']/2, box['y'] + box['height']*.5
    pg.click('[data-a="0"]'); pg.wait_for_timeout(150); pg.mouse.move(cx, cy); pg.mouse.down(); [pg.mouse.move(cx + i*10, cy) for i in range(1, 13)]; pg.mouse.up(); pg.wait_for_timeout(100)
    ang = pg.evaluate('__MK.state.ang'); ok('dragging to the right turns the body to the right', .4 < ang < 1.6, f'{math.degrees(ang):.0f} degrees'); ok('dragging selects nothing', pg.evaluate('__MK.state.sel') is None)
    pg.click('[data-a="180"]'); pg.wait_for_timeout(700); ok('button Hinten', abs(abs(pg.evaluate('__MK.state.ang')) - math.pi) < .01 and pg.get_attribute('[data-a="180"]', 'aria-pressed') == 'true')
    pg.focus('#cv'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(700); ok('arrow key turns', abs(abs(pg.evaluate('__MK.state.ang')) - math.pi*7/8) < .01)

    # 5) tapping: each place on the body belongs to the right muscle group
    pg.click('[data-z="all"]'); pg.wait_for_timeout(200); H = box['height']; PX = H/1.86
    def tap(deg, x, y):          # x and y in metres: middle of the body, floor
        pg.evaluate(f'__MK.set({math.radians(deg)})'); return pg.evaluate('([x, y]) => __MK.pick(x, y)', [cx + x*PX, box['y'] + H/2 - (y - .865)*PX])
    spots = [(0, .07, 1.33, 'chest'), (0, .035, 1.13, 'abs'), (0, .11, 1.10, 'obliques'), (0, .19, 1.36, 'delts'), (0, .10, .70, 'quads'), (0, .035, .74, 'adductors'), (0, .19, 1.22, 'biceps'), (0, .22, 1.05, 'forearms'),
             (180, .09, 1.15, 'lats'), (180, .03, 1.35, 'upperback'), (180, .02, 1.48, 'traps'), (180, .08, .90, 'glutes'), (180, .09, .62, 'hamstrings'), (180, .09, .38, 'calves'), (180, .035, 1.03, 'erectors'), (180, .185, 1.22, 'triceps'), (0, 0, 1.62, None), (0, .1, .25, None)]
    for deg, x, y, want in spots:
        got = [tap(deg, s*x, y) for s in (1, -1)]; ok(f'{want} at {deg} degrees', all(g and g['group'] == want for g in got), str(got[0]) if not all(g and g['group'] == want for g in got) else '')
    # the colour on the body is the colour in the legend, and more sets are never lighter
    pg.click('#src button >> nth=1'); pg.wait_for_timeout(200); far = []; box2 = pg.locator('#cv').bounding_box()      # the note about the example moves the page down
    for deg, x, y, want in spots:
        if want and want not in ('adductors', 'erectors'):
            pg.evaluate(f'__MK.set({math.radians(deg)})'); im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); dpr = im.width/1100
            px = im.getpixel((int((cx + x*PX)*dpr), int((box2['y'] + H/2 - (y - .865)*PX)*dpr))); rgb = [int(v) for v in pg.evaluate("m => getComputedStyle(document.querySelector(`#rows [data-m=${m}] i`)).backgroundColor", want)[4:-1].split(',')]
            if max(abs(a_ - b_) for a_, b_ in zip(px, rgb)) > 34: far.append((want, px, rgb))
    ok('colour on the body matches the legend', not far, str(far)); pg.click('#src button >> nth=0')
    lum = [sum(int(v)*w for v, w in zip(c_[4:-1].split(','), (.3, .59, .11))) for c_ in pg.evaluate("[...document.querySelectorAll('#steps i')].map(i => getComputedStyle(i).backgroundColor)")]; ok('legend gets darker step by step', lum == sorted(lum, reverse=True) and len(lum) == 6)
    ok('beside the body is nothing', tap(0, .5, 1.6) is None)
    pg.evaluate('__MK.set(0)'); pg.mouse.click(cx + .07*PX, box['y'] + H/2 - (1.33 - .865)*PX); ok('tap shows the muscle', 'Brust' in pg.inner_text('#info') and pg.locator('#steps .on').count() == 1, pg.inner_text('#info').replace('\n', ' / ')); pg.screenshot(path=out('muscles3d_tap.png'))
    pg.click('#rows button[data-m=calves]'); pg.wait_for_timeout(700); ok('list turns the body to the muscle', abs(abs(pg.evaluate('__MK.state.ang')) - math.pi) < .01 and pg.evaluate('__MK.state.sel') == 'calves')
    pg.click('#back'); pg.wait_for_selector('#stMus', state='attached'); ok('back to the statistics', pg.is_visible('#tab-statistik'))
    ok('no errors', not er, str(er)); c.close()

    # 6) phone with touch: sideways turns, up and down scrolls the page
    c = b.new_context(viewport={'width':390, 'height':700}, device_scale_factor=2, has_touch=True, is_mobile=True, reduced_motion='reduce'); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL + 'prototyp-muskeln.html'); pg.wait_for_function('window.__MK && __MK.state.ready')
    ok('phone: nothing wider than the screen', pg.evaluate('document.documentElement.scrollWidth') <= 390)
    cdp = c.new_cdp_session(pg); bx = pg.locator('#cv').bounding_box(); x0, y0 = 195, bx['y'] + 150
    def swipe(dx, dy):
        cdp.send('Input.dispatchTouchEvent', {'type':'touchStart', 'touchPoints':[{'x':x0, 'y':y0}]})
        for i in range(1, 11): cdp.send('Input.dispatchTouchEvent', {'type':'touchMove', 'touchPoints':[{'x':x0 + dx*i/10, 'y':y0 + dy*i/10}]}); pg.wait_for_timeout(16)
        cdp.send('Input.dispatchTouchEvent', {'type':'touchEnd', 'touchPoints':[]}); pg.wait_for_timeout(300)
    swipe(110, 6); ok('phone: sideways turns, page stays', pg.evaluate('__MK.state.ang') > .5 and pg.evaluate('scrollY') == 0, f"{math.degrees(pg.evaluate('__MK.state.ang')):.0f} degrees, scroll {pg.evaluate('scrollY')}")
    before = pg.evaluate('__MK.state.ang'); swipe(4, -140); ok('phone: up scrolls, body stays', pg.evaluate('scrollY') > 60 and abs(pg.evaluate('__MK.state.ang') - before) < .05, f"scroll {pg.evaluate('scrollY'):.0f}")
    pg.tap('#rows button[data-m=lats]'); pg.wait_for_timeout(400); vis = pg.evaluate('(() => { const r = document.getElementById("cv").getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()')
    ok('phone: a tap in the list brings the body into view', vis and 'Rückenmuskel' in pg.inner_text('#tag'), pg.inner_text('#tag').replace('\n', ' / ')); pg.screenshot(path=out('muscles3d_phone.png')); ok('phone: no errors', not er, str(er))
    b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
