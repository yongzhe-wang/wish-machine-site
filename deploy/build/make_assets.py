"""Makes the binary files the pages point at: the grain tile, favicon.ico, apple-touch-icon.png and the share image.

WHY: these are drawn from the brand files and the page fonts, so they are made here rather than by hand;
     the outputs are committed, the server only serves files.
Needs Pillow, rsvg-convert and Google Chrome:
    uv run --no-project --with pillow python deploy/build/make_assets.py [grain|icons|og ...]
"""
import base64
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def grain(size=200, levels=3, amax=0.12, seed=1322):
    """Fine grain: each pixel clear or a white or black speck of one of four strengths, so it reads on dark and light cards.

    The tile has two pixels per CSS pixel (the CSS lays it at 100px), so on a retina screen one speck is one
    screen pixel; a 1x screen averages four pixels and shows it fainter. White noise has no pattern to repeat,
    so a 100px period does not show. A fixed seed keeps the file the same on every run.
    Size: 200px with 3 steps is 14 KB; 256px with 4 steps was 28 KB and looked the same.
    """
    rnd = random.Random(seed)
    # palette: 0 clear, then `levels` whites, then `levels` blacks; alpha grows by step (the PNG's per-entry transparency)
    palette = [0, 0, 0] + [255, 255, 255] * levels + [0, 0, 0] * levels
    alpha = bytes([0] + [round(amax * i / levels * 255) for i in range(1, levels + 1)] * 2)
    im = Image.new('P', (size, size))
    px = im.load()
    for y in range(size):
        for x in range(size):
            v = rnd.gauss(0, 1)
            # |v| under 0.6 sigma stays clear (about 45% of pixels); each further 0.6 sigma is one step stronger
            step = min(levels, int(abs(v) / 0.6))
            px[x, y] = 0 if step == 0 else (step if v > 0 else levels + step)
    im.putpalette(palette)
    out = REPO / 'assets/grain.png'
    im.save(out, optimize=True, transparency=alpha)
    print(out.relative_to(REPO), out.stat().st_size, 'bytes')


def rsvg(svg, w, out):
    """Renders one SVG to a PNG of width w with librsvg (crisp at small sizes, no browser needed)."""
    subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(w), str(svg), '-o', str(out)], check=True)


def icons():
    """favicon.ico (16, 32, 48, each drawn at its own size) and the 180 px apple-touch-icon, all from icon D."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        # The rounded icon for browser tabs; each size is rendered on its own instead of scaled down from one.
        ims = []
        for s in (16, 32, 48):
            rsvg(REPO / 'brand/wish-machine-icon.svg', s, t / f'{s}.png')
            ims.append(Image.open(t / f'{s}.png').convert('RGBA'))
        ims[-1].save(REPO / 'favicon.ico', format='ICO', sizes=[(16, 16), (32, 32), (48, 48)], append_images=ims[:-1])
        # iOS rounds the corners itself and shows any transparency as black, so the touch icon is the square one.
        rsvg(REPO / 'brand/wish-machine-icon-square.svg', 180, t / 'touch.png')
        Image.open(t / 'touch.png').convert('RGB').save(REPO / 'apple-touch-icon.png', optimize=True)
    for f in ('favicon.ico', 'apple-touch-icon.png'):
        print(f, (REPO / f).stat().st_size, 'bytes')


def og():
    """The 1200x630 share image: the wordmark and the main line, drawn by Chrome from HTML with the site's own font."""
    logo = (REPO / 'brand/wish-machine-logo-long-on-dark.svg').read_text()
    paths = re.findall(r'<path [^>]*/>', logo)
    machine = re.search(r'<g transform="translate\(2365 0\)">(.*)</g></svg>', logo).group(1)
    ins = base64.b64encode((REPO / 'fonts/instrument-sans-latin-wght-normal.woff2').read_bytes()).decode()
    # Same layout as the home page hero: "Wish" and "Machine" share one line, the main line sits under it.
    # No grain: at the size a link preview shows it cannot be seen, and it made the PNG ten times larger (229 KB).
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Instrument Sans";font-weight:400 700;src:url(data:font/woff2;base64,{ins}) format("woff2")}}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#111814}}
body{{position:relative;display:flex;flex-direction:column;justify-content:center;padding:0 84px;box-sizing:border-box;color:#eaf2ed;font:400 46px/1.3 "Instrument Sans",sans-serif;-webkit-font-smoothing:antialiased}}
.logo{{display:flex;justify-content:space-between;margin-top:20px}}
.logo svg{{display:block;height:auto;overflow:visible}}
.wish{{width:35.72%}}.machine{{width:60.63%}}
p{{margin:44px 0 0;letter-spacing:-.006em}}
</style></head><body>
<div class="logo"><svg class="wish" viewBox="11 -830 2155 846">{paths[0]}{paths[1]}</svg><svg class="machine" viewBox="21 -830 3658 846">{machine}</svg></div>
<p>We make consumer apps and games.</p>
</body></html>'''
    with tempfile.TemporaryDirectory() as t:
        src, raw = Path(t) / 'og.html', Path(t) / 'og.png'
        src.write_text(html)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--user-data-dir={t}/prof', '--window-size=1200,630', f'--screenshot={raw}', f'file://{src}'],
                       check=True, capture_output=True, timeout=60)
        im = Image.open(raw).convert('RGB')
        assert im.size == (1200, 630), im.size
        im.save(REPO / 'assets/og.png', optimize=True)
    print('assets/og.png', (REPO / 'assets/og.png').stat().st_size, 'bytes')


if __name__ == '__main__':
    jobs = {'grain': grain, 'icons': icons, 'og': og}
    for name in sys.argv[1:] or list(jobs):
        jobs[name]()
