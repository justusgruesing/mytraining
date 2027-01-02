"""Checks the exercises with a loop band: data and texts, the filter in the area for home, the search, the band in the figure (never longer
than a real one, always around the right limbs, drawn from every angle), plan and calendar without a weight, the planner with and without
loop bands at home, and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_loop.py
"""
import datetime, json, re, sys
from common import CALM, URL, go_js, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:900] if not cond else '')
    if not cond: errors.append(name)

IDS = 'loopcrab loopduck loopsquat loopbridge loopkick loophydrant loophamcurl looppushup loopoverhead looprotate looparcher looplat loopbiceps looptriceps loopdeadbug loopplank'.split(); T = datetime.date.today().isoformat(); COACH = 'mytraining-coach-v1'

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        q = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000).new_page(); q.add_init_script(CALM); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__CO && window.__P3D'); return q
    ls = lambda q, k: q.evaluate("k => JSON.parse(localStorage.getItem(k) || 'null')", k)

    # 1) data
    q = page(); E = q.evaluate("__KB.EX.filter(e => e.equip === 'loop')"); ok('sixteen exercises', [e['id'] for e in E] == [i for i in 'loopcrab loopduck loopsquat loopbridge loopkick loophydrant loophamcurl loopoverhead looprotate looparcher looplat looppushup loopbiceps looptriceps loopdeadbug loopplank'.split()], [e['id'] for e in E])
    ok('for every region of the body', {e['group'] for e in E} == {'beine', 'schulter', 'ruecken', 'brust', 'arme', 'rumpf'} and {m for e in E for m in e['prim']} >= {'glutes', 'quads', 'hamstrings', 'delts', 'upperback', 'lats', 'chest', 'biceps', 'triceps', 'abs'}); ok('each says which band to begin with, three or four steps and what to look out for', all(re.fullmatch(r'(leicht \(orange\)|mittel \(grün\)|stark \(blau\))', e['str']) and 3 <= len(e['cues']) <= 4 and len(e['warn']) > 40 and not e['bells'] for e in E), [e['id'] for e in E if not 3 <= len(e['cues']) <= 4]); ok('the sets can be read by the plan', all(re.fullmatch(r'\d × \d+–\d+( pro Seite)?', e['dose']) for e in E), [e['dose'] for e in E])

    # 2) the area for home: filter and cards
    q.evaluate(go_js('heim')); q.wait_for_timeout(300); shown = lambda: q.evaluate("[...document.querySelectorAll('#exlist .ex:not([hidden])')].map(e => e.id.slice(3))"); q.click('#chips [data-g=loop]'); ok('filter: all of them and only them', sorted(shown()) == sorted(IDS), shown()); ok('with a note on the three bands', q.is_visible('#loopNote') and all(x in q.inner_text('#loopNote') for x in ('Orange', 'Grün', 'Blau'))); q.click('#chips [data-g=arme]'); ok('they stand under their muscles as well, the note goes', {'loopbiceps', 'looptriceps'} <= set(shown()) and 'loopcrab' not in shown() and not q.is_visible('#loopNote')); q.click('#chips [data-g=all]')
    t = q.inner_text('#ex-loopcrab .meta').replace('\n', ' '); ok('card: equipment with the strength, no weight to choose', 'Loop-Band leicht (orange)' in t and not q.locator('#ex-loopcrab .wbtn').count(), t)
    hits = lambda w: (q.fill('#exFind', w), q.evaluate("[...document.querySelectorAll('#exHits [data-id]')].map(x => x.dataset.id)"))[1]; r = {w:hits(w) for w in ('Krebsgang', 'crab', 'Entengang', 'duck walk', 'Miniband', 'Loop Gesäß', 'Außenrotation')}; ok('search: German, English and by equipment', r['Krebsgang'] == r['crab'] == ['loopcrab'] and r['Entengang'] == r['duck walk'] == ['loopduck'] and len(r['Miniband']) == 12 and 'loopbridge' in r['Loop Gesäß'] and r['Außenrotation'] == ['looprotate'], r); q.fill('#exFind', '')

    # 3) the band in the figure, all the way through the movement
    G = q.evaluate("""ids => { const P = window.__P3D, out = {}; for (const id of ids){ const pl = P.players().find(x => x.ex.id === id), f = pl.fig3, l = f.loops[0], L = []; let bad = 0;
        const at = (n, u, J) => { const t = n.slice(0, 2), s = n.slice(2), [p, q] = {th:['hp', 'kn'], sh:['kn', 'an'], ft:['he', 'to'], fa:['el', 'ha'], hd:['ha', 'fi']}[t], A = J[p + s], B = J[q + s]; return A.map((v, i) => v + (B[i] - v)*u); };
        for (let t = 0; t < pl.total; t += .05){ const P1 = pl.poseAt(t).P, J = P.joints3(P1, {}), a = at(l.a, l.u, J), b = at(l.b, l.v ?? l.u, J); L.push(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]));
          for (const th of [0, 45, 90, 200, 300]){ f.draw(P1, th); for (const k in l.parts){ const d = l.parts[k].ln.getAttribute('d'); if (/NaN|undefined/.test(d) || k[0] === 'c' && !d) bad++; } if (!l.parts.na.ln.getAttribute('d') && !l.parts.fa.ln.getAttribute('d')) bad++; } }
        out[id] = {n:f.loops.length, min:Math.min(...L), max:Math.max(...L), bad}; } return out; }""", IDS)
    ok('every figure has one band', all(g['n'] == 1 for g in G.values())); ok('drawn from every angle without gaps', not any(g['bad'] for g in G.values()), {k:g['bad'] for k, g in G.items() if g['bad']}); ok('never pulled further than a 32 cm band allows', max(g['max'] for g in G.values()) <= 66, {k:round(g['max']) for k, g in G.items()}); ok('and it gets longer when you work against it, or is held under tension', all(g['max'] - g['min'] > 12 for k, g in G.items() if k not in ('loopoverhead', 'looppushup', 'loopduck')), {k:(round(g['min']), round(g['max'])) for k, g in G.items()})
    ok('crab walk and duck walk run without numbered positions, all others have them', [i for i in IDS if not q.locator(f'#ex-{i} .step').count()] == ['loopcrab', 'loopduck'])

    # 4) plan and calendar
    q.evaluate("document.querySelector('#ex-loopcrab .ex-add').click()"); q.click('#intoSheet [data-k=A], dialog[open] [data-act=pl-in][data-k=A], dialog[open] .sh-opt >> nth=0'); q.keyboard.press('Escape'); W = ls(q, 'kb-homegym-plan-v1')['workouts'][0]; ok('into a workout of the plan', W['items'][-1]['id'] == 'loopcrab', W['items'][-1]); q.evaluate(go_js('plan')); q.evaluate("document.querySelector('.card[data-k=A] .wk-t').click()"); t = q.inner_text('.card[data-k=A] [data-ex=loopcrab]'); ok('in the plan: with the band, without a weight', 'Loop-Band' in t and 'kg' not in t and '3 × 10–15' in t, t)
    q.evaluate(go_js('kalender')); q.click('.cd.today'); q.click('#daySheet .sh-opt[data-k=A]'); x = ls(q, 'mytraining-sessions-v1')[T]['A']['items'][-1]; ok('in the calendar: sets and repetitions, no weight', x['id'] == 'loopcrab' and (x['s'], x['r'], x['kg']) == (3, 10, []), x); q.click('#daySheet [data-act=day-close]'); q.evaluate(go_js('statistik')); ok('the statistics count it', q.evaluate("document.querySelector('#stBox') ? !/NaN|undefined/.test(document.querySelector('#stBox').innerText) : !/NaN|undefined/.test(document.querySelector('#tab-statistik').innerText)"))

    # 5) the planner
    plan = lambda gear, **A: q.evaluate("A => { const X = __CO.test, S = X.cleanS({A}), P = X.build(S); return {ids:P.W.flatMap(w => w.items.map(i => i.id)), hints:X.hints(S, P), gear:S.A.gear.heim}; }", {'g':['muskel'], 'lvl':1, 't':45, 'sports':['none'], 'pl':['heim'], 'days':[0, 2, 4], 'way':'satz', 'gear':{'heim':gear, 'studio':[], 'pilates':[]}, **A})
    a = plan(['bell', 'band']); ok('without loop bands none is suggested', not [i for i in a['ids'] if i.startswith('loop')], a['ids']); d = q.evaluate("__CO.test.cleanS({A:{g:['fit']}}).A.gear.heim"); ok('nobody is assumed to own them', 'loop' not in d, d); a = plan(['loop']); L = [i for i in a['ids'] if i.startswith('loop')]; ok('only loop bands at home: a plan with pulling exercises', len(set(L)) >= 6 and {'looparcher', 'looplat'} & set(L) and not any('Zugübung' in h for h in a['hints']), (a['ids'], a['hints']))
    a = plan(['bell', 'band', 'loop']); big = {'loopsquat', 'loopduck', 'looparcher', 'looplat'} & set(a['ids']); ok('with bells at home legs and back stay with the bells', not big, a['ids']); a = plan(['bell', 'band', 'loop'], focus=['po']); ok('a focus on the glutes takes loop bands in', any(i in a['ids'] for i in ('loopcrab', 'loopkick', 'loophydrant', 'loopbridge')), a['ids']); a = plan(['loop'], care=['knie']); ok('with tender knees no duck walk', 'loopduck' not in a['ids'], a['ids'])
    ok('every one is known to the planner', q.evaluate("ids => ids.filter(i => !__CO.K[i]).length", IDS) == 0); q.evaluate("([k, A]) => localStorage.setItem(k, JSON.stringify({S:{A}, R:null, p:1}))", [COACH, {'g':['muskel'], 'lvl':1, 't':45, 'sports':['none'], 'pl':['heim'], 'days':[0, 2, 4], 'way':'satz'}]); q.reload(); q.wait_for_function('window.__CO'); q.evaluate("document.querySelector('[data-act=co-open]').click()")
    if not q.locator('#coach [data-v=loop]').count(): q.click('#coach [data-co=next]')
    c = '#coach [data-v=loop]'; ok('the question at home offers them, not ticked', q.get_attribute(c, 'aria-pressed') == 'false'); q.click(c); ok('ticked and kept', q.get_attribute(c, 'aria-pressed') == 'true' and 'loop' in ls(q, COACH)['S']['A']['gear']['heim'])

    # 6) layout
    for w in (320, 390, 820, 1180):
        q = page(w=w, h=800); q.evaluate(go_js('heim')); q.wait_for_timeout(200); q.click('#chips [data-g=loop]'); q.wait_for_timeout(200); d = q.evaluate("[document.documentElement.scrollWidth - innerWidth, ...[...document.querySelectorAll('#exlist .ex:not([hidden])')].map(e => e.scrollWidth - e.clientWidth)]"); ok(f'{w} px: nothing sticks out', max(d) <= 0, d); q.context.close()
    ok('no script errors', not er, er[:3]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(1 if errors else 0)
