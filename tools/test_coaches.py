"""Checks the four coaches, the figures that belong to the trainer voices: their names and pictures on the cards, in the sheet and in the
settings, the greeting at the start with gestures and a mouth that follows the voice, the change to the small picture and to the exercise
figure, the breaks between rounds and sides, the farewell, pausing, muting, going back, reduced motion and the layout on five screens.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_coaches.py
"""
import sys
from common import CALM, URL, go_js, launch_args, out
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, str(info)[:700] if not cond else '')
    if not cond: errors.append(name)

WHO = ['rw', 'rm', 'ew', 'em']
HOST = "document.querySelector('.gd-fig').dataset.host"
# what can be seen of coach and exercise figure
SEEN = "(() => { const o = s => { const e = document.querySelector(s); return e ? +getComputedStyle(e).opacity : 0; }; return [o('.gd-co'), o('.gd-bub'), o('.gd-fig .gfig:not(.off)')].map(x => Math.round(x * 10) / 10); })()"
# is the mouth open? the open one is filled dark red
MOUTH = "s => { const p = document.querySelector(s + ' .h-mouth path'); return p.getAttribute('fill') === '#7A2420' ? p.getBBox().height : 0; }"

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); er = []
    def page(w=390, h=844, guide=None, **kw):
        c = b.new_context(viewport={'width':w, 'height':h}, has_touch=True, **kw); c.add_init_script(CALM); q = c.new_page(); q.on('pageerror', lambda e: er.append(str(e))); q.goto(URL)
        q.evaluate("g => { localStorage.clear(); localStorage.setItem('mytraining-tour-v1', '1'); if (g) localStorage.setItem('mytraining-guide-v1', JSON.stringify(g)); }", guide); q.reload(); q.wait_for_function('!!window.__GD'); return q
    def start(q, ids=('pihundred', 'pisaw')):
        q.evaluate('l => __GD.open(l)', list(ids)); q.click('[data-act=gd-go]')
    def end(q):
        q.click('[data-act=gd-quit]'); q.click('[data-act=gd-end]')
        if q.locator('.gd-fin').count(): q.click('[data-act=gd-shut]')
    ready = lambda q: q.wait_for_function('__GD.run && !__GD.run.load'); t_ = lambda q: q.evaluate('__GD.run.t'); cue = lambda q, n: q.evaluate('n => __GD.run.C.segs[0].cues[n].on', n)
    # longest opening of the mouth within ms
    def speaks(q, sel, ms=1500): return q.evaluate("async ([s, ms]) => { const f = " + MOUTH + "; let m = 0; const t0 = performance.now(); while (performance.now() - t0 < ms){ m = Math.max(m, f(s)); await new Promise(r => requestAnimationFrame(r)); } return m; }", [sel, ms])
    arms = lambda q, s='.gd-co': q.evaluate("s => document.querySelector(s + ' .h-arms').innerHTML", s)

    # 1) the figures themselves
    q = page(); d = q.evaluate("""() => { const {CREW, Hero} = __CREW, W = Object.keys(CREW), box = document.createElement('div'), out = []; box.style.cssText = 'position:fixed;left:0;top:0;width:240px;height:322px'; document.body.append(box);
      for (const w of W) for (const [n, l] of Object.entries({rest:[CREW[w].rest], hi:[CREW[w].hi], say:CREW[w].say, go:[CREW[w].go]})) for (const a of l){ const c = CREW[w]; box.innerHTML = Hero.coach(c.A, c.O, 'all', a); const r = box.querySelector('svg').getBBox(); if (r.x < 0 || r.x + r.width > 240 || r.y < -6 || r.y + r.height > 317 || /NaN|undefined/.test(box.innerHTML)) out.push([w, n, Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]); }
      box.remove(); return {W, same:W.join() === Object.keys(__GD.WHO).join(), out, looks:new Set(W.map(w => JSON.stringify(CREW[w].A))).size, tints:new Set(W.map(w => CREW[w].tint)).size}; }""")
    ok('one coach for every voice, all different', d['same'] and d['looks'] == 4 and d['tints'] == 4, d); ok('every gesture stays inside the picture', not d['out'], d['out'])
    d = q.evaluate("(() => { const {Hero} = __CREW, h = Hero.own(Hero.PLAIN); return [/h-arms|h-mouth|h-eyes/.test(h), h.length]; })()"); ok('avatars are drawn as before', not d[0], d)

    # 2) choosing
    q.evaluate(go_js('pilates')); q.click('#guideCard [data-act=gd-open]'); ok('a picture for each of the four, with name and sample', q.locator('#guideSel .g-pic svg.hero').count() == 4 and q.locator('#guideSel .g-vo .tbtn').count() == 4 and 'Wer trainiert dich?' in q.inner_text('.g-say'))
    q.locator('.g-say').scroll_into_view_if_needed(); a = arms(q, '#guideSel .g-pic[data-who=ew]'); q.click('#guideSel .g-pic[data-who=ew]', force=True); ok('a tap on the picture chooses', q.evaluate('__GD.set.who') == 'ew' and q.is_checked('[name=gWho][value=ew]')); q.wait_for_timeout(900); z = arms(q, '#guideSel .g-pic[data-who=ew]'); q.wait_for_timeout(200); ok('the chosen coach waves', a != z and z != arms(q, '#guideSel .g-pic[data-who=ew]')); q.wait_for_timeout(2600); z = arms(q, '#guideSel .g-pic[data-who=ew]'); q.wait_for_timeout(300); ok('and then stands still', z == arms(q, '#guideSel .g-pic[data-who=ew]'))
    q.click('#guideSel .g-vo:has([value=rm]) [data-act=gd-probe]'); q.wait_for_function('__GD.Snd.sounding'); ok('a sample: the one who speaks moves the lips, without being chosen', speaks(q, '#guideSel .g-pic[data-who=rm]') > 4 and q.evaluate('__GD.set.who') == 'ew' and speaks(q, '#guideSel .g-pic[data-who=em]', 300) == 0); q.click('#guideSel .g-vo:has([value=rm]) [data-act=gd-probe]'); q.wait_for_timeout(900); ok('stopped: mouth closed', speaks(q, '#guideSel .g-pic[data-who=rm]', 300) == 0)
    q.screenshot(path=out('coaches_choose.png')); q.click('#guideSel .g-close'); q.wait_for_timeout(100)

    # 2b) on the cards and in the settings
    q = page(guide={'who':'rm'}); d = q.evaluate("Object.values(__GD.WHO).map(x => x[0])"); ok('four names, all different', d == ['Nora', 'Elias', 'Romy', 'Marlon'], d); q.evaluate(go_js('pilates')); q.locator('#guideCard').scroll_into_view_if_needed(); ok('card: picture and name of the coach', q.get_attribute('#guideCard .g-pic', 'data-who') == 'rm' and q.locator('#guideCard .g-pic svg').is_visible() and q.evaluate("document.querySelector('#guideCard select').selectedOptions[0].textContent") == 'Elias, ruhig'); q.focus('#guideCard select'); q.select_option('#guideCard select', 'em'); q.wait_for_timeout(700); a = arms(q, '#guideCard .g-pic'); q.wait_for_timeout(150)
    ok('another one chosen: new picture, waving, the focus stays', q.get_attribute('#guideCard .g-pic', 'data-who') == 'em' and a != arms(q, '#guideCard .g-pic') and q.evaluate("document.activeElement.matches('#guideCard select')")); ok('all three cards show the same coach', q.evaluate("[...document.querySelectorAll('.gcard .g-pic')].map(x => x.dataset.who).join()") == 'em,em,em'); q.click('[data-act=settings]'); ok('settings: four round pictures with names', q.locator('#voCard .g-pic.face svg').count() == 4 and [x.split('\n')[0] for x in q.locator('#voCard label.opt').all_inner_texts()] == d and q.is_checked('#voCard [value=em]'), q.locator('#voCard label.opt').all_inner_texts())
    q.locator('#voCard').scroll_into_view_if_needed(); q.click('#voCard .g-vo:has([value=ew]) [data-act=gd-probe]'); q.wait_for_function('__GD.Snd.sounding'); ok('settings: the sample moves the lips', speaks(q, '#voCard .g-pic[data-who=ew]') > 4); q.click('#voCard .g-vo:has([value=ew]) [data-act=gd-probe]'); q.click('#voCard .g-vo:has([value=ew]) label'); ok('settings: chosen, the cards follow', q.evaluate('__GD.set.who') == 'ew' and q.get_attribute('#guideCardK .g-pic', 'data-who') == 'ew')

    for w in (320, 390, 500, 820, 1180):
        q = page(w, 800); q.click('[data-act=settings]'); d = q.evaluate("[...document.querySelectorAll('#voCard .g-vo')].map(v => { const a = document.createRange(), b = v.querySelector('.tbtn'); a.selectNodeContents(v.querySelector('label>span')); return Math.round(b.getBoundingClientRect().left - a.getBoundingClientRect().right); })"); ok(f'settings, {w} px: names and buttons side by side, the buttons have a name', len(d) == 4 and min(d) >= 4 and q.evaluate("[...document.querySelectorAll('#voCard .tbtn')].every(b => b.getAttribute('aria-label') && b.offsetHeight >= 40 && b.offsetWidth >= 40)"), d)

    # 3) the greeting of a course
    for w in WHO:
        q = page(guide={'who':w}); start(q); ok(f'{w}: the coach is there at once, the exercise figure is not', q.evaluate(HOST) == 'big' and q.evaluate("document.querySelector('.gd-co .hero') !== null")); ready(q); q.wait_for_function('__GD.run.t > 1.2'); q.wait_for_timeout(200); s = q.evaluate(SEEN)
        ok(f'{w}: large, and alone', s == [1, 0, 0], s); ok(f'{w}: says so to a screen reader', q.evaluate("document.querySelector('.gd-fig').getAttribute('aria-label')") == q.evaluate('w => __GD.WHO[w][0]', w) + ' begrüßt dich'); a = arms(q); q.wait_for_timeout(160); ok(f'{w}: waves', a != arms(q)); m = speaks(q, '.gd-co', 1800); ok(f'{w}: the mouth follows the voice', 4 < m < 16, m); ok(f'{w}: background in the colour of the coach', q.evaluate("getComputedStyle(document.querySelector('.gd')).backgroundColor") == q.evaluate("w => { const d = document.createElement('i'); d.style.color = __CREW.CREW[w].tint; document.body.append(d); const c = getComputedStyle(d).color; d.remove(); return c; }", w))
        if w == 'ew': q.screenshot(path=out('coaches_hello.png'))
        q.evaluate('__GD.tick(__GD.run.C.segs[0].cues[1].on - __GD.run.t)'); q.wait_for_timeout(700); s = q.evaluate(SEEN); ok(f'{w}: as soon as the position is explained, the exercise figure is large and the coach small', q.evaluate(HOST) == 'small' and s == [0, 1, 1], s); m = speaks(q, '.gd-bub', 1500); ok(f'{w}: the small one speaks', m > 4, m)
        q.evaluate("(() => { let n = 0; while (__GD.run.C.segs[__GD.run.i].k === 'in' && n++ < 400) __GD.tick(.1); })()"); q.wait_for_timeout(700); s = q.evaluate(SEEN); ok(f'{w}: with the first exercise the coach steps aside', q.evaluate(HOST) == 'off' and s == [0, 0, 1], s); ok(f'{w}: and the colour goes back', q.evaluate("getComputedStyle(document.querySelector('.gd')).backgroundColor") == 'rgb(221, 230, 225)')
        q.click('[data-act=gd-back]'); q.wait_for_timeout(700); ok(f'{w}: back to the beginning, the coach is back', q.evaluate('__GD.run.i') == 0 and q.evaluate(SEEN) == [1, 0, 0], q.evaluate(SEEN)); end(q); ok(f'{w}: closed, nothing is left', not q.locator('.gd-co').count() and not q.evaluate("document.querySelector('#guide').open"))

    # 4) a circuit, pausing, muting, without the voice
    q = page(guide={'who':'em'}); start(q, ('swing', 'pushup', 'goblet')); ready(q); q.evaluate('__GD.tick(__GD.run.C.segs[0].cues[1].on - __GD.run.t + .3)'); q.wait_for_timeout(600); ok('circuit: stays large, there is no position to show', q.evaluate(HOST) == 'big' and q.evaluate(SEEN) == [1, 0, 0], q.evaluate(SEEN)); q.evaluate("(() => { const s = __GD.run.C.segs[0], z = s.cues[s.cues.length - 1]; __GD.tick(z.on + z.d + .4 - __GD.run.t); })()"); q.wait_for_timeout(600); a = arms(q); q.wait_for_timeout(120); ok('circuit: both fists pump before the start', a != arms(q) and a.count('M') > 4)
    q.click('.gd-play'); q.wait_for_timeout(250); a = arms(q); q.wait_for_timeout(400); ok('pause: the coach stands still', a == arms(q)); q.click('.gd-play'); end(q)
    start(q); ready(q); q.wait_for_function('__GD.run.t > 1.5'); q.click('[data-act=gd-mute]'); q.wait_for_timeout(350); ok('muted: gestures go on, the lips rest', speaks(q, '.gd-co', 600) == 0); end(q)
    q = page(guide={'who':'rw', 'voice':False}); start(q); q.wait_for_function('__GD.run.t > 1.5'); a = arms(q); q.wait_for_timeout(200); ok('without the voice the coach still greets', q.evaluate(HOST) == 'big' and a != arms(q) and speaks(q, '.gd-co', 500) == 0); end(q)
    q = page(guide={'who':'ew'}, reduced_motion='reduce'); start(q); ready(q); q.wait_for_function('__GD.run.t > 1.6'); a = arms(q); q.wait_for_timeout(250); ok('reduced motion: greets with a raised hand, but nothing moves', a == arms(q) and speaks(q, '.gd-co', 400) == 0 and q.evaluate("getComputedStyle(document.querySelector('.gd-co .h-up')).animationName") == 'none'); end(q)

    # 4b) breaks and farewell
    UNTIL = "f => { const g = new Function('s', 'R', 'return ' + f); let n = 0; while (__GD.run && !g(__GD.run.C.segs[__GD.run.i], __GD.run) && n++ < 90000) __GD.tick(.05); }"; until = lambda q, f: q.evaluate(UNTIL, f); HOSTED = "document.querySelector('.gd').classList.contains('hosted')"
    for w in ('rw', 'em'):
        q = page(guide={'who':w}); start(q, ('swing', 'pushup')); ready(q); until(q, "s.k === 'prep' && s.r === 1 && s.n === 1 && R.t > 1"); q.wait_for_timeout(600); ok(f'{w}: between two exercises the coach stays away', q.evaluate(HOST) == 'off'); until(q, "s.r === 2 && s.n === 0 && s.k === 'prep' && R.t > .1"); q.wait_for_timeout(900); ok(f'{w}: break after the round: large, speaking, with the own colour', q.evaluate(HOST) == 'big' and q.evaluate(SEEN) == [1, 0, 0] and q.evaluate(HOSTED) and speaks(q, '.gd-co') > 4, q.evaluate(SEEN)); ok(f'{w}: a screen reader hears who it is', 'in der Pause' in q.evaluate("document.querySelector('.gd-fig').getAttribute('aria-label')"))
        until(q, "s.r === 2 && s.n === 0 && R.t > 25"); q.wait_for_timeout(500); ok(f'{w}: nothing is said: the mouth rests', speaks(q, '.gd-co', 400) == 0); until(q, "s.r === 2 && s.n === 0 && R.t > s.fig[1].on"); q.wait_for_timeout(900); ok(f'{w}: in time for the explanation the exercise figure takes over', q.evaluate(HOST) == 'off' and q.evaluate(SEEN) == [0, 0, 1] and not q.evaluate(HOSTED), q.evaluate(SEEN)); until(q, "s.k === 'work' && R.t > 1"); q.wait_for_timeout(400); ok(f'{w}: nobody distracts during the exercise', q.evaluate(HOST) == 'off')
        until(q, "s.k === 'out' && R.t > .3"); q.wait_for_timeout(900); a = arms(q); ok(f'{w}: the farewell, large', q.evaluate(HOST) == 'big' and q.evaluate(SEEN) == [1, 0, 0] and 'verabschiedet' in q.evaluate("document.querySelector('.gd-fig').getAttribute('aria-label')")); until(q, 'false'); q.wait_for_timeout(700); ok(f'{w}: at the end the coach is on the last page', q.locator('.gd-win svg').is_visible() and 'Geschafft!' in q.inner_text('.gd-fin')); a = arms(q, '.gd-win'); q.wait_for_timeout(200); ok(f'{w}: and moves' if w == 'em' else f'{w}: hands together', (a != arms(q, '.gd-win')) == (w == 'em')); q.click('[data-act=gd-shut]'); q.wait_for_timeout(50); ok(f'{w}: closed', not q.locator('.gd-win').count())
    q = page(guide={'who':'ew'}); start(q, ('picircle', 'pisaw')); ready(q); until(q, "s.k === 'side' && R.t > 1"); q.wait_for_timeout(700); ok('change of sides: a small picture that speaks, the figure stays', q.evaluate(HOST) == 'small' and q.evaluate(SEEN) == [0, 1, 1] and speaks(q, '.gd-bub') > 4, q.evaluate(SEEN)); until(q, "s.k === 'work' && s.side === 2 && R.t > .5"); q.wait_for_timeout(600); ok('with the second side it is gone', q.evaluate(HOST) == 'off'); q.click('[data-act=gd-quit]'); q.click('[data-act=gd-end]'); q.wait_for_timeout(900) if q.locator('.gd-win').count() else None; ok('ended early: waves good-bye', 'Gut trainiert' in q.inner_text('.gd-fin') and q.locator('.gd-win svg').count() == 1)
    # every exercise with two sides: the small picture covers nothing
    for w, h in ((390, 844), (844, 390)):
        q = page(w, h, guide={'who':'em'}); bad = []; seen = 0
        for i in q.evaluate("__GD.ORDER.filter(i => __GD.course([i], 'mittel').segs.some(s => s.k === 'side'))"):
            start(q, (i,)); ready(q); until(q, "s.k === 'side' && R.t > .2"); q.wait_for_timeout(120)
            for t in (1.2, 1.5, 2, 2): 
                q.evaluate('t => { for (let k = 0; k < t * 20 && __GD.run.C.segs[__GD.run.i].k === "side"; k++) __GD.tick(.05); }', t); q.wait_for_timeout(380)
                d = q.evaluate("(() => { if (document.querySelector('.gd-fig').dataset.host !== 'small' || __GD.run.stage.moving) return null; const e = document.querySelector('.gd-bub'), f = document.querySelector('.gd-fig').getBoundingClientRect(), d = e.offsetHeight, x = f.left + (e.classList.contains('right') ? f.width - 8 - d / 2 : 8 + d / 2), y = f.top + e.offsetTop + d / 2; let m = 999; for (const o of document.querySelectorAll('.gfig:not(.off) .p3-ol')){ const r = o.getBoundingClientRect(); if (r.width) m = Math.min(m, Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom)) - d / 2); } return m; })()")
                if d is not None: seen += 1
                if d is not None and d < -5: bad.append((i, round(d)))
            end(q)
        ok(f'{w} × {h}: on changing sides the small picture covers no figure', not bad and seen > 15, (bad, seen))

    # 5) layout
    for w, h in ((320, 568), (390, 844), (844, 390), (820, 1180), (1180, 820)):
        q = page(w, h, guide={'who':'ew'}); q.evaluate("l => __GD.open(l)", ['pihundred']); q.locator('.g-say').scroll_into_view_if_needed(); d = q.evaluate("(() => { const bad = []; for (const v of document.querySelectorAll('.g-tiles .g-vo')){ const r = v.getBoundingClientRect(), t = v.querySelector('label>span'), b = v.querySelector('.tbtn').getBoundingClientRect(); if (t.scrollWidth > t.clientWidth + 1) bad.push('text ' + t.textContent); if (b.width < 44 || b.height < 44 || b.right > r.right + 1) bad.push('button'); } const s = document.querySelector('#guideSel'); if (s.scrollWidth > s.clientWidth) bad.push('sheet'); return bad; })()"); ok(f'{w} × {h}: names and buttons fit', not d, d)
        q.click('[data-act=gd-go]'); ready(q); q.wait_for_timeout(700); d = q.evaluate("(() => { const f = document.querySelector('.gd-fig').getBoundingClientRect(), L = [...document.querySelectorAll('.gd-co .hero .h-up, .gd-co .hero ellipse')].map(x => x.getBoundingClientRect()); return L.every(r => r.top > f.top - 6 && r.bottom < f.bottom + 6 && r.left > f.left - 6 && r.right < f.right + 6) && Math.max(...L.map(r => r.height)) > f.height * .5; })()"); ok(f'{w} × {h}: the coach fills the space and stays in it', d)
        q.evaluate('__GD.tick(__GD.run.C.segs[0].cues[1].on - __GD.run.t)'); q.wait_for_timeout(700); d = q.evaluate("(() => { const a = document.querySelector('.gd-bub').getBoundingClientRect(), x = a.x + a.width / 2, y = a.y + a.height / 2; let m = 999; for (const e of document.querySelectorAll('.gfig:not(.off) .p3-ol')){ const r = e.getBoundingClientRect(); if (r.width) m = Math.min(m, Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom)) - a.width / 2); } return [a.width, m]; })()"); ok(f'{w} × {h}: the small picture does not touch the figure', d[0] >= 48 and d[1] > 4, d); end(q)
    ok('no script errors', not er, er[:3]); b.close()
print(f'\n{len(done)} checks, {len(errors)} failed'); sys.exit(1 if errors else 0)
