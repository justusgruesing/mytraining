"""Checks planning single weeks: the sheet „Wochen planen“, the strip of the week, planned days in the calendar with drag and drop, entering what was
planned, the numbers that depend on it, backup, and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_weeks.py
"""
import datetime, json, sys
from common import CALM, URL, go_js, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)

T = datetime.date.today(); MON = T - datetime.timedelta(T.weekday()); wk = lambda n, d=0: (MON + datetime.timedelta(7 * n + d)).isoformat()      # day of the week n weeks from now
AHEAD, LOG, SESS, CARD, PLAN = 'mytraining-wochen-v1', 'mytraining-log-v1', 'mytraining-sessions-v1', 'mytraining-kardio-v1', 'kb-homegym-plan-v1'
with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000, accept_downloads=True); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__WK'); return q
    ls = lambda q, k: q.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k); tab = lambda q, t: q.evaluate(go_js(t)); on = lambda q, d: q.evaluate('d => __WK.planOn(d)', d); isopen = lambda q: q.evaluate("document.querySelector('#weekSheet').open")
    week = lambda q, n: [on(q, wk(n, i)) for i in range(7)]; R = [['A'], [], ['B'], [], ['C'], [], []]; row = lambda d: f'#weekSheet li[data-d="{d}"]'; finish = lambda q: (q.click('#weekSheet .sh-foot [data-wp=done]'), q.wait_for_timeout(60))
    def month(q, d):
        tab(q, 'kalender'); q.click('[data-act=cal-today]')
        for _ in range(14):
            if q.locator(f'.cd[data-date="{d}"]').count(): return
            q.click('[data-act=cal-next]' if d > T.isoformat() else '[data-act=cal-prev]')

    # 1) the sheet
    q = page(); ok('without planning every week follows the rhythm', week(q, 0) == R and week(q, 7) == R and ls(q, AHEAD) is None); ok('the plan says what comes next week', q.inner_text('#weekPlan p') .replace('\u00a0', ' ') == 'Nächste Woche: Mo A, Mi B, Fr C', q.inner_text('#weekPlan p'))
    q.click('#weekPlan [data-act=wp-open]'); first = 1 if T.weekday() == 6 else 0; ok('opens with this week, on a Sunday with the next', q.inner_text('.wp-nav b') == ('Nächste Woche' if first else 'Diese Woche') and q.locator('.wp-days li').count() == 7 and q.evaluate('document.activeElement.id') == 'wpT', q.inner_text('.wp-nav'))
    if not first: ok('days gone by cannot be planned, there is no week before', q.locator('.wp-days button.wp-h').count() == 7 - T.weekday() and q.locator('[data-wp=prev]').is_disabled()); q.click('[data-wp=next]')
    ok('next week', q.inner_text('.wp-nav b') == 'Nächste Woche' and q.locator('.wp-days button.wp-h').count() == 7 and q.inner_text('.wp-sum') == '3 Trainings geplant', q.inner_text('.wp-nav')); q.click(row(wk(1, 1)) + ' .wp-h'); ok('a tap on a day opens its choice: all workouts, other training and eight sports', q.locator('li.open .sh-opt').count() == 16 and q.locator('li.open').count() == 1)
    q.click('li.open [data-k=beach]'); q.click('li.open [data-k=D]'); ok('workout and sport on the same day, saved at once', ls(q, AHEAD) == {wk(1, 1):['D', 'beach']} and q.inner_text('.wp-sum') == '5 Trainings geplant' and q.evaluate('document.activeElement.dataset.k') == 'D', ls(q, AHEAD)); t = q.inner_text(row(wk(1, 1)) + ' .wp-l'); ok('the line names both', 'Mobility' in t and 'Beachvolleyball' in t, t)
    q.click(row(wk(1, 0)) + ' .wp-h'); ok('only one day is open', q.locator('li.open').count() == 1); q.click('li.open [data-k=A]'); ok('a day off instead of the rhythm', ls(q, AHEAD)[wk(1, 0)] == [] and 'frei' in q.inner_text(row(wk(1, 0)) + ' .wp-l')); ok('back to the normal day is offered', 'Hüfte und Drücken' in q.inner_text('[data-wp=day-reset]')); q.click('[data-wp=day-reset]'); ok('the day follows the rhythm again', wk(1, 0) not in ls(q, AHEAD) and on(q, wk(1, 0)) == ['A'])
    q.click('li.open [data-k=A]'); q.click('li.open [data-k=A]'); ok('what equals the rhythm is not stored', wk(1, 0) not in ls(q, AHEAD)); q.screenshot(path=out('weeks.png'))
    for k in ('B', 'C', 'E', 'F', 'run'): q.click(f'li.open [data-k={k}]')
    ok('six a day at most, and it says so', len(on(q, wk(1, 0))) == 6 and 'passen nicht' in q.inner_text('li.open')); q.click('li.open [data-k=bike]'); ok('a seventh is not taken', 'bike' not in on(q, wk(1, 0))); q.click('[data-wp=day-reset]')

    # 2) whole weeks
    q.click('[data-wp=next]'); ok('the week after next', q.inner_text('.wp-nav b') == 'Übernächste Woche' and week(q, 2) == R); q.click('[data-wp=copy]'); ok('taken over from the week before', week(q, 2) == week(q, 1) != R and 'Vorwoche' in q.inner_text('.wp-msg'), week(q, 2)); q.click('[data-wp=undo]'); ok('undone', week(q, 2) == R and 'wie vorher' in q.inner_text('.wp-msg')); q.click('[data-wp=clear]'); ok('all days off, for a holiday', week(q, 2) == [[]] * 7 and q.inner_text('.wp-sum') == 'Nichts geplant')
    q.click('[data-wp=reset]'); ok('normal week again', week(q, 2) == R and not q.locator('[data-wp=reset]').count() and 'festen Rhythmus' in q.inner_text('.wp-i')); q.click('[data-wp=next]'); ok('further ahead', q.inner_text('.wp-nav b') == 'In 3 Wochen'); q.evaluate("(() => { for (let i = 0; i < 80; i++) document.querySelector('[data-wp=next]').click(); })()"); ok('a year at most', q.inner_text('.wp-nav b') == 'In 52 Wochen' and q.locator('[data-wp=next]').is_disabled(), q.inner_text('.wp-nav b')); finish(q)
    ok('closed: the plan shows the new week', 'Di D + Beachvolleyball' in q.inner_text('#weekPlan p').replace('\u00a0', ' '), q.inner_text('#weekPlan p')); q.reload(); q.wait_for_function('window.__WK'); ok('still there after a restart', on(q, wk(1, 1)) == ['D', 'beach'])

    # 3) the strip of this week and today
    if T.weekday() < 6: q = page({AHEAD:{T.isoformat():['B', 'run'], wk(0, 6):['bike']}})
    else: q = page({AHEAD:{T.isoformat():['B', 'run']}})
    d = q.locator('#week .day.now'); ok('strip: today with workout and sport', d.locator('.k').inner_text() == 'B' and d.locator('.k .ci').count() == 1 and 'Workout B und Laufen' in d.get_attribute('aria-label'), d.get_attribute('aria-label')); d.click(); ok('a tap opens the workout', q.locator('.card[data-k=B].open').count() == 1); ok('the card names the days of this week', DAYS[T.weekday()] in q.inner_text('.card[data-k=B] .sub')) if (DAYS := ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']) else None
    q.evaluate('scrollTo(0, 0)'); off = q.locator('#week [data-act=wp-open]')
    if T.weekday() < 6: q.click(f'#week [data-d="{wk(0, 6)}"]'); ok('a day with sport only leads to planning it', isopen(q) and q.locator('li.open').get_attribute('data-d') == wk(0, 6)); finish(q)
    tab(q, 'kalender'); q.click('.cd.today'); o = q.locator('#daySheet .sh-opt'); ok('today: what is planned comes first', 'Laufen' in o.nth(0).inner_text() and 'geplant' in o.nth(0).inner_text() and o.nth(1).get_attribute('data-k') == 'B' and 'geplant' in o.nth(1).inner_text(), o.all_inner_texts()[:3]); o.nth(0).click(); ok('one tap enters the planned run', ls(q, CARD)[T.isoformat()] == [{'s':'run'}] and not q.locator('#daySheet [data-act=card-add]').count()); q.click('#daySheet .sh-opt[data-k=B]'); ok('and the workout', ls(q, LOG)[T.isoformat()] == 'B'); q.click('#daySheet [data-act=day-close]')
    s = q.inner_text('#calStats'); n = len([k for i in range(7) for k in on(q, wk(0, i))]); ok('this week: both count towards the plan', f'2 von {n} geplanten Trainings.' in s, s); q.evaluate("document.querySelector('#calPlan').click()")
    if first: q.keyboard.press('Escape')
    else: ok('the sheet ticks off what is done', q.locator(row(T.isoformat()) + ' .did').count() == 2); finish(q)
    q = page(); tab(q, 'kalender'); q.click('.cd.today'); q.click('#daySheet [data-act=wp-open]'); ok('„etwas anderes planen“ leads to today', isopen(q) and not q.evaluate("document.querySelector('#daySheet').open") and q.locator('li.open').get_attribute('data-d') == T.isoformat()); finish(q)

    # 4) calendar: days to come
    q = page(); nm = (T.replace(day=1) + datetime.timedelta(32)).replace(day=1); m1 = nm + datetime.timedelta((7 - nm.weekday()) % 7); D = lambda n: (m1 + datetime.timedelta(n)).isoformat(); month(q, D(0)); c = lambda d: f'.cd[data-date="{d}"]'; ok('planned letters are pale', q.inner_text(c(D(0)) + ' .pk') == 'A' and not q.locator(c(D(1)) + ' .pk').count())
    q.click(c(D(1))); ok('a day to come opens the planning, with this day', isopen(q) and q.locator('li.open').get_attribute('data-d') == D(1)); q.click('li.open [data-k=swim]'); q.click('li.open [data-k=G]'); finish(q); ok('afterwards the same month, with both signs', q.locator(c(D(1)) + ' .pk i').count() == 2 and 'geplant: Workout G und Schwimmen' in q.get_attribute(c(D(1)), 'aria-label') and q.evaluate('document.activeElement.dataset.date') == D(1), q.get_attribute(c(D(1)), 'aria-label')); ok('nothing was entered', ls(q, LOG) is None and ls(q, CARD) is None)
    def drag(q, a, z):
        q.evaluate("document.getElementById('cal').scrollIntoView({block:'center', behavior:'instant'})"); q.wait_for_timeout(80); A, Z = [q.locator(c(x)).bounding_box() for x in (a, z)]; P = lambda r: (r['x'] + r['width']/2, r['y'] + r['height']/2); q.mouse.move(*P(A)); q.mouse.down(); q.wait_for_timeout(420)
        for i in range(1, 7): q.mouse.move(P(A)[0] + (P(Z)[0] - P(A)[0]) * i/6, P(A)[1] + (P(Z)[1] - P(A)[1]) * i/6); q.wait_for_timeout(16)
        q.mouse.up(); q.wait_for_timeout(450)
    drag(q, D(0), D(3)); ok('a planned training can be dragged to another day', on(q, D(0)) == [] and on(q, D(3)) == ['A'] and 'jetzt geplant am' in q.inner_text('#calMove') and not isopen(q), q.inner_text('#calMove')); q.click('[data-act=move-undo]'); ok('and back again', on(q, D(0)) == ['A'] and on(q, D(3)) == [] and 'alten Tag' in q.inner_text('#calMove')); drag(q, D(1), D(2)); ok('joined with what is planned there', on(q, D(2)) == ['B', 'G', 'swim'] and on(q, D(1)) == [], on(q, D(2)))
    if T.day > 1:
        q.click('[data-act=cal-today]'); y = (T - datetime.timedelta(1)).isoformat(); q.evaluate("d => { const a = JSON.parse(localStorage.getItem('mytraining-wochen-v1')); a[d] = ['B']; localStorage.setItem('mytraining-wochen-v1', JSON.stringify(a)); }", T.isoformat()); q.reload(); q.wait_for_function('window.__WK'); month(q, T.isoformat()); drag(q, T.isoformat(), y); ok('not into the past', on(q, T.isoformat()) == ['B'] and 'ab heute' in q.inner_text('#calMove'), q.inner_text('#calMove'))

    # 5) numbers: last week was planned on its own, with two trainings
    A = {wk(-1, 0):['A'], wk(-1, 1):['run'], wk(-1, 2):[], wk(-1, 4):[]}; L = {LOG:{wk(-1, 0):'A'}, CARD:{wk(-1, 1):[{'s':'run', 'km':5, 'min':30}]}}; q = page({AHEAD:A, **L}); m = q.evaluate('__AW.test.measure().at'); ok('a full week is measured by what was planned for it, sport included', m.get('wk1') == wk(-1), m); q0 = page(L); ok('without planning two of three are not enough', 'wk1' not in q0.evaluate('__AW.test.measure().at'))
    tab(q, 'statistik'); t = q.inner_text('.st-tiles'); now_ = sum(len(on(q, wk(0, i))) for i in range(T.weekday() + 1)); ok('statistics: planned and done', f'2 von {2 + now_} geplanten Trainings' in t, t)

    # 6) editing the plan
    q = page({AHEAD:{wk(2, 1):['D', 'run'], wk(2, 3):['D']}}); q.click('[data-act=edit]'); ok('while editing the strip is the fixed rhythm', q.locator('#week select[data-act=day]').count() == 7 and q.locator('#week select[data-act=sport]').count() == 7 and 'normale Woche' in q.inner_text('#weekPlan') and not q.locator('#weekPlan button').count()); q.select_option('[data-act=day][data-d="5"]', 'E'); q.click('.card[data-k=D] .wk-t'); q.once('dialog', lambda x: x.accept()); q.click('.card[data-k=D] [data-act=delw]'); q.click('[data-act=edit]')
    ok('a deleted workout leaves the weeks to come, the rest stays', ls(q, AHEAD) == {wk(2, 1):['run']}, ls(q, AHEAD)); ok('a new rhythm reaches the weeks that are not planned', on(q, wk(3, 5)) == ['E'] and on(q, wk(2, 5)) == ['E'])

    # 7) backup
    tab(q, 'einstellungen')
    with q.expect_download() as d: q.click('[data-act=export]')
    fn = out('backup_weeks.json'); d.value.save_as(fn); j = json.load(open(fn)); ok('backup holds the planned weeks', j['weeks'] == {wk(2, 1):['run']}); j['weeks'].update({'x':['A'], wk(4, 0):'A', wk(4, 1):['A', 'A', 'zzz', 5, 'swim']}); j['log'] = {wk(-1, 0):'A'}; json.dump(j, open(fn, 'w')); r = page(); r.once('dialog', lambda x: x.accept()); r.set_input_files('#dataFile', fn); r.wait_for_timeout(500); ok('restored, rubbish is left out', ls(r, AHEAD) == {wk(2, 1):['run'], wk(4, 1):['A', 'swim']}, ls(r, AHEAD))

    # 8) sizes
    for w, h in ((320, 568), (390, 844), (768, 1024), (1180, 820), (667, 375)):
        q = page({AHEAD:{wk(0, i):['A', 'B', 'C', 'run', 'beach', 'bike'] for i in range(7)}}, w, h); wide = lambda: q.evaluate('document.documentElement.scrollWidth <= innerWidth'); cut = lambda s: q.evaluate("s => [...document.querySelectorAll(s)].every(e => e.scrollWidth <= e.clientWidth + 1)", s); ok(f'{w} × {h}: strip with full days', wide() and cut('#week .day')); tab(q, 'kalender'); ok(f'{w} × {h}: calendar with full days', wide() and cut('#cal .cd'))
        q.evaluate("document.querySelector('#calPlan').click()"); q.click('.wp-days button.wp-h >> nth=-1'); q.wait_for_timeout(60); v = q.evaluate("(() => { const d = document.querySelector('#weekSheet'), r = d.getBoundingClientRect(), f = d.querySelector('.sh-foot').getBoundingClientRect(), o = d.querySelector('li.open').getBoundingClientRect(); return [d.scrollWidth <= d.clientWidth, r.top >= 0 && r.bottom <= innerHeight + 1, f.bottom <= innerHeight + 1, o.top >= r.top - 1]; })()"); ok(f'{w} × {h}: the sheet fits, the opened day is in sight', all(v), v); q.screenshot(path=out(f'weeks_{w}.png')); q.context.close()
    ok('no script errors', not er, er[:3]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
