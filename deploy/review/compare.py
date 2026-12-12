"""One 1280-wide picture of the home page: the A version the user picked next to the new one.

WHY: the brief asks for it {BRIEF #1322 "首页再加一张「A 原版 对 新版」的对比图（同样 1280 宽），让人一眼看出精致和质感加在哪里"}
     [CONFIDENCE: CONFIRMED 100% — mother's brief]
Flow: both pages shot at DPR 1 (whole page) and DPR 2 (details) by shoot.mjs -> the same boxes cropped from each
      -> laid out in HTML, whole pages on top, details below at twice their size -> Chrome draws it to one PNG.
Usage (needs Pillow): uv run --no-project --with pillow python deploy/review/compare.py <shots dir> <out.jpg|out.png>
    <shots dir> holds a1/ n1/ (DPR 1) and a2/ n2/ (DPR 2), each with home-1280.png.
"""
import base64
import io
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
COL = 630   # each side's width in the picture; 2 x 630 + 20 gap = 1280
# Detail boxes in page (CSS) pixels: x, y, width 315 (shown at 630, so twice the size), height; and what changed there.
DETAILS = [
    ((925, 345, 315, 160), 'Sparrow 卡右上角：月光从角上晕开，卡边一圈细线，整面细颗粒'),
    ((915, 680, 315, 260), '月亮右下有暗面，叶子半边暗；还是平涂'),
    ((250, 370, 315, 150), 'Curve 飞着的卡片：底边暗一点、深色卡顶边亮一点，像有厚度'),
    ((520, 600, 315, 220), '箱沿在箱子上压出一条阴影，标签下有软阴影；圆角统一'),
    ((470, 850, 315, 290), 'Effable：卡片和气泡下有很淡的投影；字在颗粒上面，干净'),
]


def uri(im):
    """PNG data URI, so the HTML needs no files next to it."""
    b = io.BytesIO()
    im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def main(shots, out):
    shots = Path(shots)
    a1, n1 = (Image.open(shots / d / 'home-1280.png').convert('RGB') for d in ('a1', 'n1'))
    a2, n2 = (Image.open(shots / d / 'home-1280.png').convert('RGB') for d in ('a2', 'n2'))
    # The two whole pages must line up box for box, or the picture would compare different layouts.
    assert a1.size == n1.size and a2.size == n2.size, (a1.size, n1.size, a2.size, n2.size)
    whole_h = round(a1.height * COL / a1.width)
    rows = []
    for (x, y, w, h), text in DETAILS:
        crop = lambda im: im.crop((x * 2, y * 2, (x + w) * 2, (y + h) * 2))  # DPR 2: one screen pixel each
        rows.append(f'<div class="pair"><img src="{uri(crop(a2))}" width="{COL}" height="{h * 2}"><img src="{uri(crop(n2))}" width="{COL}" height="{h * 2}"></div><p>{text}</p>')
    ins = base64.b64encode((REPO / 'fonts/instrument-sans-latin-wght-normal.woff2').read_bytes()).decode()
    html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Instrument Sans";font-weight:400 700;src:url(data:font/woff2;base64,{ins}) format("woff2")}}
html,body{{margin:0;background:#0b100d;color:#eaf2ed;font:500 17px/1.4 "Instrument Sans","PingFang SC",sans-serif;-webkit-font-smoothing:antialiased}}
.head,.pair{{display:flex;gap:20px;width:1280px}}
.head div{{width:{COL}px;padding:16px 6px 10px;font-weight:700;font-size:20px}}
.head div+div{{color:#7ecfa9}}
img{{display:block;border-radius:6px}}
p{{margin:8px 0 26px;padding:0 6px;color:#a3b3aa}}
h2{{margin:30px 0 4px;padding:0 6px;font-size:17px;color:#eaf2ed}}
</style></head><body>
<div class="head"><div>A 原版（用户挑的）</div><div>新版：精致 + 一点质感</div></div>
<div class="pair"><img src="{uri(a1.resize((COL, whole_h), Image.LANCZOS))}" width="{COL}" height="{whole_h}"><img src="{uri(n1.resize((COL, whole_h), Image.LANCZOS))}" width="{COL}" height="{whole_h}"></div>
<p>整页：版式、文字、卡片、颜色都没动（逐个元素量过，只有两张卡里状态行多了 2px 间距）。远看几乎一样。</p>
<h2>凑近看（局部放大 2 倍，retina 截图）</h2>
{''.join(rows)}
</body></html>'''
    with tempfile.TemporaryDirectory() as t:
        src, raw = Path(t) / 'c.html', Path(t) / 'c.png'
        src.write_text(html)
        # Tall window, then cut at the bottom of the content (the page background is one flat color).
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--user-data-dir={t}/prof', '--window-size=1280,5200', f'--screenshot={raw}', f'file://{src}'],
                       check=True, capture_output=True, timeout=90)
        im = Image.open(raw).convert('RGB')
        bg = Image.new('RGB', im.size, (11, 16, 13))
        from PIL import ImageChops
        bottom = ImageChops.difference(im, bg).getbbox()[3]
        # A .jpg at quality 92 without chroma subsampling keeps the grain (checked side by side) at under half the PNG size.
        im = im.crop((0, 0, 1280, bottom + 24))
        if str(out).endswith('.jpg'):
            im.save(out, quality=92, subsampling=0, optimize=True)
        else:
            im.save(out, optimize=True)
    print(out, Image.open(out).size, Path(out).stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
