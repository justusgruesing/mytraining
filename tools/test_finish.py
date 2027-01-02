"""Checks the last page of a guided workout and the way into the calendar: it comes however you get to the end, what you did is ticked and can be
changed, the button is always on the screen, a workout that was interrupted can be entered afterwards, a workout over midnight belongs to the day
it began, several profiles, damaged data and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_finish.py
"""
import datetime, json, sys
from common import CALM, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:900] if not cond else '')
    if not cond: errors.append(name)

LOG, SESS, OPEN, PROFS, AW = 'mytraining-log-v1', 'mytraining-sessions-v1', 'mytraining-guide-offen-v1', 'mytraining-profiles-v1', 'mytraining-erfolge-v1'; now = datetime.datetime.now(); T = now.date().isoformat(); Y = (now.date() - datetime.timedelta(1)).isoformat()

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        q = b.new_context(viewport={'width':w, 'height':h}, has_touch=True).new_page(); q.add_init_script(CALM); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); return load(q)
    def load(q): q.reload(); q.wait_for_function('window.__GD && window.__CO'); return q
    ls = lambda q, k: q.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k); note = lambda q: q.inner_text('#gdNote').replace('\n', ' ') if q.is_visible('#gdNote') else ''; item = lambda q, k='+', d=T: [(x['id'], x['s'], x['done']) for x in ((ls(q, SESS) or {}).get(d, {}).get(k) or {'items':[]})['items']]
    def start(q, ids): q.evaluate('l => __GD.open(l)', list(ids)); q.click('[data-act=gd-go]'); q.wait_for_function('__GD.run && !__GD.run.load')
    until = lambda q, f: q.evaluate("f => { const g = new Function('s', 'R', 'return ' + f); let n = 0; while (__GD.run && !g(__GD.run.C.segs[__GD.run.i], __GD.run) && n++ < 90000) __GD.tick(.05); }", f)
    def skip(q, part):      # goes on after a part of each exercise
        q.evaluate("""f => { let n = 0; while (__GD.run && n++ < 3000){ const s = __GD.run.C.segs[__GD.run.i], i = __GD.run.i; if (s.k === 'work') while (__GD.run && __GD.run.i === i && __GD.run.t < s.dur*f) __GD.tick(.05); if (__GD.run && __GD.run.i === i) document.querySelector('[data-act=gd-next]').click(); } }""", part)
    ticked = lambda q: q.evaluate("[...document.querySelectorAll('.gd-fin input:checked')].map(x => x.value)"); seen = lambda q: q.evaluate("(() => { const r = document.querySelector('[data-act=gd-book]').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight && r.width > 120; })()"); IDS = ('pihundred', 'pirollup', 'pisaw')

    # 1) to the end, into the calendar
    q = page(); start(q, IDS); until(q, 'false'); n = q.locator('.gd-fin li').count(); ok('at the end: a page with all exercises ticked and the button', 'Geschafft' in q.inner_text('.gd-fin h2') and n == 3 and sorted(ticked(q)) == sorted(IDS) and seen(q), (n, ticked(q))); ok('says what it will be', 'Eingetragen wird es heute als „Sonstiges Training“' in q.inner_text('#gdBook'), q.inner_text('#gdBook')); ok('kept until there is an answer', ls(q, OPEN)['whole'] == 1)
    q.uncheck('.gd-fin [value=pisaw]'); ok('the count follows the ticks', '2 Übungen' in q.inner_text('.gd-sum')); q.click('[data-act=gd-book]'); ok('entered: what is ticked', ls(q, LOG) == {T:'+'} and [x[0] for x in item(q)] == ['pihundred', 'pirollup'] and all(x[2] for x in item(q)), item(q)); ok('nothing left over, no second entry by accident', ls(q, OPEN) is None and q.locator('.gd-fin input:enabled').count() == 0 and 'Steht heute im Kalender' in q.inner_text('#gdBook'))
    q.click('[data-act=gd-day]'); ok('leads to the day in the calendar', q.locator('#daySheet[open]').count() == 1 and not q.locator('#guide[open]').count() and q.evaluate('location.hash') == '#kalender' and '2 von 2 erledigt' in q.inner_text('#daySheet'), q.evaluate('location.hash')); q.click('#daySheet [data-act=day-close]'); q.wait_for_timeout(500); ok('the award for a whole workout', bool((ls(q, AW) or {}).get('seen')), ls(q, AW)); ok('no note', not note(q))

    # 2) going on early
    q = page(); start(q, IDS); skip(q, .4); ok('going on after 40 %: counts as done', sorted(ticked(q)) == sorted(IDS) and seen(q), ticked(q)); q.click('[data-act=gd-shut]'); ok('„Nicht eintragen“: nothing entered, nothing kept', not ls(q, LOG) and ls(q, OPEN) is None and not note(q))
    start(q, IDS); skip(q, .05); ok('only looked through: the page comes all the same, nothing ticked', q.locator('.gd-fin li').count() == 3 and not ticked(q) and q.is_disabled('[data-act=gd-book]') and 'Hak die Übungen ab' in q.inner_text('#gdBook') and 'Geschafft' not in q.inner_text('.gd-fin h2'), ticked(q)); q.check('.gd-fin [value=pirollup]'); ok('a tick is enough', q.is_enabled('[data-act=gd-book]') and '1 Übung in' in q.inner_text('.gd-sum')); q.click('[data-act=gd-book]'); ok('entered by hand', [x[0] for x in item(q)] == ['pirollup'], item(q)); q.click('[data-act=gd-shut]')
    q = page(); start(q, IDS); q.click('[data-act=gd-quit]'); q.click('[data-act=gd-end]'); ok('ended before the first exercise: just closed', not q.locator('#guide[open]').count() and not note(q)); start(q, IDS); until(q, "s.k === 'work' && s.n === 1 && R.t > 1"); q.click('[data-act=gd-quit]'); q.click('[data-act=gd-end]'); ok('ended in the second one: the first ticked, the second not, the third not there', q.locator('.gd-fin li').count() == 2 and len(ticked(q)) == 1 and 'Gut trainiert' in q.inner_text('.gd-fin h2')); q.click('[data-act=gd-shut]')

    # 3) interrupted
    start(q, IDS); until(q, "s.k === 'work' && s.n === 1 && R.t > 1"); load(q); t = note(q); ok('the app was closed in between: a note', 'Workout von heute steht noch nicht im Kalender (1 Übung)' in t, t); q.screenshot(path=out('finish_note.png')); q.click('[data-act=gd-late]'); ok('the page with what was done so far', q.locator('.gd-fin li').count() == 2 and len(ticked(q)) == 1 and seen(q)); q.keyboard.press('Escape'); ok('closed without an answer: the note stays', 'noch nicht im Kalender' in note(q)); load(q); q.click('[data-act=gd-late]'); q.click('.gd-fin li:nth-child(2) label'); q.click('[data-act=gd-book]'); q.click('[data-act=gd-shut]'); ok('entered afterwards', len(item(q)) == 2 and not note(q) and ls(q, OPEN) is None, item(q)); load(q); ok('and it stays like that', not note(q) and len(item(q)) == 2)
    start(q, IDS); until(q, "s.k === 'work' && s.n === 1 && R.t > 1"); load(q); q.click('[data-act=gd-drop]'); load(q); ok('thrown away', not note(q) and len(item(q)) == 2); start(q, IDS); until(q, "s.k === 'work' && s.n === 0 && R.t > 1"); load(q); ok('nothing done yet: no note', not note(q))

    # 4) over midnight, and a workout of the plan
    q = page(); D = lambda day, h, m: now.replace(hour=h, minute=m, second=0) - datetime.timedelta(day); q.clock.set_fixed_time(D(1, 23, 50)); start(q, IDS); q.clock.set_fixed_time(D(0, 0, 12)); until(q, 'false'); t = q.inner_text('#gdBook'); ok('begun before midnight: belongs to the day it began', 'Eingetragen wird es am ' in t and 'heute' not in t, t); q.click('[data-act=gd-book]'); ok('entered there', ls(q, LOG) == {Y:'+'} and 'Steht am ' in q.inner_text('#gdBook'), ls(q, LOG)); q.click('[data-act=gd-day]'); ok('and this day opens', str(int(Y[8:])) + '. ' in q.inner_text('#daySheet h3'), q.inner_text('#daySheet h3'))
    q = page(); q.evaluate("__GD.openPlan('G')"); q.click('[data-act=gd-go]'); q.wait_for_function('__GD.run && !__GD.run.load'); until(q, "s.k === 'prep' && s.r === 2 && s.n === 3"); load(q); q.click('[data-act=gd-late]'); ok('a circuit after an interruption: rounds and workout are still known', 'Workout G' in q.inner_text('#gdBook') and '2 Runden' in q.inner_text('.gd-fin ul') and '1 Runde' in q.inner_text('.gd-fin ul') and 'geschätzt' in q.inner_text('#gdBook'), q.inner_text('.gd-fin')); q.click('[data-act=gd-book]'); ok('entered as workout G with its rounds', sorted({x[1] for x in item(q, 'G')}) == [1, 2] and ls(q, LOG) == {T:'G'}, item(q, 'G')); q.click('[data-act=gd-shut]')

    # 5) profiles, damaged data
    P = {'cur':'p1', 'list':[{'id':'p1', 'name':'Justus', 'c':0}, {'id':'pmia111', 'name':'Mia', 'c':3}]}; o = {'d':T, 'at':int(now.timestamp()*1000), 'ids':list(IDS), 'done':['pihundred'], 'cnt':{}, 'circ':0, 'from':'', 'secs':300, 'whole':0}; q = page({PROFS:P, OPEN:o}); ok('the note belongs to one profile', 'Workout von heute' in note(q)); q.evaluate("([k, v]) => localStorage.setItem(k, JSON.stringify(v))", [PROFS, {**P, 'cur':'pmia111'}]); load(q); ok('not in the other one', not note(q))
    bad = [[], 'x', {'d':T}, {**o, 'd':'2027-02-31'}, {**o, 'ids':['gibtsnicht'], 'done':['gibtsnicht']}, {**o, 'at':0}, {**o, 'ids':None}, {**o, 'done':['<b>']}]; r = []
    for x in bad: q = page({OPEN:x}); r.append(note(q)); q.context.close()
    ok('damaged or old data: no note', not any(r), r); q = page({OPEN:{**o, 'cnt':{'pihundred':'x'}, 'circ':'<i>', 'from':7, 'secs':None}}); q.click('[data-act=gd-late]'); ok('strange values do no harm', ticked(q) == ['pihundred'] and q.is_enabled('[data-act=gd-book]'))

    # 6) layout: the button is on the screen from the start, the whole list can be reached
    long = q.evaluate("__GD.ORDER.filter(i => __GD.usable(i) && i.startsWith('pi')).slice(0, 18)")
    for w, h in ((320, 568), (375, 667), (390, 664), (390, 844), (844, 390), (667, 375), (820, 1180), (1180, 820)):
        q = page({OPEN:{**o, 'ids':long, 'done':long, 'whole':1}}, w, h); q.click('[data-act=gd-late]'); q.wait_for_timeout(150); r = q.evaluate("() => { const S = document.querySelector('.gd-res'), L = [...document.querySelectorAll('.gd-fin li')], f = document.querySelector('.gd-foot').getBoundingClientRect(), top = document.querySelector('.gd-win').getBoundingClientRect().top, first = L[0].getBoundingClientRect(); S.scrollTop = 1e5; const last = Math.max(...L.map(x => x.getBoundingClientRect().bottom)); return {top:top >= 0, first:first.top < f.top - 8, last:last <= f.top + 1, wide:[S.scrollWidth - S.clientWidth, document.querySelector('.gd').scrollWidth - innerWidth], small:[...document.querySelectorAll('.gd-foot button')].filter(b => b.offsetHeight < 40).length, foot:f.bottom <= innerHeight}; }")
        ok(f'{w} × {h}: button visible, list can be reached', seen(q) and r['top'] and r['first'] and r['last'] and r['foot'] and r['wide'][0] <= 0 and r['wide'][1] <= 0 and not r['small'], r); q.screenshot(path=out(f'finish_{w}.png')); q.context.close()
    ok('no script errors', not er, er[:3]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(1 if errors else 0)
