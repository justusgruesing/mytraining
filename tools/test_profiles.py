"""Checks the profiles: separate data, adding, copying, changing, deleting, opening a backup, old data untouched.

  python3 -m http.server 8765 --bind 127.0.0.1 &
  python3 tools/test_profiles.py
"""
import datetime, json, sys
from common import CALM, go_js, URL, launch_args, out, OPEN_ALL
from playwright.sync_api import sync_playwright

errors = []; done = []
def ok(name, cond, info=''):
    done.append(name); print(('ok   ' if cond else 'FAIL ') + name, info if not cond or info else '')
    if not cond: errors.append(name)
today = datetime.date.today(); day = lambda n: str(today - datetime.timedelta(days=n))
LOG = {day(1):'A', day(3):'B'}; SESS = {day(1):{'A':{'warm':True, 'items':[{'id':'goblet', 's':4, 'r':10, 'kg':[16], 'done':True}]}}}

with sync_playwright() as p:
    b = p.chromium.launch(**launch_args()); c = b.new_context(viewport={'width':390, 'height':800}, has_touch=True, is_mobile=True, accept_downloads=True); c.add_init_script(CALM); pg = c.new_page(); er = []; pg.on('pageerror', lambda e: er.append(str(e)))
    ls = lambda k: pg.evaluate('k => JSON.parse(localStorage.getItem(k) || "null")', k); tab = lambda t: pg.evaluate(go_js(t))
    def loaded(): pg.wait_for_function('window.__KB'); pg.wait_for_timeout(150)
    pg.goto(URL); pg.evaluate("([l, s]) => { localStorage.setItem('mytraining-log-v1', l); localStorage.setItem('mytraining-sessions-v1', s); localStorage.setItem('mytraining-bells-v1', '[8,12,16]'); }", [json.dumps(LOG), json.dumps(SESS)]); pg.reload(); loaded()

    # 1) one person: nothing new in the way, nothing written
    ok('one profile: no switch at the top', not pg.is_visible('#who')); ok('no profile data written yet', ls('mytraining-profiles-v1') is None); ok('sync stays hidden without a server', not pg.is_visible('#syncCard'))
    tab('einstellungen'); ok('card in the settings', 'Mein Profil' in pg.inner_text('#profCard') and 'Abgleich' not in pg.inner_text('#profCard'))

    # 2) add a second person
    pg.click('[data-act=prof-add]'); pg.click('[data-act=prof-create]'); ok('asks for the own name first', 'deinen Namen' in pg.inner_text('.pr-err')); pg.fill('#pfMine', 'Justus'); pg.click('[data-act=prof-create]'); ok('asks for the new name', 'einen Namen' in pg.inner_text('.pr-err'))
    pg.fill('#pfName', ' justus '); pg.click('[data-act=prof-create]'); ok('no name twice', 'gibt es schon' in pg.inner_text('.pr-err')); before = pg.evaluate("JSON.stringify([localStorage.getItem('mytraining-log-v1'), localStorage.getItem('mytraining-sessions-v1'), localStorage.getItem('mytraining-bells-v1')])")
    pg.fill('#pfName', 'Alex'); pg.click('.pcols [data-c="4"]')
    with pg.expect_navigation(): pg.keyboard.press('Tab'); pg.click('[data-act=prof-create]')
    loaded(); P = ls('mytraining-profiles-v1'); a = P['list'][1]['id']; ok('second profile is active', P['cur'] == a and [x['name'] for x in P['list']] == ['Justus', 'Alex'] and P['list'][1]['c'] == 4 and 'Alex' in pg.inner_text('#who'), (P, a, pg.inner_text('#who')))
    tab('kalender'); ok('own, empty calendar', pg.locator('.cd.done').count() == 0); ok('bells are taken over', ls('mytraining-bells-v1@' + a) == [8, 12, 16]); ok('data of the first profile untouched', pg.evaluate("JSON.stringify([localStorage.getItem('mytraining-log-v1'), localStorage.getItem('mytraining-sessions-v1'), localStorage.getItem('mytraining-bells-v1')])") == before)

    # 3) changes stay in the active profile
    pg.click(f'.cd[data-date="{day(0)}"]'); pg.click('#daySheet .sh-opt[data-k="C"]'); pg.click('#daySheet [data-act=day-close]'); tab('infos'); pg.click('#bellSet [data-kg="24"]')
    ok('entry and bells are stored for Alex only', ls('mytraining-log-v1@' + a) == {day(0):'C'} and day(0) not in ls('mytraining-log-v1') and ls('mytraining-bells-v1@' + a) == [8, 12, 16, 24] and ls('mytraining-bells-v1') == [8, 12, 16])
    pg.evaluate("scrollTo({top:0, behavior:'instant'})"); pg.click('[data-act=prof-menu]'); pg.screenshot(path=out('profiles_menu.png'))
    with pg.expect_navigation(): pg.click('#profSheet [data-id=p1]')
    loaded(); tab('kalender'); ok('back: own calendar is there', pg.locator('.cd.done').count() == len([d for d in LOG if d[:7] == str(today)[:7]]) and 'Justus' in pg.inner_text('#who')); tab('statistik'); ok('statistics belong to the profile', pg.locator('.st-tile .val').first.inner_text() == '2')

    # 4) copy the plan of a profile, without the weights
    tab('plan'); pg.evaluate(OPEN_ALL); pg.click('[data-act=edit]'); pg.fill('[data-act=title][data-wi="0"]', 'Mein Workout'); pg.click('[data-act=edit]'); tab('uebungen'); pg.click('#ex-goblet .wbtn[data-kg="12"]'); tab('einstellungen'); pg.click('[data-act=prof-add]'); ok('own name is known now', pg.locator('#pfMine').count() == 0); pg.fill('#pfName', 'Kim'); pg.click('[name=pfPlan][value=copy]')
    with pg.expect_navigation(): pg.click('[data-act=prof-create]')
    loaded(); k = ls('mytraining-profiles-v1')['cur']; pl = ls('mytraining-plan-v1@' + k) or ls('kb-homegym-plan-v1@' + k); ok('plan copied, weights not', pl['workouts'][0]['title'] == 'Mein Workout' and not pl['weights'] and 'goblet' in ls('kb-homegym-plan-v1')['weights'])

    # 5) backup carries the name; opened as a new profile it leaves the others alone
    pg.click('[data-act=prof-menu]')
    with pg.expect_navigation(): pg.click('#profSheet [data-id=p1]')
    loaded(); tab('kalender')
    with pg.expect_download() as dl: (tab('einstellungen'), pg.click('#bakCard [data-act=export]'))
    f = out('backup_profile.json'); dl.value.save_as(f); j = json.load(open(f)); ok('backup is named after the person', dl.value.suggested_filename == 'mytraining-sicherung-justus.json' and j['profile'] == 'Justus' and j['log'] == LOG)
    j['profile'] = 'Mia'; json.dump(j, open(f, 'w')); tab('einstellungen'); keep = pg.evaluate("JSON.stringify(Object.entries(localStorage).filter(([k]) => /log|sessions|plan/.test(k)).sort())")
    pg.set_input_files('#profFile', f); pg.wait_for_selector('#pfName'); ok('name comes from the file', pg.input_value('#pfName') == 'Mia')
    with pg.expect_navigation(): pg.click('[data-act=prof-create]')
    loaded(); m = ls('mytraining-profiles-v1')['cur']; ok('backup became a profile of its own', ls('mytraining-log-v1@' + m) == LOG and ls('mytraining-sessions-v1@' + m)[day(1)]['A']['items'][0]['id'] == 'goblet'); ok('all other data unchanged', pg.evaluate("m => JSON.stringify(Object.entries(localStorage).filter(([k]) => /log|sessions|plan/.test(k) && !k.endsWith('@' + m)).sort())", m) == keep)
    asked = []; pg.once('dialog', lambda d: (asked.append(d.message), d.dismiss())); tab('kalender'); pg.set_input_files('#dataFile', f); pg.wait_for_timeout(400); ok('import names the profile it goes into', asked and 'In das Profil „Mia“' in asked[0], asked)

    # 6) rename and delete
    tab('einstellungen'); pg.click(f'[data-act=prof-edit][data-id={a}]'); pg.fill('#pfName', 'Alexander'); pg.keyboard.press('Enter'); ok('renamed', 'Alexander' in pg.inner_text('#profCard') and not pg.is_visible('#profSheet'))
    pg.click(f'[data-act=prof-edit][data-id={a}]'); pg.once('dialog', lambda d: d.dismiss()); pg.click('[data-act=prof-del]'); ok('delete can be cancelled', ls('mytraining-log-v1@' + a) is not None); pg.once('dialog', lambda d: d.accept()); pg.click('[data-act=prof-del]'); pg.wait_for_timeout(200)
    ok('deleted with all its data', not pg.evaluate("a => Object.keys(localStorage).some(k => k.endsWith('@' + a))", a) and len(ls('mytraining-profiles-v1')['list']) == 3)
    pg.click(f'[data-act=prof-edit][data-id={m}]'); pg.once('dialog', lambda d: d.accept())
    with pg.expect_navigation(): pg.click('[data-act=prof-del]')
    loaded(); ok('deleting the active one leads to another', ls('mytraining-profiles-v1')['cur'] == 'p1' and ls('mytraining-log-v1') == LOG)
    # the very first profile can go as well
    tab('einstellungen'); pg.click('[data-act=prof-edit][data-id=p1]'); pg.once('dialog', lambda d: d.accept())
    with pg.expect_navigation(): pg.click('[data-act=prof-del]')
    loaded(); P = ls('mytraining-profiles-v1'); ok('first profile deleted, last one stays', P['cur'] == k and len(P['list']) == 1 and ls('mytraining-log-v1') is None and not pg.is_visible('#who')); tab('einstellungen'); pg.click(f'[data-act=prof-edit][data-id={k}]'); ok('the last profile cannot be deleted', pg.locator('[data-act=prof-del]').count() == 0); pg.click('[data-act=prof-close]')
    # damaged list
    pg.evaluate("localStorage.setItem('mytraining-profiles-v1', '{\"cur\":\"px\",\"list\":[{\"id\":\"../x\"},7]}')"); pg.reload(); loaded(); n = pg.locator('#profCard .pr-list li').count(); tab('kalender'); ok('damaged list does not stop the app', n == 1 and pg.locator('.cd').count() > 27)
    ok('nothing wider than the screen', pg.evaluate('document.documentElement.scrollWidth') <= 390); ok('no errors', not er, str(er)); b.close()
print(f'{len(done) - len(errors)} of {len(done)} checks passed'); sys.exit(bool(errors))
