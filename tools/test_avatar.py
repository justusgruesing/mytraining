"""Checks the avatars: the kit with its preview, saving and cancelling, one per profile, portrait instead of the initial, backup, old choices.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_avatar.py
"""
import json, sys
from common import CALM, go_js, URL, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond else '')
    if not cond: errors.append(name)

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(data=None, w=390, h=844):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=w < 1000, accept_downloads=True); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("o => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); for (const k in o) localStorage.setItem(k, JSON.stringify(o[k])); }", data or {}); q.reload(); q.wait_for_function('window.__AV'); q.wait_for_timeout(150); return q
    tab = lambda q, t: q.evaluate(go_js(t)); ls = lambda q, k='mytraining-avatar-v1': q.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k); set_ = lambda q, k, v: q.click(f'#profSheet [data-act=av-set][data-k={k}][data-v="{v}"]'); to = lambda q, t: q.click(f'.av-tabs [data-v={t}]'); pic = lambda q: q.inner_html('#avFig')

    # 1) drawing: every choice changes the picture and nothing in it is broken
    q = page(); r = q.evaluate("""() => { const H = __HERO, bad = [], same = [], clean = s => s.replace(/h\\d+r?/g, ''), base = {g:0, h:0, mo:1};
      for (const [k, L] of Object.entries(H.OPT)){ const n = k === 'x' ? 1 << L.length : L.length, seen = new Set(); for (let v = 0; v < n; v++) for (const part of ['all', 'face', 'top', 'legs', 'feet', 'head']){ const s = H.own({...base, ...(k === 'kc' ? {hw:1} : {}), [k]:v}, part); if (/NaN|undefined|null|Infinity/.test(s)) bad.push([k, v, part]); if (part === 'all') seen.add(clean(s)); } if (seen.size !== n) same.push([k, n, seen.size]); }
      return {bad, same}; }"""); ok('all choices draw cleanly and differ', not r['bad'] and not r['same'], r)
    ok('every combination of hair, build and headband works', q.evaluate("[0, 1, 2].every(g => __HERO.OPT.h.every((n, h) => { const d = document.createElement('div'); d.innerHTML = __HERO.draw(5, 7, {g, h}); return d.querySelector('.h-num').textContent === '7'; }))")); ok('long sleeves and trousers stay long in the looks of the streak', q.evaluate("(() => { const c = s => s.replace(/h\\d+r?/g, ''), a = __HERO.draw(3, 3, {tp:3, bt:2}), b = __HERO.draw(3, 3, {tp:1, bt:0}); return c(a) !== c(b); })()"))
    bad = q.evaluate("""async () => { const H = __HERO, bald = 12, scarf = 13, cv = document.createElement('canvas'), x = cv.getContext('2d', {willReadFrequently:true}); cv.width = 480; cv.height = 632;
      const shot = async svg => { const i = new Image(); i.src = 'data:image/svg+xml,' + encodeURIComponent(svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="632" ')); await i.decode(); x.clearRect(0, 0, 480, 632); x.drawImage(i, 0, 0); return [[112, 103, 16, 8], [98, 118, 44, 50]].map(([a, b, w, h]) => x.getImageData(a * 2, b * 2, w * 2, h * 2).data); };
      const how = {free:(g, h) => H.own({g, h, hc:9}), cheer:(g, h) => H.own({g, h, hc:9}, 'all', 'cheer'), cap:(g, h) => H.own({g, h, hc:9, hw:1}), streak:(g, h) => H.draw(3, 3, {g, h, hc:9})}, bad = [];
      for (const k in how) for (const g of [0, 1, 2]){ const want = await shot(how[k](g, bald)); for (let h = 0; h < H.OPT.h.length; h++) if (h !== scarf){ const got = await shot(how[k](g, h)); got.forEach((d, n) => { let c = 0; for (let i = 0; i < d.length; i++) if (Math.abs(d[i] - want[n][i]) > 12) c++; if (c > 40) bad.push([k, g, H.OPT.h[h], n ? 'chest' : 'neck', c]); }); } }
      return bad; }"""); ok('no hair in front of neck and chest', not bad, bad[:12])
    ok('hair falls freely without a headband', q.evaluate("(() => { const c = s => s.replace(/h\\d+[a-z]?/g, ''), front = o => c(__HERO.own({g:1, ...o}, 'head')); return __HERO.OPT.h.map((n, h) => [n, front({h, hw:0}) !== front({h, hw:4}).replace(/x/, 'x')]).every(x => x[1]) && __HERO.OPT.h.length === 25; })()"))
    ok('a cap replaces neither hair nor streak: the headband wins', q.evaluate("(() => { const c = s => s.replace(/h\\d+[a-z]?/g, ''); return c(__HERO.draw(3, 3, {h:6, hw:1})) === c(__HERO.draw(3, 3, {h:6, hw:0})); })()"))
    ok('rubbish becomes a plain figure', q.evaluate("[null, 7, 'x', {g:9, t:-1, h:'3', x:99}, {g:1.5}].every(x => JSON.stringify(__HERO.clean(x)) === JSON.stringify(__HERO.PLAIN))"))

    # 2) without an avatar everything is as before; the kit
    tab(q, 'einstellungen'); ok('initial as before, nothing stored', q.locator('#profCard .av.pic').count() == 0 and q.inner_text('#profCard .av') == 'M' and ls(q) is None); q.click('#profCard [data-act=av-open]'); a = pic(q); ok('kit with preview, portrait and four parts', q.is_visible('#avFig svg') and q.is_visible('#avPic .av.pic') and q.locator('.av-tabs button').all_inner_texts() == ['Figur', 'Haare', 'Gesicht', 'Outfit'])
    set_(q, 'g', 1); ok('preview follows, with a matching hairstyle to begin with', pic(q) != a and q.evaluate('__AV.draft.h') == 8); set_(q, 't', 5); to(q, 'hair'); ok('hairstyles as pictures', q.locator('[data-k=h] svg').count() == 25 and q.locator('[data-k=hw] svg').count() == 5 and q.locator('[data-k=kc]').count() == 0); set_(q, 'hw', 3); ok('a cap brings its own colours', q.locator('[data-k=kc]').count() == 12); set_(q, 'hw', 0); set_(q, 'h', 6); set_(q, 'hc', 9); to(q, 'body'); set_(q, 'g', 2); ok('a chosen hairstyle stays when the build changes', q.evaluate('__AV.draft.h') == 6); set_(q, 'g', 1)
    to(q, 'face'); ok('no beards for her, glasses and extras yes', q.locator('[data-k=b]').count() == 0 and q.locator('[data-k=gl]').count() == 4); set_(q, 'gl', 1); q.click('[data-act=av-x][data-v="1"]'); q.click('[data-act=av-x][data-v="2"]'); q.click('[data-act=av-x][data-v="1"]'); ok('extras can be combined and taken off', q.evaluate('__AV.draft.x') == 2)
    to(q, 'wear'); set_(q, 'tp', 2); ok('no print on the sports top', q.locator('[data-k=mo]').count() == 0); set_(q, 'tp', 4); set_(q, 'mo', 3); set_(q, 'tc', 7); set_(q, 'bt', 3); set_(q, 'bc', 1); set_(q, 'sc', 5); q.screenshot(path=out('avatar_kit.png'))
    q.click('#profSheet [data-act=prof-close]'); ok('cancelled: nothing is stored', ls(q) is None and q.locator('#profCard .av.pic').count() == 0); q.click('#profCard [data-act=av-open]'); set_(q, 'g', 1); set_(q, 't', 5); q.click('[data-act=av-save]'); s = ls(q); ok('saved', s['g'] == 1 and s['t'] == 5 and s['h'] == 8 and s['at'] > 0, s); ok('portrait instead of the initial', q.locator('#profCard .av.pic').count() == 1 and 'Avatar ändern' in q.inner_text('#profCard'))
    q.reload(); q.wait_for_function('window.__AV'); tab(q, 'statistik'); ok('the figure of the streak looks like it', '#8F5B3A' in q.inner_html('#stHero .hc-fig')); q.click('.hc-fig'); ok('and all its looks', q.locator('.hero-looks li').count() == 12 and all('#8F5B3A' in x for x in q.locator('.hero-looks li').evaluate_all('l => l.map(e => e.innerHTML)'))); q.click('#profSheet [data-act=av-open]'); x = q.evaluate('JSON.stringify(__AV.draft)')
    seen = set()
    for _ in range(12): q.click('[data-act=av-dice]'); seen.add(q.evaluate('JSON.stringify(__AV.draft)'))
    ok('random ones differ and are valid', len(seen) > 10 and q.evaluate("(() => { const d = {...__AV.draft}; delete d.at; return JSON.stringify(__HERO.clean(d)) === JSON.stringify(Object.fromEntries(Object.keys(__HERO.PLAIN).map(k => [k, d[k]]))); })()")); q.click('#profSheet [data-act=prof-close]')

    # 3) every profile has its own; the name typed so far is kept
    tab(q, 'einstellungen'); q.click('[data-act=prof-add]'); q.fill('#pfMine', 'Justus'); q.fill('#pfName', 'Alex')
    with q.expect_navigation(): q.click('[data-act=prof-create]')
    q.wait_for_function('window.__AV'); tab(q, 'einstellungen'); ok('second profile starts with its initial, the first keeps its portrait', q.locator('#profCard .pr-list .av.pic').count() == 1 and q.inner_text('#who .av') == 'A'); q.click('[data-act=prof-edit] >> nth=1'); q.fill('#pfName', 'Alexander'); q.click('#profSheet [data-act=av-open]'); ok('from the profile to its avatar', 'Alexander' in q.inner_text('#profTitle')); to(q, 'face'); set_(q, 'b', 4); q.click('[data-act=av-save]'); cur = ls(q, 'mytraining-profiles-v1'); k = cur['cur']; ok('stored for this profile only', ls(q, 'mytraining-avatar-v1@' + k)['b'] == 4 and ls(q)['b'] == 0 and [x['name'] for x in cur['list']] == ['Justus', 'Alexander'], cur); ok('portrait at the top as well', q.locator('#who .av.pic').count() == 1)
    q.click('[data-act=prof-edit] >> nth=0'); q.click('#profSheet [data-act=av-open]'); to(q, 'hair'); set_(q, 'h', 11); q.click('[data-act=av-save]'); ok('the avatar of another profile can be changed too', ls(q)['h'] == 11 and ls(q, 'mytraining-avatar-v1@' + k)['h'] == 0); q.click('[data-act=prof-menu]'); ok('faces when choosing who trains', q.locator('#profSheet .av.pic').count() == 2); q.screenshot(path=out('avatar_who.png')); q.click('#profSheet .sh-foot [data-act=prof-close]')

    # 4) backup, and what somebody chose in the first version
    with q.expect_download() as d: q.click('#bakCard [data-act=export]')
    fn = out('backup_avatar.json'); d.value.save_as(fn); j = json.load(open(fn)); ok('backup holds the avatar', j['avatar']['b'] == 4, j.get('avatar')); r = page(); r.once('dialog', lambda x: x.accept()); r.set_input_files('#dataFile', fn); r.wait_for_timeout(500); tab(r, 'einstellungen'); ok('and brings it back', ls(r)['b'] == 4 and r.locator('#profCard .av.pic').count() == 1)
    r = page({'mytraining-erfolge-v1':{'seen':{}, 'goal':{}, 'guide':'', 'st':{'k':'', 'l':0}, 'look':{'t':3, 'h':2, 'at':5}}}); ok('skin tone and hair from the first version stay', (ls(r)['t'], ls(r)['h']) == (5, 3), ls(r)); r = page({'mytraining-erfolge-v1':{'seen':{}, 'goal':{}, 'guide':'', 'st':{'k':'', 'l':0}, 'look':{'t':1, 'h':0, 'at':0}}}); ok('nothing chosen then: still the initial', ls(r) is None)

    # 5) sizes
    for w, h in ((320, 568), (390, 844), (820, 1180), (1280, 720)):
        r = page(None, w, h); tab(r, 'einstellungen'); r.click('#profCard [data-act=av-open]'); bad = []
        for t in ('body', 'hair', 'face', 'wear'):
            to(r, t); v = r.evaluate("(() => { const d = document.querySelector('#profSheet'), f = document.querySelector('#avFig').getBoundingClientRect(), b = document.querySelector('[data-act=av-save]').getBoundingClientRect(); return [d.scrollWidth - d.clientWidth, f.height, b.bottom <= innerHeight, [...d.querySelectorAll('.av-tabs button, .av-tiles span')].filter(e => e.scrollWidth > e.clientWidth + 1).length]; })()")
            if v[0] > 0 or v[1] < 120 or not v[2] or v[3]: bad.append((t, v))
        ok(f'{w} × {h}: everything fits', not bad, bad)
    ok('no errors', not er, er); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
