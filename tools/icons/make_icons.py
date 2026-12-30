"""App-Symbol: rot schattierte Kettlebell auf dunklem Grund (Rot #E50914 und #B20710, Grund #141414 bis Schwarz).

Zeichnet das Symbol als SVG, rendert es mit Chromium und schreibt alle Größen nach icons/
(icon.svg, icon-512, icon-192, apple-touch-icon 180, favicon-32, icon-maskable-512) sowie eine Vorschau nach tools/out/.

  python3 tools/icons/make_icons.py
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
import sys; sys.path.insert(0, str(ROOT / 'tools'))
from common import launch_args, out
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image

def svg(scale=1.0):
    # Kettlebell on a 1024 canvas: body circle with a flat base, thick handle arch. Gradients only, no filters.
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1024" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#141414"/>
      <stop offset="1" stop-color="#000000"/>
    </linearGradient>
    <radialGradient id="glow" cx="512" cy="600" r="520" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#E50914" stop-opacity=".07"/>
      <stop offset="1" stop-color="#E50914" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="body" cx="440" cy="560" r="360" fx="410" fy="520" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#FF3A40"/>
      <stop offset=".5" stop-color="#E50914"/>
      <stop offset="1" stop-color="#B20710"/>
    </radialGradient>
    <radialGradient id="core" cx="660" cy="820" r="330" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#5C0306" stop-opacity=".55"/>
      <stop offset="1" stop-color="#5C0306" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="spec" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(418 520) rotate(-35) scale(120 78)">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/>
      <stop offset=".6" stop-color="#FFFFFF" stop-opacity=".12"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="handle" x1="300" y1="190" x2="720" y2="520" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#F0111C"/>
      <stop offset="1" stop-color="#B20710"/>
    </linearGradient>
    <linearGradient id="hgloss" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity=".0"/>
      <stop offset=".25" stop-color="#FFFFFF" stop-opacity=".30"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="rim" x1="0" y1="820" x2="0" y2="888" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#3A0204" stop-opacity="0"/>
      <stop offset="1" stop-color="#3A0204" stop-opacity=".45"/>
    </linearGradient>
    <radialGradient id="shadow" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(512 900) scale(270 36)">
      <stop offset="0" stop-color="#000" stop-opacity=".6"/>
      <stop offset="1" stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="bodyClip"><path d="M512 362 a278 278 0 0 1 233 430 L 745 792 Q 700 888 600 888 L 424 888 Q 324 888 279 792 A278 278 0 0 1 512 362 Z"/></clipPath>
  </defs>
  <rect width="1024" height="1024" fill="url(#bg)"/>
  <rect width="1024" height="1024" fill="url(#glow)"/>
  <g transform="translate(512 560) scale({scale}) translate(-512 -560)">
    <ellipse cx="512" cy="900" rx="270" ry="36" fill="url(#shadow)"/>
    <path d="M334 520 L 318 336 Q 310 200 446 196 L 578 196 Q 714 200 706 336 L 690 520"
          fill="none" stroke="url(#handle)" stroke-width="92" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M300 410 L 296 336 Q 290 182 440 176 L 560 176" transform="translate(14 22)"
          fill="none" stroke="url(#hgloss)" stroke-width="14" stroke-linecap="round"/>
    <g clip-path="url(#bodyClip)">
      <rect x="200" y="340" width="624" height="560" fill="url(#body)"/>
      <rect x="200" y="340" width="624" height="560" fill="url(#core)"/>
      <rect x="200" y="340" width="624" height="560" fill="url(#spec)"/>
      <rect x="200" y="780" width="624" height="120" fill="url(#rim)"/>
    </g>
  </g>
</svg>'''

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_args())
        pg = await b.new_page(viewport={"width":1024,"height":1024})
        for name, sc in (("icon-1024.png", 1.0), ("maskable-1024.png", 0.80)):
            await pg.set_content(f'<html><body style="margin:0;background:#000">{svg(sc)}</body></html>')
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=out(name), clip={"x":0,"y":0,"width":1024,"height":1024})
        await b.close()

ICONS = ROOT / 'icons'
asyncio.run(main())
(ICONS / 'icon.svg').write_text(svg(1.0))
big = Image.open(out('icon-1024.png')).convert('RGB')
mask = Image.open(out('maskable-1024.png')).convert('RGB')
for n, s in (('icon-512.png',512), ('icon-192.png',192), ('apple-touch-icon.png',180), ('favicon-32.png',32)):
    big.resize((s, s), Image.LANCZOS).save(ICONS / n, optimize=True)
mask.resize((512,512), Image.LANCZOS).save(ICONS / 'icon-maskable-512.png', optimize=True)
# preview: icon with iOS-like rounded mask at a few sizes on a light and a dark wallpaper
prev = Image.new('RGB', (1100, 420), '#ECEEEA')
from PIL import ImageDraw
def rounded(img, s):
    im = img.resize((s, s), Image.LANCZOS)
    m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).rounded_rectangle([0,0,s-1,s-1], radius=int(s*.2237), fill=255)
    return im, m
dark = Image.new('RGB', (550, 420), '#3B4A63'); prev.paste(dark, (550, 0))
for x0 in (0, 550):
    for (s, x) in ((300, 30), (120, 360), (60, 470)):
        im, m = rounded(big, s); prev.paste(im, (x0 + x, 60), m)
prev.save(out('icon_preview.png'))
print('ok')
