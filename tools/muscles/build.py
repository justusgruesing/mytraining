"""Puts prototyp-muskeln.html together: page.html + model.txt + the two fonts of index.html.

  python3 tools/muscles/build.py            write the page
  python3 tools/muscles/build.py --check    only report whether the page is up to date
"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; OUT = ROOT / 'prototyp-muskeln.html'
page = (HERE / 'page.html').read_text(encoding='utf-8')
fonts = re.findall(r'^@font-face\{[^}]*\}', (ROOT / 'index.html').read_text(encoding='utf-8'), re.M); assert len(fonts) == 2, len(fonts)
for mark, text in (('/*FONTS*/', '\n'.join(fonts)), ('/*MODEL*/', (HERE / 'model.txt').read_text(encoding='utf-8').strip())):
    assert page.count(mark) == 1, mark; page = page.replace(mark, text)
if '--check' in sys.argv:
    ok = OUT.exists() and OUT.read_text(encoding='utf-8') == page; print('prototyp-muskeln.html is', 'up to date' if ok else 'NOT up to date'); sys.exit(not ok)
OUT.write_text(page, encoding='utf-8'); print(f'{OUT.name}: {len(page.encode())//1024} KB')
