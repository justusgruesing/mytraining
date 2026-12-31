"""Checks the guided workout for Pilates and Mobility: the sound files of the four voices against the table in index.html, the timetable of
every exercise, length and voice, the big figure on its way between all positions, choosing by area and from the plan, the choice of the
voice, starting, pausing, skipping, ending, the calendar entry, offline use and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_guide.py              needs ffprobe (part of ffmpeg) for the length of the sound files
"""
import datetime, hashlib, itertools, json, subprocess, sys
from common import CALM, go_js, ROOT, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:700] if not cond else '')
    if not cond: errors.append(name)
today = str(datetime.date.today())

# the figure goes from one exercise to the next in steps of 1/60 s; its picture must not jump, nothing may sink into the mat
WAY = """pairs => { const {Stage3, A3} = __P3D, host = document.createElement('div'); host.style.cssText = 'position:absolute;left:0;top:0;width:240px;height:170px'; document.body.append(host); const bad = [], V = JSON.parse(JSON.stringify(__GD.voice));
 const R = Math.PI/180, seen = (st, p) => { const c = Math.cos(st.theta*R), s = Math.sin(st.theta*R), a = Math.cos(st.pitch*R), b = Math.sin(st.pitch*R); return [120 + (p[0] - 120)*c - p[2]*s, 188 - 70*b + (p[1] - 188)*a + ((p[0] - 120)*s + p[2]*c)*b - st.y0]; };
 const marks = st => { const J = st.J, f = k => seen(st, J[k]); return [[f('head')], [f('hip')], [f('knR'), f('knL')], [f('anR'), f('anL')], [f('haR'), f('haL')], [f('elR'), f('elL')]]; };
 const d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), far = (A, B) => Math.max(...A.map((a, i) => { const b = B[i]; return a.length === 1 ? d(a[0], b[0]) : Math.min(Math.max(d(a[0], b[0]), d(a[1], b[1])), Math.max(d(a[0], b[1]), d(a[1], b[0]))); }));
 const deep = J => Math.max(J.head[1] + 11, ...J.spine.map((p, i) => p[1] + [9.5, 8.5, 9.5, 9][i]), ...['R', 'L'].flatMap(s => [J['kn' + s][1] + 5.9, J['an' + s][1] + 3.9, J['to' + s][1] + 2.6, J['ha' + s][1] + 3.2])) - 182.5;
 let n = 0, most = 0, longest = 0; const names = {};
 for (const [a, fa, b, fb] of pairs){ const st = new Stage3(host); st.go(a, V[a] ? V[a].pos : a, fa, [1], {jump:true}); for (let i = 0; i < 25; i++) st.tick(1/60); let last = marks(st); st.go(b, V[b] ? V[b].pos : b, fb, [1], {wait:.1}); const T0 = deep(st.J); let t = 0, mx = 0, low = -9, nan = false;
   while (st.moving && t < 20){ st.tick(1/60); t += 1/60; const m = marks(st); mx = Math.max(mx, far(m, last)); last = m; low = Math.max(low, deep(st.J)); if (/NaN/.test(st.shown.svg.innerHTML.slice(0, 9000))) nan = true; }
   const T1 = deep(st.J); n++; most = Math.max(most, mx); longest = Math.max(longest, t); if (mx > 8 || low > Math.max(1.6, T0 + .4, T1 + .4) || nan || t > 12) bad.push(`${a}${fa ? '*' : ''} > ${b}${fb ? '*' : ''}: ${mx.toFixed(1)} px, ${low.toFixed(1)} tief, ${t.toFixed(1)} s${nan ? ', NaN' : ''}`); st.keep([]); host.innerHTML = ''; }
 host.remove(); return {n, most, longest, bad}; }"""
PLAN = "([ids, len]) => { const c = __GD.course(ids, len); return {total:c.total, ids:c.ids, segs:c.segs.map(s => ({k:s.k, id:s.id, side:s.side, dur:s.dur, cues:s.cues.map(q => [q.on, q.d, q.f, q.t]), fig:s.fig.map(f => [f.on, f.id, f.pos, f.flip])}))}; }"

