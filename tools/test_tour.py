"""Checks the guided tour: every step shows its place, nothing is changed, it can be left at any time.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_tour.py
"""
import datetime, json, sys
from common import URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond or info else '')
    if not cond: errors.append(name)

today = datetime.date.today(); log = {str(today - datetime.timedelta(days=n)):k for n, k in ((1, 'A'), (3, 'B'), (6, 'C'), (15, 'AD'))}
sess = {str(today - datetime.timedelta(days=1)):{'A':{'warm':True, 'items':[{'id':'goblet', 's':4, 'r':10, 'kg':[16], 'done':True}]}}}
STORE = "JSON.stringify(Object.keys(localStorage).filter(k => !['mytraining-tab', 'mytraining-tour-v1'].includes(k)).sort().map(k => [k, localStorage.getItem(k)]))"
# where hole and card are, and whether the middle of the hole really shows the place that is explained
VIEW = """() => { const h = document.querySelector('.tour-hole'), c = document.querySelector('.tour-card').getBoundingClientRect(), r = h.getBoundingClientRect(), none = h.classList.contains('none');
  const over = Math.max(0, Math.min(r.right, c.right) - Math.max(r.left, c.left)) * Math.max(0, Math.min(r.bottom, c.bottom) - Math.max(r.top, c.top));
  return {none, hole:[r.left, r.top, r.width, r.height].map(Math.round), inside: c.left >= 0 && c.top >= 0 && c.right <= innerWidth + .5 && c.bottom <= innerHeight + .5, over, title:document.querySelector('.tour-card h3').textContent, where:document.querySelector('.tour-where').textContent, tab:document.querySelector('#app').dataset.tab, focus:document.activeElement.textContent}; }"""

