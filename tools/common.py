"""Shared settings for the check scripts: where the app runs, which browser opens it, where pictures go.

Environment variables (all optional):
  MYTRAINING_URL   address of the running app, default http://localhost:8765/
  MYTRAINING_OUT   folder for screenshots and downloads, default tools/out/
  CHROME           path to a Chrome or Chromium program; otherwise Playwright's own Chromium is used
"""
import os
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = os.environ.get('MYTRAINING_URL', 'http://localhost:8765/')
OUT = pathlib.Path(os.environ.get('MYTRAINING_OUT', ROOT / 'tools' / 'out'))
OUT.mkdir(parents=True, exist_ok=True)


def launch_args():
    """Arguments for playwright's chromium.launch()."""
    exe = os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
    args = {'args': ['--no-sandbox']}
    if exe:
        args['executable_path'] = exe
    return args


def out(name):
    """Path for a file in the output folder."""
    return str(OUT / name)


# the exercises live in areas of the tab Übungen, profiles, sync and backup behind the gear
AREAS = ('heim', 'geraete', 'sprung', 'mobility', 'pilates')


def go_js(where):
    """JavaScript that opens a tab, an area of the tab Übungen or the settings the way a finger does."""
    sel = '[data-act=settings]' if where == 'einstellungen' else f'.tabbar a[data-tab={"uebungen" if where in AREAS else where}]'
    area = f"(document.querySelector('#areas [data-v={'heim' if where == 'uebungen' else where}]') || {{click(){{}}}}).click();" if where in AREAS or where == 'uebungen' else ''
    return f"(() => {{ if ('{where}' !== 'einstellungen' || document.querySelector('#app').dataset.tab !== 'einstellungen') (document.querySelector('{sel}') || document.querySelector('.tabbar a[data-tab=infos]')).click(); {area} }})()"


# unfolds all workouts of the plan
OPEN_ALL = "(b => b && b.textContent === 'Alle aufklappen' && b.click())(document.querySelector('[data-act=wk-all]'))"


def choose(q, *ids):
    """Picks exercises in the open sheet „Übungen hinzufügen“ or „Übung tauschen“ and closes it (for playwright's sync API)."""
    if q.locator('#exPick [data-pk=clear]').count():
        q.click('#exPick [data-pk=clear]')
    for i in ids:
        q.click(f'#exPick li[data-ex="{i}"] [data-pk=set]')
    if q.locator('#exPick[open]').count():
        q.click('#exPick .sh-foot [data-pk=done]')


async def achoose(pg, *ids):
    """The same for the async API."""
    if await pg.locator('#exPick [data-pk=clear]').count():
        await pg.click('#exPick [data-pk=clear]')
    for i in ids:
        await pg.click(f'#exPick li[data-ex="{i}"] [data-pk=set]')
    if await pg.locator('#exPick[open]').count():
        await pg.click('#exPick .sh-foot [data-pk=done]')


def month_js(day):
    """JavaScript that leafs back in the calendar until this day is on the screen; two days ago can be last month."""
    return f"(() => {{ for (let i = 0; i < 400 && !document.querySelector('.cd[data-date=\"{day}\"]'); i++) document.querySelector('[data-act=cal-prev]').click(); }})()"


# the congratulation after an entry would lie over the next step; tests about something else switch it off
CALM = "HTMLDialogElement.prototype.showModal = (o => function(){ if (this.id !== 'cheer') return o.call(this); })(HTMLDialogElement.prototype.showModal);"
