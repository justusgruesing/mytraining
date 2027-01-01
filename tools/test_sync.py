"""Checks the sync with several simulated devices against a locally running storage (cloudflare/worker.js).

  python3 -m http.server 8765 --bind 127.0.0.1 &
  npx wrangler dev --config cloudflare/wrangler.jsonc --local --port 8787 --var "ORIGINS:http://localhost:8765" &
  python3 tools/test_sync.py
"""
import base64, datetime, json, sys
from common import CALM, go_js, URL, launch_args, out, OPEN_ALL
from playwright.sync_api import sync_playwright

SERVER = 'http://localhost:8787'; errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)
today = datetime.date.today(); day = lambda n: str(today - datetime.timedelta(days=n))
SESS = lambda kg: {'A':{'warm':True, 'items':[{'id':'goblet', 's':4, 'r':10, 'kg':[kg], 'done':True}]}}

class Dev:
    """one device: its own browser storage"""
    def __init__(self, b, name, data=None, server=True):
        self.c = b.new_context(viewport={'width':390, 'height':800}, has_touch=True, is_mobile=True); self.c.add_init_script(CALM); self.name = name; self.p = self.c.new_page(); self.er = []; self.sent = []
        self.p.on('pageerror', lambda e: self.er.append(str(e))); self.p.on('request', lambda r: self.sent.append((r.method, r.url, r.post_data)) if r.url.startswith(SERVER) else None)
        self.p.goto(URL); self.p.evaluate('d => { for (const k in d) localStorage.setItem(k, typeof d[k] === "string" ? d[k] : JSON.stringify(d[k])); }', {**(data or {}), **({'mytraining-sync-url':SERVER} if server else {})}); self.load()
    def load(self): self.p.reload(); self.ready()
    def ready(self): self.p.wait_for_function('window.__SYNC'); self.idle()
    def idle(self): self.p.wait_for_function('!__SYNC.state.busy'); self.p.wait_for_timeout(60)
    def tab(self, t): self.p.evaluate(go_js(t))
    def ls(self, k): return self.p.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k)
    def pk(self, k):
        P = self.ls('mytraining-profiles-v1'); cur = P['cur'] if P else 'p1'; return k if cur == 'p1' else f'{k}@{cur}'
    def log(self): return self.ls(self.pk('mytraining-log-v1')) or {}
    def sess(self): return self.ls(self.pk('mytraining-sessions-v1')) or {}
    def plan(self): return self.ls(self.pk('kb-homegym-plan-v1'))
    def sync(self): self.p.evaluate('__SYNC.run()'); self.idle(); return self.p.evaluate('__SYNC.state.state')
    def mark(self, d, k):
        self.tab('kalender'); self.p.click(f'.cd[data-date="{d}"]'); self.p.click(f'#daySheet .sh-opt[data-k="{k}"]'); self.p.click('#daySheet [data-act=day-close]'); self.p.wait_for_timeout(260)
    def shown(self, d): return 'done' in (self.p.get_attribute(f'.cd[data-date="{d}"]', 'class') or '')
    def join(self, code, to='here'):
        self.tab('einstellungen'); self.p.click('[data-act=sync-join]'); self.p.fill('#syIn', code)
        if self.p.locator(f'[name=syTo][value={to}]').count(): self.p.check(f'[name=syTo][value={to}]')
        self.p.click('[data-act=sync-do]')

