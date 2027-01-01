"""Test: die Figuren zeigen das gewählte Gewicht.

Prüft: Glocken wechseln Farbe, Größe und Zahl auf der Karte und im Trainingsplan, zwei Glocken beim Gorilla Row, eigene Glocken-Auswahl, Scheiben auf
Langhantel, Landmine und Beinpresse, Größe und Zahl der Kurzhanteln, Zahl und Höhe im Gewichtsstapel, andere Haltung bei Sit-up, Dead Bug und Seitstütz mit Gewicht, und dass alles nach dem
Neuladen stimmt. Bricht mit Exit-Code 1 ab, wenn etwas nicht stimmt.

  python3 tools/test_figure_weight.py
"""
import asyncio
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import go_js, URL, launch_args, OPEN_ALL
from playwright.async_api import async_playwright

fails = []
PINK, YELLOW, GREEN = '#EE7BB0', '#F0B400', '#2E9A55'
# what is really drawn: bells [number, colour, radius], visible round plates [colour, radius], number on the stack and height of the lifted block
READ = """root => { const svg = document.querySelector(root + ' svg.f3'), on = e => { for (; e && e !== svg; e = e.parentNode) if (e.getAttribute('display') === 'none') return false; return true; };
  const bells = [...svg.querySelectorAll('.kb-t')].filter(on).map(t => { const c = t.parentNode.querySelector('circle'); return [+t.textContent, c.getAttribute('fill'), +c.getAttribute('r')]; });
  const p = __P3D.players().find(x => x.root.contains(svg));
  const pl = p.fig3.props.filter(q => q.tint && q.grp && on(q.grp)).map(q => q.body.getAttribute('fill')), num = svg.querySelector('.m-num');
  return {bells, plates:pl, num:num ? num.textContent : null, n:p.frames.length, label:p.frames.map(f => f.label).join(' | ')}; }"""


