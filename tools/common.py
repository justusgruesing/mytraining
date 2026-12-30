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
