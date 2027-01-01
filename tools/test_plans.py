"""Checks several plans side by side and what stays in the calendar when a plan changes: a created plan beside the workouts that are there,
which plan makes the week, switching and deleting plans, sets and repetitions of each plan, names and contents of calendar entries after
renaming, editing and deleting, sharing, undoing, the largest number of workouts, and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_plans.py
"""
import datetime, json, sys
from common import CALM, URL, go_js, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:900] if not cond else '')
    if not cond: errors.append(name)

PLAN, SESS, AHEAD, COACH, TODAY = 'kb-homegym-plan-v1', 'mytraining-sessions-v1', 'mytraining-wochen-v1', 'mytraining-coach-v1', datetime.date.today()
MON = TODAY - datetime.timedelta(TODAY.weekday()); wk = lambda n, d=0: (MON + datetime.timedelta(7 * n + d)).isoformat()

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []; asked = []
    def page(data=None, w=390, h=844):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000, accept_downloads=True); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.on('dialog', lambda d: (asked.append(d.message), d.accept())); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__CO'); return q
    ls = lambda q, k: q.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k); plan = lambda q: ls(q, PLAN); keys = lambda q: [w['key'] for w in plan(q)['workouts']]; heads = lambda q: [x.strip() for x in q.locator('.ps h3').all_inner_texts()]; tab = lambda q, t: q.evaluate(go_js(t)); body = lambda q: q.inner_text('#coach').replace('\u00a0', ' ')
    def create(q, goals=('muskel',), days=(0, 2, 4), t=45, way='satz', sports=('none',)):      # from the answers to the finished suggestion
        q.evaluate("([k, A]) => { const o = JSON.parse(localStorage.getItem(k) || '{}'); localStorage.setItem(k, JSON.stringify({...o, S:{A}, R:null, p:5})); }", [COACH, {'g':list(goals), 'lvl':1, 't':t, 'sports':list(sports), 'pl':['heim'], 'days':list(days), 'way':way}]); q.click('[data-act=co-open]')
        for _ in range(6): q.click('#coach [data-co=next]')
        q.wait_for_selector('.co-week')
    def take(q, add=True, new=True):
        q.click('#coach [data-co=adopt]'); q.click(f'#coach [data-co=way][data-f=add][data-v="{int(add)}"]')
        if add and q.locator('#coach [data-f=week]').count(): q.click(f'#coach [data-co=way][data-f=week][data-v="{int(new)}"]')
        q.click('#coach [data-co=adopt]'); q.wait_for_timeout(60)
    def enter(q, k): tab(q, 'kalender'); q.click('.cd.today'); q.click(f'#daySheet .sh-opt[data-k={k}]'); q.click('#daySheet [data-act=day-close]'); tab(q, 'plan')
    def entry(q):      # name and contents of today's entry, as the calendar shows them
        tab(q, 'kalender'); q.click('.cd.today'); r = (q.locator('#daySheet .lg-head h4').all_inner_texts(), q.locator('#daySheet .lg-t').all_inner_texts()); q.click('#daySheet [data-act=day-close]'); tab(q, 'plan'); return r

    # 1) the calendar keeps what was done
    q = page(); enter(q, 'A'); e0 = entry(q); ok('an entry: name, exercises, sets, repetitions and weight', e0[0] == ['Workout A: Hüfte und Drücken'] and len(e0[1]) == 9 and '24' in e0[1][1], e0); A = '.card[data-k=A]'
    q.click(f'{A} [data-act=edit-one]'); q.fill(f'{A} [data-act=title]', 'Ganz anders'); q.click(f'{A} li[data-i="0"] [data-act=del]'); q.fill(f'{A} li[data-i="0"] [data-act=dose]', '9 × 99'); q.click(f'{A} [data-act=edit-one]'); ok('workout renamed, exercise taken out, repetitions changed: the entry stays', entry(q) == e0, entry(q))
    q.click('[data-act=edit]'); q.evaluate("document.querySelector('.card[data-k=A] .delw').click()"); ok('deleted: still the same', entry(q) == e0, entry(q)); q.click('[data-act=addw]'); ok('a new workout takes a letter that no entry uses', keys(q)[-1] == 'H', keys(q)); q.click('[data-act=edit]')
    q.reload(); q.wait_for_function('window.__CO'); ok('also after a restart', entry(q) == e0); tab(q, 'kalender'); q.click('.cd.today'); o = q.locator('#daySheet .sh-opt[data-k=A]'); ok('the day names it, with a note', o.count() == 1 and 'Hüfte und Drücken' in o.inner_text() and 'nicht mehr im Plan' in o.text_content(), o.all_inner_texts()); o.click(); ok('it can be taken out', ls(q, SESS) in ({}, None) or 'A' not in ls(q, SESS).get(TODAY.isoformat(), {})); q.click('#daySheet [data-act=day-close]')
    old = {'warm':True, 'items':[{'id':'swing', 's':5, 'r':12, 'kg':[24], 'done':True}]}; q = page({SESS:{wk(-1):{'B':old}, wk(-2):{'B':{**old, 'n':'Von früher'}}}, 'mytraining-log-v1':{wk(-1):'B', wk(-2):'B'}})
    if not ls(q, 'mytraining-log-v1'): ok('calendar key', False, q.evaluate('Object.keys(localStorage)'))
    q.click('.card[data-k=B] [data-act=edit-one]'); q.fill('.card[data-k=B] [data-act=title]', 'Neu'); s = ls(q, SESS); ok('an entry from before this version gets the old name when the workout is renamed, others keep theirs', s[wk(-1)]['B'].get('n') == 'Technik und Schultern' and s[wk(-2)]['B']['n'] == 'Von früher' and s[wk(-1)]['B']['items'] == old['items'], s)

    # 2) a created plan beside the others
    q = page(); enter(q, 'A'); e0 = entry(q); create(q); q.click('#coach [data-co=adopt]'); ok('asks how to take it over', q.inner_text('#coT') == 'Plan übernehmen' and plan(q) is None and q.get_attribute('[data-co=way][data-f=add][data-v="1"]', 'aria-pressed') == 'true' and 'Deine 7 bisherigen bleiben. Die neuen heißen H, J und L.' in body(q), body(q)); ok('and which week counts', 'Mo H, Mi J, Fr L' in body(q) and 'Mo A, Mi B, Fr C' in body(q), body(q)); q.click('#coach [data-co=back]'); ok('back to the suggestion', q.inner_text('#coT') == 'Dein Wochenplan')
    take(q); P = plan(q); ok('added: all workouts are there', [w['key'] for w in P['workouts']] == list('ABCDEFGHJL') and P['week'] == ['H', '', 'J', '', 'L', '', ''], (keys(q), P['week'])); ok('two plans with names, the new one first', heads(q) == ['Muskeln aufbauen', 'Mein bisheriger Plan'] and q.locator('.ps.on').get_attribute('data-p') == str(P['on']), heads(q)); ok('the message with the way back', 'dazugekommen' in q.inner_text('.tstat') and q.locator('[data-act=fr-undo]').count() == 1); ok('the old one waits with its days', 'gedacht für Mo, Mi und Fr' in q.inner_text('.ps[data-p="1"]'), q.inner_text('.ps[data-p="1"]')); ok('the calendar follows the new week', q.evaluate('d => __WK.planOn(d)', wk(1, 0)) == ['H'] and entry(q) == e0)
    q.screenshot(path=out('plans.png')); q.reload(); q.wait_for_function('window.__CO'); ok('kept after a restart', plan(q) == P and heads(q) == ['Muskeln aufbauen', 'Mein bisheriger Plan']); q.click('[data-act=co-why]'); n = q.locator('.co-bars li').count(); v = q.inner_text('.co-bars'); ok('the reasons only count the plan that was made', n == 10 and 'So ist dein Plan gedacht' in body(q)); q.click('#coach .sh-foot [data-co=close]')
    # sets and repetitions of their own
    sq = lambda q, k, i: (lambda s: (s['s'], s['r']))(next(x for x in q.evaluate("k => { const d = new Date().toISOString().slice(0, 10); return __PL.newSession(k).items; }", k) if x['id'] == i)); both = [x['id'] for x in P['workouts'][0]['items'] if any(x['id'] == y['id'] for w in P['workouts'][7:] for y in w['items'])]; ok('exercises that stand in both plans', len(both) >= 2, both)
    first = {i:sq(q, 'A', i) for i in both}; q.evaluate("i => { __PL.setDose(i, 5, 17); }", both[0]); ok('a number changed for the plan that is on does not touch the other one', sq(q, 'A', both[0]) == first[both[0]] and any(sq(q, k, both[0]) == (5, 17) for k in 'HJL' if both[0] in [x['id'] for w in P['workouts'] if w['key'] == k for x in w['items']]), (sq(q, 'A', both[0]), first[both[0]]))
    q.click('.ps[data-p="1"] [data-act=set-on]'); Q = plan(q); ok('switched: the week of the old plan, it stands first', Q['week'] == ['A', '', 'B', '', 'C', '', ''] and Q['on'] == 1 and heads(q)[0] == 'Mein bisheriger Plan' and 'bestimmt jetzt deine Woche' in q.inner_text('.tstat'), (Q['week'], heads(q))); ok('with its numbers', all(sq(q, 'A', i) == first[i] for i in both)); q.click('.ps[data-p="2"] [data-act=set-on]'); R = plan(q); ok('and back: days and the changed number are there again', R['week'] == P['week'] and R['doses'].get(both[0]) == {'s':5, 'r':17}, (R['week'], R['doses'].get(both[0])))

    # 3) editing
    q.click('[data-act=edit]'); q.fill('.ps[data-p="2"] [data-act=set-n]', 'Winterplan'); q.select_option('#week [data-act=day][data-d="1"]', 'A'); q.evaluate("document.querySelector('.addw[data-p=\"1\"]').click()"); q.click('[data-act=edit]'); P = plan(q); ok('renamed, a workout of the other plan in the week, a new one in the plan where it was added', heads(q)[0] == 'Winterplan' and P['week'][1] == 'A' and next(w for w in P['workouts'] if w['key'] == 'M')['p'] == 1, (heads(q), P['week'], [(w['key'], w['p']) for w in P['workouts']]))
    q.click('.ps[data-p="1"] [data-act=set-on]'); q.click('.ps[data-p="2"] [data-act=set-on]'); ok('a mixed week survives switching', plan(q)['week'] == P['week'], plan(q)['week']); q.evaluate(go_js('heim')); q.evaluate("document.querySelector('#ex-swing .ex-add').click()"); q.click('[data-act=pl-new]'); ok('a new workout from an exercise belongs to the plan that is on', plan(q)['workouts'][-1]['p'] == 2); q.keyboard.press('Escape'); tab(q, 'plan')

    # 4) deleting a whole plan, undoing
    q.evaluate("([k, v]) => { localStorage.setItem(k, JSON.stringify(v)); }", [AHEAD, {wk(1, 1):['B', 'run'], wk(1, 3):['H']}]); q.reload(); q.wait_for_function('window.__CO'); q.click('[data-act=edit]'); asked.clear(); q.click('.ps[data-p="1"] [data-act=set-del]'); q.click('[data-act=edit]'); P = plan(q); ok('asks first and says that the calendar stays', len(asked) == 1 and 'allen 8 Workouts' in asked[0] and 'Kalender bleiben' in asked[0], asked); ok('gone, one plan without headings is left', not heads(q) and 'sets' not in P and all('p' not in w for w in P['workouts']) and set(P['week']) <= {'H', 'J', 'L', ''}, (heads(q), P.get('sets'), P['week'])); ok('single weeks: its workouts go, everything else stays', ls(q, AHEAD) == {wk(1, 1):['run'], wk(1, 3):['H']}, ls(q, AHEAD)); ok('the entry in the calendar stays', entry(q) == e0, entry(q))
    q = page(); create(q); take(q, new=False); P = plan(q); ok('the other answer: the old week goes on', P['week'] == ['A', '', 'B', '', 'C', '', ''] and P['on'] == 1 and heads(q) == ['Mein bisheriger Plan', 'Muskeln aufbauen'] and 'gedacht für Mo, Mi und Fr' in q.inner_text('.ps[data-p="2"]'), (P['week'], heads(q))); ok('its first workout gets the focus', q.evaluate("document.activeElement.dataset.k") == 'H'); create(q, ('ausdauer',), (1, 3, 5, 6), 30, 'zirkel', ('run',)); take(q); P = plan(q); ok('a third one, with cardio', heads(q)[0] == 'Die Ausdauer verbessern' and len(P['sets']) == 3 and any(P['sport']) and len(P['workouts']) >= 11, (heads(q), P.get('sport')))
    create(q); take(q); ok('the same goal again: told apart by a number', heads(q)[0] == 'Muskeln aufbauen 2', heads(q)); q.click('[data-act=edit]'); q.click('.ps.on [data-act=set-del]'); q.click('[data-act=edit]'); ok('the plan that was on is deleted: the next one takes over', len(heads(q)) == 3 and any(plan(q)['week']) and 'Jetzt gilt' in q.inner_text('.tstat'), (heads(q), plan(q)['week'], q.inner_text('.tstat')))
    n = len(heads(q)); q.click('[data-act=fr-undo]'); ok('undo brings back the state before the last one was added', len(heads(q)) == 3 and heads(q)[0] == 'Die Ausdauer verbessern', heads(q)); create(q); take(q, add=False); ok('replacing still works', not heads(q) and keys(q) == list('ABC'), (heads(q), keys(q)))

    # 5) the limit, sharing, tidying
    std = q.evaluate("JSON.parse(document.getElementById('plan-data').textContent)"); L = 'ABCDEFGHJLMNPQRSTUVWXYZ'; full = {**std, 'workouts':[{**std['workouts'][0], 'key':k, 'title':'W ' + k} for k in L]}; q = page({PLAN:full, 'mytraining-mobility-v1':1, 'mytraining-plyo-v1':1, 'mytraining-pilates-v1':1, 'mytraining-hiit-v1':1}); ok('23 workouts fit', keys(q) == list(L) and q.locator('#planTables .card').count() == 23, keys(q)); d = q.evaluate("L => { const c = [...L].map(k => getComputedStyle(document.querySelector(`.card[data-k=${k}] .key`)).color); return new Set(c).size; }", L); ok('each with a colour of its own', d == 23, d); create(q); q.click('#coach [data-co=adopt]'); ok('full: adding is not possible and it says why', q.locator('[data-co=way][data-f=add][data-v="1"]').is_disabled() and 'kein Platz' in body(q) and q.get_attribute('[data-co=way][data-f=add][data-v="0"]', 'aria-pressed') == 'true', body(q)); q.click('#coach .g-close')
    for k in 'JZ': enter(q, k)
    ok('the calendar takes all letters', ls(q, 'mytraining-log-v1' if ls(q, 'mytraining-log-v1') else 'kb-homegym-log-v1')[TODAY.isoformat()] == 'JZ')
    q = page(); create(q); take(q); s = q.evaluate("() => { const c = __WK.clean, p = JSON.parse(localStorage.getItem('kb-homegym-plan-v1')); return [c(p).sets.length, c({...p, sets:null}).workouts.some(w => w.p), !!c({...p, workouts:p.workouts.filter(w => w.p === 2)}).sets, c({...p, on:9}).on, c({...p, sets:[...p.sets, {i:7, n:'leer', w:['A']}, {i:'x'}, null]}).sets.length, c({...p, sets:p.sets.map(x => ({...x, w:['Q', 'A']}))}).sets[0].w.join()]; }"); ok('plans from outside are tidied up', s == [2, False, False, 1, 2, ',A,,,,,'], s)
    q.evaluate("document.querySelector('.card[data-k=H] .wk-t').click()"); q.click('.card[data-k=H] [data-act=share]')
    with q.expect_download() as dl: (q.click('#profSheet [data-act=fr-file]') if q.locator('#profSheet [data-act=fr-file]').count() else q.click('#profSheet .tbtn.solid'))
    f = json.load(open(dl.value.path())); ok('a single workout is shared without the plans around it', len(f['plan']['workouts']) == 1 and 'sets' not in f['plan'] and 'p' not in f['plan']['workouts'][0], f['plan'].get('sets')); q.set_input_files('#dataFile', dl.value.path()); q.wait_for_selector('#adL'); q.click('[data-act=fr-ok]'); ok('taken over it joins the plan that is on', plan(q)['workouts'][-1].get('p') == plan(q)['on'], plan(q)['workouts'][-1].get('p'))

    # 6) layout
    for w in (320, 390, 820, 1180):
        q = page(w=w, h=800); create(q, ('muskel', 'sprung')); q.click('#coach [data-co=adopt]'); wide = lambda s: q.evaluate("s => { const d = document.querySelector(s); return [d.scrollWidth - d.clientWidth, document.documentElement.scrollWidth - innerWidth]; }", s); a = wide('#coach'); take_ = q.click('#coach [data-co=adopt]'); q.wait_for_timeout(60); c = wide('#planTables'); q.click('[data-act=edit]'); e = wide('#planTables'); q.click('[data-act=edit]'); small = q.evaluate("[...document.querySelectorAll('.ps button')].filter(b => b.offsetHeight < 40).length"); ok(f'{w} px: nothing sticks out, buttons are large enough', a == c == e == [0, 0] and not small, (a, c, e, small))
    ok('no script errors', not er, er[:3]); b.close()
print(f'\n{len(done)} checks, {len(errors)} failed'); sys.exit(1 if errors else 0)