def check(name, ok, info=''):
    print(('ok    ' if ok else 'FEHLER') + ' ' + name + (f'  ({info})' if info != '' else ''))
    if not ok:
        fails.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        ctx = await b.new_context(viewport={'width': 1024, 'height': 1366})
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL); await pg.wait_for_timeout(500)
        tab = lambda t: pg.evaluate(go_js(t))
        fig = lambda root: pg.evaluate('(' + READ + ")('" + root + "')")

        async def tap(ex, kg):
            await pg.click(f'#ex-{ex} .wbtn[data-kg="{kg}"]')

        async def only(ex, *kgs):   # select exactly these bells
            for kg in kgs:
                if await pg.get_attribute(f'#ex-{ex} .wbtn[data-kg="{kg}"]', 'aria-pressed') != 'true':
                    await tap(ex, kg)
            for x in await pg.eval_on_selector_all(f'#ex-{ex} .wbtn[aria-pressed=true]', 'l => l.map(e => +e.dataset.kg)'):
                if x not in kgs:
                    await tap(ex, x)

        # 1) single bell on the card
        await tab('uebungen'); r = {}
        for kg, col in ((8, PINK), (16, YELLOW), (24, GREEN)):
            await only('goblet', kg); f = await fig('#ex-goblet'); r[kg] = f['bells'][0][2]
            check(f'Goblet Squat mit {kg} kg', len(f['bells']) == 1 and f['bells'][0][:2] == [kg, col], f['bells'])
        check('Schwerere Glocke ist größer', r[8] < r[16] < r[24], r)
        await tap('goblet', 8); check('Zwei gewählt: die zuletzt angetippte', (await fig('#ex-goblet'))['bells'][0][0] == 8)
        await tap('goblet', 8); check('Wieder abgewählt: die andere', (await fig('#ex-goblet'))['bells'][0][0] == 24)
        await tap('goblet', 24); check('Nichts gewählt: letzte Glocke bleibt', (await fig('#ex-goblet'))['bells'][0][0] == 24)
        await tap('goblet', 8)
        ids = await pg.evaluate("[...document.querySelectorAll('#exlist .ex')].filter(e => e.querySelector('.wbtn') && e.querySelector('.kb-t')).map(e => e.id.slice(3))")
        bad = []
        for ex in ids:
            for kg in (8, 24):
                await only(ex, kg)
                if {x[0] for x in (await fig(f'#ex-{ex}'))['bells']} != {kg}:
                    bad.append((ex, kg))
        check('Jede Übung mit Glocke folgt der Auswahl', len(ids) > 25 and not bad, bad or len(ids))

        # 2) two bells at once
        await only('gorillarow', 8, 24); f = await fig('#ex-gorillarow')
        check('Gorilla Row mit zwei Glocken', sorted(x[0] for x in f['bells']) == [8, 24], f['bells'])
        await only('gorillarow', 16); f = await fig('#ex-gorillarow')
        check('Gorilla Row, nur eine Größe gewählt', [x[0] for x in f['bells']] == [16, 16], f['bells'])

        # 3) mat exercises are held differently with a weight
        for ex, word in (('situp', 'Hörnern'), ('deadbug', 'beiden Händen'), ('sideplank', 'oberen Arm')):
            for x in await pg.eval_on_selector_all(f'#ex-{ex} .wbtn[aria-pressed=true]', 'l => l.map(e => +e.dataset.kg)'):
                await tap(ex, x)
            a = await fig(f'#ex-{ex}'); await tap(ex, 8); w = await fig(f'#ex-{ex}'); await tap(ex, 8); z = await fig(f'#ex-{ex}')
            check(f'{ex}: ohne Gewicht keine Glocke, mit 8 kg andere Haltung', not a['bells'] and [x[0] for x in w['bells']] == [8] and word in w['label'] and word not in a['label'] and w['n'] == a['n'] and not z['bells'], w['label'])
        await tap('situp', 16)

        # 4) barbell, landmine, leg press, stack
        await tab('geraete')

        async def kg(ex, v):
            await pg.fill(f'#ex-{ex} .kg-in', str(v).replace('.', ',')); await pg.keyboard.press('Tab')
            return await fig(f'#ex-{ex}')
        hint = lambda ex: pg.inner_text(f'#ex-{ex} .pl-hint')
        B20, Y15, G10, W5, R2, S1 = '#2D6CD2', YELLOW, GREEN, '#C9CED3', '#D5392B', '#8B939C'
        for v, side, text in ((20, [], 'nur die Stange'), (42.5, [G10, S1], '10 + 1,25 kg'), (60, [B20], '20 kg'), (105, [B20, B20, R2], '20 + 20 + 2,5 kg'), (100, [B20, B20], '20 + 20 kg')):
            f = await kg('bbsquat', v); h = await hint('bbsquat')
            check(f'Kniebeuge mit {v} kg', sorted(f['plates']) == sorted(side*2) and text in h, h)
        check('Zu wenig für die Stange', 'leichter als' in (await kg('bbsquat', 15) and await hint('bbsquat')))
        await kg('bbsquat', 72.5)
        for v, side in ((20, []), (30, [G10]), (47.5, [B20, W5, R2]), (35, [Y15])):
            f = await kg('lmrow', v); check(f'Landmine-Rudern mit {v} kg', sorted(f['plates']) == sorted(side), await hint('lmrow'))
        f = await kg('legpress', 100); check('Beinpresse mit 100 kg: 2 × 50', sorted(f['plates']) == sorted([B20, B20, G10]*2), f['plates'])
        await kg('legpress', 500); check('Beinpresse mit 500 kg bleibt im Bild', await pg.evaluate("(() => { const s = document.querySelector('#ex-legpress svg.f3'), a = s.getBoundingClientRect(); return __P3D.players().find(p => p.ex.id === 'legpress').fig3.props.filter(q => q.tint && q.grp && q.grp.getAttribute('display') !== 'none').every(q => { const b = q.grp.getBoundingClientRect(); return b.left > a.left && b.right < a.right; }); })()"))
        h = {}
        for v in (20, 52.5, 90):
            f = await kg('latpull', v)
            h[v] = await pg.evaluate("(() => { const q = __P3D.players().find(p => p.ex.id === 'latpull').fig3.props.find(q => q.num); return q.grp.getBBox().height; })()")
            check(f'Stapel zeigt {v} kg', f['num'] == str(v).replace('.', ','), f['num'])
        check('Mehr Gewicht: höherer Block', h[20] < h[52.5] < h[90], h)
        nums = await pg.evaluate("[...document.querySelectorAll('#machlist .ex')].filter(e => e.querySelector('.m-num')).map(e => [e.id.slice(3), e.querySelector('.m-num').textContent, e.querySelector('.kg-in').value])")
        check('Zahl im Stapel = eingestelltes Gewicht, alle Maschinen', len(nums) == 25 and all(a == c for _, a, c in nums), nums)

        q = "(() => { const p = __P3D.players().find(p => p.ex.id === '%s'), h = p.fig3.props.filter(q => q.cyl && q.num); return {n:h.length, r:+h[0].rr.toFixed(2), t:[...new Set(h.map(q => q.txt.textContent).filter(Boolean))]}; })()"
        r = {}
        for ex, n in (('dbbench', 4), ('dbrow', 2)):
            for v in (4, 12.5, 30):
                await kg(ex, v); x = await pg.evaluate(q % ex); r[v] = x['r']
                check(f'{ex}: Kurzhantel mit {v} kg', x['n'] == n and x['t'] == [str(v).replace('.', ',')], x)
            check(f'{ex}: schwerere Hantel ist größer', r[4] < r[12.5] < r[30], r)

        # 4b) optional weight: calf raises with a bell, the back extension bench with a plate in front of the chest
        disc = "(() => { const p = __P3D.players().find(p => p.ex.id === 'hyperext'), d = p.fig3.props.find(q => q.cyl && q.num); return {on:!!(d.on ? d.on(p.fig3.kg[0]) : 1), r:d.r(p.fig3.kg[0]), t:d.txt ? d.txt.textContent : '', label:p.labelEl.textContent, field:document.querySelector('#ex-hyperext .kg-in').value, minus:document.querySelector('#ex-hyperext [data-d=\"-1\"]').getAttribute('aria-disabled')}; })()"
        a = await pg.evaluate(disc); check('Rückenstrecker-Bank: zuerst ohne Gewicht', a['field'] == '0' and not a['on'] and a['minus'] == 'true' and 'Gewicht' not in a['label'] and 'Zusatzgewicht' in await pg.inner_text('#ex-hyperext .wsel'), a)
        await pg.click('#ex-hyperext [data-act=mkg][data-d="1"]'); await pg.wait_for_timeout(200); w = await pg.evaluate(disc); check('Rückenstrecker-Bank: Plus legt die erste Scheibe dazu', w['field'] == '2,5' and w['on'] and w['minus'] is None and 'Gewicht' in w['label'], w)
        await kg('hyperext', 15); x = await pg.evaluate(disc); check('Rückenstrecker-Bank: schwerere Scheibe ist größer', x['r'] > w['r'], [w['r'], x['r']]); await kg('hyperext', 0); z = await pg.evaluate(disc); check('Rückenstrecker-Bank: mit 0 wieder ohne Gewicht', not z['on'] and z['field'] == '0' and z['label'] == a['label'], z)
        check('Rückenstrecker-Bank: 0 wird nicht gespeichert', await pg.evaluate("!('hyperext' in JSON.parse(localStorage.getItem('kb-homegym-plan-v1') || '{}').weights)"))
        await tab('uebungen')
        a = await fig('#ex-calfboth'); await tap('calfboth', 16); w = await fig('#ex-calfboth'); await tap('calfboth', 16); z = await fig('#ex-calfboth'); check('Wadenheben beidbeinig: Gewicht ist freiwillig', not a['bells'] and [x[0] for x in w['bells']] == [16] and not z['bells'], [a['bells'], w['bells'], z['bells']])
        a = await fig('#ex-calfraise'); await tap('calfraise', a['bells'][0][0]); z = await fig('#ex-calfraise'); check('Wadenheben einbeinig: Glocke lässt sich abwählen', a['bells'] and not z['bells'], [a['bells'], z['bells']])

        # 5) the same exercise in the plan panel: starts with the chosen weight and follows it, both ways
        await tab('uebungen'); await only('goblet', 16); await tab('plan'); await pg.evaluate(OPEN_ALL)
        row = pg.locator('details.pi', has=pg.locator('summary', has_text='Goblet Squat')).first
        await row.locator('summary').click(); await pg.wait_for_timeout(300)
        shown = lambda: pg.evaluate("__P3D.players().filter(p => p.ex.id === 'goblet').map(q => q.fig3.bells[0].w)")
        before = await shown(); await row.locator('.wbtn[data-kg="24"]').click(); after = await shown()
        check('Trainingsplan: Karte und Plan zeigen dieselbe Glocke', before == [16, 16] and after == [24, 24], [before, after])
        await row.locator('.wbtn[data-kg="16"]').click()

        # 6) other bells than 8, 16, 24
        await pg.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
        await tab('uebungen')
        here = await pg.evaluate("document.querySelector('[data-act=bell][data-kg=\"32\"]').closest('.tabpanel').dataset.tab"); await tab(here)
        await pg.click('[data-act=bell][data-kg="32"]'); await tab('uebungen'); await only('goblet', 32); f = await fig('#ex-goblet')
        check('Eigene Glocke mit 32 kg', f['bells'][0][0] == 32 and f['bells'][0][1] not in (PINK, YELLOW, GREEN), f['bells'])

        # 7) after a reload
        await pg.reload(); await pg.wait_for_timeout(500)
        f, s, q, m = await fig('#ex-goblet'), await fig('#ex-situp'), await fig('#ex-bbsquat'), await fig('#ex-latpull')
        check('Nach dem Neuladen gleich', f['bells'][0][0] == 32 and s['bells'][0][0] == 16 and sorted(q['plates']) == sorted([B20, W5, S1]*2) and m['num'] == '90', [f['bells'], s['bells'], len(q['plates']), m['num']])

        # 8) every plate combination adds up
        wrong = await pg.evaluate("(() => { const out = []; for (let k = 1.25; k <= 250; k += 1.25){ const p = __P3D.plates(k), t = p.list.reduce((a, x) => a + x.w, 0); if (Math.abs(t - k) > 1e-6 || p.list.length > 15) out.push(k); } return out; })()")
        check('Scheiben ergeben immer das Gewicht (1,25 bis 250 kg je Seite)', not wrong, wrong[:5])
        check('Keine Seitenfehler', not errs, errs or '')
        await b.close()
    print('\n' + ('Alles in Ordnung.' if not fails else f'{len(fails)} Fehler: ' + ', '.join(fails)))
    return 1 if fails else 0

sys.exit(asyncio.run(main()))
