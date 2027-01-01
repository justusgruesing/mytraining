"""Checks giving a training from the calendar to somebody else: to a friend, into another profile on the same device and as a file. What comes
along and what stays, the same workout in the other plan, days that are taken already, cardio, several devices, an older version of the app,
damaged files and the layout.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  npx wrangler dev --config cloudflare/wrangler.jsonc --local --port 8787 --var "ORIGINS:http://localhost:8765" &
  python3 tools/test_share.py
"""
import datetime, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'test_friends.py'), encoding='utf8').read().split('with sync_playwright() as p:')[0])      # ok(), Dev and the other helpers

T = today.isoformat(); Y = day(1); SEEN = {'mytraining-tour-v1':'1'}; LOG, SESS, CARD, PLAN, PROFS = 'mytraining-log-v1', 'mytraining-sessions-v1', 'mytraining-kardio-v1', 'kb-homegym-plan-v1', 'mytraining-profiles-v1'
item = lambda i, s=3, r=10, kg=(), **k: {'id':i, 's':s, 'r':r, 'kg':list(kg), 'done':True, **k}
OWN = [item('goblet', 4, 10, [24], add=True), item('swing', 5, 15, [24], add=True), item('pushup', 3, 12, add=True), item('sideplank', 3, 40, add=True, done=False)]
other = lambda d=T, items=OWN: {LOG:{d:'+'}, SESS:{d:{'+':{'warm':None, 'items':items}}}}
def sheet(a, k='+', d=T, i=None):
    a.tab('kalender')
    if a.p.locator('#daySheet[open]').count(): a.p.click('#daySheet [data-act=day-close]')
    if not a.p.locator(f'.cd[data-date="{d}"]').count(): a.p.click('[data-act=cal-prev]')
    a.p.click(f'.cd[data-date="{d}"]'); a.p.click(f'#daySheet [data-act=tr-open][data-k="{k}"]' + (f'[data-i="{i}"]' if i is not None else ''))
