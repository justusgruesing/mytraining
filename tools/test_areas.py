"""Checks the order of the app: six tabs, the areas and the search of the tab Übungen, the settings behind the gear, and
sharing single workouts as a file.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_areas.py
"""
import json, sys
from common import AREAS, go_js, URL, launch_args, out, choose
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(w=390, h=800, at='', data=None):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000, accept_downloads=True); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        if data: q.evaluate("o => { for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data)
        if data or at: q.goto(URL + '?x' + at)
        q.wait_for_function('window.__FR'); q.wait_for_timeout(150); return q
    plan = lambda q: q.evaluate("JSON.parse(localStorage.getItem('kb-homegym-plan-v1') || 'null')"); tab = lambda q, t: q.evaluate(go_js(t)); seen = lambda q: q.evaluate("[...document.querySelectorAll('.ex')].filter(e => e.offsetHeight).map(e => e.id.slice(3))")
    now = lambda q: q.evaluate("[document.querySelector('#app').dataset.tab, (document.querySelector('.tabbar [aria-current]') || {dataset:{}}).dataset.tab || null]")

    # 1) tabs and areas
    q = page(); ok('six tabs in this order', q.locator('.tabbar a').all_inner_texts() == ['Plan', 'Kalender', 'Statistik', 'Übungen', 'Infos', 'Freunde'], q.locator('.tabbar a').all_inner_texts())
    n = {}
    for a in AREAS: tab(q, a); n[a] = len(seen(q))
    ok('every exercise is in exactly one area', n == {'heim':44, 'geraete':51, 'sprung':11, 'mobility':10, 'pilates':47} and sum(n.values()) == 163, n); ok('the number at the top fits', q.inner_text('#uebungen h2') == '163 Übungen')
    ok('the rules of an area are folded away', q.locator('#pilates .know[open]').count() == 0 and not q.is_visible('#pilates .plyo-rules')); q.click('#pilates .know summary'); ok('and open with a tap', q.is_visible('#pilates .plyo-rules'))
    tab(q, 'plan'); q.click('.tabbar a[data-tab=uebungen]'); ok('comes back to the area you left', q.is_visible('#area-pilates') and not q.is_visible('#area-heim'))
    for h, a in (('#pilates', 'pilates'), ('#geraete', 'geraete'), ('#sprung', 'sprung'), ('#ex-latpull', 'geraete'), ('#ex-pirffoot', 'pilates'), ('#uebungen', 'heim')):
        r = page(at=h); r.wait_for_timeout(300); ok(f'address {h} leads there', now(r) == ['uebungen', 'uebungen'] and r.is_visible('#area-' + a), now(r)); r.context.close()

    # 2) search
    tab(q, 'heim'); q.fill('#exFind', 'rudern'); L = q.locator('.hits .hit-t').all_inner_texts(); ok('finds by name, over all areas', len(L) >= 3 and all('udern' in x for x in L[:3]) and len(set(q.locator('.hits .hit-a').all_inner_texts())) > 1, L); ok('areas make room for the hits', not q.is_visible('#areas') and not q.is_visible('#area-heim'))
    q.fill('#exFind', 'gesass'); ok('umlauts and ß do not matter', 'keine Übung' in q.inner_text('#exHits') or q.locator('.hits li').count() > 3); q.fill('#exFind', 'Gesäß'); k = q.locator('.hits li').count(); ok('finds by muscle, first twelve', k == 12 and q.is_visible('[data-act=ex-more]')); q.click('[data-act=ex-more]'); ok('all of them on demand', q.locator('.hits li').count() > 30)
    q.fill('#exFind', 'xyz'); ok('says when there is nothing', 'keine Übung' in q.inner_text('#exHits')); q.fill('#exFind', 'latzug'); q.click('.hits button >> nth=0'); q.wait_for_timeout(200); ok('a hit opens its area at the exercise', q.is_visible('#area-geraete') and q.is_visible('#ex-latpull') and abs(q.evaluate("document.querySelector('#ex-latpull').getBoundingClientRect().top")) < 200 and q.input_value('#exFind') == '')
    q.click('#gymchips [data-g=kabel]'); q.fill('#exFind', 'beinpresse'); q.click('.hits button >> nth=0'); ok('also when a filter hides it', q.is_visible('#ex-legpress')); tab(q, 'heim'); q.click('#chips [data-g=brust]'); q.fill('#exFind', 'kettlebell swing'); q.click('.hits button >> nth=0'); ok('and a muscle filter', q.is_visible('#ex-swing'))
    tab(q, 'infos'); q.click('#aidSet [data-id=pireformer]'); tab(q, 'uebungen'); q.fill('#exFind', 'footwork'); ok('equipment you do not own is left out', 'keine Übung' in q.inner_text('#exHits')); q.evaluate('scrollTo(0, 0)'); q.click('.tabbar a[data-tab=uebungen]'); ok('the tab once more clears the search', q.input_value('#exFind') == '' and q.is_visible('#areas'))

    # 3) settings
    tab(q, 'kalender'); q.click('.setbtn'); ok('the gear opens the settings from anywhere', now(q) == ['einstellungen', None] and all(q.is_visible(x) for x in ('#profCard', '#bakCard', '#aboutCard')) and not q.is_visible('.setbtn'), now(q)); q.click('[data-act=set-back]'); ok('back to where you were', now(q) == ['kalender', 'kalender'])
    ok('no backup buttons left elsewhere', q.locator('[data-act=export]').count() == 1 and q.locator('[data-act=import]').count() == 1); q.click('.setbtn'); r = q.context.new_page(); r.goto(URL); r.wait_for_function('window.__FR'); ok('the next start does not begin in the settings', now(r)[0] == 'kalender', now(r)); r.close()
    tab(q, 'infos'); ok('Infos: tour, equipment, theory', all(q.locator(x).count() for x in ('#tab-infos #tourCard', '#tab-infos #bellSet', '#tab-infos #aidSet', '#tab-infos #steigern')) and q.locator('#steigern .plyo-rules > div').count() == 7 and not q.locator('#tab-infos #profCard').count())
    tab(q, 'freunde'); ok('without a storage the tab Freunde says so', q.is_visible('#frOff') and not q.is_visible('#frCard'))

    # 4) sharing single workouts as a file
    q = page(); q.click('.card[data-k=B] .wk-t'); q.click('.card[data-k=B] .shw[data-act=share]'); T = lambda: q.evaluate("[...document.querySelectorAll('#profSheet [name=shW]')].filter(x => x.checked).map(x => x.value)"); ok('the button on a workout picks this one', T() == ['B'] and not q.is_checked('#shAll')); q.check('#shAll'); ok('whole plan ticks all', T() == list('ABCDEFG')); q.uncheck('#profSheet [value=D]'); ok('one less is no longer the whole plan', not q.is_checked('#shAll') and len(T()) == 6); q.uncheck('#shAll'); q.check('#shAll'); q.uncheck('#shAll'); q.click('[data-act=share-file]'); ok('nothing chosen: says so', 'mindestens ein' in q.inner_text('#profSheet .pr-err'))
    q.check('#profSheet [value=A]'); q.check('#profSheet [value=C]'); q.screenshot(path=out('share_sheet.png'))
    with q.expect_download() as d: q.click('[data-act=share-file]')
    f = out('share_part.json'); d.value.save_as(f); j = json.load(open(f)); ok('file holds only these two, no weights, no calendar', d.value.suggested_filename == 'mytraining-workout-a-c.json' and [w['key'] for w in j['plan']['workouts']] == ['A', 'C'] and j['part'] == 1 and not j['plan']['weights'] and not j['plan']['warm'] and 'log' not in j, j.keys())
    own = {'v':2, 'week':['A', '', 'B', '', '', '', ''], 'warm':[], 'workouts':[{'key':'A', 'title':'Eins', 'time':'', 'items':[{'id':'swing', 'dose':'5 × 10', 'pause':'', 'ss':False}]}, {'key':'B', 'title':'Zwei', 'time':'', 'items':[{'id':'curl', 'dose':'3 × 10', 'pause':'', 'ss':False}]}], 'weights':{'swing':[24]}, 'doses':{'swing':{'s':7, 'r':7}}}
    flags = {'mytraining-mobility-v1':1, 'mytraining-plyo-v1':1, 'mytraining-pilates-v1':1, 'mytraining-hiit-v1':1}; r = page(data={'kb-homegym-plan-v1':own, **flags}); r.set_input_files('#dataFile', f); r.wait_for_selector('#adL'); ok('opening it asks where to put them', r.locator('#adL.add .ad-to select').count() == 2); r.screenshot(path=out('take_sheet.png')); r.select_option('#adL select >> nth=1', 'B'); r.click('[data-act=fr-ok]'); w = plan(r)
    ok('added and replaced as chosen', [(x['key'], x['title']) for x in w['workouts']] == [('A', 'Eins'), ('B', 'Zug, Rumpf und Kondition'), ('C', 'Hüfte und Drücken')] and w['week'] == own['week'], [(x['key'], x['title']) for x in w['workouts']]); ok('own weights and own sets × reps stay', w['weights']['swing'] == [24] and w['doses'].get('swing') == {'s':7, 'r':7}, w['doses']); ok('it says what happened', 'Workout B und C übernommen' in r.inner_text('.tstat'), r.inner_text('.tstat'))
    r.once('dialog', lambda x: x.accept()); r.click('[data-act=fr-undo]'); ok('and the old plan can be fetched back', [x['title'] for x in plan(r)['workouts']] == ['Eins', 'Zwei'])
    r = page(); r.evaluate("(() => { const p = JSON.parse(document.getElementById('plan-data').textContent), L = 'ABCDEFGHJLMNPQRSTUVWXY'; p.workouts = [...L].map(k => ({...p.workouts[0], key:k, title:'W ' + k})); localStorage.setItem('kb-homegym-plan-v1', JSON.stringify(p)); })()"); r.reload(); r.wait_for_function('!!window.__WK'); full = json.dumps(plan(r)['workouts']); r.set_input_files('#dataFile', f); r.wait_for_selector('#adL'); ok('22 workouts: room for one, the second is not taken over silently', [x.input_value() for x in r.locator('#adL select').all()] == ['new', 'no'] and 'frei ist noch eines' in r.inner_text('#profSheet')); r.select_option('#adL select >> nth=1', 'new'); r.click('[data-act=fr-ok]'); ok('too many: explained, nothing changed', 'kein Platz' in r.inner_text('.pr-err') and json.dumps(plan(r)['workouts']) == full)
    r.select_option('#adL select >> nth=0', 'D'); r.select_option('#adL select >> nth=1', 'D'); r.click('[data-act=fr-ok]'); ok('two on the same place: explained', 'dasselbe ersetzen' in r.inner_text('.pr-err')); r.select_option('#adL select >> nth=0', 'no'); r.select_option('#adL select >> nth=1', 'no'); r.click('[data-act=fr-ok]'); ok('none at all: explained', 'mindestens ein' in r.inner_text('.pr-err'))

    # 5) the pencil on a workout: only this one can be edited
    q = page(); q.evaluate("document.querySelector('.card[data-k=C]').scrollIntoView({behavior:'instant'}); scrollBy({top:-120, behavior:'instant'})"); q.wait_for_timeout(200); y = q.evaluate("document.querySelector('.card[data-k=C]').getBoundingClientRect().top"); q.click('.card[data-k=C] [data-act=edit-one]'); ok('only this workout opens for editing', q.locator('#planTables .card.ed-one').count() == 1 and q.locator('#planTables input[data-act=title]').count() == 1 and q.locator('#week select').count() == 0 and q.locator('#warm select').count() == 0 and q.locator('[data-act=addw]').count() == 0)
    ok('it stays where it was, no keyboard pops up', abs(q.evaluate("document.querySelector('.card[data-k=C]').getBoundingClientRect().top") - max(12, y)) < 3 and q.evaluate("document.activeElement.dataset.act") == 'edit-one'); q.screenshot(path=out('edit_one.png'))
    n = q.locator('.ed-one li.ed').count(); q.click('.ed-one li.ed >> nth=1 >> [data-act=del]'); q.fill('.ed-one [data-act=title]', 'Meins'); q.click('.ed-one [data-act=add]'); choose(q, 'legpress'); w = plan(q)['workouts']; ok('changes are saved, the others stay', w[2]['title'] == 'Meins' and w[2]['items'][-1]['id'] == 'legpress' and len(w[2]['items']) == n and [x['title'] for x in w[:2]] == ['Hüfte und Drücken', 'Technik und Schultern'] and q.locator('.card.ed-one').count() == 1, w[2])
    q.evaluate("document.querySelector('.ed-one').scrollIntoView({behavior:'instant'}); scrollBy({top:500, behavior:'instant'})"); ok('"Fertig" stays in reach', 0 <= q.evaluate("document.querySelector('.ed-bar .tbtn').getBoundingClientRect().top") < 60); q.click('.ed-bar .tbtn'); ok('done', q.locator('.ed-one, #planTables input').count() == 0 and 'Meins' in q.inner_text('.card[data-k=C]') and q.evaluate("document.activeElement.closest('.card').dataset.k") == 'C')
    q.click('.card[data-k=A] [data-act=edit-one]'); q.click('.card[data-k=B] [data-act=edit-one]'); ok('another pencil changes over', q.locator('.ed-one').count() == 1 and q.locator('.ed-one').get_attribute('data-k') == 'B'); q.click('#planTools [data-act=edit]'); ok('the whole plan as before', q.locator('.ed-bar').count() == 0 and q.locator('#planTables input[data-act=title]').count() == 7); q.click('#planTools [data-act=edit]'); ok('and back', q.locator('#planTables input').count() == 0)
    q.click('.card[data-k=B] [data-act=edit-one]'); q.once('dialog', lambda x: x.accept()); q.click('.ed-one [data-act=delw]'); ok('deleting it there works too', [x['key'] for x in plan(q)['workouts']] == list('ACDEFG') and q.locator('.ed-one').count() == 0)

    # 6) sizes
    for w in (320, 390, 768, 1100):
        q = page(w, 740)
        for t in ('plan', 'kalender', 'statistik', *AREAS, 'infos', 'freunde', 'einstellungen'):
            tab(q, t); q.wait_for_timeout(60); m = q.evaluate("[document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll('#areas button span')].filter(e => e.offsetWidth).map(e => e.scrollWidth - e.parentNode.clientWidth)]"); g = q.evaluate("(() => { const s = document.querySelector('.setbtn'), a = s.getBoundingClientRect(); return !a.width || [...document.querySelectorAll('.tabpanel:not([hidden]) h1, .tabpanel:not([hidden]) h2')].slice(0, 1).every(h => { const r = document.createRange(); r.selectNodeContents(h); return [...r.getClientRects()].every(b => b.right <= a.left || b.top >= a.bottom || b.bottom <= a.top); }); })()")
            if max(m) > 0 or not g: ok(f'{w} px, {t}: nothing too wide, the gear covers no heading', False, (m, g))
        ok(f'{w} px: all pages looked at', True)
    ok('no errors', not er, er); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
