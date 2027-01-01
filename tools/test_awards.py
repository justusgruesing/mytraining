"""Checks the weekly streak with its athlete and the awards: counting, weeks off, what is celebrated and what is not, storage, backup.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_awards.py
"""
import datetime, json, sys
from common import go_js, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)

T = datetime.date.today(); MON = T - datetime.timedelta(T.weekday()); wk = lambda n, day=0: (MON - datetime.timedelta(7*n - day)).isoformat()      # day of the week n weeks ago
item = lambda i, s=3, r=10, kg=(): {'id':i, 's':s, 'r':r, 'kg':list(kg), 'done':True}

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844, **kw):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000, accept_downloads=True, **kw); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__AW'); q.wait_for_timeout(150); return q
    tab = lambda q, t: q.evaluate(go_js(t)); aw = lambda q: q.evaluate("JSON.parse(localStorage.getItem('mytraining-erfolge-v1') || 'null')"); cheer = lambda q: q.evaluate("document.querySelector('#cheer').open")
    S = lambda q, days: q.evaluate("d => __AW.streak(d.map(x => ({d:x})))", days); M = lambda q: q.evaluate("(() => { const m = __AW.test.measure(); return {V:m.V, at:m.at, goals:m.goals}; })()")
    def mark(q, d, k):
        tab(q, 'kalender')
        for _ in range(3):
            if q.locator(f'.cd[data-date="{d}"]').count(): break
            q.click('[data-act=cal-prev]')
        q.click(f'.cd[data-date="{d}"]'); q.click(f'#daySheet .sh-opt[data-k="{k}"]'); q.click('#daySheet [data-act=day-close]'); q.wait_for_timeout(700)

    # 1) counting weeks
    q = page(); s = S(q, []); ok('no training: no streak', s['n'] == 0 and not s['weeks']); s = S(q, [wk(0)]); ok('one training: one week', s['n'] == 1 and s['done']); s = S(q, [wk(2), wk(2, 4), wk(1, 6), wk(0)]); ok('several in a week count once, Sunday belongs to the week before', s['n'] == 3, s)
    s = S(q, [wk(3), wk(2), wk(1)]); ok('the week that is still running does not break it', s['n'] == 3 and not s['done'] and s['weeks'][-1][1] == 'open', s); s = S(q, [wk(4), wk(3), wk(1), wk(0)]); ok('a missed week ends it', s['n'] == 2 and s['best'] == 2 and s['weeks'][2][1] == 'off', s)
    s = S(q, [wk(n) for n in range(10, 2, -1)] + [wk(1), wk(0)]); ok('eight weeks earn a week off, which steps in', s['n'] == 10 and s['free'] == 0 and [x[1] for x in s['weeks']].count('free') == 1, s); s = S(q, [wk(n) for n in range(11, 3, -1)] + [wk(1), wk(0)]); ok('two missed weeks are too many for one week off', s['n'] == 2 and s['best'] == 8, s)
    s = S(q, [wk(n) for n in range(40, -1, -1)]); ok('never more than two weeks off', s['n'] == 41 and s['free'] == 2, s['free'])
    L = q.evaluate("__HERO.LOOKS.map(l => l.w)"); gap = [y - x for x, y in zip(L[1:], L[2:])]; ok('a new look every week at first, then at growing distances', L[:5] == [0, 1, 2, 3, 4] and gap == sorted(gap) and len(L) == 13, L)
    ok('the headband carries the streak', q.evaluate("[1, 7, 52, 120].every(n => { const d = document.createElement('div'); d.innerHTML = __HERO.draw(__HERO.levelOf(n), n, {t:1, h:0}); const t = [...d.querySelectorAll('.h-num')].map(x => x.textContent); return t.includes(String(n)); })") and q.evaluate("!__HERO.draw(0, 0, {}).includes('h-num')")); ok('every look is different', q.evaluate("new Set(__HERO.LOOKS.map((l, i) => __HERO.draw(i, 5, {}).replace(/h\\d+r?/g, ''))).size") == 13)
    ok('drawings hold no broken numbers', q.evaluate("__HERO.LOOKS.every((l, i) => __HERO.OPT.h.every((n, h) => ['', 'cheer'].every(p => !/NaN|undefined|null/.test(__HERO.draw(i, l.w, {g:h % 3, t:h % 7, h, tp:h % 5, bt:h % 5, b:h % 5}, p || undefined)))))"))

    # 2) first training: congratulations once
    ok('nothing pops up without a reason', not cheer(q)); tab(q, 'statistik'); ok('streak and awards are there from the start', q.is_visible('#stHero') and q.is_visible('#stAw') and '0' in q.inner_text('.hc-n')); mark(q, T.isoformat(), 'A'); ok('first training: congratulations and first look', cheer(q) and 'Erstes Training' in q.inner_text('#cheer') and 'Angefangen' in q.inner_text('#cheer'), q.inner_text('#cheer') if cheer(q) else ''); q.screenshot(path=out('cheer.png'))
    q.click('[data-act=aw-go]'); ok('leads to the awards', q.is_visible('#stHero') and not cheer(q) and f"{len(M(q)['at'])} von 72" in q.inner_text('#stAw')); mark(q, T.isoformat(), 'A'); ok('taken back: award and streak are gone', M(q)['V'] == {} or not M(q)['at'].get('tr1')); mark(q, T.isoformat(), 'A'); ok('entered again: not celebrated twice', not cheer(q) and M(q)['at'].get('tr1') == T.isoformat())
    q.reload(); q.wait_for_function('window.__AW'); q.wait_for_timeout(600); ok('nor after a restart', not cheer(q))

    # 3) somebody with older trainings
    log = {}; sess = {}
    for n in range(5, 0, -1):
        for j, k in ((0, 'A'), (2, 'B'), (4, 'C')): log[wk(n, j)] = k
        sess[wk(n, 0)] = {'A':{'warm':True, 'items':[item('swing', 5, 10, [16 if n > 2 else 24]), item('row', 3, 10, [24]), item('legpress', 3, 10, [80]), item('squatjump', 3, 5), item('catcow', 1, 8), item('pihundred', 1, 10)]}}
    q = page({'mytraining-log-v1':log, 'mytraining-sessions-v1':sess}); q.wait_for_timeout(500); m = M(q); ok('older trainings count, without a flood of messages', not cheer(q) and m['at']['tr10'] == wk(2, 0) and len(aw(q)['seen']) == len(m['at']), m['at'])
    ok('full weeks by the plan', m['V']['wk'] == 5 and m['at']['wk4'] == wk(2), m['V']); ok('areas, muscles, exercises', m['V']['ar'] == 5 and m['V']['mu'] == 16 and m['V']['ex'] >= 25, m['V']); ok('a higher weight counts as a step up', m['V']['up'] == 1 and m['at']['up1'] == wk(2), m['at'].get('up1'))
    ok('tonnes: weight × sets × repetitions, both sides', abs(m['V']['kg']*1000 - sum(5*10*(16 if n > 2 else 24) + 2*3*10*24 + 3*10*80 for n in range(1, 6))) < 1, m['V']['kg'])
    tab(q, 'statistik'); ok('streak goes on until Sunday', 'fehlt noch ein Workout' in q.inner_text('#stHero') and q.locator('.hc-w .on').count() == 5 and q.locator('.hc-w .open').count() == 1, q.inner_text('#stHero')); ok('the nearest goals come next', q.locator('#stAw .aw-next li').count() == 2); q.click('.aw-all summary'); ok('all awards on demand', q.locator('.aw-all .aw-grid li').count() == 72)
    tab(q, 'plan'); q.click('[data-act=edit]')
    for i in range(7): q.select_option(f'[data-act=day][data-d="{i}"]', 'A')
    q.click('[data-act=edit]'); ok('a new plan does not take full weeks away', M(q)['V']['wk'] == 5, M(q)['V']); q.evaluate('__AW.check()')
    mark(q, T.isoformat(), 'A'); ok('sixth week: new look', cheer(q) and 'Lässig' in q.inner_text('#cheer') and '6 Wochen in Folge' in q.inner_text('#cheer'), q.inner_text('#cheer') if cheer(q) else ''); q.click('[data-act=aw-ok]')
    q2 = page({'mytraining-log-v1':{wk(6):'A', wk(1):'A'}, 'mytraining-sessions-v1':{}}); m2 = M(q2); ok('coming back after a break is an award', m2['at'].get('cb1') == wk(1), m2['at']); q2 = page({'mytraining-log-v1':{f'{T.year}-01-01':'A'}}); ok('training on New Year', M(q2)['at'].get('ny1') == f'{T.year}-01-01')

    # 3b) distances, each compared with something known
    day = lambda n: (datetime.date(2026, 3, 1) + datetime.timedelta(n)).isoformat(); K = {day(n):[{'s':'bike', 'km':60, 'hm':1000}] for n in range(56)}; q2 = page({'mytraining-kardio-v1':K}); m2 = M(q2)['at']
    ok('bike: a stage, along the Danube, along the Rhine, the whole Tour de France', [m2.get('bk' + x) for x in ('160', '325', '1230', '3333')] == [day(2), day(5), day(20), day(55)], m2); ok('climbing: Zugspitze, Everest, and the mountains jersey not earlier than it should be', m2.get('hm2962') == day(2) and m2.get('hm8849') == day(8) and m2.get('hm54450') == day(54), m2); ok('sixty kilometres are not a hundred in one go', 'bx100' not in m2)
    tab(q2, 'statistik'); q2.click('.aw-all summary'); t = q2.inner_text('.aw-all'); ok('the tour is among the awards, with what is still missing for others', 'Tour de France' in t and 'Große Strecken' in t and '0 von 14 km' in t and '0 von 770 km' in t, t[-900:])
    K = {day(0):[{'s':'run', 'km':21.1}, {'s':'swim', 'm':1500}], day(1):[{'s':'run', 'km':42.2}], day(2):[{'s':'bike', 'km':39.9}], day(3):[{'s':'bike', 'km':100.5}], day(4):[{'s':'swim', 'm':2300}], day(5):[{'s':'bike', 'km':40}], '2026-12-24':[{'s':'beach', 'set':3, 'won':2}], '2026-12-31':[{'s':'other', 'txt':'Wandern', 'km':500}]}; q2 = page({'mytraining-kardio-v1':K}); m2 = M(q2); at = m2['at']
    ok('in one go: 10, half and whole marathon, 100 on the bike', [at.get(x) for x in ('rx10', 'rx21', 'rx42', 'bx100')] == [day(0), day(0), day(1), day(3)], at); ok('triathlon: only when all three are complete', at.get('ti100') == day(3) and at.get('tl100') == day(5), at); ok('swimming adds up, hiking is not running', abs(m2['V']['sm'] - 3.8) < 1e-6 and abs(m2['V']['rn'] - 63.3) < 1e-6 and 'rn169' not in at, m2['V']); ok('days of the year', at.get('xm1') == '2026-12-24' and at.get('sy1') == '2026-12-31', at); ok('beach volleyball and sets won', m2['V']['bv'] == 1 and m2['V']['ws'] == 2)
    ok('progress never runs over', q2.evaluate("__AW.test.measure().items.every(a => a.v <= a.goal && a.v >= 0 && a.n && a.x && !/undefined|NaN/.test(a.n + a.x + a.g))") and q2.evaluate("new Set(__AW.test.ALL.map(a => a.id)).size === 72"))
    q2 = page({'mytraining-log-v1':{day(0):'A', day(1):'A'}, 'mytraining-sessions-v1':{day(n):{'A':{'warm':True, 'items':[item('swing', 20, 20, [24]), item('gorillaswing', 20, 10, [24])]}} for n in range(2)}}); m2 = M(q2); ok('swings of all kinds add up', m2['V']['sg'] == 1200 and m2['at'].get('sg1000') == day(1), m2['V'])

    # 4) the athlete's looks
    tab(q, 'statistik'); q.click('.hc-fig'); ok('all looks, the ones not reached yet are shadows', q.locator('.hero-looks li').count() == 12 and q.locator('.hero-looks .off').count() == 7 and q.locator('.hero-looks .now').count() == 1, q.locator('.hero-looks .off').count()); q.screenshot(path=out('looks.png')); q.click('#profSheet [data-act=av-open]'); ok('leads to the avatar', q.is_visible('.av-kit')); q.click('#profSheet [data-act=prof-close]')

    # 5) backup, profiles, two devices
    tab(q, 'einstellungen')
    with q.expect_download() as d: q.click('[data-act=export]')
    fn = out('backup_awards.json'); d.value.save_as(fn); j = json.load(open(fn)); ok('backup holds what cannot be worked out', len(j['awards']['goal']) >= 5 and len(j['awards']['seen']) > 5, j.get('awards'))
    r = page(); r.once('dialog', lambda x: x.accept()); r.set_input_files('#dataFile', fn); r.wait_for_timeout(700); ok('restored without congratulations', not cheer(r) and M(r)['V']['tr'] == 16 and len(aw(r)['seen']) >= len(M(r)['at']), M(r)['V'])
    del j['awards']; json.dump(j, open(fn, 'w')); r = page(); r.once('dialog', lambda x: x.accept()); r.set_input_files('#dataFile', fn); r.wait_for_timeout(700); ok('also from a backup of an older version', not cheer(r) and M(r)['V']['tr'] == 16 and len(aw(r)['seen']) >= len(M(r)['at']))
    tab(q, 'einstellungen'); q.click('[data-act=prof-add]'); q.fill('#pfMine', 'Justus'); q.fill('#pfName', 'Alex')
    with q.expect_navigation(): q.click('[data-act=prof-create]')
    q.wait_for_function('window.__AW'); tab(q, 'statistik'); ok('every profile has its own', '0' in q.inner_text('.hc-n') and q.evaluate('Object.keys(__AW.test.AW.seen).length') == 0 and len(aw(q)['seen']) > 5, q.inner_text('.hc-n'))
    ok('merging gives the same on both devices', q.evaluate("""() => { const {merge, clean} = __AW.test, a = clean({seen:{tr1:'2026-01-05', ex10:'2026-02-01'}, goal:{'2026-01-05':3}, st:{k:'2026-01-05', l:2}, look:{t:2, h:1, at:5}}), b = clean({seen:{wk1:'2026-01-05', tr1:'2026-01-05'}, goal:{'2026-01-12':2, '2026-01-05':2}, guide:'2026-03-01', st:{k:'2026-03-02', l:1}, look:{t:4, h:0, at:9}}), x = JSON.stringify(merge(a, b)); return x === JSON.stringify(merge(b, a)) && x === JSON.stringify(merge(clean(JSON.parse(x)), a)) && merge(a, b).look.t === 4 && JSON.stringify(merge(a, b).goal) === '{"2026-01-05":2,"2026-01-12":2}'; }"""))
    ok('rubbish in the storage does no harm', q.evaluate("(() => { const c = __AW.test.clean; return [null, 5, {seen:[1], goal:'x', st:9, look:'y', guide:{}}, {seen:{'<b>':'2026-01-01', tr1:'<b>'}, goal:{x:1, '2026-01-01':'<b>'}, look:{t:99, h:-1}}].every(x => { const r = c(x); return !Object.keys(r.seen).length && !Object.keys(r.goal).length && r.look.t === 1 && r.look.h === 0; }); })()"))

    # 6) sizes, and calm for those who asked for it
    big = {wk(n):'A' for n in range(110, 0, -1)}
    for w in (320, 390, 820, 1280):
        r = page({'mytraining-log-v1':big}, w, 800); tab(r, 'statistik'); r.wait_for_timeout(200); v = r.evaluate("(() => { const c = document.querySelector('#stHero').getBoundingClientRect(), t = document.querySelector('.hc-t').getBoundingClientRect(); return [document.documentElement.scrollWidth - innerWidth, t.right <= c.right + 1, c.height]; })()"); r.click('.aw-all summary'); ok(f'{w} px: nothing too wide', v[0] <= 0 and v[1] and v[2] < (600 if w < 350 else 460) and r.evaluate('document.documentElement.scrollWidth <= innerWidth'), v); r.screenshot(path=out(f'streak_{w}.png'))
    r = page({'mytraining-log-v1':big}, reduced_motion='reduce'); tab(r, 'statistik'); ok('reduced motion: the figure stands still', r.evaluate("getComputedStyle(document.querySelector('.h-up')).animationName") == 'none')
    ok('no errors', not er, er); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