def give(a, **k): sheet(a, **k); a.p.click('#profSheet [data-act=tr-give]')
def done_(a): a.p.click('#profSheet [data-act=prof-close]'); a.p.click('#daySheet [data-act=day-close]')
text = lambda a: a.p.inner_text('#profSheet').replace('\u00a0', ' ')
def pass_on(a, c): a.visit(); c.visit()

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); devs = []
    def dev(name, data=None, **k): d = Dev(b, name, {**SEEN, **(data or {})}, **k); devs.append(d); return d

    # 1) other training to a friend
    A = dev('Justus', {**other(), 'kb-homegym-plan-v1':None}); B = dev('Lisa'); c = A.invite('Justus'); A.close(); B.accept(c, 'Lisa'); A.visit(); B.visit(); A.visit()
    sheet(A); t = text(A); ok('the sheet names the training, its day and the friend', 'Sonstiges Training' in t and '3 Übungen' in t and 'Lisa' in t and 'Meine Gewichte mitgeben' in t and A.p.is_checked('[name=trF]') and not A.p.is_checked('#trKg'), t); A.p.uncheck('[name=trF]'); A.p.click('[data-act=tr-give]'); ok('nobody chosen: says so', 'Wähl aus' in A.err()); A.p.check('[name=trF]'); A.p.click('[data-act=tr-give]'); ok('given', 'Training geteilt' in text(A) and 'Lisa sieht es' in text(A), text(A)); done_(A); A.visit()
    o = next(iter(A.fr().values()))['out']; ok('on its way: no weights, no plan', len(o) == 1 and 'plan' not in o[0] and all(not x['kg'] for x in o[0]['t']['items']) and 'w' not in o[0]['t'], o); A.tab('freunde'); ok('the board says that it waits', 'dein Training wartet' in A.p.inner_text('#frCard .fb'))
    raw = [x for x in A.sent if x[0] == 'PUT'][-1][2] or ''; ok('the server only sees a sealed parcel', 'goblet' not in raw and 'swing' not in raw and len(raw) > 50)
    B.visit(); B.tab('plan'); ok('the friend is told', 'Justus hat dir ein Training vom' in B.p.inner_text('#frNote')); ok('nothing is entered without a yes', not B.ls(LOG)); B.p.click('#frNote [data-act=fr-later]'); ok('later: the note goes, the board keeps it', not B.p.locator('#frNote .frnote').count()); B.tab('freunde'); B.p.click('#frCard [data-act=fr-plan]'); t = text(B)
    ok('the preview: exercises that were done, with my own weights', 'Training von Justus' in t and '4 × 10' in t and '16 kg' in t and '5 × 15' in t and 'Seitstütz' not in t and 'deine eigenen Gewichte' in t and not B.p.locator('[name=trHow]').count(), t); B.p.click('[data-act=tr-ok]'); B.p.wait_for_timeout(150); s = B.ls(SESS)[T]['+']
    ok('entered: exercises, sets, repetitions', B.ls(LOG) == {T:'+'} and [(x['id'], x['s'], x['r'], x['kg'], x['done']) for x in s['items']] == [('goblet', 4, 10, [16], True), ('swing', 5, 15, [24], True), ('pushup', 3, 12, [], True)] and not any('add' in x for x in s['items']), s); ok('the day opens, to change something', B.p.locator('#daySheet[open]').count() == 1 and B.p.evaluate('location.hash') == '#kalender' and not B.p.locator('#profSheet[open]').count())
    B.p.click('#daySheet [data-act=day-close]'); pass_on(B, A); A.tab('freunde'); ok('the answer arrives', 'hat dein Training übernommen' in A.p.inner_text('#frCard .fb') and not next(iter(A.fr().values()))['out'], A.p.inner_text('#frCard .fb')); ok('mine is untouched', [x['kg'] for x in A.ls(SESS)[T]['+']['items']] == [[24], [24], [], []])
    B.load(); ok('kept after a restart, not offered again', B.ls(LOG) == {T:'+'} and not B.p.locator('#frNote .frnote').count())

    # 2) with weights, on a day that is taken; declining
    sheet(A); A.p.check('#trKg'); A.p.click('[data-act=tr-give]'); done_(A); pass_on(A, B); B.p.click('#frNote [data-act=fr-plan]'); t = text(B); ok('a taken day: asks what to do; the weights came along', 'steht schon ein sonstiges Training' in t and '24 kg' in t and 'eigenen Gewichte' not in t and B.p.is_checked('[name=trHow][value=add]'), t); B.p.click('[data-act=tr-ok]'); ok('adding keeps what is there', B.ls(SESS)[T]['+'] == s, B.ls(SESS)[T]); B.p.click('#daySheet [data-act=day-close]'); pass_on(B, A)
    sheet(A); A.p.check('#trKg'); A.p.click('[data-act=tr-give]'); done_(A); pass_on(A, B); B.p.click('#frNote [data-act=fr-plan]'); B.p.check('[name=trHow][value=swap]'); B.p.click('[data-act=tr-ok]'); ok('replacing takes the one that came', [x['kg'] for x in B.ls(SESS)[T]['+']['items']] == [[24], [24], []], B.ls(SESS)[T]); B.p.click('#daySheet [data-act=day-close]'); pass_on(B, A)
    give(A); done_(A); pass_on(A, B); before = B.me(); B.p.click('#frNote [data-act=fr-plan]'); B.p.click('#profSheet [data-act=fr-no]'); pass_on(B, A); A.tab('freunde'); ok('declined: nothing changes, and I am told', B.me() == before and 'hat dein Training abgelehnt' in A.p.inner_text('#frCard .fb'))

    # 3) a workout of the plan: the same one there or not; cardio; a plan and a training at the same time
    A.mark(Y, 'A'); A.tab('kalender'); give(A, k='A', d=Y); done_(A); pass_on(A, B); B.p.click('#frNote [data-act=fr-plan]'); t = text(B); ok('the same workout in both plans: entered as this one', 'Workout A: Hüfte und Drücken' in t, t); B.p.click('[data-act=tr-ok]'); ok('with its letter and name', B.ls(LOG).get(Y) == 'A' and B.ls(SESS)[Y]['A']['n'] == 'Hüfte und Drücken' and len(B.ls(SESS)[Y]['A']['items']) == 8, B.ls(SESS).get(Y)); B.p.click('#daySheet [data-act=day-close]'); pass_on(B, A)
    std = B.p.evaluate("JSON.parse(document.getElementById('plan-data').textContent)"); mine = {**std, 'workouts':[{**w, 'title':'Beine' if w['key'] == 'A' else w['title']} for w in std['workouts']]}; B.p.evaluate("([k, v, l, s]) => { localStorage.setItem(k, JSON.stringify(v)); localStorage.removeItem(l); localStorage.removeItem(s); }", [PLAN, mine, LOG, SESS]); B.load()
    give(A, k='A', d=Y); done_(A); pass_on(A, B); B.p.click('#frNote [data-act=fr-plan]'); B.p.click('[data-act=tr-ok]'); ok('another workout under this letter: entered as other training, with the title', B.ls(LOG) == {Y:'+'} and B.ls(SESS)[Y]['+']['n'] == 'Hüfte und Drücken' and 'Hüfte und Drücken' in B.p.inner_text('#daySheet .lg-head h4'), (B.ls(LOG), B.ls(SESS))); B.p.click('#daySheet [data-act=day-close]'); ok('also for a screen reader in the calendar', 'Hüfte und Drücken' in B.p.get_attribute(f'.cd[data-date="{Y}"]', 'aria-label') if B.p.locator(f'.cd[data-date="{Y}"]').count() else True); B.load(); ok('the title stays after a restart', B.ls(SESS)[Y]['+'].get('n') == 'Hüfte und Drücken'); pass_on(B, A)
    A.p.evaluate("([k, v]) => localStorage.setItem(k, JSON.stringify(v))", [CARD, {T:[{'s':'run', 'min':30, 'km':5, 'bpm':150, 'e':2}]}]); A.load(); sheet(A, k='K', i=0); t = text(A); ok('cardio: what concerns only me stays here, and it says so', 'Laufen' in t and 'Puls und Anstrengung bleiben bei dir' in t and not A.p.locator('#trKg').count(), t); A.p.click('[data-act=tr-give]'); done_(A)
    A.tab('plan'); A.p.click('#planTools [data-act=share]'); A.p.click('#profSheet [data-act=fr-give]'); A.p.click('#profSheet [data-act=prof-close]'); ok('a plan and a training travel together', len(next(iter(A.fr().values()))['out']) == 2); pass_on(A, B); ok('first the plan, then the training', 'Trainingsplan' in B.p.inner_text('#frNote') or 'Training vom' in B.p.inner_text('#frNote')); n = B.p.evaluate("Object.values(__FR.state.C)[0].doc.out.map(o => o.t ? 't' : 'p').sort().join()"); ok('both arrive', n == 'p,t', n)
    B.tab('plan'); 
    for _ in range(2):
        B.p.click('#frNote [data-act=fr-plan]')
        if B.p.locator('#profSheet [data-act=tr-ok]').count(): B.p.click('[data-act=tr-ok]'); ok('cardio entered without pulse and effort', B.ls(CARD) == {T:[{'s':'run', 'min':30, 'km':5}]}, B.ls(CARD)); B.p.click('#daySheet [data-act=day-close]')
        else: B.p.click('#profSheet [data-act=fr-no]')
    give(A, k='K', i=0); done_(A); pass_on(B, A); pass_on(A, B); B.p.click('#frNote [data-act=fr-plan]'); ok('the same sport on this day: asks', 'steht schon Laufen' in text(B)); B.p.click('[data-act=tr-ok]'); ok('as a second one', len(B.ls(CARD)[T]) == 2); B.p.click('#daySheet [data-act=day-close]'); pass_on(B, A)

    # 4) offline; a friend with an older version
    A.c.set_offline(True); give(A); ok('offline: says that it follows', 'offline' in text(A)); done_(A); A.c.set_offline(False); pass_on(A, B); ok('and it does', B.p.locator('#frNote [data-act=fr-plan]').count() == 1); B.p.click('#frNote [data-act=fr-plan]'); B.p.click('#profSheet [data-act=prof-close]')

    V47 = 'e381c2a'      # the last version that cannot give trainings
    try: open(out('v47.html'), 'w', encoding='utf-8').write(subprocess.run(['git', 'show', V47 + ':index.html'], capture_output=True, check=True, text=True).stdout); old = True
    except Exception: old = False; print('     (older version left out: no git history here)')
    if old:
        C = dev('Kai', old='tools/out/v47.html'); c = A.invite(); A.close(); C.accept(c, 'Kai'); A.visit(); C.visit(); A.visit(); sheet(A); ok('two friends: none is ticked beforehand', A.p.locator('[name=trF]').count() == 2 and not A.p.locator('[name=trF]:checked').count()); A.p.locator('label.opt', has_text='Kai').locator('input').check(); A.p.click('[data-act=tr-give]'); done_(A); pass_on(A, C); C.visit(); A.visit(); e = next(v for v in A.fr().values() if v['n'] == 'Kai')
        ok('a friend with the version before: nothing breaks, it goes on waiting', not C.er and not C.p.locator('#frNote [data-act=fr-plan]').count() and len(e['out']) == 1, (C.er, e))
        C.p.goto(URL); C.ready(); C.visit(); ok('after the update it is there', C.p.locator('#frNote [data-act=fr-plan]').count() == 1); C.p.click('#frNote [data-act=fr-plan]'); C.p.click('[data-act=tr-ok]'); C.p.click('#daySheet [data-act=day-close]'); pass_on(C, A); ok('and can be answered', C.ls(LOG) == {T:'+'} and not next(v for v in A.fr().values() if v['n'] == 'Kai')['out'])

    # 5) another profile on this device
    prof = {PROFS:{'cur':'p1', 'list':[{'id':'p1', 'name':'Justus', 'c':0}, {'id':'pmia111', 'name':'Mia', 'c':3}, {'id':'pview11', 'name':'Ole', 'c':4, 'view':True}]}}; flags = {f'mytraining-{x}-v1@pmia111':1 for x in ('mobility', 'plyo', 'pilates', 'hiit')}; M = dev('Familie', {**other(), **prof, **flags, PLAN + '@pmia111':{**std, 'weights':{'goblet':[8]}}}, server=False)
    key = lambda k: M.ls(k + '@pmia111'); sheet(M); t = text(M); ok('profiles on this device to choose from, not the ones for looking only', 'Mia' in t and 'wird sofort eingetragen' in t and 'Ole' not in t and M.p.locator('[name=trF]').count() == 0, t); M.p.click('[data-act=tr-give]'); ok('entered at once', 'Im Kalender von Mia eingetragen' in text(M) and key(LOG) == {T:'+'} and [x['kg'] for x in key(SESS)[T]['+']['items']] == [[8], [24], []], (text(M), key(SESS))); done_(M); ok('my own calendar stays as it was', len(M.ls(SESS)[T]['+']['items']) == 4)
    M.p.evaluate("([k, v]) => localStorage.setItem(k, JSON.stringify(v))", [SESS + '@pmia111', {T:{'+':{'warm':None, 'items':[item('goblet', 2, 5, [8])]}}}]); give(M); ok('a taken day there: only what is missing', 'ergänzt' in text(M) and [(x['id'], x['s']) for x in key(SESS)[T]['+']['items']] == [('goblet', 2), ('swing', 5), ('pushup', 3)], key(SESS)); done_(M)
    M.p.evaluate("([k, v]) => localStorage.setItem(k, JSON.stringify(v))", [CARD, {T:[{'s':'beach', 'min':60, 'set':3}]}]); M.load(); give(M, k='K', i=0); ok('cardio as well', key(CARD) == {T:[{'s':'beach', 'min':60, 'set':3}]}, key(CARD)); done_(M); give(M, k='K', i=0); ok('not twice', len(key(CARD)[T]) == 1 and 'nichts geändert' in text(M), text(M)); done_(M)
    M.p.evaluate("() => { const o = Storage.prototype.setItem; Storage.prototype.setItem = function(k, v){ if (k.endsWith('@pmia111')) throw new Error('full'); return o.call(this, k, v); }; }"); was = (key(LOG), key(SESS)); give(M); ok('storage full: nothing changes, and it says so', 'voll' in text(M) and (key(LOG), key(SESS)) == was, text(M)); M.load()
    M.p.click('#who [data-act=prof-menu]'); M.p.click('#profSheet [data-act=prof-go][data-id=pmia111]'); M.p.wait_for_function("window.__FR && JSON.parse(localStorage.getItem('mytraining-profiles-v1')).cur === 'pmia111'"); M.tab('kalender'); M.p.click('.cd.today'); ok('there it stands in the calendar', 'Kettlebell Swing' in M.p.inner_text('#daySheet'))
    # a profile that is shared with another device of this person: the training travels on
    S1 = dev('iPad'); S1.p.evaluate('__SYNC.act("sync-new", document.createElement("button"))'); S1.p.wait_for_selector('#profSheet .scode'); code = S1.p.get_attribute('.scode', 'data-code'); S1.close(); S1.idle(); S2 = dev('Familie 2', {**other(), **prof, **flags, 'mytraining-sync-v1@pmia111':{'code':code, 'rev':0, 't':{}, 'h':{}, 'dirty':False, 'last':0, 'fresh':True}}); give(S2); ok('with the sync on as well', 'Im Kalender von Mia' in text(S2), text(S2)); done_(S2)
    S2.p.click('#who [data-act=prof-menu]'); S2.p.click('#profSheet [data-act=prof-go][data-id=pmia111]'); S2.p.wait_for_function("window.__FR && JSON.parse(localStorage.getItem('mytraining-profiles-v1')).cur === 'pmia111'"); S2.idle(); S2.sync(); S1.sync(); ok('and arrives on her own device', (S1.ls(LOG) or {}).get(T) == '+' and len(S1.ls(SESS)[T]['+']['items']) == 3, (S1.ls(LOG), S2.p.evaluate('__SYNC.state.state')))

    # 6) as a file
    F = dev('allein', other(), server=False); sheet(F); t = text(F); ok('nobody to choose from: a file, with a hint how it is opened', 'Datei öffnen' in t and not F.p.locator('[data-act=tr-give]').count(), t)
    with F.p.expect_download() as dl: F.p.click('#profSheet [data-act=tr-file]')
    path = dl.value.path(); j = json.load(open(path)); ok('the file holds this training and nothing else', dl.value.suggested_filename == f'mytraining-training-{T}.json' and j['kind'] == 'training' and j['training']['d'] == T and set(j) == {'app', 'v', 'kind', 'from', 'exported', 'training'} and all(not x['kg'] for x in j['training']['items']), j)
    G = dev('anderes', server=False); G.tab('kalender'); G.p.set_input_files('#dataFile', path); G.p.wait_for_selector('#profSheet [data-act=tr-ok]'); ok('opened: a preview, without declining', 'Abbrechen' in text(G) and not G.p.locator('[data-act=fr-no]').count()); G.p.click('[data-act=tr-ok]'); ok('entered from the file', G.ls(LOG) == {T:'+'} and len(G.ls(SESS)[T]['+']['items']) == 3); G.p.click('#daySheet [data-act=day-close]')
    def load(t):
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f: json.dump({'app':'mytraining', 'kind':'training', 'from':'<img src=x onerror=alert(1)>', 'training':t}, f)
        G.p.set_input_files('#dataFile', f.name); G.p.wait_for_timeout(250); return G.p.locator('#profSheet[open]').count()
    bad = [load(t) for t in (None, {}, {'d':'2027-02-31', 'items':[item('swing')]}, {'d':T, 'items':[item('gibtsnicht')]}, {'d':T, 'c':{'s':'nix'}}, {'d':'x', 'c':{'s':'run'}}, [1])]; ok('damaged files are refused', not any(bad), bad); was = G.me(); x = load({'d':Y, 'k':'§', 'n':'<b>x</b>' * 60, 'items':[item('swing')] * 90}); ok('strange values are tidied up, names stay text', x == 1 and G.p.locator('#profSheet li').count() == 40 and not G.p.locator('#profSheet img, #profSheet .tr-h b b').count() and G.me() == was); G.p.click('#profSheet [data-act=prof-close]')

    # 7) layout
    long = [item(i, 4, 12, [24]) for i in ('goblet', 'swing', 'pushup', 'row', 'rdl', 'press', 'halo', 'clean', 'snatch', 'tgu', 'facepull', 'deadbug', 'sideplank', 'hipthrust')]
    for w, h in ((320, 568), (390, 844), (844, 390), (820, 1180), (1180, 820)):
        L = dev('Breite', {**other(items=long), **prof}, server=False); L.p.set_viewport_size({'width':w, 'height':h}); wide = lambda q='#profSheet': L.p.evaluate("q => { const d = document.querySelector(q), f = d.querySelector('.sh-foot').getBoundingClientRect(), r = d.getBoundingClientRect(); return [d.scrollWidth - d.clientWidth, f.bottom <= r.bottom + 1 && f.top >= r.top, [...d.querySelectorAll('button')].filter(b => b.offsetHeight && b.offsetHeight < 32).length]; }", q); sheet(L); a = wide(); L.p.click('#profSheet [data-act=prof-close]'); d = wide('#daySheet'); L.p.click('#daySheet [data-act=day-close]')
        L.p.evaluate("t => __TR.sheet({name:'Justus', t:__TR.clean(t)})", {'d':T, 'k':'+', 'items':long}); c = wide(); ok(f'{w} × {h}: nothing sticks out, the buttons can be reached', a == c == d == [0, True, 0], (a, c, d))
    ok('no script errors', not any(x.er for x in devs), [x.er for x in devs if x.er]); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(1 if errors else 0)