with sync_playwright() as p:
    b = p.chromium.launch(**{**launch_args(), 'args':['--no-sandbox', '--autoplay-policy=user-gesture-required']}); er = []
    def page(w=390, h=844, data=None, **kw):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=True, **kw); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate('d => { localStorage.clear(); for (const k in d) localStorage.setItem(k, typeof d[k] === "string" ? d[k] : JSON.stringify(d[k])); }', data or {}); q.reload(); q.wait_for_function('!!window.__GD'); return q
    ls = lambda q, k: q.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k)
    def src(q, k): q.click(f'#guideSel .g-place label:has([value={k}])')
    def pick(q, preset, s='pilates'):
        q.evaluate(go_js('pilates')); q.click('#guideCard [data-act=gd-open]')
        if not q.is_checked(f'[name=gSrc][value={s}]'): src(q, s)
        if preset: q.click(f'#guideSel .g-quick [data-k={preset}]')
    def plan(q, k): pick(q, None, 'plan'); q.click(f'#guideSel .g-pl:has([value="{k}"])')
    def begin(q): q.click('#guideSel [data-act=gd-go]'); q.wait_for_function('__GD.run && !__GD.run.load', timeout=15000)
    # lets the time run fast until a condition holds
    def until(q, cond, step=.05): return q.evaluate("([c, d]) => { const f = new Function('R', 's', 'return ' + c); let g = 0; while (__GD.run && !f(__GD.run, __GD.run.C.segs[__GD.run.i]) && g++ < 400000) __GD.tick(d); return !!__GD.run; }", [cond, step])
    now = lambda q: q.evaluate("(() => { const R = __GD.run; if (!R) return null; const s = R.C.segs[R.i]; return {i:R.i, k:s.k, id:s.id, t:R.t, on:R.on, done:[...R.done], how:R.how}; })()")

    # 1) sound files and table, for each of the four voices
    q = page(); VOICES = q.evaluate('Object.keys(__GD.WHO)'); ok('four voices', VOICES == ['rw', 'rm', 'ew', 'em'] and {f.parent.name for f in (ROOT / 'stimme').rglob('*.mp3')} == set(VOICES) and not list((ROOT / 'stimme').glob('*.mp3'))); lengths = {}
    for who in VOICES:
        q.evaluate('w => __GD.setWho(w)', who); V = q.evaluate('__GD.voice'); files = {f.stem:f for f in (ROOT / 'stimme' / who).glob('*.mp3')}; probe = files.pop('probe', None); ok(f'{who}: a sound file for every exercise, one for the rest and a sample', set(files) == set(V) and len(files) == 58 and probe, set(files) ^ set(V))
        ok(f'{who}: files are the ones the table was made for', all(hashlib.sha1(files[k].read_bytes()).hexdigest()[:8] == V[k]['v'] for k in V if k in files) and q.evaluate("w => __GD.Snd.file(w, 'probe')", who) == f'stimme/{who}/probe.mp3?v={hashlib.sha1(probe.read_bytes()).hexdigest()[:8]}'); wrong = []; lengths[who] = 0
        for k, v in V.items():
            clips = list(v['c'].values()) if k == 'allgemein' else [v['at'], *v['h'], *([v['side']] if 'side' in v else [])]; L = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', files[k]], capture_output=True, text=True).stdout); lengths[who] += L
            clips.sort()
            if clips[-1][0] + clips[-1][1] > L or any(a[0] + a[1] > c[0] - .3 for a, c in itertools.pairwise(clips)): wrong.append(k)
        ok(f'{who}: times lie inside the files and do not overlap', not wrong, wrong); ok(f'{who}: all files together stay small', sum(f.stat().st_size for f in files.values()) < 20e6, sum(f.stat().st_size for f in files.values()))
    print('     minutes per voice', {k:round(v/60, 1) for k, v in lengths.items()}); ok('the energetic voices speak faster', max(lengths['ew'], lengths['em']) < min(lengths['rw'], lengths['rm']), lengths)
    q.evaluate("__GD.setWho('rw')"); V = q.evaluate('__GD.voice'); all_ = q.evaluate('__GD.ORDER'); ok('every exercise of Pilates and Mobility is part of the order', set(all_) == set(q.evaluate("[...document.querySelectorAll('#pillist .ex, #moblist .ex')].map(e => e.id.slice(3))")) and len(all_) == 57)
    mob = [i for i in all_ if not i.startswith('pi')]; ids = [i for i in all_ if i.startswith('pi') and not i.startswith('pirf')]; rf = [i for i in all_ if i.startswith('pirf')]; ok('ten for Mobility', len(mob) == 10, mob)

    # 2) the timetable, for each voice and length: all exercises, and each one alone
    for who, (len_, one, side) in itertools.product(VOICES, (('kurz', 30, 20), ('mittel', 45, 30), ('lang', 60, 40))):
        q.evaluate('w => __GD.setWho(w)', who); bad = []; few = []; counts = []
        for sel in [ids, rf, mob, ids + mob] + [[i] for i in all_] + [l[a::3] for l in (ids, rf, mob) for a in range(3)]:
            c = q.evaluate(PLAN, [sel, len_]); S = c['segs']
            if abs(c['total'] - sum(s['dur'] for s in S)) > .01 or S[0]['k'] != 'in' or S[-1]['k'] != 'out': bad.append(('total', sel[:2]))
            for s in S:
                C = s['cues']
                if any(a[0] + a[1] > n[0] - .25 for a, n in itertools.pairwise(C)) or (C and C[-1][0] + C[-1][1] > s['dur'] - .5): bad.append((s['k'], s.get('id'), 'overlap'))
                if s['k'] == 'work':
                    if s['dur'] != (side if s['side'] else one): bad.append((s['id'], s['dur']))
                    own = [x for x in C if x[2] == s['id']]; counts.append(len(own))
                    if len(own) < 2: few.append((s['id'], len(own)))
                    if len_ != 'kurz' and not s['side'] and not C[-1][3].startswith('Noch zehn Sekunden'): bad.append((s['id'], 'ten'))
                if s['k'] == 'prep' and (s['dur'] < 12 or s['dur'] > (60 if s['id'].startswith('pirf') else 45)): bad.append((s['id'], 'prep', s['dur']))
        ok(f'{who}, {len_}: nothing overlaps, every phase is long enough', not bad, bad[:8]); ok(f'{who}, {len_}: at least two hints in every round', not few, few); print('     hints per round', min(counts), 'to', max(counts))
    q.evaluate("__GD.setWho('rw')")
    c = q.evaluate(PLAN, [ids, 'mittel']); txt = [' '.join(x[3] for x in s['cues']) for s in c['segs']]; preps = [i for i, s in enumerate(c['segs']) if s['k'] == 'prep']
    pos = [V[c['segs'][i]['id']]['pos'] for i in preps]; ok('few changes of position', sum(a != d for a, d in itertools.pairwise(pos)) == 5, pos)
    moved = [any(w in txt[i] for w in ('Rücken', 'Sitz', 'Setz', 'Bauch', 'Vierfüßler', 'Seite', 'Kniestand')) for j, i in enumerate(preps) if j and pos[j] != pos[j - 1]]; ok('every change of position is announced', all(moved) and len(moved) == 5, txt)
    ok('equipment is put away before something else is needed', sum('zur Seite.' in t and 'Leg d' in t or 'Manschette ab' in t for t in txt) >= 6, [t for t in txt if 'zur Seite' in t]); ok('the last one is announced', 'letzte Übung' in txt[preps[-1]])
    ok('both sides are trained', all(sum(s['k'] == 'work' and s['id'] == i for s in c['segs']) == (2 if 'side' in V[i] else 1) for i in ids))
    side = [(s['id'], s['fig'][-1][3]) for s in c['segs'] if s['k'] == 'work' and V[s['id']]['pos'] == 'side']; ok('no needless turning over between two side exercises', all(a[1] == d[1] for a, d in itertools.pairwise(side) if a[0] != d[0]), side)

    # … for Mobility
    c = q.evaluate(PLAN, [mob, 'mittel']); txt = [' '.join(x[3] for x in s['cues']) for s in c['segs']]; preps = [i for i, s in enumerate(c['segs']) if s['k'] == 'prep']; pos = [V[c['segs'][i]['id']]['pos'] for i in preps]
    ok('mobility: every position in one go', [k for k, _ in itertools.groupby(pos)] == ['sit', 'prone', 'quad', 'half', 'stand'], pos); ok('mobility: changes of position are announced', 'Bauch' in txt[preps[1]] and 'Vierfüßler' in txt[preps[2]] and 'Fuß nach vorn' in txt[preps[4]] and 'komm in den Stand' in txt[preps[7]], txt); ok('mobility: the bell is put aside', 'Glocke zur Seite' in txt[preps[8]] and 'Band zur Seite' in txt[preps[9]])
    half = [(s['id'], s['fig'][-1][3] != (s['id'] == 'hipflexor')) for s in c['segs'] if s['k'] == 'work' and V[s['id']]['pos'] == 'half']; ok('mobility: from one exercise to the next the same foot stays in front', all(a[1] == d[1] for a, d in itertools.pairwise(half) if a[0] != d[0]) and all(a[1] != d[1] for a, d in itertools.pairwise(half) if a[0] == d[0]), half)
    c = q.evaluate(PLAN, [ids + mob, 'mittel']); pos = [V[s['id']]['pos'] for s in c['segs'] if s['k'] == 'prep']; ok('mixed with Pilates: still every position in one go', len([k for k, _ in itertools.groupby(pos)]) == len(set(pos)) == 8, pos)

    # … and on the reformer
    c = q.evaluate(PLAN, [rf, 'mittel']); txt = [' '.join(x[3] for x in s['cues']) for s in c['segs']]; preps = [i for i, s in enumerate(c['segs']) if s['k'] == 'prep']; pos = [V[c['segs'][i]['id']]['pos'] for i in preps]; sp = [V[c['segs'][i]['id']]['sp'] for i in preps]
    ok('reformer: safety first', 'Federn eingehängt' in txt[0] and 'Socken' in txt[0] and 'steig langsam ab' in txt[-1], txt[0]); ok('reformer: springs are announced whenever they change, and only then', all(('Stell die Federn' in txt[i]) == (j > 0 and sp[j] != sp[j - 1]) for j, i in enumerate(preps)) and 'Stell die Federn' in txt[0] and sum(a != d for a, d in itertools.pairwise(sp)) == 3, sp)
    ok('reformer: every position in one go', len(pos) - sum(a == d for a, d in itertools.pairwise(pos)) == len(set(pos)) == 8, pos); ok('reformer: box and foot bar are put back', 'Box wieder zur Seite' in txt[preps[pos.index('rb') + 1]] and 'Fußstange wieder auf' in txt[preps[pos.index('rx') + 1]]); ok('reformer: scooter and lunge on the same side', 'gleich auf dieser Seite' in txt[preps[rf.index('pirflunge')]])

    # 3) the figure on its way
    two = {i:'side' in V[i] for i in ids}; pairs = [[a, two[a], d, False if V[d]['pos'] != 'side' or V[a]['pos'] != 'side' else True] for a, d in itertools.pairwise(ids)] + [[i, False, i, True] for i in ids if two[i]]
    path = [f[1::2] for s in q.evaluate(PLAN, [mob, 'mittel'])['segs'] for f in s['fig']]; pairs += [[*a, *d] for a, d in itertools.pairwise(path) if a != d]; more = ids[::4] + mob
    rest = 'STLPQKHU'; pairs += [[a, False, d, False] for a in more for d in more if a != d and (a in mob or d in mob)]; pairs += [[a, False, d, False] for a in rest for d in rest if a != d] + [[a, False, d, False] for k, a in enumerate(ids) for d in ids[(k * 7) % 5::5] if a != d] + [['pibandclam', True, d, False] for d in rest]
    r = q.evaluate(WAY, pairs); ok(f'{r["n"]} ways between positions without a jump and without sinking in', not r['bad'], r['bad']); print('     largest step per picture', round(r['most'], 1), 'px of 240, longest way', round(r['longest'], 1), 's')

    lying = [i for i in rf if V[i]['pos'] == 'rl'] + ['RL']; bar = [i for i in rf if V[i]['pos'] == 'rh'] + ['RH']; r = q.evaluate(WAY.replace('MATY', '0'), [[a, False, d, False] for l in (lying, bar, ['pirfhug', 'RK'], ['pirfchest', 'RP'], ['pirfpull', 'RB'], ['pirfsplits', 'RX'], ['pirfmermaid', 'RS']) for a in l for d in l if a != d]); r['bad'] = [x for x in r['bad'] if float(x.split(': ')[1].split(' px')[0]) > 8 or 'NaN' in x]; ok(f'{r["n"]} ways on the reformer without a jump', not r['bad'], r['bad']); print('     largest step per picture', round(r['most'], 1))
    r = q.evaluate("""ids => { const {Stage3} = __P3D, V = __GD.voice, h = document.createElement('div'); document.body.append(h); const st = new Stage3(h), bad = []; st.go('RL', 'rl', false, null, {jump:true}); for (const i of ids) for (const f of V[i].side ? [false, true] : [false]){ st.go(i, V[i].pos, f, null); let n = 0; while (st.moving && n++ < 400) st.tick(1/60); const o = st.shown.svg.style.opacity; if (st.moving || st.at.g.id !== i || st.at.flip !== f || (o && o !== '1') || h.querySelectorAll('.gfig:not(.off)').length !== 1 || /NaN/.test(st.shown.svg.innerHTML)) bad.push([i, f, o]); } h.remove(); return bad; }""", rf); ok('all of them one after the other, both sides: always one figure, never see-through', not r, r)

    # 4) choosing
    q = page(); pick(q, 'kurz'); n = q.locator('#guideSel .g-ex input:checked').count(); s1 = q.inner_text('#gSum'); ok('short choice', n == 6 and '6 Übungen' in s1, s1); q.click('#guideSel .g-len label:nth-child(3)'); s2 = q.inner_text('#gSum'); ok('more time per exercise, longer workout', int(s2.split('etwa ')[1].split()[0]) > int(s1.split('etwa ')[1].split()[0]), (s1, s2)); q.click('#guideSel .g-len label:nth-child(2)')
    q.click('#guideSel .g-quick [data-k=none]'); ok('nothing chosen: no start', q.locator('[data-act=gd-go]').is_disabled()); q.click('#guideSel .g-ex:has([data-id=piballtap])'); ok('names what is needed', 'Redondo-Ball' in q.inner_text('#gNeed'), q.inner_text('#gNeed')); q.click('.g-close'); ok('closes', not q.evaluate("document.querySelector('#guideSel').open"))
    q2 = page(data={'mytraining-aids-v1':{'off':['piring', 'picuff'], 'pil':'all'}}); pick(q2, 'all'); ok('equipment you do not have is left out', q2.locator('#guideSel .g-ex').count() == 31 - 5 and 'fehlen hier' in q2.inner_text('#guideSel'), q2.locator('#guideSel .g-ex').count())

    q2 = page(); pick(q2, 'kurz'); src(q2, 'reformer'); ok('reformer: its own exercises and choices', q2.locator('#guideSel .g-ex').count() == 16 and q2.locator('#guideSel .g-ex input:checked').count() == 12 and 'Reformer' in q2.inner_text('#gNeed'), q2.inner_text('#gNeed')); q2.click('#guideSel .g-quick [data-k=kurz]'); begin(q2); q2.wait_for_timeout(1500); ok('reformer: starts with the voice', now(q2)['how'] == 'datei'); until(q2, "s.k === 'work' && s.id === 'pirfelephant' && R.t > 5"); ok('reformer: the springs are shown', 'Federn: mittel' in q2.inner_text('.gd-kick'), q2.inner_text('.gd-kick')); until(q2, 'false'); q2.click('[data-act=gd-book]'); ok('reformer: entered', [i['id'] for i in ls(q2, 'mytraining-sessions-v1')[today]['+']['items']] == ['pirffoot', 'pirfbridge', 'pirffrog', 'pirfelephant', 'pirfchest', 'pirfmermaid'])
    q2.click('[data-act=gd-shut]'); q2.click('#guideCard [data-act=gd-open]'); ok('remembers place and choice for both', q2.locator('#guideSel .g-ex input:checked').count() == 6 and q2.is_checked('[name=gSrc][value=reformer]') and q2.evaluate("(document.querySelector('[name=gSrc][value=pilates]').click(), document.querySelectorAll('#guideSel .g-ex input:checked').length)") > 0)
    q2 = page(data={'mytraining-aids-v1':{'off':['pireformer'], 'pil':'all'}, 'mytraining-guide-v1':{'place':'reformer'}}); pick(q2, 'all'); ok('no reformer: only the mat', q2.locator('.g-place label').all_inner_texts() == ['Pilates', 'Mobility', 'Mein Plan'] and q2.locator('#guideSel .g-ex').count() == 31)

    # 4b) Mobility and the workouts of the plan
    names = lambda q: q.locator('#guideSel .g-plt').all_inner_texts(); ticked = lambda q: q.evaluate("[...document.querySelectorAll('#guideSel .g-ex input:checked')].map(c => c.dataset.id)"); DEF = {w['key']:[x['id'] for x in w['items']] for w in q.evaluate("JSON.parse(document.getElementById('plan-data').textContent)")['workouts']}
    q = page(); q.evaluate(go_js('mobility')); ok('card in the area Mobility', q.locator('#guideCardM').is_visible()); q.click('#guideCardM [data-act=gd-open]'); ok('mobility: its ten exercises, all ticked at first', q.is_checked('[name=gSrc][value=mobil]') and set(ticked(q)) == set(mob) and 'Kettlebell' in q.inner_text('#gNeed') and 'Resistance Band' in q.inner_text('#gNeed'), (ticked(q), q.inner_text('#gNeed')))
    q.click('#guideSel .g-quick [data-k=kurz]'); ok('mobility: short choice without equipment', ticked(q) == ['catcow', 'threadneedle', 'hipflexor', 'wgs'] and q.inner_text('#gNeed') == 'Du brauchst nur die Matte', q.inner_text('#gNeed')); src(q, 'pilates'); src(q, 'mobil'); ok('another source and back: a fresh choice', len(ticked(q)) == 10)
    src(q, 'plan'); ok('plan: the workouts with exercises that can be guided', [n.split('\n')[0] for n in names(q)] == ['Workout D: Mobility', 'Workout F: Pilates'] and 'Workout A, B, C und E fehlen hier' in q.inner_text('#guideSel'), names(q)); q.click('#guideSel .g-pl:has([value=F])'); f = ticked(q); q.click('#guideSel .g-pl:has([value=D])'); d = ticked(q)
    ok('plan: each workout brings its own exercises', set(f) == set(DEF['F']) and set(d) == set(DEF['D']) and q.locator('#guideSel .g-ex').count() == len(d), (f, d)); q.click('#guideSel .g-ex:has([data-id=pry])'); begin(q); until(q, "s.k === 'work' && s.id === 'catcow' && R.t > 5"); ok('mobility: runs with the voice', now(q)['id'] == 'catcow'); until(q, "s.k === 'work' && s.id === 'passthrough' && R.t > 2"); ok('mobility: the band is in the hands', q.evaluate("(() => { const s = document.querySelector('.gd-fig .gfig:not(.off)'); return !!s.querySelector('.band') && !s.classList.contains('bare'); })()"))
    until(q, 'false'); ok('mobility: belongs to workout D', 'Workout D' in q.inner_text('#gdBook') and q.locator('.gd-fin li').count() == len(d) - 1, q.inner_text('#gdBook')); q.click('[data-act=gd-book]'); S = ls(q, 'mytraining-sessions-v1')[today]['D']['items']; ok('mobility: entered, the one left out stays open', [i['id'] for i in S if not i['done']] == ['pry'] and len(S) == len(DEF['D']), S); q.click('[data-act=gd-shut]'); q.click('#guideCardM [data-act=gd-open]'); ok('opens with your plan again', q.is_checked('[name=gSrc][value=plan]') and q.is_checked('[name=gPlan][value=D]'))
    own = json.loads(q.evaluate("document.getElementById('plan-data').textContent")); it = lambda i: {'id':i, 'w':[], 'dose':'1 × 10'}; own['warm'] = [it('catcow'), it('halo')]; own['workouts'] = [{'key':'A', 'title':'Kraft und <b>Dehnen</b>', 'time':'', 'items':[it('swing'), it('wgs'), it('pihundred'), it('pirffoot')]}, {'key':'B', 'title':'', 'time':'', 'items':[it('swing')]}, {'key':'C', 'title':'Schlitten', 'time':'', 'items':[it('pirffoot'), it('pirfchest'), it('pisaw')]}]; own['week'] = ['C'] * 7; keepplan = {k:'1' for k in ('mytraining-mobility-v1', 'mytraining-plyo-v1', 'mytraining-pilates-v1')}
    q = page(data={'kb-homegym-plan-v1':own, **keepplan}); pick(q, None, 'plan'); ok('own plan: warm-up, mixed and reformer workouts', names(q) == ['Aufwärmen\n1 von 2 Übungen geführt', 'Workout A: Kraft und <b>Dehnen</b>\n2 von 4 Übungen geführt', 'Workout C: Schlitten\n2 von 3 Übungen geführt'] and 'Workout B fehlt hier' in q.inner_text('#guideSel'), names(q)); ok("own plan: today's workout comes first", ticked(q) == ['pirffoot', 'pirfchest'], ticked(q)); q.click('#guideSel .g-pl:has([value=A])'); ok('own plan: Pilates and Mobility in one workout', ticked(q) == ['pihundred', 'wgs'], ticked(q)); q.click('#guideSel .g-pl:has([value=warm])'); ok('own plan: the warm-up', ticked(q) == ['catcow'])
    own['warm'] = []; own['workouts'] = own['workouts'][1:2]; q = page(data={'kb-homegym-plan-v1':own, **keepplan}); pick(q, None, 'plan'); ok('nothing to guide in the plan: says what to do', 'steht noch keine Übung' in q.inner_text('#guideSel') and q.locator('[data-act=gd-go]').is_disabled() and q.locator('.g-plans').count() == 0)
    q = page(data={'mytraining-guide-v1':{'place':'reformer', 'ids':['pihundred', 'pirffoot', 'pirfchest'], 'len':'lang'}}); ok('the choice of the version before is kept', '2 Übungen auf dem Reformer' in q.locator('#guideCard .g-last').inner_text(), q.locator('#guideCard .g-last').inner_text()); q.evaluate(go_js('pilates')); q.click('#guideCard [data-act=gd-open]'); ok('… also in the sheet', ticked(q) == ['pirffoot', 'pirfchest'] and q.is_checked('[name=gLen][value=lang]'))

    # 4c) the four voices
    q = page(); q.click('[data-act=settings]'); ok('settings: four voices, the calm woman at first', q.locator('#voCard [name=sWho]').count() == 4 and q.is_checked('#voCard [value=rw]')); short = q.evaluate("__GD.course(['pihundred', 'pisaw'], 'mittel').total")
    q.click('#voCard .g-vo:nth-child(4) [data-act=gd-probe]'); q.wait_for_function("__GD.Snd.testing === 'em' && __GD.Snd.ctx.state === 'running'"); q.wait_for_timeout(500); ok('sample: plays, the button stops it', 'Stopp' in q.inner_text('#voCard .g-vo:nth-child(4) .tbtn') and q.is_checked('#voCard [value=rw]')); q.click('#voCard .g-vo:nth-child(2) [data-act=gd-probe]'); q.wait_for_timeout(500); ok('sample: another one takes over', q.evaluate('__GD.Snd.testing') == 'rm' and q.locator('#voCard .tbtn.on').count() == 1); q.click('#voCard .g-vo:nth-child(2) [data-act=gd-probe]'); ok('sample: stopped', q.evaluate('__GD.Snd.testing') is None and q.locator('#voCard .tbtn.on').count() == 0)
    q.click('#voCard .g-vo:nth-child(4) label'); ok('chosen voice is stored and changes the times', ls(q, 'mytraining-guide-v1')['who'] == 'em' and q.evaluate("__GD.course(['pihundred', 'pisaw'], 'mittel').total") < short); q.reload(); q.wait_for_function('!!window.__GD'); ask = []; q.on('request', lambda r: ask.append(r.url) if '.mp3' in r.url else None); pick(q, 'kurz'); ok('the sheet names the voice', 'Energischer Trainer' in q.inner_text('.g-wd summary')); begin(q); q.wait_for_timeout(1500); ok('the workout uses the files of this voice', now(q)['how'] == 'datei' and ask and all('/stimme/em/' in u for u in ask), ask[:3]); until(q, "s.k === 'prep' && s.n === 1 && R.t > 1.5"); ok('energetic words', 'Stark!' in q.inner_text('.gd-cap'), q.inner_text('.gd-cap')); q.click('[data-act=gd-quit]'); q.click('[data-act=gd-end]'); ok('closed again', not q.evaluate('!!__GD.run'))
    if q.locator('.gd-fin').count(): q.click('[data-act=gd-shut]')
    pick(q, None); q.click('.g-wd summary'); q.click('.g-wd .g-vo:nth-child(3) label'); ok('also in the sheet, both places agree', ls(q, 'mytraining-guide-v1')['who'] == 'ew' and 'Energische Trainerin' in q.inner_text('.g-wd summary') and q.is_checked('#voCard [value=ew]')); q.context.set_offline(True); q.click('.g-wd .g-vo:nth-child(1) [data-act=gd-probe]'); q.wait_for_timeout(600); ok('sample without a connection: says so', 'Internet' in q.inner_text('.g-wd .g-vomsg'), q.inner_text('.g-wd .g-vomsg'))


    # 5) running, with the real sound files
    q = page(); plan(q, 'F'); q.click('#guideSel .g-len label:nth-child(1)'); begin(q); q.wait_for_timeout(1700); ok('full screen, the voice comes from the files', q.evaluate("document.querySelector('#guide').open") and now(q)['how'] == 'datei' and q.evaluate('__GD.Snd.ctx.state') == 'running', now(q))
    a = q.evaluate('__GD.Snd.ctx.currentTime'); q.click('.gd-play'); q.wait_for_timeout(300); t = now(q); q.wait_for_timeout(500); ok('pause stops time and sound', now(q)['t'] == t['t'] and not t['on'] and q.evaluate('__GD.Snd.ctx.state') == 'suspended' and 'Pause' in q.inner_text('.gd-kick'), (t, now(q))); q.click('.gd-play'); q.wait_for_timeout(400); ok('goes on', now(q)['t'] > t['t'] and q.evaluate('__GD.Snd.ctx.state') == 'running')
    until(q, "s.k === 'work' && R.t > 3"); q.wait_for_timeout(700); t = now(q); ok('exercise runs with its own voice', t['id'] == 'pihundred' and t['how'] == 'datei', t)
    T = lambda q: [sum(int(x) * m for x, m in zip(q.evaluate(f"document.querySelector('.gd-t{k} b').textContent").split(':'), (60, 1))) for k in (1, 2)]; x = T(q); q.wait_for_timeout(2100); y = T(q); ok('both timers count down together', 1 <= x[0] - y[0] <= 3 and abs((x[0] - y[0]) - (x[1] - y[1])) <= 1 and x[1] > x[0], (x, y))
    q.click('[data-act=gd-next]'); t = now(q); ok('next: explanation of the second exercise, the first one does not count', t['k'] == 'prep' and t['id'] == 'pirollup' and t['done'] == [], t); q.click('[data-act=gd-back]'); ok('back: the exercise before', now(q)['id'] == 'pihundred', now(q))
    q.evaluate("0"); q.click('[data-act=gd-next]'); ok('next during the explanation starts the exercise at once', now(q)['k'] == 'work' and now(q)['id'] == 'pihundred'); q.keyboard.press('ArrowRight'); q.keyboard.press('ArrowLeft'); q.focus('.gd-play'); q.keyboard.press(' '); ok('keyboard', not now(q)['on']); q.keyboard.press(' ')
    q.click('[data-act=gd-mute]'); until(q, "s.k === 'work' && R.t > 4"); ok('sound off', now(q)['how'] == 'aus' and q.locator('.gd-cap').inner_text() != ''); q.click('[data-act=gd-mute]')
    q.click('[data-act=gd-quit]'); ok('asks before ending and waits', q.locator('.gd-ask').count() == 1 and not now(q)['on']); q.keyboard.press('Escape'); ok('escape goes on training', q.locator('.gd-ask').count() == 0 and now(q)['on'])
    q.evaluate("Object.defineProperty(document, 'hidden', {value:true, configurable:true}); document.dispatchEvent(new Event('visibilitychange'))"); ok('pauses when the phone is put away', not now(q)['on']); q.evaluate("delete document.hidden"); q.click('.gd-play')
    until(q, "s.id === 'picircle' && s.side === 1 && R.t > 13.5"); ok('the circle turns the other way', q.evaluate('__GD.run.stage.dir') == -1); until(q, "s.k === 'side'"); ok('second side: its own announcement', 'andere Bein' in q.evaluate("(__GD.tick(1.2), document.querySelector('.gd-cap').textContent)"))
    until(q, 'false'); q.wait_for_timeout(200); d = q.locator('.gd-fin li').count(); ok('finished: 14 exercises', d == 14 and 'Geschafft' in q.inner_text('.gd-fin'), d); ok('belongs to workout F', 'Workout F' in q.inner_text('#gdBook'), q.inner_text('#gdBook')); q.click('[data-act=gd-book]')
    L = ls(q, 'mytraining-log-v1'); S = ls(q, 'mytraining-sessions-v1')[today]['F']; ok('entered as workout F with all exercises', L[today] == 'F' and len(S['items']) == 14 and all(i['done'] and i['s'] == 1 for i in S['items']), (L, S)); q.click('[data-act=gd-shut]'); ok('counts as a guided workout for the awards', q.evaluate("!!__AW.test.AW.guide && !!__AW.test.measure().at.gd1")); ok('closed, the page works again', not q.evaluate("document.querySelector('#guide').open") and q.evaluate("document.querySelector('#guideCard').textContent").count('Beim letzten Mal') == 1)

    # 6) ended early, another choice on the same day
    pick(q, 'none'); [q.click(f'#guideSel .g-ex:has([data-id={i}])') for i in ('pihug', 'pibandrow', 'pisaw')]; begin(q); until(q, "s.k === 'work' && s.id === 'pisaw' && R.t > 1"); q.click('[data-act=gd-quit]'); q.click('[data-act=gd-end]'); ok('only what was done is listed', q.locator('.gd-fin li').all_inner_texts() == ['Rudern mit Band'], q.locator('.gd-fin li').all_inner_texts())
    q.click('[data-act=gd-book]'); L = ls(q, 'mytraining-log-v1'); S = ls(q, 'mytraining-sessions-v1')[today]; ok('counts as other training next to F', set(L[today]) == {'F', '+'} and [i['id'] for i in S['+']['items']] == ['pibandrow'], (L, S)); q.click('[data-act=gd-shut]')
    pick(q, 'none'); q.click('#guideSel .g-ex:has([data-id=pihug])'); begin(q); until(q, 'false'); q.click('[data-act=gd-book]'); S = ls(q, 'mytraining-sessions-v1')[today]; ok('a second one on the same day is added', [i['id'] for i in S['+']['items']] == ['pibandrow', 'pihug'] and len(S['F']['items']) == 14, S['+']); q.click('[data-act=gd-shut]')
    begin_empty = page(); pick(begin_empty, 'kurz'); begin(begin_empty); begin_empty.click('[data-act=gd-quit]'); begin_empty.click('[data-act=gd-end]'); ok('ended without a finished exercise: simply closed', not begin_empty.evaluate("document.querySelector('#guide').open") and not ls(begin_empty, 'mytraining-log-v1'))
    q.click('.tabbar a[data-tab=plan]'); ok('plan: button at Mobility and Pilates', q.locator('.gd-plan').count() == 2); q.click('.card[data-k=F] .gd-plan'); ok('start from the plan', q.locator('#guideSel .g-ex input:checked').count() == 14 and q.is_checked('[name=gPlan][value=F]'))

    # 7) offline: files that were used once stay, others are read by the device
    q = page(); q.evaluate('navigator.serviceWorker.ready.then(() => 1)'); q.wait_for_timeout(900); q.reload(); q.wait_for_function('!!window.__GD'); pick(q, 'kurz'); begin(q); q.wait_for_timeout(1500); K = q.evaluate("caches.open('mytraining-stimme').then(c => c.keys()).then(k => k.map(r => r.url.split('/stimme/').pop().split('.')[0]))"); ok('the voice of this workout is kept', set(x.split('/')[1] for x in K) == {'allgemein', 'pihundred', 'picircle', 'pibridge', 'pispine', 'piswan', 'pisidekick'}, K)
    q.context.set_offline(True); q.reload(); q.wait_for_function('!!window.__GD'); pick(q, 'kurz'); begin(q); q.wait_for_timeout(1700); ok('offline with the recorded voice', now(q)['how'] == 'datei', now(q)); q.evaluate("document.querySelector('[data-act=gd-quit]').click()"); q.click('[data-act=gd-end]'); pick(q, 'none'); q.click('#guideSel .g-ex:has([data-id=pihug])'); begin(q); until(q, "s.k === 'work' && R.t > 3"); ok('without a file the course goes on', now(q)['how'] in ('gerät', 'stumm') and q.locator('.gd-cap').inner_text() != '', now(q))

    # 8) layout: everything on the screen, texts fit, nothing covers anything
    LAY = """() => { const r = s => document.querySelector(s).getBoundingClientRect(), W = innerWidth, H = innerHeight, bad = [], c = document.querySelector('.gd-cap'), n = document.querySelector('.gd-name');
      for (const s of ['.gd-top', '.gd-fig', '.gd-name', '.gd-cap', '.gd-time', '.gd-ctl', '.gd-play']){ const q = r(s); if (q.left < -9 || q.top < -1 || q.right > W + 9 || q.bottom > H + 1) bad.push(s + ' outside'); }
      if (r('.gd-cap').bottom > r('.gd-t1 b').top + 1) bad.push('text over timer: ' + c.textContent.slice(0, 40)); if (r('.gd-time').bottom > r('.gd-ctl').top + 1) bad.push('timer over buttons'); if (r('.gd-fig').height < 120) bad.push('figure small ' + r('.gd-fig').height); if (r('.gd-t1 b').right > r('.gd-t2 b').left) bad.push('timers touch');
      if (n.scrollWidth > n.clientWidth + 1) bad.push('name ' + n.textContent); if (document.querySelector('.gd').scrollHeight > H + 1) bad.push('scrolls'); return bad; }"""
    for w, h, *more in ((390, 844), (340, 620), (375, 667), (820, 1180), (1180, 820), (844, 390), (667, 375), (1366, 1024), (1500, 900), (390, 844, 'reformer'), (340, 620, 'reformer'), (1180, 820, 'reformer'), (667, 375, 'reformer'), (390, 844, 'mobil'), (340, 620, 'mobil'), (820, 1180, 'mobil'), (667, 375, 'mobil')):
        kind = more[0] if more else ''; q = page(w, h, data={'mytraining-guide-v1':{'who':'ew' if kind == 'mobil' else 'rw'}}); pick(q, 'all', kind or 'pilates'); begin(q); bad = set(); y0 = set()
        while q.evaluate("(() => { const R = __GD.run; if (!R) return false; const i = R.i; let g = 0; while (__GD.run && R.i === i && R.cue < R.C.segs[i].cues.length && g++ < 5000) __GD.tick(.1); return !!__GD.run; })()"):
            bad |= set(q.evaluate(LAY)); y0.add(round(q.evaluate("document.querySelector('.gd-time').getBoundingClientRect().top")))
            q.evaluate("(() => { const R = __GD.run, i = R.i; let g = 0; while (__GD.run && __GD.run.i === i && g++ < 5000) __GD.tick(.1); })()")
        ok(f'{w} × {h}{kind and ", " + kind}: everything fits, the timers stay in place', not bad and len(y0) == 1, (sorted(bad)[:6], y0)); f = q.locator('.gd-fin'); ok(f'{w} × {h}: end', f.count() == 1 and q.evaluate("document.querySelector('.gd').scrollWidth <= innerWidth"))
        q.context.close()
    ok('no script errors', not er, er[:4]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(1 if errors else 0)
