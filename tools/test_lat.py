"""Checks the exercises for the broad back muscle at home (two with the band at the door, the row under a table, the floor pulldown on a towel):
data and texts, filter and search, the figures (arms long at the start, hands that stay where they belong, a straight body under the table),
plan and calendar without a weight, the planner with its focus "Latissimus" and with what somebody has at home, and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_lat.py
"""
import datetime, json, sys
from common import CALM, URL, go_js, launch_args
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:900] if not cond else '')
    if not cond: errors.append(name)

IDS = ['bandpullover', 'bandlat1', 'tablerow', 'floorpull']; T = datetime.date.today().isoformat(); COACH = 'mytraining-coach-v1'

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        q = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000).new_page(); q.add_init_script(CALM); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__CO && window.__P3D'); return q
    ls = lambda q, k: q.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k)

    # 1) data
    q = page(); E = q.evaluate("ids => ids.map(i => __KB.EX.find(e => e.id === i))", IDS); ok('all four are there, for the back, mainly for the lats, without a weight', all(e and e['group'] == 'ruecken' and e['prim'][0] == 'lats' and not e['bells'] for e in E))
    ok('steps, a warning and a dose for each', all(len(e['cues']) == 4 and len(e['warn']) > 60 and '×' in e['dose'] for e in E)); w = {e['id']:e['warn'] for e in E}
    ok('door and table: the warning says what has to hold', 'Tür' in w['bandpullover'] and 'Tür' in w['bandlat1'] and 'kippen' in w['tablerow'] and 'Glastisch' in w['tablerow'], w)

    # 2) the area for home
    q.evaluate(go_js('heim')); q.wait_for_timeout(300); shown = lambda: q.evaluate("[...document.querySelectorAll('#exlist .ex:not([hidden])')].map(e => e.id.slice(3))"); q.click('#chips [data-g=ruecken]'); s = shown(); ok('filter for the back shows them', set(IDS) <= set(s), s)
    ok('cards name what is needed', ['Band' in q.inner_text('#ex-bandlat1 .meta'), 'Stabiler Tisch' in q.inner_text('#ex-tablerow .meta'), 'Handtuch' in q.inner_text('#ex-floorpull .meta')] == [True] * 3 and not q.locator('#ex-tablerow .wbtn').count())
    hits = lambda w: (q.fill('#exFind', w), q.evaluate("[...document.querySelectorAll('#exHits [data-id]')].map(x => x.dataset.id)"))[1]; r = {w:hits(w) for w in ('Latissimus', 'Tisch', 'Handtuch', 'Inverted Row', 'Überzug Band', 'Latzug')}; h = lambda k, *ids: set(ids) <= set(r[k])
    ok('search finds them', h('Tisch', 'tablerow') and h('Handtuch', 'floorpull') and h('Inverted Row', 'tablerow') and h('Überzug Band', 'bandpullover') and h('Latzug', 'bandlat1', 'floorpull'), r)

    # 3) the figures
    G = q.evaluate("""ids => { const P = window.__P3D, out = {}, d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), ang = (a, b, c) => { const u = a.map((v, i) => v - b[i]), w = c.map((v, i) => v - b[i]); return Math.acos((u[0]*w[0] + u[1]*w[1] + u[2]*w[2]) / Math.hypot(...u) / Math.hypot(...w)) * 180 / Math.PI; };
      for (const id of ids){ const pl = P.players().find(x => x.ex.id === id), L = []; for (let t = 0; t < pl.total; t += .05){ const J = P.joints3(pl.poseAt(t).P, {}); L.push({el:ang(J.shR, J.elR, J.haR), body:ang(J.sc, J.hip, J.anR), ha:J.haR, hL:J.haL, hip:J.hip, an:J.anR, up:J.shR[1] - J.haR[1]}); }
        const el = L.map(x => x.el), far = k => Math.max(...L.map(x => d(x[k], L[0][k]))); out[id] = {e0:el[0], min:Math.min(...el), max:Math.max(...el), body:Math.min(...L.map(x => x.body)), ha:Math.max(far('ha'), far('hL')), an:far('an'), hip:far('hip'), up:Math.max(...L.map(x => x.up))}; } return out; }""", IDS)
    ok('straight-arm pulldown: the elbows stay almost straight', G['bandpullover']['min'] > 155, G['bandpullover']); ok('one arm: long at the top, bent at the bottom', G['bandlat1']['e0'] > 165 and G['bandlat1']['min'] < 60 and G['bandlat1']['up'] > 40, G['bandlat1'])
    ok('table: the hands hold the edge, the heels stay, the body is one line', G['tablerow']['ha'] < 3 and G['tablerow']['an'] < 3 and G['tablerow']['body'] > 165 and G['tablerow']['e0'] > 155, G['tablerow']); ok('floor: the hands stay, the body slides', G['floorpull']['ha'] < 3 and G['floorpull']['hip'] > 40 and G['floorpull']['e0'] > 155, G['floorpull'])
    ok('numbered positions below each figure', all(q.locator(f'#ex-{i} .step').count() for i in IDS))

    # 4) plan and calendar
    q.fill('#exFind', ''); q.evaluate("document.querySelector('#ex-tablerow .ex-add').click()"); q.click('#intoSheet [data-k=A], dialog[open] [data-act=pl-in][data-k=A], dialog[open] .sh-opt >> nth=0'); q.keyboard.press('Escape'); W = ls(q, 'kb-homegym-plan-v1')['workouts'][0]; ok('taken into workout A', W['items'][-1]['id'] == 'tablerow', W['items'][-1])
    q.evaluate(go_js('kalender')); q.click('.cd.today'); q.click('#daySheet .sh-opt[data-k=A]'); x = ls(q, 'mytraining-sessions-v1')[T]['A']['items'][-1]; ok('in the calendar without a weight', x['id'] == 'tablerow' and not x['kg'], x)

    # 5) the planner
    plan = lambda gear, **A: q.evaluate("""A => { const X = __CO.test, S = X.cleanS({A}), P = X.build(S), I = P.days.flat().filter(x => x.w !== undefined).flatMap(x => P.W[x.w].items), sum = f => I.filter(f).reduce((a, x) => a + x.s, 0);
        return {ids:[...new Set(I.map(i => i.id))], top:sum(x => /^l[vi]$/.test(__CO.K[x.id].p)), all:sum(x => __KB.EX.find(e => e.id === x.id).prim.includes('lats')), back:X.setsOf(P.W, P.days).ruecken, min:P.W.map(w => w.min), focus:S.A.focus}; }""", {'g':['muskel'], 'lvl':1, 't':45, 'sports':['none'], 'pl':['heim'], 'days':[0, 2, 4], 'way':'satz', 'gear':{'heim':gear, 'studio':[], 'pilates':[]}, **A})
    ok('every one is known to the planner', q.evaluate("ids => ids.filter(i => !__CO.K[i]).length", IDS) == 0); a = plan(['bell', 'band']); ok('a new plan uses them on its own: the one-arm pulldown', 'bandlat1' in a['ids'], a); ok('nothing that needs a table or a smooth floor unless it is ticked', not {'tablerow', 'floorpull'} & set(a['ids']))
    f = plan(['bell', 'band'], focus=['lat']); ok('focus on the lats: at least nine sets from above or with long arms, more than without', f['focus'] == ['lat'] and f['top'] >= 9 > a['top'] and f['all'] > a['all'], [a, f]); ok('and still inside the time', max(f['min']) <= 50, f['min'])
    r = plan(['bell', 'band'], focus=['ruecken']); ok('focus on the back: more back sets than without', r['back'] > a['back'], [a['back'], r['back']]); t = plan(['bell', 'band', 'table', 'towel'], focus=['lat']); ok('ticked: table and floor are used', {'tablerow', 'floorpull'} <= set(t['ids']), t['ids'])
    ok('sore shoulders: no floor pulldown', 'floorpull' not in plan(['bell', 'band', 'table', 'towel'], focus=['lat'], care=['schulter'])['ids']); z = plan(['bell', 'band'], focus=['lat'], way='zirkel'); ok('in a circuit as well', z['top'] > plan(['bell', 'band'], way='zirkel')['top'], z)
    for lv in (0, 1, 2):
        for d in ([0, 3], [0, 2, 4], [0, 1, 3, 4]):
            n, f = plan(['bell', 'band'], lvl=lv, days=d), plan(['bell', 'band'], lvl=lv, days=d, focus=['lat']); ok(f'level {lv}, {len(d)} days: the focus adds work for the lats', f['top'] > n['top'], [n, f])
    d = q.evaluate("__CO.test.cleanS({A:{g:['fit']}}).A.gear.heim"); ok('nobody is assumed to have a table for this', not {'table', 'towel'} & set(d), d)
    q.evaluate("([k, A]) => localStorage.setItem(k, JSON.stringify({S:{A}, R:null, p:1}))", [COACH, {'g':['muskel'], 'lvl':1, 't':45, 'sports':['none'], 'pl':['heim'], 'days':[0, 2, 4], 'gear':{'heim':['bell', 'band'], 'studio':[], 'pilates':[]}}]); q.reload(); q.wait_for_function('window.__CO'); q.evaluate(go_js('plan')); q.evaluate("document.querySelector('[data-act^=\"co-\"]').click()"); q.wait_for_selector('#coach[open]')
    for _ in range(5):
        if q.locator('#coach [data-v=table]').count(): break
        q.click('#coach [data-co=next]')
    ok('the question at home offers both, not ticked', [q.get_attribute(f'#coach [data-v={v}]', 'aria-pressed') for v in ('table', 'towel')] == ['false', 'false']); q.click('#coach [data-v=table]'); ok('ticked and kept', 'table' in ls(q, COACH)['S']['A']['gear']['heim'])
    for _ in range(5):
        if q.locator('#coach [data-v=lat]').count(): break
        q.click('#coach [data-co=next]')
    q.click('#coach [data-v=lat]'); ok('the focus can be chosen', ls(q, COACH)['S']['A']['focus'] == ['lat'])

    # 6) layout
    for w in (320, 390, 820, 1180):
        q = page(w=w, h=800); q.evaluate(go_js('heim')); q.wait_for_timeout(200); q.click('#chips [data-g=ruecken]'); q.wait_for_timeout(200); d = q.evaluate("[document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll('#exlist .ex:not([hidden])')].map(e => e.scrollWidth - e.clientWidth)]"); ok(f'{w}px: nothing sticks out', max(d) <= 1, d)
    ok('no script errors', not er, er[:3]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(1 if errors else 0)