with sync_playwright() as p:
    a = launch_args(); a['args'] = a['args'] + ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']; b = p.chromium.launch(**a)
    next_ = lambda q: q.click('.tour-nav button >> nth=1'); wait = lambda q: q.wait_for_timeout(850)

    for name, size, full in (('phone', (390, 740), True), ('small phone', (375, 600), False), ('tablet', (820, 1180), True), ('desktop', (1280, 800), True)):
        c = b.new_context(viewport={'width':size[0], 'height':size[1]}, has_touch=size[0] < 1000, is_mobile=size[0] < 1000); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL)
        if full: pg.evaluate("([l, s]) => { localStorage.setItem('mytraining-log-v1', l); localStorage.setItem('mytraining-sessions-v1', s); }", [json.dumps(log), json.dumps(sess)]); pg.reload()
        hint = pg.is_visible('#tourHint'); ok(f'{name}: hint on the first start only without data', hint == (not full))
        pg.click('.tabbar a[data-tab=infos]'); pg.wait_for_timeout(300); before = pg.evaluate(STORE); pg.click('#tourCard .tourgo'); V = []
        while pg.locator('.tour-card').count() and len(V) < 40: wait(pg); V.append(pg.evaluate(VIEW)); next_(pg)
        ok(f'{name}: all steps', len(V) == (34 if full else 32), len(V)); ok(f'{name}: card always on the screen', all(v['inside'] for v in V), str([v['title'] for v in V if not v['inside']]))
        ok(f'{name}: every place is visible and not covered by the card', all(v['none'] or (v['hole'][2] > 40 and v['hole'][3] > 30 and v['over'] < 2) for v in V[1:]) and not any(v['none'] for v in V[1:]), str([(v['title'], v['hole'], v['over']) for v in V[1:] if v['none'] or v['over'] >= 2 or v['hole'][3] <= 30]))
        tabs = [v['tab'] for v in V]; ok(f'{name}: goes through all tabs in order', list(dict.fromkeys(tabs[1:])) == ['plan', 'kalender', 'statistik', 'uebungen', 'infos', 'einstellungen'], str(list(dict.fromkeys(tabs[1:]))))
        ok(f'{name}: nothing changed', pg.evaluate(STORE) == before); ok(f'{name}: back at the start', pg.is_visible('#tab-infos') and not pg.evaluate("document.querySelector('main').inert || !!document.querySelector('.tour, .tour-run, .tour-free')")); ok(f'{name}: opened exercise is closed again', pg.locator('#planTables details[open], .fold.open').count() == 0)
        ok(f'{name}: no errors', not er, str(er)); c.close()

    c = b.new_context(viewport={'width':390, 'height':740}, has_touch=True, is_mobile=True); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e))); pg.goto(URL)
    # first start: decline, stays away
    ok('first start offers the tour', pg.is_visible('#tourHint')); pg.click('[data-act=tour-no]'); ok('"Nicht jetzt" hides the hint', not pg.is_visible('#tourHint')); pg.reload(); ok('and it stays away', not pg.is_visible('#tourHint'))
    # keyboard
    pg.click('.tabbar a[data-tab=infos]'); pg.click('#tourCard .tourgo'); wait(pg); ok('focus on the button', pg.evaluate(VIEW)['focus'] == 'Los geht’s'); pg.keyboard.press('Enter'); wait(pg); pg.keyboard.press('ArrowRight'); wait(pg); ok('Enter and arrow go on', 'Schritt 3 ' in pg.evaluate(VIEW)['where']); pg.keyboard.press('ArrowLeft'); wait(pg); ok('arrow goes back', 'Schritt 2 ' in pg.evaluate(VIEW)['where'])
    [pg.keyboard.press('Tab') for _ in range(4)]; ok('Tab stays on the card', pg.evaluate("!!document.activeElement.closest('.tour-card')")); pg.keyboard.press('Escape'); ok('Escape ends the tour', pg.locator('.tour').count() == 0 and pg.is_visible('#tab-infos'))
    # one part only; the app behind it is blocked
    pg.click('#tourParts [data-p=kalender]'); wait(pg); v = pg.evaluate(VIEW); ok('one part only', v['where'] == 'Kalender, Schritt 1 von 3' and v['title'] == 'Training eintragen', v['where']); x, y, w, h = v['hole']; pg.touchscreen.tap(x + w/2, y + h*.6); pg.wait_for_timeout(200); ok('a tap on the calendar enters nothing', not pg.evaluate("document.getElementById('daySheet').open") and pg.evaluate("!localStorage.getItem('mytraining-log-v1')"))
    pg.click('.tour-top button'); ok('"Beenden" ends the tour', pg.locator('.tour').count() == 0)
    # body and figures can be tried out
    pg.click('#tourParts [data-p=statistik]'); wait(pg); [(next_(pg), wait(pg)) for _ in range(3)]; pg.wait_for_function("__B3.state.name === 'ready'"); pg.wait_for_timeout(2200); cdp = c.new_cdp_session(pg)
    def swipe(v, dx):
        x, y, w, h = v['hole']; x0 = x + w/2; y0 = y + h*.45; cdp.send('Input.dispatchTouchEvent', {'type':'touchStart', 'touchPoints':[{'x':x0, 'y':y0}]})
        for i in range(1, 11): cdp.send('Input.dispatchTouchEvent', {'type':'touchMove', 'touchPoints':[{'x':x0 + dx*i/10, 'y':y0}]}); pg.wait_for_timeout(16)
        cdp.send('Input.dispatchTouchEvent', {'type':'touchEnd', 'touchPoints':[]}); pg.wait_for_timeout(200)
    a0 = pg.evaluate('__B3.state.ang'); swipe(pg.evaluate(VIEW), 110); ok('the 3D body can be turned during the tour', abs(pg.evaluate('__B3.state.ang') - a0) > .5); pg.keyboard.press('Escape')
    pg.click('#tourParts [data-p=uebungen]'); wait(pg); next_(pg); wait(pg); next_(pg); wait(pg); TH = "__P3D.players().find(x => x.ex.id === 'swing' && !x.root.closest('.xp')).theta"; t0 = pg.evaluate(TH); swipe(pg.evaluate(VIEW), 100); ok('figures can be turned during the tour', abs(pg.evaluate(TH) - t0) > 20, f'{t0:.0f} to {pg.evaluate(TH):.0f} degrees')
    pg.screenshot(path=out('tour_phone_step.png')); pg.click('.tour-top button')
    # a plan being edited, and a filter that hides exercises, do not stop it
    pg.click('.tabbar a[data-tab=plan]'); pg.click('[data-act=edit]'); pg.click('.tabbar a[data-tab=infos]'); pg.click('#tourParts [data-p=plan]'); wait(pg); next_(pg); wait(pg); next_(pg); wait(pg); next_(pg); wait(pg); next_(pg); wait(pg); ok('works while the plan is being edited', pg.evaluate(VIEW)['title'].startswith('Gewicht') and not pg.evaluate(VIEW)['none']); pg.keyboard.press('Escape')
    ok('no errors', not er, str(er)); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
