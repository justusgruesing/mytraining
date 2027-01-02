"""Copy the 3D figure sources from tools/3d/ into index.html.

index.html stays the single file the app runs from. This script replaces three marked parts in it:
  - the styles from "/* 3D figures */" up to </style>          <- tools/3d/style3d.css
  - the script block "3D figures (drag to rotate)" up to the
    "animation controller" heading                               <- tools/3d/engine3d.js, exercises3d.js, machines3d.js, barbell3d.js,
                                                                    cable3d.js, dumbbell3d.js, single3d.js, pilates3d.js, reformer3d.js, loop3d.js, lat3d.js, guide3d.js, player3d.js
  - the line "const SPEECH = …"                                   <- tools/stimme/tabelle.json

Usage (from the repository folder):
  python3 tools/build3d.py             update index.html
  python3 tools/build3d.py --release   also count up the cache name in sw.js, so installed apps show "Neu laden"
  python3 tools/build3d.py --check     only report whether index.html matches the sources
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / '3d'
JS_START = '/* ================= 3D figures (drag to rotate) ================= */\n'
JS_END = '/* ================= animation controller ================= */'
CSS_START = '\n/* 3D figures */\n'


def read(name):
    return (SRC / name).read_text(encoding='utf-8')


def build(html):
    a = html.index(CSS_START) + 1
    b = html.index('</style>', a)
    html = html[:a] + read('style3d.css') + html[b:]
    js = ("const P3D = (() => {\n'use strict';\n" + read('engine3d.js') + "\n" + read('exercises3d.js') + "\n"
          + read('machines3d.js') + "\n" + read('barbell3d.js') + "\n" + read('cable3d.js') + "\n"
          + read('dumbbell3d.js') + "\n" + read('single3d.js') + "\n" + read('pilates3d.js') + "\n" + read('reformer3d.js') + "\n" + read('loop3d.js') + "\n" + read('lat3d.js') + "\n" + read('guide3d.js') + "\n" + read('player3d.js') + "\n})();\n\n")
    # what the trainer of the guided workout says, with the times in the sound files of the four voices (written by tools/stimme/sprechen.py)
    table = json.loads((ROOT / 'tools' / 'stimme' / 'tabelle.json').read_text(encoding='utf-8'))
    line = 'const SPEECH = ' + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ';\n'
    html = re.sub(r'^const SPEECH = .*\n', lambda m: line, html, count=1, flags=re.M)
    a = html.index(JS_START) + len(JS_START)
    b = html.index(JS_END, a)
    return html[:a] + js + html[b:]


def main():
    index = ROOT / 'index.html'
    old = index.read_text(encoding='utf-8')
    new = build(old)
    if '--check' in sys.argv:
        print('index.html matches tools/3d' if new == old else 'index.html differs from tools/3d: run python3 tools/build3d.py')
        sys.exit(0 if new == old else 1)
    index.write_text(new, encoding='utf-8')
    print('index.html', 'updated' if new != old else 'unchanged')
    if '--release' in sys.argv:
        sw = ROOT / 'sw.js'
        text = sw.read_text(encoding='utf-8')
        m = re.search(r"const CACHE = 'mytraining-v(\d+)';", text)
        n = int(m.group(1)) + 1
        sw.write_text(text.replace(m.group(0), f"const CACHE = 'mytraining-v{n}';"), encoding='utf-8')
        print(f'sw.js: cache mytraining-v{n}')


if __name__ == '__main__':
    main()
