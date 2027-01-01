"""Checks the friends with several simulated devices against a locally running storage: invitation, statistics, plans,
what is shared, several devices of one person, an older version of the app in between, ending.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  npx wrangler dev --config cloudflare/wrangler.jsonc --local --port 8787 --var "ORIGINS:http://localhost:8765" &
  python3 tools/test_friends.py
"""
import base64, datetime, json, subprocess, sys
from common import CALM, go_js, URL, launch_args, out, OPEN_ALL
from playwright.sync_api import sync_playwright

SERVER = 'http://localhost:8787'; OLD = '1fe732d'; errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:900] if not cond else '')
    if not cond: errors.append(name)
today = datetime.date.today(); day = lambda n: str(today - datetime.timedelta(days=n))
def training(kg, every, ids=('goblet', 'swing')):
    log = {day(i):'ABC'[i % 3] for i in range(0, 60, every)}
    return {'mytraining-log-v1':log, 'mytraining-sessions-v1':{d:{k:{'warm':True, 'items':[{'id':x, 's':4, 'r':10, 'kg':[kg], 'done':True} for x in ids]}} for d, k in log.items()}}

class Dev:
    def __init__(self, b, name, data=None, server=True, old=None):
        self.c = b.new_context(viewport={'width':390, 'height':800}, has_touch=True, is_mobile=True, permissions=['clipboard-read', 'clipboard-write'], service_workers='block'); self.c.add_init_script(CALM); self.name = name; self.p = self.c.new_page(); self.er = []; self.sent = []
        self.p.on('pageerror', lambda e: self.er.append(str(e))); self.p.on('request', lambda r: self.sent.append((r.method, r.url, r.post_data)) if r.url.startswith(SERVER) else None)
        self.p.goto(URL + (old or '')); self.p.evaluate('d => { for (const k in d) localStorage.setItem(k, typeof d[k] === "string" ? d[k] : JSON.stringify(d[k])); }', {**(data or {}), **({'mytraining-sync-url':SERVER} if server else {})}); self.old = bool(old); self.load()
    def load(self): self.p.reload(); self.ready()
    def ready(self): self.p.wait_for_function('window.__SYNC' if self.old else 'window.__FR'); self.idle()
    def idle(self):
        self.p.wait_for_timeout(60)
        for _ in range(200):
            if self.p.evaluate('!__SYNC.state.busy' + ('' if self.old else ' && !__FR.state.busy')): break
            self.p.wait_for_timeout(50)
    def tab(self, t): self.p.evaluate(go_js(t))
    def ls(self, k): return self.p.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k)
    def fr(self): return {k:v for k, v in ((self.ls('mytraining-friends-v1') or {}).get('l') or {}).items() if not v.get('gone')}
    def visit(self): self.p.evaluate('async () => { await __FR.run(); await __FR.run(); }'); self.idle()
    def sync(self): self.p.evaluate('__SYNC.run()'); self.idle(); return self.p.evaluate('__SYNC.state.state')
    def all(self): self.sync(); self.visit()
    def me(self): return self.p.evaluate("JSON.stringify(['mytraining-log-v1','mytraining-sessions-v1','kb-homegym-plan-v1','mytraining-bells-v1'].map(k => localStorage.getItem(k)))")
    def invite(self, name=None, sh=2):
        self.tab('freunde'); self.p.click('[data-act=fr-inv]')
        if name: self.p.fill('#frMe', name)
        self.p.check(f'[name=frSh][value="{sh}"]'); self.p.click('[data-act=fr-make]'); self.p.wait_for_selector('#profSheet .scode'); c = self.p.get_attribute('.scode', 'data-code'); return c
    def close(self): self.p.click('#profSheet [data-act=prof-close]')
    def look(self, text): self.tab('freunde'); self.p.click('[data-act=fr-join]'); self.p.fill('#frIn', text); self.p.click('[data-act=fr-look]'); self.p.wait_for_function("document.querySelector('[data-act=fr-yes]') || (document.querySelector('.pr-err') || {}).textContent")
    def accept(self, text, name=None, sh=2):
        self.look(text)
        if name: self.p.fill('#frMe', name)
        self.p.check(f'[name=frSh][value="{sh}"]'); self.p.click('[data-act=fr-yes]'); self.p.wait_for_function("!document.querySelector('#profSheet').open"); self.idle()
    def err(self): return self.p.inner_text('#profSheet .pr-err')
    def tiles(self): self.p.wait_for_timeout(120); return self.p.inner_text('#statistik-body .st-tiles'), self.p.inner_text('#stMus .mlist:not(.hlist)'), self.p.locator('#stProg .st-table').inner_text() if self.p.locator('#stProg .st-table').count() else ''
    def who(self, n): self.tab('statistik'); self.p.click(f'#stWho .chip >> nth={n}')
    def doc(self): return next(iter(self.p.evaluate('__FR.state.C').values()))['doc']
    def mark(self, d, k):
        self.tab('kalender')
        if not self.p.locator(f'.cd[data-date="{d}"]').count(): self.p.click('[data-act=cal-prev]')
        self.p.click(f'.cd[data-date="{d}"]'); self.p.click(f'#daySheet .sh-opt[data-k="{k}"]'); self.p.click('#daySheet [data-act=day-close]'); self.p.wait_for_timeout(260)

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args())
    # 0) without a storage there is no friends feature, and the plan is shared as a file as before
    z = Dev(b, 'none', server=False); z.tab('freunde'); ok('without server: nothing to see, nothing sent', not z.p.is_visible('#frCard') and not z.sent); z.c.close()

    # the tour explains the friends: as a part of its own and within the whole tour; TOUR walks through and notes tab, title and whether the shown place is visible
    TOUR = '''() => { const c = document.querySelector('.tour-card').getBoundingClientRect(), h = document.querySelector('.tour-hole').getBoundingClientRect(); return {tab:document.querySelector('#app').dataset.tab, t:document.querySelector('#tourTitle').textContent, x:document.querySelector('#tourText').textContent, ok:c.top >= 0 && c.bottom <= innerHeight + 1 && h.width > 20 && h.top >= -8 && h.bottom <= innerHeight + 8 && (h.bottom <= c.top + 1 || h.top >= c.bottom - 1 || h.right <= c.left + 1 || h.left >= c.right - 1)}; }'''
    def tour(d, sel, shot=None, at='infos'):
        d.tab(at); keep = d.me() + json.dumps(d.fr()); d.p.click(sel); V = []
        while d.p.locator('.tour-card').count() and len(V) < 45:
            d.p.wait_for_timeout(900); V.append(d.p.evaluate(TOUR))
            if shot: d.p.screenshot(path=out(f'{shot}_{len(V)}.png'))
            d.p.click('.tour-nav button >> nth=1')
        return V, d.me() + json.dumps(d.fr()) == keep and d.p.is_visible('#tab-' + at)
    PATH = [('freunde', 'Mit Freunden verbinden'), ('freunde', 'Was Freunde sehen'), ('statistik', 'Statistik deiner Freunde'), ('plan', 'Plan teilen'), ('kalender', 'Training teilen')]
    z = Dev(b, 'new', {'mytraining-tour-v1':'1'}); V, same = tour(z, '#tourParts [data-p=freunde]', 'tour_fr'); ok('tour about friends, nobody connected yet', [(v['tab'], v['t']) for v in V] == PATH and all(v['ok'] for v in V) and same and 'Sobald du' in V[2]['x'], V); z.tab('freunde'); V, same = tour(z, '#frCard [data-p=freunde]', at='freunde'); ok('also from the card', len(V) == 5 and same); z.c.close()

    # 1) invitation
    a = Dev(b, 'Justus', {**training(16, 2), 'mytraining-bells-v1':[8, 16, 24]}); f = Dev(b, 'Alex', training(24, 3, ('goblet', 'press')))
    ok('nobody there yet: no switch in the statistics', (a.tab('statistik') or True) and not a.p.is_visible('#stWho') and not a.sent); a.tab('freunde'); a.p.click('[data-act=fr-inv]'); a.p.click('[data-act=fr-make]'); ok('asks for the own name', 'deinen Namen' in a.err()); a.close()
    before = a.me(), f.me(); code = a.invite('Justus'); a.p.click('[data-act=fr-copy]'); a.p.wait_for_timeout(100); msg = a.p.evaluate('navigator.clipboard.readText()'); a.close()
    ok('message holds link and code', code in msg and f'#freund={code}' in msg and 'Justus' in msg, msg); ok('open invitation is listed', 'Offene Einladung' in a.p.inner_text('#frCard')); a.p.locator('#frCard').scroll_into_view_if_needed(); a.p.screenshot(path=out('friends_card.png'))
    a.look(code); ok('own invitation is recognised', 'deine eigene' in a.err()); a.close()
    a.tab('einstellungen'); a.p.click('[data-act=sync-join]'); a.p.fill('#syIn', code); a.p.click('[data-act=sync-do]'); a.p.wait_for_timeout(200); ok('friend code in the wrong field', 'Einladung eines Freundes' in a.err()); a.close()
    f.look(code[:-1] + ('A' if code[-1] != 'A' else 'B')); ok('wrong code', 'kein gültiger Code' in f.err()); f.close(); f.accept(msg.lower(), 'Alex')
    ok('accepted with the whole message', [v['n'] for v in f.fr().values()] == ['Justus'] and 'Wartet' in f.p.inner_text('#frCard'), f.fr())
    t = Dev(b, 'third'); t.look(code); ok('an invitation only works once', any(x in t.err() for x in ('schon jemand angenommen', 'gilt nicht mehr')), t.err()); t.close()
    a.visit(); ok('inviter is connected and told', [v['n'] for v in a.fr().values()] == ['Alex'] and 'Alex ist jetzt mit dir verbunden' in a.p.inner_text('#frNote')); t.look(code); ok('the code is worthless afterwards', 'gilt nicht mehr' in t.err(), t.err()); t.close(); f.visit()
    ok('own data untouched on both sides', (a.me(), f.me()) == before); secret = next(iter(a.fr().values()))['s']; raw = b''.join(base64.b64decode(x[2]) for d in (a, f) for x in d.sent if x[0] == 'PUT'); ok('server only gets sealed data', all(w not in raw for w in (b'goblet', b'Justus', b'Alex', day(0).encode())) and not any(secret in str(x) or code in str(x) for d in (a, f) for x in d.sent))

    # 2) statistics of the friend are the same as he sees them
    a.tab('statistik'); mine = a.tiles(); f.tab('statistik'); his = f.tiles(); a.who(1); ok('same numbers as on his own phone', a.tiles() == his and mine != his, (a.tiles(), his)); ok('it says whose they are', 'Statistik von Alex' in a.p.inner_text('#stTitle') and not a.p.is_visible('#stIntro'))
    a.p.click('[data-act=st-range][data-r="3m"]'); a.p.click('[data-act=st-mrange][data-r="365"]'); a.p.click('[data-act=st-prange][data-r="12m"]'); a.p.select_option('[data-act=st-ex]', 'press'); a.p.click('.mrow >> nth=3'); a.p.wait_for_timeout(200)
    f.p.click('[data-act=st-range][data-r="3m"]'); f.p.click('[data-act=st-mrange][data-r="365"]'); f.p.click('[data-act=st-prange][data-r="12m"]'); f.p.select_option('[data-act=st-ex]', 'press'); ok('periods, exercise and muscles work there too', a.tiles() == f.tiles(), (a.tiles(), f.tiles())); a.p.screenshot(path=out('friends_stats.png'), full_page=True)
    a.p.click('.mrow[aria-pressed=true]'); a.p.click('[data-act=st-range][data-r="4w"]'); a.p.click('[data-act=st-mrange][data-r="28"]'); a.p.click('[data-act=st-prange][data-r="3m"]'); a.who(0); ok('back to the own numbers, own data unchanged', a.tiles()[:2] == mine[:2] and a.me() == before[0])
    f.mark(day(1), 'E'); f.p.wait_for_function('!__FR.state.timer && !__FR.state.busy', timeout=9000); a.visit(); ok('a new training of the friend arrives by itself', 'E' in a.doc()['st']['log'].get(day(1), ''))

    V, same = tour(a, '#tourParts [data-p=freunde]', 'tour_fr2'); ok('tour about friends, with a friend', [(v['tab'], v['t']) for v in V] == PATH and all(v['ok'] for v in V) and same and 'Hier wechselst du' in V[2]['x'], V); a.who(1); V, same = tour(a, '#tourCard .tourgo'); ok('whole tour with friends', len(V) == 39 and all(t in [v['t'] for v in V] for _, t in PATH) and same and [v['t'] for v in V if not v['ok']] in ([], ['Willkommen bei mytraining']), [(v['t'], v['ok']) for v in V])

    # 3) what is shared
    f.tab('freunde'); f.p.click('[data-act=fr-edit]'); f.p.check('[name=frSh][value="1"]'); f.p.click('[data-act=fr-save]'); f.visit(); a.visit(); d = a.doc(); ok('without weights: they are not even sent', all(not x['kg'] for s in d['st']['sess'].values() for w in s.values() for x in w['items']) and not d['st']['plan']['weights'] and len(d['st']['log']) > 10); a.who(1); ok('and it says so', 'teilt keine Gewichte' in a.p.inner_text('#stProg') and ' kg' not in a.p.inner_text('#stProg'), a.p.inner_text('#stProg'))
    f.p.click('[data-act=fr-edit]'); f.p.check('[name=frSh][value="0"]'); f.p.click('[data-act=fr-save]'); f.visit(); a.visit(); ok('nothing: no training data left', a.doc()['st'] is None and 'teilt gerade keine Statistik' in a.p.inner_text('#statistik-body')); f.p.click('[data-act=fr-edit]'); f.p.check('[name=frSh][value="2"]'); f.p.click('[data-act=fr-save]'); f.visit(); a.visit(); a.who(0)

    # 4) plans
    f.tab('plan'); f.p.evaluate(OPEN_ALL); f.p.click('[data-act=edit]'); f.p.fill('[data-act=title][data-wi="0"]', 'Alex <b>Spezial</b>'); f.p.click('[data-act=edit]'); f.tab('uebungen'); f.p.click('#ex-goblet .wbtn[data-kg="8"]'); a.tab('uebungen'); a.p.click('#ex-goblet .wbtn[data-kg="24"]'); a.p.wait_for_timeout(100); w = a.ls('kb-homegym-plan-v1')['weights']; own = a.ls('kb-homegym-plan-v1'); lg = a.ls('mytraining-log-v1')
    f.tab('plan'); f.p.click('#planTools [data-act=share]'); f.p.click('#profSheet [data-act=fr-give]'); f.close(); f.visit(); a.visit(); ok('plan arrives, without weights', 'Trainingsplan geschickt' in a.p.inner_text('#frNote') and not a.doc()['out'][0]['plan']['weights'], a.p.inner_text('#frNote')); a.p.click('[data-act=fr-later]'); ok('can wait', not a.p.is_visible('#frNote')); a.tab('freunde'); ok('and stays in the list', 'Plan ansehen' in a.p.inner_text('#frCard'))
    a.p.click('#frCard [data-act=fr-plan]'); a.p.click('.fr-plan summary >> nth=0'); ok('preview, text from outside is only text', 'Alex <b>Spezial</b>' in a.p.inner_text('.fr-plan') and a.p.locator('.fr-plan b').count() == 0); a.p.click('[data-act=fr-ok]'); n = a.ls('kb-homegym-plan-v1'); ok('taken over: plan new, weights and calendar stay', n['workouts'][0]['title'] == 'Alex <b>Spezial</b>' and n['weights'] == w and a.ls('mytraining-log-v1') == lg, n['weights'])
    a.visit(); f.visit(); f.tab('freunde'); ok('sender sees the answer', 'hat deinen Plan übernommen' in f.p.inner_text('#frCard') and not next(iter(f.fr().values()))['out'], f.p.inner_text('#frCard')); a.tab('plan'); a.p.once('dialog', lambda x: x.accept()); a.p.click('[data-act=fr-undo]'); ok('the old plan comes back', a.ls('kb-homegym-plan-v1') == own and a.p.locator('[data-act=fr-undo]').count() == 0)
    a.c.set_offline(True); a.p.click('#planTools [data-act=share]'); a.p.click('#profSheet [data-act=fr-give]'); ok('offline: says that it goes later', 'sobald du wieder online' in a.p.inner_text('#profSheet')); a.close(); a.p.wait_for_timeout(400); a.c.set_offline(False); a.visit(); f.visit(); f.p.click('#frNote [data-act=fr-plan]'); f.p.click('[data-act=fr-no]'); f.visit(); a.visit(); a.tab('freunde'); ok('offline sending arrives; declining is answered', 'abgelehnt' in a.p.inner_text('#frCard') and f.ls('kb-homegym-plan-v1')['workouts'][0]['title'] == 'Alex <b>Spezial</b>', a.p.inner_text('#frCard'))

    # 4b) single workouts: they are added and do not replace the plan; an app that does not know them yet never gets to see them as a whole plan
    f.tab('plan'); f.p.click('#planTables .shw[data-act=share] >> nth=2'); ok('sheet: this workout and the only friend are chosen', f.p.locator('[name=shW]:checked').count() == 1 and f.p.is_checked('[name=shF]')); f.p.click('#profSheet [data-act=fr-give]'); ok('confirmation', 'Workout geschickt' in f.p.inner_text('#profSheet'), f.p.inner_text('#profSheet')); f.close(); f.visit(); a.visit(); ok('workout arrives', 'ein Workout geschickt' in a.p.inner_text('#frNote') and [o.get('part') for o in a.doc()['out']] == [1], a.p.inner_text('#frNote'))
    raw = a.p.evaluate("async url => { const e = Object.values(__FR.state.FR.l).find(x => x.s), k = await __FR.test.chan(e.s, e.side === 'a' ? 'b' : 'a'); const d = (await __SYNC.test.open(k, await (await fetch(url + '/v1/' + k.id)).text())).u; return [d.out.length, d.parts.length]; }", SERVER); ok('travels apart from whole plans', raw == [0, 1], raw)
    own = a.ls('kb-homegym-plan-v1'); a.tab('freunde'); a.p.click('.fb [data-act=fr-plan]'); a.p.click('[data-act=fr-ok]'); n = a.ls('kb-homegym-plan-v1'); ok('added as a new workout, everything else stays', [w['key'] for w in n['workouts']] == list('ABCDEFGH') and n['workouts'][:7] == own['workouts'] and n['workouts'][7]['title'] == 'Zug, Rumpf und Kondition' and n['week'] == own['week'] and n['weights'] == own['weights'], [w['title'] for w in n['workouts']])
    a.visit(); f.visit(); f.tab('freunde'); ok('sender sees the answer to the workout', 'hat dein Workout übernommen' in f.p.inner_text('#frCard'), f.p.inner_text('#frCard')); a.tab('plan'); a.p.once('dialog', lambda x: x.accept()); a.p.click('[data-act=fr-undo]')
    f.tab('plan'); f.p.click('#planTables .shw[data-act=share] >> nth=0'); f.p.click('#profSheet [data-act=fr-give]'); f.close(); f.p.click('#planTables .shw[data-act=share] >> nth=1'); f.p.click('#profSheet [data-act=fr-give]'); f.close(); f.visit(); a.visit(); ok('two sent one after the other both arrive', len(a.doc()['out']) == 2, a.doc()['out'])
    for _ in range(2): a.p.click('#frNote [data-act=fr-plan]'); a.p.click('[data-act=fr-no]')
    a.visit(); f.visit()

    # 4c) the board of a friend: trainings of the last 30 days and the body of the last 7 days
    a.tab('freunde'); a.p.wait_for_function("document.querySelectorAll('.fb-body.ok img').length === 2 && [...document.querySelectorAll('.fb-body img')].every(i => i.naturalWidth > 50)", timeout=20000); L = f.ls('mytraining-log-v1'); m = sum(len(k) for x, k in L.items() if day(29) <= x <= day(0)); wk = sum(len(k) for x, k in L.items() if day(6) <= x <= day(0)); T = a.p.inner_text('.fb'); ok('numbers on the board', f'{m}\nTrainings' in T and f'{wk} in den letzten 7' in T.replace('\xa0', ' '), (m, wk, T)); a.p.screenshot(path=out('friends_board.png'))
    col = a.p.evaluate("JSON.parse(document.querySelector('.fb-body').dataset.c)"); f.tab('statistik'); f.p.click('[data-act=st-mrange][data-r="7"]'); f.p.wait_for_timeout(200); his = f.p.evaluate("Object.fromEntries([...document.querySelectorAll('.mrow')].map(r => [r.dataset.m, r.querySelector('i').style.getPropertyValue('--c')]))"); ok('same colours as in his own statistics for 7 days', col == his, (col, his)); f.p.click('[data-act=st-mrange][data-r="28"]')
    f.tab('statistik'); f.p.click('.hc-fig'); f.p.click('#profSheet [data-act=av-open]'); f.p.click('[data-k=t][data-v="6"]'); f.p.click('.av-tabs [data-v=hair]'); f.p.click('[data-k=h][data-v="3"]'); f.p.click('[data-act=av-save]'); n = f.p.evaluate('__AW.test.streak().n'); f.visit(); a.visit(); ok('his portrait instead of the initial, on the board, in the statistics and when sharing', a.p.locator('.fb-head .av.pic').count() == 1 and '#5E3B28' in a.p.inner_html('.fb-head .av.pic') and a.p.locator('#stWho .av.pic').count() == 1 and a.p.locator('.fr-me .av.pic').count() == 0, a.p.inner_html('.fb-head')[:200]); ok('streak on the board', f'Serie: {n} ' in a.p.inner_text('.fb'), (n, a.p.inner_text('.fb')))
    a.p.click('.fb-main'); a.p.wait_for_timeout(200); ok('a tap opens the whole statistics', 'Statistik von Alex' in a.p.inner_text('#stTitle') and a.p.locator('.st-tile').count() == 4); ok('with his athlete and his awards', 'Serie von Alex' in a.p.inner_text('#stHero') and '#5E3B28' in a.p.inner_html('#stHero') and 'Erfolge von Alex' in a.p.inner_text('#stAw') and a.p.is_disabled('.hc-fig')); a.p.click('#stBack'); ok('and the way back', a.p.is_visible('#tab-freunde')); a.who(0)

    # 4d) cardio: on the board, in the numbers, and not for somebody who sees nothing
    f.p.evaluate("d => localStorage.setItem('mytraining-kardio-v1', JSON.stringify(d))", {day(0):[{'s':'run', 'min':31, 'km':5}], day(3):[{'s':'beach', 'min':60, 'set':3}], day(20):[{'s':'swim', 'm':800}]}); f.load(); f.visit(); a.visit(); a.tab('freunde'); a.p.wait_for_timeout(200); t2 = a.p.inner_text('.fb').replace('\xa0', ' '); ok('cardio counts on the board', f'{m + 3}\nTrainings' in t2 and f'{wk + 2} in den letzten 7 Tagen, davon 2 Kardio' in t2, (m, wk, t2)); ok('and colours the heart', a.p.evaluate("JSON.parse(document.querySelector('.fb-body').dataset.c).heart") == '#D94F49')
    a.who(1); t2 = a.p.inner_text('#stCardio'); ok('his sports in his statistics, without a button to enter', all(x in t2 for x in ('Laufen', 'Beachvolleyball', 'Schwimmen')) and a.p.locator('#stCardio [data-act=card-today]').count() == 0, t2); ok('mine stay mine', a.ls('mytraining-kardio-v1') is None and a.p.evaluate('Object.keys(__CA.data).length') == 0); a.who(0); f.p.evaluate("localStorage.removeItem('mytraining-kardio-v1')"); f.load(); f.visit(); a.visit(); ok('taken away again', not a.doc()['st'].get('car'), a.doc()['st'].get('car'))

    # 5) one person with two devices
    a.tab('einstellungen'); a.p.click('[data-act=sync-new]'); a.p.wait_for_selector('#profSheet .scode'); sc = a.p.get_attribute('.scode', 'data-code'); a.close(); a.all(); i = Dev(b, 'iPad'); i.tab('einstellungen'); i.p.click('[data-act=sync-join]'); i.p.fill('#syIn', sc); i.p.click('[data-act=sync-do]'); i.p.wait_for_function("!document.querySelector('#profSheet').open"); i.all()
    ok('the friend is there on the iPad as well', i.fr() == a.fr() and i.fr(), (i.fr(), a.fr())); i.who(1); ok('with his statistics', 'Statistik von Alex' in i.p.inner_text('#stTitle') and i.p.locator('.st-tile').count() == 4)
    i.mark(day(5), 'D'); i.all(); f.visit(); ok('a training from the iPad reaches the friend', 'D' in f.doc()['st']['log'].get(day(5), '')); a.all(); puts = len([x for x in a.sent + i.sent if x[0] == 'PUT']); a.all(); i.all(); a.all(); i.all(); ok('the two devices do not fight over the box', len([x for x in a.sent + i.sent if x[0] == 'PUT']) == puts)
    f.tab('plan'); f.p.click('#planTools [data-act=share]'); f.p.click('#profSheet [data-act=fr-give]'); f.close(); f.visit(); a.all(); i.all(); ok('the plan shows up on both', a.p.is_visible('#frNote') and i.p.is_visible('#frNote')); i.p.click('#frNote [data-act=fr-plan]'); i.p.click('[data-act=fr-no]'); i.all(); a.all(); ok('answered on one, gone on both', not a.p.is_visible('#frNote') and not i.p.is_visible('#frNote'), a.p.inner_text('#frNote'))
    c2 = i.invite(); i.close(); i.all(); k = Dev(b, 'Kim', training(8, 4)); k.accept(c2, 'Kim'); a.all(); ok('an invitation may be picked up by the other device', sorted(v.get('n') or '-' for v in a.fr().values()) == ['-', 'Kim'] or sorted(v['n'] for v in a.fr().values()) == ['Alex', 'Kim'], a.fr()); a.all(); i.all(); a.all(); ok('both have both friends', sorted(v['n'] for v in a.fr().values()) == sorted(v['n'] for v in i.fr().values()) == ['Alex', 'Kim'], (a.fr(), i.fr())); k.visit(); ok('and the friend sees Justus', k.doc()['n'] == 'Justus' and k.doc()['st'])

    # 6) the code for looking must not open the friends
    v = a.p.evaluate("""async ([sc, url]) => { const T = __SYNC.test, full = await T.keysOfCode(sc), look = await T.keysOfCode(full.look), d = await T.open(look, await (await fetch(url + '/v1/' + look.id)).text()), f = Object.entries(d.u).filter(([k]) => k.startsWith('f:')); let opened = 0; for (const [, r] of f) for (const key of [look.key, full.key]) try { await T.open({id:look.id, key}, r.v); opened++; } catch(e){} return {n:f.length, str:f.every(([, r]) => typeof r.v === 'string'), opened, fk:look.fk, plain:JSON.stringify(d).includes('Alex')}; }""", [sc, SERVER]); ok('looking only: friends stay closed', v['n'] >= 2 and v['str'] and v['opened'] == 0 and v['fk'] is None and not v['plain'], v)
    look = a.p.evaluate('async sc => (await __SYNC.test.keysOfCode(sc)).look', sc); g = Dev(b, 'viewer'); g.tab('einstellungen'); g.p.click('[data-act=sync-join]'); g.p.fill('#syIn', look); g.p.click('[data-act=sync-do]'); g.p.wait_for_function("window.__FR && document.documentElement.classList.contains('ro')", timeout=9000); g.idle(); g.tab('freunde'); ok('no friends in a profile that is only looked at', not g.p.is_visible('#frCard') and not g.p.evaluate("Object.keys(localStorage).some(k => k.includes('friends'))"))

    # 7) an own device that still runs the version without friends must not lose them
    try: open(out('old.html'), 'w', encoding='utf-8').write(subprocess.run(['git', 'show', OLD + ':index.html'], capture_output=True, check=True, text=True).stdout); old = True
    except Exception: old = False; print('note: old version not in the repository, skipped')
    if old:
        o = Dev(b, 'old', old='tools/out/old.html'); o.tab('einstellungen'); o.p.click('[data-act=sync-join]'); o.p.fill('#syIn', sc); o.p.click('[data-act=sync-do]'); o.p.wait_for_function("!document.querySelector('#profSheet').open"); o.idle(); o.mark(day(4), 'E'); o.sync(); o.sync(); a.all(); i.all(); a.all(); o.sync(); i.all()
        ok('friends survive an old version in between', len(a.fr()) == len(i.fr()) == 2 and 'E' in a.ls('mytraining-log-v1')[day(4)] and 'E' in i.ls('mytraining-log-v1')[day(4)], (a.fr().keys(), i.fr().keys())); y = Dev(b, 'new'); y.tab('einstellungen'); y.p.click('[data-act=sync-join]'); y.p.fill('#syIn', sc); y.p.click('[data-act=sync-do]'); y.p.wait_for_function("!document.querySelector('#profSheet').open"); y.all(); a.all(); y.all(); ok('and a further device still gets them', len(y.fr()) == 2, y.fr()); y.tab('einstellungen'); y.p.click('[data-act=sync-stop]'); y.p.click('[data-act=sync-off]'); y.p.wait_for_function("!document.querySelector('#profSheet').open"); a.all(); f.visit(); ok('sync ended on one device: friends only leave this one', not y.fr() and len(a.fr()) == 2 and f.fr())

    # 8) rubbish in the box of a friend
    f.p.evaluate("""async url => { const e = Object.values(__FR.state.FR.l).find(x => x.s), T = __SYNC.test, k = await __FR.test.chan(e.s, e.side), r = await fetch(url + '/v1/' + k.id), rev = r.headers.get('x-rev'); const bad = {n:'<img src=x onerror=window.__hit=1>' , c:99, sh:'x', st:{log:{'2026-01-01':'<b>', x:1, [new Date().toISOString().slice(0, 10)]:'A'}, sess:{'2026-01-01':{A:{items:'no'}}, y:3}, plan:{workouts:[{key:'A', title:{}, items:[{id:'__proto__'}, null, {id:'goblet', dose:7}]}, 5], week:'no', doses:{goblet:{s:'x'}}}}, out:[{id:'zz'}, null, {id:'0123abcd', at:'x', plan:{workouts:[{title:'<img src=x onerror=window.__hit=2>', items:[{id:'goblet'}]}]}}], got:[1, 2]};
      await fetch(url + '/v1/' + k.id, {method:'PUT', headers:{'x-rev':rev, 'x-write':k.write}, body:await T.seal(k, {v:1, u:bad})}); }""", SERVER); a.all(); a.who(1); a.tab('freunde'); a.p.locator('#frCard [data-act=fr-plan]').first.click(); a.p.wait_for_timeout(200); ok('rubbish from outside does no harm', not a.er and a.p.evaluate('window.__hit') is None and 'goblet' in json.dumps(a.p.evaluate('__FR.state.C')), a.er); a.close()

    # 9) ending
    f.p.evaluate("__FR.state.C[Object.keys(__FR.state.C)[0]].pub = null"); f.visit(); a.all(); fid = next(q for q, x in a.fr().items() if x['n'] == 'Alex'); s = a.fr()[fid]['s']; a.tab('freunde'); a.p.click(f'[data-act=fr-edit][data-id="{fid}"]'); a.c.set_offline(True); a.p.once('dialog', lambda x: x.accept()); a.p.click('[data-act=fr-end]'); a.p.wait_for_timeout(300); ok('ended while offline', len(a.fr()) == 1); a.c.set_offline(False); a.all(); i.all(); f.visit(); f.p.evaluate('scrollTo(0, 0)')
    ok('gone on my other device', [x['n'] for x in i.fr().values()] == ['Kim'], i.fr()); ok('the friend is told', not f.fr() and 'hat die Verbindung beendet' in f.p.inner_text('#frNote'), (f.fr(), f.p.inner_text('#frNote'))); st = a.p.evaluate("async ([s, url]) => { const r = []; for (const x of ['a', 'b']) r.push((await fetch(url + '/v1/' + (await __FR.test.chan(s, x)).id)).status); return r; }", [s, SERVER]); f.visit(); ok('nothing of it is left on the server', st == [404, 404], st)
    c3 = f.invite(); f.close(); f.p.once('dialog', lambda x: x.accept()); f.p.click('[data-act=fr-back]'); f.p.wait_for_timeout(500); f.idle(); t.look(c3); ok('a withdrawn invitation is worthless', 'gilt nicht mehr' in t.err(), t.err()); t.close()
    c4 = k.invite(); k.close(); t.accept(c4, 'Toni'); k.visit(); t.visit(); t.tab('einstellungen'); t.p.click('[data-act=prof-add]'); t.p.fill('#pfName', 'Zweite')
    with t.p.expect_navigation(): t.p.click('[data-act=prof-create]')
    t.ready(); ok('friends belong to one profile', not t.p.evaluate('__FR.list().length')); t.tab('einstellungen'); t.p.click('[data-act=prof-edit][data-id=p1]'); t.p.once('dialog', lambda x: (done.append(x.message), x.accept())); t.p.click('[data-act=prof-del]'); t.p.wait_for_function("JSON.parse(localStorage.getItem('mytraining-profiles-v1')).list.length === 1", timeout=9000); ok('the question names the friends', 'Freunden enden' in done.pop()); k.visit(); ok('deleting a profile ends its friendships', [x['n'] for x in k.fr().values()] == ['Justus'], k.fr())
    # link opens the invitation
    c5 = k.invite(); k.close(); t.p.goto(URL + '#freund=' + c5); t.p.wait_for_function("document.querySelector('[data-act=fr-yes]')", timeout=9000); ok('a link leads to the invitation', 'Einladung von Kim' in t.p.inner_text('#profSheet') and 'freund=' not in t.p.evaluate('location.hash')); t.close()
    a.tab('infos'); a.p.click('#tourParts [data-p=freunde]'); T = []
    for _ in range(9):
        if not a.p.locator('#tourTitle').count(): break
        T.append(a.p.inner_text('#tourTitle')); a.p.keyboard.press('ArrowRight'); a.p.wait_for_timeout(350)
    ok('tour shows the friends', 'Mit Freunden verbinden' in T, T)
    for d in (a, f, i, k, t, g): d.tab('infos'); ok(f'{d.name}: no errors, nothing too wide', not d.er and d.p.evaluate('document.documentElement.scrollWidth') <= 390, d.er)
    b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
