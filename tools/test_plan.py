"""Checks the tab Plan: folding workouts, the strip of the week, and the sheet for choosing exercises with search and filters, in the plan and in the calendar.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_plan.py
"""
import datetime, json, sys
from common import CALM, OPEN_ALL, URL, choose, go_js, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)

T = datetime.date.today().isoformat(); PLAN = 'kb-homegym-plan-v1'; OPEN = 'mytraining-auf-v1'
with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__AW'); return q
    ls = lambda q, k: q.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k); tab = lambda q, t: q.evaluate(go_js(t)); tall = lambda q: q.evaluate('document.documentElement.scrollHeight')
    opened = lambda q: q.evaluate("[...document.querySelectorAll('.fold.open')].map(c => c.dataset.k || 'warm')"); ids = lambda q, k: [x['id'] for x in (ls(q, PLAN) or q.evaluate("JSON.parse(document.getElementById('plan-data').textContent)"))['workouts']['ABCDEFGH'.index(k)]['items']]
    rows = lambda q: q.locator('#exPick .pk-l li').evaluate_all('l => l.map(x => x.dataset.ex)'); n_ = lambda q: int(q.inner_text('#exPick .pk-n span').split()[0]); top = lambda q, s: q.evaluate("s => document.querySelector(s).getBoundingClientRect().top", s)

    # 1) folding
    q = page(); ok('everything is folded at first, the plan fits on two screens', opened(q) == [] and tall(q) < 1700 and not q.locator('details.pi >> visible=true').count(), tall(q)); t = q.inner_text('.card[data-k=A] .sub'); ok('the head says how long, how many and when', 'Minuten' in t and '8 Übungen' in t and t.endswith('Mo'), t)
    q.click('.card[data-k=B] .wk-t'); ok('a tap unfolds', opened(q) == ['B'] and q.get_attribute('.card[data-k=B] .wk-t', 'aria-expanded') == 'true' and q.locator('.card[data-k=B] details.pi >> visible=true').count() == 8); q.locator('.card[data-k=B] .ch .sub').click(force=True); ok('the whole head is the switch', opened(q) == []); q.click('.card[data-k=B] .wk-t'); q.click('.card[data-k=D] .wk-t'); q.click('#warm .wk-t')
    ok('several can be open, the warm-up too', sorted(opened(q)) == ['B', 'D', 'warm']); q.reload(); q.wait_for_function('window.__AW'); ok('still open after a restart', sorted(opened(q)) == ['B', 'D', 'warm']); q.evaluate("k => { const o = JSON.parse(localStorage.getItem(k)); o.d = '2026-01-05'; localStorage.setItem(k, JSON.stringify(o)); }", OPEN); q.reload(); q.wait_for_function('window.__AW'); ok('the next day everything is folded again', opened(q) == [])
    ok('share only appears when it is open, the pencil is always there', q.locator('.card[data-k=A] [data-act=edit-one]').is_visible() and not q.locator('.card[data-k=A] [data-act=share]').is_visible()); q.click('.card[data-k=A] [data-act=edit-one]'); ok('the pencil edits straight from the folded workout', q.locator('.ed-one li.ed').count() == 8); q.click('.ed-one [data-act=edit-one]'); ok('afterwards it is open', opened(q) == ['A'])
    q.click('[data-act=wk-all]'); ok('unfold all', len(opened(q)) == 8 and q.inner_text('[data-act=wk-all]') == 'Alle zuklappen'); q.click('[data-act=wk-all]'); ok('fold all', opened(q) == [] and q.inner_text('[data-act=wk-all]') == 'Alle aufklappen')
    q.click('.week .day.on >> nth=2'); ok('a day of the week opens its workout and goes there', opened(q) == ['C'] and abs(top(q, '.card[data-k=C]') - 12) < 3 or q.evaluate('scrollY + innerHeight >= document.documentElement.scrollHeight - 2'), top(q, '.card[data-k=C]')); ok('today is marked in the week', q.locator('.week .now').count() == 1 and 'heute' in q.locator('.week .now').get_attribute('aria-label'))
    q.evaluate('scrollTo(0, 0)'); ok('the explanations are folded up below the plan', not q.locator('.plan-intro').is_visible()); q.click('#planInfo summary'); ok('… and can be read', q.locator('.plan-intro').is_visible() and q.locator('.phases').is_visible())
    tab(q, 'heim'); q.click('#ex-halo .ex-add'); q.click('[data-act=pl-go]'); ok('„Plan ansehen“ opens the place', 'warm' in opened(q) and q.is_visible('#warm .wk-b'))

    # 2) editing the whole plan
    q = page(); q.click('[data-act=edit]'); ok('editing starts with folded workouts', tall(q) < 1900 and q.locator('#planTables li.ed >> visible=true').count() == 0, tall(q)); q.click('.card[data-k=C] .wk-t'); q.fill('.card[data-k=C] [data-act=title]', 'Mein <b>C</b>'); ok('the head follows the new name, as text only', 'Mein <b>C</b>' in q.inner_text('.card[data-k=C] .wk-t') and not q.locator('.wk-t b').count())
    q.click('[data-act=addw]'); ok('a new workout is open at once', opened(q)[-1] == 'H' and q.is_visible('.card[data-k=H] [data-act=title]')); q.click('.card[data-k=H] [data-act=add]'); ok('the sheet opens without a keyboard', q.evaluate("document.querySelector('#exPick').open && document.activeElement.id") == 'pkT' and n_(q) == 163, n_(q))

    # 3) search and filters
    q.screenshot(path=out('pick.png')); ok('grouped like the tab Übungen', q.locator('#exPick .pk-l h4').first.inner_text() == 'Ganzkörper' and q.locator('#exPick .pk-l h4').count() > 10); q.fill('#exPick [data-pk=q]', 'rudern'); r = rows(q); ok('search by name', 3 <= len(r) < 20 and 'row' in r and not q.locator('#exPick h4').count(), r); q.fill('#exPick [data-pk=q]', 'gesäß langhantel'); r = rows(q); ok('search by muscle and equipment', r and all(i.startswith('bb') or i in r for i in r) and n_(q) < 10, r)
    q.fill('#exPick [data-pk=q]', 'xyzxyz'); ok('nothing found: says so', 'keine Übung' in q.inner_text('#exPick .pk-l')); q.click('#exPick [data-pk=clear]'); ok('reset brings everything back', n_(q) == 163 and q.input_value('#exPick [data-pk=q]') == '' and not q.locator('#exPick [data-pk=clear]').count())
    q.click('#exPick [data-pk=area][data-v=geraete]'); g = q.locator('#exPick [data-pk=g] option').all_inner_texts(); ok('area: 51 in the gym, only equipment that is there', n_(q) == 51 and g == ['Alle Geräte', 'Kurzhantel', 'Langhantel', 'Landmine', 'Kabelturm', 'Maschine'], g); q.select_option('#exPick [data-pk=g]', 'kabel'); ok('equipment', n_(q) == 11); q.select_option('#exPick [data-pk=m]', 'triceps'); h = q.locator('#exPick h4').all_inner_texts(); ok('muscle: main and supporting apart', h[0] == 'Als Hauptmuskel' and 0 < n_(q) < 11, h)
    a = q.evaluate("[...document.querySelectorAll('#exPick [data-pk=area]')].map(b => b.textContent)"); ok('filters that lead nowhere are not offered', a == ['Alle', 'Studio'], a); q.click('#exPick [data-pk=clear]'); q.select_option('#exPick [data-pk=g]', 'bell'); K = rows(q); ok('kettlebell only', 'swing' in K and all(q.evaluate("i => __KB.EX.find(e => e.id === i).bells.length > 0", i) for i in K), len(K)); q.select_option('#exPick [data-pk=g]', 'none'); N = rows(q); ok('without equipment', 'pushup' in N and 'swing' not in N and 'legpress' not in N, N[:5])

    # 4) adding
    q.click('#exPick [data-pk=clear]'); q.click('#exPick li[data-ex=swing] [data-pk=see]'); q.wait_for_timeout(300); ok('a look at the exercise: figure and muscles, no settings', q.locator('#exPick li[data-ex=swing] svg.fig').is_visible() and q.locator('#exPick .cues li').count() > 1 and not q.locator('#exPick .wbtn, #exPick .stp').count()); q.screenshot(path=out('pick_look.png')); q.click('#exPick li[data-ex=swing] [data-pk=see]'); ok('and closed again', not q.locator('#exPick li[data-ex=swing] .xp').is_visible())
    s0 = q.evaluate("document.querySelector('#exPick').scrollTop"); q.click('#exPick li[data-ex=swing] [data-pk=set]'); q.click('#exPick li[data-ex=goblet] [data-pk=set]'); q.click('#exPick li[data-ex=halo] [data-pk=set]'); ok('several in one go', ids(q, 'H') == ['swing', 'goblet', 'halo'] and q.inner_text('#exPick .pk-msg') == '3 hinzugefügt', ids(q, 'H')); q.click('#exPick li[data-ex=goblet] [data-pk=set]'); ok('a second tap takes it out again', ids(q, 'H') == ['swing', 'halo'] and q.get_attribute('#exPick li[data-ex=goblet] [data-pk=set]', 'aria-pressed') == 'false')
    q.click('#exPick .sh-foot [data-pk=done]'); ok('they stand in the workout', q.locator('.card[data-k=H] li.ed').count() == 2 and q.evaluate("document.activeElement.dataset.act") == 'add' and ls(q, PLAN)['workouts'][7]['items'][0]['pause'] == '60 s'); q.click('.card[data-k=H] [data-act=add]'); q.click('#exPick li[data-ex=swing] [data-pk=set]', force=True); ok('what is there already is marked and stays', 'schon dabei' in q.inner_text('#exPick .pk-msg') and ids(q, 'H') == ['swing', 'halo'] and 'Schon dabei' in q.inner_text('#exPick li[data-ex=swing]')); q.keyboard.press('Escape'); ok('Escape closes', not q.evaluate("document.querySelector('#exPick').open"))
    q.click('#warm .wk-t'); q.click('#warm [data-act=add]'); choose(q, 'catcow'); w = ls(q, PLAN)['warm'][-1]; ok('warm-up: without a pause', w['id'] == 'catcow' and w['pause'] == '', w)

    # 5) another exercise instead
    q.click('.card[data-k=C] li.ed >> nth=1 >> [data-act=swap]'); old = ids(q, 'C')[1]; m = q.input_value('#exPick [data-pk=m]'); ok('swapping starts with the same area and muscle', q.locator('#exPick [data-pk=area][aria-pressed=true]').inner_text() == 'Zu Hause' and m == q.evaluate("i => __KB.EX.find(e => e.id === i).prim[0]", old) and 3 < n_(q) < 40, (old, m, n_(q))); before = ids(q, 'C'); q.click('#exPick .sh-foot [data-pk=done]'); ok('cancel changes nothing', ids(q, 'C') == before)
    q.click('.card[data-k=C] li.ed >> nth=1 >> [data-act=swap]'); new = [i for i in rows(q) if i not in before][0]; q.click(f'#exPick li[data-ex="{new}"] [data-pk=set]'); ok('one tap swaps and closes', ids(q, 'C') == [before[0], new, *before[2:]] and not q.evaluate("document.querySelector('#exPick').open") and q.evaluate("document.activeElement.dataset.act") == 'swap', ids(q, 'C'))

    # 6) the calendar uses the same sheet
    q = page(); tab(q, 'kalender'); q.click(f'.cd[data-date="{T}"]'); q.click('#daySheet .sh-opt[data-k="A"]'); q.click('#daySheet [data-act=lg-add][data-k=A]'); q.fill('#exPick [data-pk=q]', 'bizepscurl'); i = rows(q)[0]; q.click('#exPick .pk-l li >> nth=0 >> [data-pk=set]'); q.click('#exPick .sh-foot [data-pk=done]'); q.wait_for_selector('#daySheet .lg-row.open'); S = lambda: ls(q, 'mytraining-sessions-v1')[T]['A']['items']
    ok('calendar: added and opened for weight and sets', S()[-1]['id'] == i and S()[-1].get('add') is True and q.locator('#daySheet .lg-row.open').count() == 1 and q.evaluate("document.querySelector('#daySheet').open"), S()[-1]); q.click('#daySheet [data-act=lg-open][data-i="0"]'); q.click('#daySheet [data-act=lg-swap][data-i="0"]'); choose(q, 'deadlift'); ok('calendar: swapped, the planned one is remembered', S()[0]['id'] == 'deadlift' and S()[0]['for'] == 'swing', S()[0])

    # 7) sizes
    for w, h in ((320, 568), (390, 844), (768, 1024), (1180, 820), (667, 375)):
        q = page(w=w, h=h); q.evaluate(OPEN_ALL); ok(f'{w} × {h}: plan is not too wide', q.evaluate('document.documentElement.scrollWidth <= innerWidth')); q.click('[data-act=edit]'); ok(f'{w} × {h}: editing neither', q.evaluate('document.documentElement.scrollWidth <= innerWidth')); q.click('.card[data-k=A] [data-act=add]'); q.wait_for_timeout(100)
        v = q.evaluate("(() => { const d = document.querySelector('#exPick'), r = d.getBoundingClientRect(), f = d.querySelector('.sh-foot').getBoundingClientRect(); return [d.scrollWidth <= d.clientWidth, r.top >= 0 && r.bottom <= innerHeight + 1, f.bottom <= innerHeight + 1]; })()"); ok(f'{w} × {h}: the sheet fits, „Fertig“ is in reach', all(v), v); q.select_option('#exPick [data-pk=m]', 'glutes'); q.evaluate("document.querySelector('#exPick').scrollTop = 400"); q.wait_for_timeout(50); q.click('#exPick .pk-l li >> nth=6 >> [data-pk=set]'); ok(f'{w} × {h}: still fits after scrolling', q.evaluate("document.querySelector('#exPick').scrollWidth <= document.querySelector('#exPick').clientWidth")); q.context.close()
    ok('no script errors', not er, er[:3]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
