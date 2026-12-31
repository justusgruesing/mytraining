"""Checks Pilates: the tab, the filter, switching equipment on and off, what that does to lists and plan, the new workout in an
existing plan, weights in half kilograms, backup, profiles and statistics.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_pilates.py
"""
import datetime, json, sys
from common import CALM, go_js, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:500] if not cond else '')
    if not cond: errors.append(name)
today = datetime.date.today(); day = lambda n: str(today - datetime.timedelta(days=n))

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(w=390, h=800, data=None):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=True, accept_downloads=True); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate('d => { localStorage.clear(); for (const k in d) localStorage.setItem(k, typeof d[k] === "string" ? d[k] : JSON.stringify(d[k])); }', data or {}); q.reload(); q.wait_for_function('window.__FR'); return q
    ls = lambda q, k: q.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k); tab = lambda q, t: q.evaluate(go_js(t))
    shown = lambda q: q.locator('#pillist .grp:not([hidden]) .ex').evaluate_all('l => l.map(e => e.id.slice(3))')

    # 1) the tab
    q = page(); tab(q, 'pilates'); q.wait_for_timeout(400); ids = shown(q); ok('47 exercises in seven sections', len(ids) == 47 and q.locator('#pillist .grp:not([hidden])').count() == 7, len(ids)); ok('numbers in the text are right', '15 klassische' in q.inner_text('.plyo-lede >> visible=true') and '16 mit Hilfsmitteln' in q.inner_text('.plyo-lede >> visible=true') and '16 auf dem Reformer' in q.inner_text('.plyo-lede >> visible=true'))
    ok('every one has a 3D figure, steps, muscles and advice', q.evaluate("ids => ids.every(id => { const e = document.getElementById('ex-' + id); return __P3D.A3[id] && e.querySelector('svg.f3') && e.querySelectorAll('.step').length > 1 && e.querySelectorAll('.cues li').length > 2 && e.querySelector('.warn').textContent.length > 60; })", ids))
    ok('not in the area for home', q.evaluate("!document.querySelector('#exlist [id^=ex-pi]:not(#ex-pistol)') || [...document.querySelectorAll('#exlist .ex')].every(e => !['pilates', 'piball', 'piband', 'piring', 'pihantel', 'picuff', 'pireformer'].includes(e.dataset.group))") and q.text_content('#exTotal') == '163' and q.text_content('#exStrength') == '44', q.text_content('#exTotal'))
    q.click('#pilchips [data-g=piring]'); ok('filter by equipment', len(shown(q)) == 3 and all(i.startswith('piring') for i in shown(q))); q.click('#pilchips [data-g=pilates]'); ok('mat only', len(shown(q)) == 15); q.click('#pilchips [data-g=pireformer]'); ok('reformer only, with springs and advice on safety', len(shown(q)) == 16 and q.locator('#pillist .ex >> visible=true').filter(has_text='Federn').count() == 16 and 'Mindestens eine Feder' in q.inner_text('#pillist .grp[data-grp=pireformer] .group-note')); q.click('#pilchips [data-g=all]')

    # 2) equipment
    q.click('#pilhint [data-act=aid-go]'); ok('the hint leads to the choice', q.is_visible('#aidSet') and q.locator('#aidSet [aria-pressed=true]').count() == 6); q.click('#aidSet [data-id=piball]'); q.click('#aidSet [data-id=picuff]'); q.screenshot(path=out('pilates_aids.png')); tab(q, 'pilates')
    ok('switched off: sections, filter and hint follow', len(shown(q)) == 41 and not q.locator('#pilchips [data-g=piball]').count() and '6 Übungen sind ausgeblendet' in q.inner_text('#pilhint') and 'Redondo-Ball und Gewichtsmanschetten' in q.inner_text('#pilhint'), q.inner_text('#pilhint')); ok('stored', ls(q, 'mytraining-aids-v1')['off'] == ['piball', 'picuff'], ls(q, 'mytraining-aids-v1'))
    q.reload(); q.wait_for_function('window.__FR'); tab(q, 'pilates'); ok('still off after a restart', len(shown(q)) == 41); tab(q, 'plan'); q.click('[data-act=edit]'); opts = q.locator('#planTables select[data-act=add] >> nth=0').locator('option').evaluate_all('l => l.map(o => o.value)'); ok('left out of the lists', 'piballtap' not in opts and 'picuffside' not in opts and 'piringchest' in opts and 'pihundred' in opts)
    q.select_option('#planTables select[data-act=add][data-wi="0"]', 'piringchest'); q.click('[data-act=edit]'); tab(q, 'infos'); q.click('#aidSet [data-id=piring]'); tab(q, 'plan'); ok('stays in the plan when it is switched off later', any(i['id'] == 'piringchest' for i in ls(q, 'kb-homegym-plan-v1')['workouts'][0]['items']) and 'Ringdrücken im Kniestand' in q.inner_text('#planTables')); q.click('[data-act=edit]'); ok('and keeps its place in the selection', q.evaluate("[...document.querySelectorAll('#planTables select[data-act=ex]')].some(s => s.value === 'piringchest')")); q.click('[data-act=edit]')

    # 3) small weights
    tab(q, 'pilates'); f = '#ex-pihug .kg-in'; ok('starts with 1 kg', q.input_value(f) == '1'); q.click('#ex-pihug [data-act=mkg][data-d="-1"]'); ok('half kilograms', q.input_value(f) == '0,5' and ls(q, 'kb-homegym-plan-v1')['weights']['pihug'] == [.5], q.input_value(f)); q.wait_for_timeout(200); ok('the figure shows it', '0,5' in q.evaluate("__P3D.players().find(p => p.ex.id === 'pihug').root.querySelector('svg.fig').textContent") or q.evaluate("__P3D.players().find(p => p.ex.id === 'pihug').fig3.kg[0]") == .5)
    q.locator('#ex-pihundred').scroll_into_view_if_needed(); ok('no weight where there is none, but sets and repetitions', q.locator('#ex-pihundred .kg-in, #ex-pihundred .wbtn, #ex-piringchest .kg-in').count() == 0 and q.locator('#ex-pihundred [data-act=pd-step]').count() >= 2)

    # 4) workout F
    q = page(); tab(q, 'plan'); ok('standard plan has the Pilates workout', 'Workout F: Pilates' in q.inner_text('#planTables') and ls(q, 'kb-homegym-plan-v1') is None)
    own = {'v':2, 'week':['A', '', '', '', '', '', ''], 'warm':[], 'workouts':[{'key':'A', 'title':'Meins', 'time':'', 'items':[{'id':'goblet', 'dose':'3 × 10', 'pause':'', 'ss':False}]}], 'weights':{}, 'doses':{}}
    q = page(data={'kb-homegym-plan-v1':own, 'mytraining-mobility-v1':'1', 'mytraining-plyo-v1':'1', 'mytraining-hiit-v1':'1'}); w = ls(q, 'kb-homegym-plan-v1')['workouts']; ok('an own plan gets it once', [x['title'] for x in w] == ['Meins', 'Pilates'] and w[1]['key'] == 'B' and len(w[1]['items']) == 14, w); tab(q, 'plan'); q.click('[data-act=edit]'); q.once('dialog', lambda d: d.accept()); q.click('[data-act=delw][data-wi="1"]'); q.reload(); q.wait_for_function('window.__FR'); ok('deleted, it does not come back', len(ls(q, 'kb-homegym-plan-v1')['workouts']) == 1)

    # 5) calendar and statistics: Pilates counts as training for the muscles
    q = page(data={'mytraining-log-v1':{day(1):'F'}}); tab(q, 'statistik'); q.wait_for_timeout(300); n = q.evaluate("document.querySelector('.mrow[data-m=abs] .mnum.m b').textContent"); ok('counts for the abdominals', int(n) >= 8, n); tab(q, 'kalender')
    if not q.locator(f'.cd[data-date="{day(0)}"]').count(): q.click('[data-act=cal-next]')
    q.click(f'.cd[data-date="{day(0)}"]'); q.click('#daySheet .sh-opt[data-k="F"]'); ok('can be entered in the calendar', 'The Hundred' in q.inner_text('#daySheet')); q.click('#daySheet [data-act=day-close]')

    # 6) backup and profiles
    tab(q, 'infos'); q.click('#aidSet [data-id=piband]'); tab(q, 'kalender')
    with q.expect_download() as dl: (tab(q, 'einstellungen'), q.click('#bakCard [data-act=export]'))
    fn = out('backup_pilates.json'); dl.value.save_as(fn); j = json.load(open(fn)); ok('backup holds the choice', j['aids']['off'] == ['piband'], j.get('aids')); q2 = page(); tab(q2, 'kalender'); q2.once('dialog', lambda d: d.accept()); q2.set_input_files('#dataFile', fn); q2.wait_for_timeout(500); tab(q2, 'pilates'); ok('and brings it back', len(shown(q2)) == 43)
    tab(q, 'einstellungen'); q.click('[data-act=prof-add]'); q.fill('#pfMine', 'Justus'); q.fill('#pfName', 'Alex')
    with q.expect_navigation(): q.click('[data-act=prof-create]')
    q.wait_for_function('window.__FR'); tab(q, 'infos'); q.click('#aidSet [data-id=piring]'); pr = ls(q, 'mytraining-profiles-v1')['cur']; ok('every profile has its own choice', ls(q, 'mytraining-aids-v1@' + pr)['off'] == ['piband', 'piring'] and ls(q, 'mytraining-aids-v1')['off'] == ['piband'])

    # 7) small screens
    for w in (320, 360, 390, 768, 1100):
        q = page(w, 700); tab(q, 'pilates'); q.wait_for_timeout(200); over = q.evaluate("[...document.querySelectorAll('.tabbar a')].filter(a => a.lastElementChild.scrollWidth > a.clientWidth + 1).map(a => a.textContent)"); ok(f'{w} px: nothing too wide, labels fit', q.evaluate('document.documentElement.scrollWidth') <= w and (not over or w < 360), over)
    ok('no errors', not er, er); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
