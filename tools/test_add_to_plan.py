"""Checks the button „Zum Plan“ on the cards of the exercises: adding, taking out again, new workout, warm-up, what the button shows,
other places where the plan changes, view only, four screen widths.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_add_to_plan.py
"""
import json, sys
from common import AREAS, CALM, go_js, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)
PLAN = 'kb-homegym-plan-v1'

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__KB'); q.wait_for_timeout(150); return q
    tab = lambda q, t: q.evaluate(go_js(t)); ls = lambda q: q.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', PLAN); ids = lambda q, k: [x['id'] for x in (ls(q)['warm'] if k == 'warm' else next(w for w in ls(q)['workouts'] if w['key'] == k)['items'])]
    add = lambda id: f'#ex-{id} .ex-add'; row = lambda k: f'#profSheet [data-act=pl-set][data-k={k}]'

    # 1) every card has one, and it tells the truth
    q = page(); D = q.evaluate("(() => { const P = JSON.parse(document.getElementById('plan-data').textContent); const m = {}; const put = (k, L) => L.forEach(x => (m[x.id] = m[x.id] || []).includes(k) || m[x.id].push(k)); put('warm', P.warm); P.workouts.forEach(w => put(w.key, w.items)); return {m, n:__KB.EX.length}; })()")
    got = q.evaluate("Object.fromEntries([...document.querySelectorAll('.ex')].map(e => { const b = e.querySelectorAll('.ex-add'); return [e.id.slice(3), b.length === 1 ? b[0].dataset.in : '?']; }))"); ok('one button on every exercise', len(got) == D['n'] and '?' not in got.values(), len(got)); ok('it shows where the exercise is', {k:v for k, v in got.items() if v} == {k:','.join(v) for k, v in D['m'].items()}, [(k, v, D['m'].get(k)) for k, v in got.items() if v != ','.join(D['m'].get(k, []))][:5])
    tab(q, 'heim'); ok('words for both cases', q.inner_text(add('lunge')).strip() == 'Zum Plan' and 'in Workout A' in q.get_attribute(add('goblet'), 'aria-label') and q.locator(add('goblet') + ' .key').count() >= 1, [q.inner_text(add('lunge')), q.get_attribute(add('goblet'), 'aria-label')])

    # 2) adding and taking out
    q.click(add('lunge')); ok('sheet with all workouts, a new one and the warm-up', q.locator('.pl-list .sh-opt').count() == 9 and q.is_visible('[data-act=pl-new]') and 'Ausfallschritt' in q.inner_text('#profTitle')); ok('looking stores nothing', ls(q) is None)
    y = q.evaluate('scrollY'); q.click(row('B')); L = next(w for w in ls(q)['workouts'] if w['key'] == 'B')['items']; ok('one tap adds it at the end, with its sets', L[-1]['id'] == 'lunge' and L[-1]['dose'] and L[-1]['pause'] == '60 s' and L[-1]['ss'] is False, L[-1]); ok('says so and marks it', 'ist jetzt in Workout B' in q.inner_text('.pl-now') and q.get_attribute(row('B'), 'aria-pressed') == 'true' and q.evaluate("document.activeElement.dataset.k") == 'B'); q.screenshot(path=out('plan_add.png'))
    q.click(row('D')); ok('into several workouts', ids(q, 'D')[-1] == 'lunge'); q.click(row('D')); ok('a second tap takes it out', 'lunge' not in ids(q, 'D') and 'nicht mehr in Workout D' in q.inner_text('.pl-now')); q.click('[data-act=prof-close]'); ok('the button knows, the page stays where it was', q.inner_text(add('lunge')).strip() == 'B' and abs(q.evaluate('scrollY') - y) < 2 and q.evaluate("document.activeElement.className").startswith('ex-add'), q.inner_text(add('lunge')))
    tab(q, 'plan'); ok('it is in the plan at once', q.locator('#planTables .card[data-k=B] details.pi[data-ex=lunge]').count() == 1); q.reload(); q.wait_for_function('window.__KB'); ok('and after a restart', ids(q, 'B')[-1] == 'lunge' and q.get_attribute(add('lunge'), 'data-in') == 'B')
    tab(q, 'heim'); before = ls(q); k = q.get_attribute(add('goblet'), 'data-in').split(',')[0]; q.click(add('goblet')); q.click(row(k)); ok('something from the plan can be taken out here', 'goblet' not in ids(q, k)); q.click(row(k)); ok('put back, it stands where it stood', ls(q) == before); q.click('[data-act=prof-close]')

    # 3) warm-up and a new workout
    q.click(add('lunge')); q.click(row('warm')); ok('warm-up', ids(q, 'warm')[-1] == 'lunge' and ls(q)['warm'][-1]['pause'] == '' and 'im Aufwärmen' in q.inner_text('.pl-now')); q.click('[data-act=pl-new]'); W = ls(q)['workouts'][-1]; ok('new workout begins with it', W['key'] == 'H' and [x['id'] for x in W['items']] == ['lunge'] and 'H' not in ls(q)['week'], W); ok('there is room for more', q.locator('[data-act=pl-new]').count() == 1); q.click(row('H')); ok('taken out again, the new workout is gone too', len(ls(q)['workouts']) == 7 and q.is_visible('[data-act=pl-new]')); q.click('[data-act=pl-new]'); q.click('[data-act=pl-go]'); ok('leads to the plan', q.evaluate("document.querySelector('#app').dataset.tab") == 'plan' and not q.evaluate("document.querySelector('#profSheet').open")); c = q.locator('#planTables .card[data-k=B]').bounding_box(); ok('to the workout with the exercise', -5 < c['y'] < 500, c)

    # 4) the plan changes elsewhere
    q.once('dialog', lambda x: x.accept()); q.click('[data-act=reset]') if q.locator('[data-act=reset]').is_visible() else (q.click('#planTools [data-act=edit]'), q.click('[data-act=reset]')); ok('standard plan again: the button follows', q.get_attribute(add('lunge'), 'data-in') == '', q.get_attribute(add('lunge'), 'data-in')); q.context.close()

    # 5) from the search straight to the name and its button, in every area
    q = page(w=390); tab(q, 'heim'); q.fill('#exFind', 'ausfallschritt'); q.click('.hits [data-id=lunge]'); q.wait_for_timeout(300); r = q.evaluate("(() => { const b = document.querySelector('#ex-lunge .ex-add').getBoundingClientRect(), n = document.querySelector('#ex-lunge .ex-name').getBoundingClientRect(), at = document.elementFromPoint(b.x + b.width/2, b.y + b.height/2), an = document.elementFromPoint(n.x + 20, n.y + 10); return !!at.closest('.ex-add') && !!an.closest('.ex-head') && b.y < 400; })()"); ok('found by search: name and button are not behind the filters', r)
    for a in AREAS:
        tab(q, a); e = q.evaluate("a => { const c = [...document.querySelectorAll(`#area-${a} .ex`)].find(x => x.offsetHeight && !x.querySelector('.ex-add').dataset.in); return c && c.id.slice(3); }", a)
        if not e: ok(f'{a}: all in the plan already', a in ('mobility', 'pilates')); continue
        q.evaluate("id => document.querySelector(`#ex-${id} .ex-add`).scrollIntoView({block:'center', behavior:'instant'})", e); q.click(add(e)); q.click(row('A')); q.click('[data-act=prof-close]'); ok(f'{a}: added', ids(q, 'A')[-1] == e and 'A' in q.get_attribute(add(e), 'data-in'), e)
    q.context.close()

    # 6) view only; every width
    P = {'cur':'p2', 'list':[{'id':'p1', 'name':'Mia', 'c':0}, {'id':'p2', 'name':'Jo', 'c':1, 'view':True}]}; q = page({'mytraining-profiles-v1':P}); tab(q, 'heim'); ok('only looking: no button', q.evaluate("document.documentElement.classList.contains('ro')") and not q.is_visible(add('lunge'))); q.evaluate("document.querySelector('#ex-lunge .ex-add').click()"); ok('and no way round it', not q.evaluate("document.querySelector('#profSheet').open")); q.context.close()
    full = lambda q: q.evaluate("() => { for (const id of ['slrdl', 'lunge', 'goblet']){ document.querySelector(`#ex-${id} .ex-add`).click(); for (const k of ['A', 'B', 'C', 'D', 'E', 'warm']){ const b = document.querySelector(`#profSheet [data-act=pl-set][data-k=${k}]`); if (b.getAttribute('aria-pressed') === 'false') b.click(); } document.querySelector('#profSheet [data-act=prof-close]').click(); } }")
    for w, h in ((320, 568), (390, 844), (820, 1180), (1280, 800)):
        q = page(w=w, h=h); tab(q, 'heim'); full(q) if q.locator('#ex-slrdl').count() else None; bad = []
        for a in AREAS:
            tab(q, a); q.wait_for_timeout(60); bad += q.evaluate("a => [...document.querySelectorAll(`#area-${a} .ex`)].filter(e => e.offsetHeight).filter(e => { const b = e.querySelector('.ex-add').getBoundingClientRect(), n = e.querySelector('.ex-name').getBoundingClientRect(), c = e.getBoundingClientRect(), H = e.querySelector('.ex-name'); return b.right > c.right || b.height < 38 || b.left < n.right - 1 && b.top < n.bottom && b.bottom > n.top || H.scrollWidth > H.clientWidth + 1; }).map(e => e.id)", a)
        ok(f'{w} px: name and button beside each other on every card', not bad and q.evaluate('document.documentElement.scrollWidth <= innerWidth'), bad[:6]); tab(q, 'heim'); q.evaluate("document.querySelector('#ex-lunge').scrollIntoView({block:'center', behavior:'instant'})"); q.wait_for_timeout(200); q.screenshot(path=out(f'plan_card_{w}.png')); q.context.close()
    ok('no errors', not er, er[:4]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