# all test days have to be in the month that is shown, otherwise the calendar has to be turned first
D = [d for d in (day(i) for i in range(12)) if d[:7] == str(today)[:7]]
if len(D) < 6: D = [str(today.replace(day=1) + datetime.timedelta(days=i)) for i in range(6)]
future = [d for d in D if d > str(today)]

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args())
    # 0) without an address there is nothing to see and nothing is sent
    z = Dev(b, 'none', server=False); z.tab('einstellungen'); ok('without server: card hidden, nothing sent', not z.p.is_visible('#syncCard') and not z.sent); z.c.close()
    if future: print('note: too early in the month, days are partly in the future; run again later'); sys.exit(0)

    # the tour explains the sync as soon as there is a storage
    z = Dev(b, 'tour'); z.tab('einstellungen'); ok('with server: card is shown, still nothing sent', z.p.is_visible('#syncCard') and not z.sent); z.tab('infos'); z.p.click('#tourParts [data-p=einstellungen]'); T = []
    for _ in range(9):
        if not z.p.locator('#tourTitle').count(): break
        T.append(z.p.inner_text('#tourTitle')); z.p.keyboard.press('ArrowRight'); z.p.wait_for_timeout(350)
    ok('tour shows the sync', 'Auf mehreren Geräten' in T, T); z.c.close()

    # 1) code: form, typing errors, two kinds
    a = Dev(b, 'iPhone', {'mytraining-log-v1':{D[1]:'A', D[3]:'B'}, 'mytraining-sessions-v1':{D[1]:SESS(16)}})
    r = a.p.evaluate("""async () => { const T = __SYNC.test, s = crypto.getRandomValues(new Uint8Array(13)), c = await T.toCode(1, s), k = await T.keysOfCode(c), v = await T.keysOfCode(k.look);
      const back = await T.fromCode(' ' + c.toLowerCase().replace(/-/g, ' ').replace(/0/g, 'o').replace(/1/g, 'l') + ' '); let bad = 0, n = 0;
      const t = c.replace(/-/g, ''), A = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'; for (let i = 0; i < 24; i++) for (const x of 'A7Z') if (x !== t[i]){ n++; if (await T.fromCode(t.slice(0, i) + x + t.slice(i + 1))) bad++; }
      const p = await T.seal(k, {v:1, u:{plan:{t:1, v:null}}}); let foreign = 'opened'; const o = await T.keysOfCode(await T.toCode(1, crypto.getRandomValues(new Uint8Array(13)))); try { await T.open(o, p); } catch(e){ foreign = e.kind; }
      return {form:/^([0-9A-Z]{4}-){5}[0-9A-Z]{4}$/.test(c), back:!!back && back.kind === 1 && back.secret.join() === s.join(), bad, n, sameRoom:k.id === v.id, noWrite:v.write === null && v.kind === 2, reads:JSON.stringify(await T.open(v, p)), foreign}; }""")
    ok('code has 6 groups and survives sloppy typing', r['form'] and r['back'], r); ok('one wrong character is noticed', r['bad'] == 0, r); ok('look code: same place, can open, cannot write', r['sameRoom'] and r['noWrite'] and '"plan"' in r['reads'], r); ok('another code cannot open the parcel', r['foreign'] == 'bad', r)

    # 2) create on the phone, join on the tablet which already has a day of its own
    a.tab('einstellungen'); a.p.click('[data-act=sync-new]'); a.p.wait_for_selector('.scode'); code = a.p.get_attribute('.scode', 'data-code'); a.p.click('[data-act=prof-close]'); a.idle()
    ok('data on the phone unchanged by switching on', a.log() == {D[1]:'A', D[3]:'B'} and a.sess() == {D[1]:SESS(16)})
    body = next(x[2] for x in a.sent if x[0] == 'PUT'); raw = base64.b64decode(body); ok('server only gets sealed data', b'goblet' not in raw and D[1].encode() not in raw and code.replace('-', '').encode() not in raw and all(code[:4] not in x[1] for x in a.sent))
    t = Dev(b, 'iPad', {'mytraining-log-v1':{D[0]:'C'}, 'mytraining-bells-v1':[12, 20]}); t.tab('einstellungen'); t.p.click('[data-act=sync-join]'); t.p.fill('#syIn', code[:-1] + ('A' if code[-1] != 'A' else 'B')); t.p.click('[data-act=sync-do]'); t.p.wait_for_timeout(300); ok('wrong code: clear message, nothing happens', 'stimmt so nicht' in t.p.inner_text('.pr-err') and t.log() == {D[0]:'C'}); t.p.click('[data-act=prof-close]')
    t.join(code.lower().replace('-', ' ')); t.p.wait_for_function("!document.querySelector('#profSheet').open"); t.idle()
    ok('calendars are joined', t.log() == {D[0]:'C', D[1]:'A', D[3]:'B'} and t.sess() == {D[1]:SESS(16)}, t.log()); ok('bells of the code win', (t.ls('mytraining-bells-v1') or [8, 16, 24]) == (a.ls('mytraining-bells-v1') or [8, 16, 24]), t.ls('mytraining-bells-v1'))
    a.sync(); a.tab('kalender'); ok('phone gets the day of the tablet and shows it at once', a.log() == t.log() and a.shown(D[0]), a.log())

    # 3) both directions, by itself after a change
    a.mark(D[2], 'B'); a.p.wait_for_function("!__SYNC.state.S.dirty && !__SYNC.state.busy", timeout=9000); t.sync(); ok('new day travels by itself', t.log().get(D[2]) == 'B')
    t.tab('kalender'); t.p.click(f'.cd[data-date="{D[2]}"]'); t.p.click('#daySheet .sh-opt.on'); t.p.click('#daySheet [data-act=day-close]'); t.p.wait_for_timeout(300); ok('day deleted on the tablet', D[2] not in t.log(), t.log()); t.sync(); a.sync(); ok('deleting travels too', D[2] not in a.log(), a.log()); t.sync(); ok('and the day does not come back', D[2] not in t.log())
    a.tab('uebungen'); a.p.click('#ex-goblet .wbtn[data-kg="24"]'); a.p.wait_for_timeout(300); a.sync(); t.sync(); t.tab('uebungen'); ok('weights travel and are shown', (t.plan() or {}).get('weights', {}).get('goblet') and t.p.get_attribute('#ex-goblet .wbtn[data-kg="24"]', 'aria-pressed') == 'true', t.plan() and t.plan().get('weights'))
    t.tab('plan'); t.p.evaluate(OPEN_ALL); t.p.click('[data-act=edit]'); t.p.fill('[data-act=title][data-wi="0"]', 'Vom iPad'); t.p.click('[data-act=edit]'); t.p.wait_for_timeout(300); t.sync(); a.sync(); ok('plan travels', a.plan()['workouts'][0]['title'] == 'Vom iPad')
    # single weeks planned ahead: every day travels on its own, taking back as well
    WK = 'mytraining-wochen-v1'; mon = today - datetime.timedelta(today.weekday()); ahd = lambda n: str(mon + datetime.timedelta(14 + n)); put = lambda d, f: (d.p.evaluate("([d, L]) => { const t = document.createElement('button'); t.dataset.act = 'wp-open'; t.dataset.d = d; document.body.append(t); t.click(); t.remove(); for (const k of L) document.querySelector(`#weekSheet li.open [data-k=\"${k}\"]`).click(); document.querySelector('#weekSheet .sh-foot [data-wp=done]').click(); }", f), d.p.wait_for_timeout(260))
    put(t, [ahd(1), ['D', 'beach']]); t.sync(); a.sync(); ok('a planned day travels', a.ls(WK) == {ahd(1):['D', 'beach']} and a.p.evaluate('d => __WK.planOn(d)', ahd(1)) == ['D', 'beach'], a.ls(WK)); put(a, [ahd(3), ['run']]); put(t, [ahd(4), ['C']]); a.sync(); t.sync(); a.sync(); ok('planned on two devices: joined day by day', a.ls(WK) == t.ls(WK) == {ahd(1):['D', 'beach'], ahd(3):['run'], ahd(4):[]}, (a.ls(WK), t.ls(WK)))
    a.tab('kalender'); put(a, [ahd(1), ['D', 'beach']]); a.p.click('[data-act=cal-today]'); a.sync(); t.sync(); ok('back to the rhythm travels too', ahd(1) not in t.ls(WK) and t.p.evaluate('d => __WK.planOn(d)', ahd(1)) == [], t.ls(WK))
    t.tab('infos'); t.p.click('#bellSet [data-kg="12"]'); t.p.wait_for_timeout(300); t.sync(); a.sync(); ok('bells travel, plan stays', 12 in a.ls('mytraining-bells-v1') and a.plan()['workouts'][0]['title'] == 'Vom iPad', a.ls('mytraining-bells-v1'))

    # small equipment, and the Pilates workout which must neither get lost nor come twice
    seen = lambda d: d.p.evaluate('Object.keys(__AW.test.AW.seen).sort()'); ok('awards: both devices know what was celebrated', seen(a) == seen(t) and len(seen(a)) > 0, (seen(a), seen(t))); a.p.evaluate('__AW.guided()'); t.tab('statistik'); t.p.click('.hc-fig'); t.p.click('#profSheet [data-act=av-open]'); t.p.click('.av-tabs [data-v=hair]'); t.p.click('[data-k=h][data-v="9"]'); t.p.click('[data-act=av-save]'); t.p.wait_for_timeout(300); a.sync(); t.sync(); a.sync(); t.sync(); ok('what the calendar cannot tell travels both ways', (a.p.evaluate('__AV.get()') or {}).get('h') == 9 and t.p.evaluate('!!__AW.test.AW.guide'), (a.ls('mytraining-erfolge-v1'), t.ls('mytraining-erfolge-v1')))
    n = [len([x for x in d.sent if x[0] == 'PUT']) for d in (a, t)]; a.sync(); t.sync(); a.sync(); t.sync(); ok('and then there is peace', n == [len([x for x in d.sent if x[0] == 'PUT']) for d in (a, t)])
    t.tab('infos'); t.p.click('#aidSet [data-id=piring]'); t.p.wait_for_timeout(300); t.sync(); a.sync(); ok('choice of the equipment travels', a.ls('mytraining-aids-v1')['off'] == ['piring'] and a.p.get_attribute('#aidSet [data-id=piring]', 'aria-pressed') == 'false', a.ls('mytraining-aids-v1'))
    F = lambda d: [w['title'] for w in (d.plan() or {'workouts':[]})['workouts']].count('Pilates'); ok('one Pilates workout on both', F(a) == F(t) == 1, (F(a), F(t)))

    # 4) both offline, different days and the same day
    a.c.set_offline(True); t.c.set_offline(True); a.mark(D[4], 'A'); a.mark(D[5], 'A'); ok('offline: the app keeps working', a.log()[D[4]] == 'A' and a.sync() == 'net'); a.tab('einstellungen'); ok('offline is said calmly', 'Keine Verbindung' in a.p.inner_text('#syncLine'))
    t.mark(D[2], 'C'); t.p.wait_for_timeout(50); t.mark(D[5], 'B'); ok('unsent changes are remembered', a.ls('mytraining-sync-v1')['dirty'])
    a.c.set_offline(False); a.sync(); t.c.set_offline(False); t.sync(); a.sync(); ok('both sets of changes are there', a.log() == t.log() and a.log()[D[4]] == 'A' and a.log()[D[2]] == 'C', (a.log(), t.log())); ok('same day: the later change wins on both', a.log()[D[5]] == 'B' and t.log()[D[5]] == 'B')

    # 5) both at the same moment: the slower one must not overwrite the faster one
    a.mark(D[2], 'A'); a.mark(D[3], 'A'); t.p.evaluate("""() => { const f = window.fetch; let once = true; window.__late = null; window.fetch = async (u, o) => { if (once && o && o.method === 'PUT'){ once = false; await new Promise(r => window.__late = r); } return f(u, o); }; }""")
    t.tab('uebungen'); t.p.click('#ex-goblet .wbtn[data-kg="8"]'); t.p.wait_for_function('!!window.__late', timeout=9000); st = a.log(); a.sync(); t.p.evaluate('__late()'); t.idle(); t.p.wait_for_timeout(300); t.idle(); a.sync(); t.sync(); ok('a collision loses nothing', a.log() == st == t.log() and a.plan() == t.plan() and '8' in json.dumps(a.plan()['weights'].get('goblet')), (st, a.log(), t.log(), a.plan()['weights'], t.plan()['weights']))

    # 5b) cardio trainings
    C = lambda d: d.ls('mytraining-kardio-v1') or {}
    def cardio(d, day, sport, **v):
        d.tab('kalender'); d.p.click('[data-act=cal-today]')
        for _ in range(2):
            if d.p.locator(f'.cd[data-date="{day}"]').count(): break
            d.p.click('[data-act=cal-prev]')
        d.p.click(f'.cd[data-date="{day}"]'); d.p.click('#daySheet [data-act=card-pick]'); d.p.click(f'.k-grid [data-s={sport}]')
        for k, x in v.items(): d.p.locator(f'.k-sec input[data-f={k}]').last.fill(str(x))
        d.p.click('#daySheet [data-act=day-close]'); d.p.wait_for_timeout(100)
    cardio(a, D[1], 'run', min='31', km='5,1'); a.sync(); t.sync(); ok('cardio travels', C(a) == C(t) == {D[1]:[{'s':'run', 'min':31, 'km':5.1}]}, (C(a), C(t))); t.tab('kalender'); ok('and is shown at once', t.p.locator(f'.cd[data-date="{D[1]}"] .ci').count() == 1)
    a.c.set_offline(True); t.c.set_offline(True); cardio(a, D[2], 'swim', m='1000'); cardio(t, D[3], 'foot', goal='2'); a.c.set_offline(False); t.c.set_offline(False); a.sync(); t.sync(); a.sync(); ok('both offline: different days are joined', C(a) == C(t) and sorted(C(a)) == sorted([D[1], D[2], D[3]]), (C(a), C(t)))
    t.tab('kalender'); t.p.click(f'.cd[data-date="{D[2]}"]'); t.p.click('.k-sec [data-act=card-del]'); t.p.click('#daySheet [data-act=day-close]'); t.p.wait_for_timeout(200); t.sync(); a.sync(); t.sync(); ok('deleting travels, workouts of that day stay', D[2] not in C(a) and D[2] not in C(t) and D[2] in a.log(), (C(a), a.log())); n = [len([x for x in d.sent if x[0] == 'PUT']) for d in (a, t)]; a.sync(); t.sync(); a.sync(); ok('and then there is peace again', n == [len([x for x in d.sent if x[0] == 'PUT']) for d in (a, t)])

    # 6) nothing is redrawn under the finger
    t.tab('plan'); t.p.click('[data-act=edit]'); a.mark(D[4], 'A'); a.sync(); before = t.log(); s = t.p.evaluate("(async () => { document.dispatchEvent(new Event('visibilitychange')); await new Promise(r => setTimeout(r, 900)); return __SYNC.state.state; })()"); ok('waits while the plan is edited', s in ('later', 'ok') and t.log() == before, s); t.p.click('[data-act=edit]'); t.sync(); ok('and takes it afterwards', t.log() == a.log(), (t.log(), a.log()))

    # 7) looking only
    a.tab('einstellungen'); a.p.click('[data-act=sync-look]'); a.p.wait_for_selector('.scode'); look = a.p.get_attribute('.scode', 'data-code'); a.p.click('[data-act=prof-close]'); ok('look code is a different one', look != code)
    f = Dev(b, 'friend', {'mytraining-log-v1':{D[0]:'B'}}); f.join(look, 'here'); f.p.wait_for_function("window.__SYNC && document.documentElement.classList.contains('ro')", timeout=9000); f.ready(); P = f.ls('mytraining-profiles-v1'); ok('becomes a profile of its own to look at', len(P['list']) == 2 and P['list'][1]['view'] and f.ls('mytraining-log-v1') == {D[0]:'B'} and f.log() == a.log(), P)
    f.tab('kalender'); f.p.screenshot(path=out('sync_look.png')); n = len([x for x in f.sent if x[0] != 'GET']); f.p.click(f'.cd[data-date="{D[1]}"]'); f.p.wait_for_timeout(200); f.p.evaluate("() => { const o = document.querySelector('#daySheet .sh-opt'); if (o) o.click(); }"); f.p.evaluate("() => { const d = document.querySelector('#daySheet'); if (d.open) d.close(); }"); f.tab('uebungen'); f.p.evaluate("document.querySelector('#ex-goblet .wbtn[data-kg=\"8\"]').click()"); f.tab('infos'); f.p.evaluate("document.querySelector('#bellSet [data-kg]').click()"); f.p.wait_for_timeout(2500)
    ok('nothing can be changed, nothing is sent', f.log() == a.log() and f.plan() == a.plan() and len([x for x in f.sent if x[0] != 'GET']) == n); a.mark(D[0], 'C') if D[0] not in a.log() else a.mark(D[0], 'A'); a.sync(); f.sync(); ok('sees new trainings', f.log() == a.log(), (f.log(), a.log()))
    w = f.p.evaluate("""async ([look, url]) => { const k = await __SYNC.test.keysOfCode(look); const r = await fetch(url + '/v1/' + k.id, {method:'PUT', headers:{'x-rev':'1', 'x-write':'0'.repeat(64)}, body:'A'.repeat(64)}); return r.status; }""", [look, SERVER]); ok('server refuses a change without the full code', w == 403, w); ok('and the data is still fine', a.sync() == 'ok' and t.sync() == 'ok')

    f.p.click('[data-act=prof-close]') if f.p.locator('#profSheet[open]').count() else None; f.tab('plan'); ok('planned weeks can be seen but not changed', f.p.evaluate('d => __WK.planOn(d)', ahd(3)) == ['run'] and not f.p.locator('#weekPlan button').count()); f.p.evaluate("d => { const t = document.createElement('button'); t.dataset.act = 'wp-open'; t.dataset.d = d; document.body.append(t); t.click(); t.remove(); }", ahd(3)); ok('the sheet only shows', 'Laufen' in f.p.inner_text('#weekSheet') and not f.p.locator('#weekSheet button.wp-h, #weekSheet .wp-acts').count()); f.p.click('#weekSheet .sh-foot [data-wp=done]')
    # 8) the same code as a second profile, and the same code twice
    o = Dev(b, 'second', {'mytraining-log-v1':{D[0]:'B'}}); o.join(code, 'new'); o.p.wait_for_function("(JSON.parse(localStorage.getItem('mytraining-profiles-v1') || '{\"list\":[]}').list.length > 1) && window.__SYNC && __SYNC.state.S && !__SYNC.state.busy && !__SYNC.state.S.fresh", timeout=9000); ok('as a new profile the own one stays untouched', o.ls('mytraining-log-v1') == {D[0]:'B'} and o.log() == a.log(), (o.log(), a.log())); o.join(code); o.p.wait_for_timeout(300); ok('the same code is not connected twice', 'schon verbunden' in o.p.inner_text('.pr-err')); o.p.click('[data-act=prof-close]')
    o.mark(D[3], 'C'); o.p.click('[data-act=prof-menu]')
    with o.p.expect_navigation(): o.p.click('#profSheet [data-id=p1]')
    o.ready(); a.sync(); ok('a change just before switching is not lost', 'C' in a.log().get(D[3], ''), a.log())

    # 8b) devices with different versions of the app: OLD does not know Pilates yet
    import subprocess
    try: open(out('old28.html'), 'w', encoding='utf-8').write(subprocess.run(['git', 'show', '78cebae:index.html'], capture_output=True, check=True, text=True).stdout); old = True
    except Exception: old = False; print('note: old version not in the repository, skipped')
    if old:
        def dev(name, page='', data=None):
            d = Dev(b, name, data); d.page = page; d.p.goto(URL + page); d.ready(); return d
        base = json.loads(json.dumps(a.plan())); base['workouts'] = [w for w in base['workouts'] if w['title'] != 'Pilates']; base['title'] = 'x'
        m = Dev(b, 'old A'); m.p.goto(URL + 'tools/out/old28.html'); m.p.evaluate("p => { localStorage.clear(); localStorage.setItem('mytraining-sync-url', '%s'); for (const f of ['mobility', 'plyo']) localStorage.setItem('mytraining-' + f + '-v1', '1'); localStorage.setItem('kb-homegym-plan-v1', JSON.stringify(p)); }" % SERVER, base); m.load(); m.tab('einstellungen'); m.p.click('[data-act=sync-new]'); m.p.wait_for_selector('.scode'); c8 = m.p.get_attribute('.scode', 'data-code'); m.p.click('[data-act=prof-close]')
        o2 = Dev(b, 'old B'); o2.p.goto(URL + 'tools/out/old28.html'); o2.p.evaluate("() => { localStorage.clear(); localStorage.setItem('mytraining-sync-url', '%s'); }" % SERVER); o2.load(); o2.tab('einstellungen'); o2.p.click('[data-act=sync-join]'); o2.p.fill('#syIn', c8); o2.p.click('[data-act=sync-do]'); o2.p.wait_for_function("!document.querySelector('#profSheet').open"); o2.sync()
        m.p.goto(URL); m.ready(); m.sync(); m.sync(); n = [w for w in m.plan()['workouts'] if w['title'] == 'Pilates']; ok('updated device adds the workout once', len(n) == 1 and len(n[0]['items']) == 14, m.plan()['workouts']); m.tab('infos'); m.p.click('#aidSet [data-id=piball]'); m.p.wait_for_timeout(300); m.sync()
        o2.sync(); o2.mark(D[0], 'A'); o2.sync(); m.sync(); ok('the older one does no harm', [len(w['items']) for w in m.plan()['workouts'] if w['title'] == 'Pilates'] == [14] and D[0] in m.log())
        o2.p.goto(URL); o2.ready(); o2.sync(); o2.sync(); m.sync(); g = lambda d: [len(w['items']) for w in d.plan()['workouts'] if w['title'] == 'Pilates']; ok('after its update everything is there, once', g(o2) == g(m) == [14], (g(o2), g(m), [w['title'] for w in o2.plan()['workouts']])); ok('and the choice of the first one counts', o2.ls('mytraining-aids-v1')['off'] == m.ls('mytraining-aids-v1')['off'] == ['piball'], (o2.ls('mytraining-aids-v1'), m.ls('mytraining-aids-v1')))
        ok('no errors with mixed versions', not m.er and not o2.er, (m.er, o2.er))

    # 8c) a device with an older version in between (35: before cardio, 37: before the last hairstyles): it passes on what it does not know, and the new choices of the avatar survive
    for ver, sha, hair in (('35', '0fbf886', 23), ('37', '0fc4f90', 26)):
        try: open(out(f'old{ver}.html'), 'w', encoding='utf-8').write(subprocess.run(['git', 'show', sha + ':index.html'], capture_output=True, check=True, text=True).stdout)
        except Exception: print('note: old version not in the repository, skipped'); continue
        AV = {'g':1, 't':2, 'hc':2, 'h':hair, 'b':0, 'gl':0, 'x':8, 'tp':5, 'tc':8, 'mo':6, 'bt':6, 'bc':2, 'sc':8, 'hw':1, 'kc':4, 'sh':3, 'at':5}
        m = Dev(b, 'new', {'mytraining-kardio-v1':{D[1]:[{'s':'bike', 'km':20}]}, 'mytraining-avatar-v1':AV, 'mytraining-log-v1':{D[0]:'A'}}); m.tab('einstellungen'); m.p.click('[data-act=sync-new]'); m.p.wait_for_selector('.scode'); c9 = m.p.get_attribute('.scode', 'data-code'); m.p.click('[data-act=prof-close]')
        o2 = Dev(b, 'v' + ver); o2.p.goto(URL + f'tools/out/old{ver}.html'); o2.p.evaluate("() => { localStorage.clear(); localStorage.setItem('mytraining-sync-url', '%s'); }" % SERVER); o2.load(); o2.tab('einstellungen'); o2.p.click('[data-act=sync-join]'); o2.p.fill('#syIn', c9); o2.p.click('[data-act=sync-do]'); o2.p.wait_for_function("!document.querySelector('#profSheet').open"); o2.sync()
        o2.mark(D[2], 'B'); o2.sync(); m.sync(); o2.sync(); m.sync(); g = {k:v for k, v in (m.ls('mytraining-avatar-v1') or {}).items() if k != 'at'}; ok(f'version {ver} in between takes nothing away', m.log() == {D[0]:'A', D[2]:'B'} and C(m) == {D[1]:[{'s':'bike', 'km':20}]} and g == {k:v for k, v in AV.items() if k != 'at'}, (m.log(), C(m), g))
        o2.p.goto(URL); o2.ready(); o2.sync(); o2.sync(); m.sync(); o2.sync(); ok(f'version {ver}: after its update it has everything too', C(o2) == C(m) and {k:v for k, v in (o2.ls('mytraining-avatar-v1') or {}).items() if k != 'at'} == g, (C(o2), o2.ls('mytraining-avatar-v1'))); ok(f'version {ver}: no errors beside it', not m.er and not o2.er, (m.er, o2.er))

    # 9) ending: here only, then everywhere
    t.sync(); t.tab('einstellungen'); t.p.click('[data-act=sync-stop]'); t.p.click('[data-act=sync-off]'); t.p.wait_for_function("!document.querySelector('#profSheet').open"); keep = t.log(); ok('ended here: data stays, others go on', keep == a.log() and t.ls('mytraining-sync-v1') is None and a.sync() == 'ok'); n = len(t.sent); t.mark(D[1], 'B'); t.p.wait_for_timeout(2300); ok('nothing is sent any more', len(t.sent) == n)
    x = Dev(b, 'late', {}); x.join(code); x.p.wait_for_function("!document.querySelector('#profSheet').open"); x.idle(); ok('empty device gets everything', x.log() == a.log() and x.plan() == a.plan(), (x.log(), a.log()))
    a.tab('einstellungen'); a.p.click('[data-act=sync-stop]'); a.p.click('[data-act=sync-wipe]'); a.p.wait_for_function("!document.querySelector('#profSheet').open"); ok('ended everywhere: own data stays', len(a.log()) > 3 and 'gelöscht' in a.p.inner_text('#syncCard')); keep = x.log(); x.sync(); x.tab('einstellungen'); ok('the other device notices and keeps its data', x.log() == keep and 'beendet' in x.p.inner_text('#syncCard') and x.ls('mytraining-sync-v1') is None, x.p.inner_text('#syncCard')); f.p.evaluate('__SYNC.run()'); f.idle(); f.tab('einstellungen'); ok('the friend is told', 'nicht mehr geteilt' in f.p.inner_text('#syncCard'), f.p.inner_text('#syncCard'))
    x.join(code); x.p.wait_for_timeout(600); ok('the old code leads nowhere', 'keine Daten mehr' in x.p.inner_text('.pr-err'), x.p.inner_text('.pr-err'))
    for d in (a, t, f, o, x): ok(f'no errors on {d.name}', not d.er, str(d.er))
    b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
