"""Builds wish-machine.com as plain static files: one HTML file per page at its real path in the repo root.

WHY: the site moved from one file with hash routes to real pages
    {BRIEF #1322 "改成多页的静态站，每页一个真路径，不用 HASH 路由"}
    [CONFIDENCE: CONFIRMED 100% — mother's brief]
    Caddy serves the repo root as it is ({deploy/gce-startup.sh "ROOT * /SRV/SITE"}; .git and deploy/ are hidden),
    so what this script writes is what goes live; this script itself sits in deploy/ and is never served.
Flow: read the brand files and arts.py -> render every page with one shared <head>, header and footer
      -> write them (or, with --check, compare them with the files on disk) -> sitemap.xml, robots.txt, security.txt.
Run after changing a page, arts.py or assets/site.css:
    python3 deploy/build/build.py            write everything
    python3 deploy/build/build.py --check    exit 1 if any committed file differs from what this script makes
"""
import hashlib
import json
import re
import sys
from html import escape
from pathlib import Path

import arts

REPO = Path(__file__).resolve().parents[2]
SITE = 'https://wish-machine.com'
# The date the legal pages were written; a constant, not the build date, so a rebuild does not change it.
# {BRIEF #1322 "写上「LAST UPDATED DECEMBER 11, 2026」"} [CONFIDENCE: CONFIRMED 100% — mother's brief]
UPDATED = '2026-12-11'
UPDATED_TEXT = 'December 11, 2026'
MAIL_TO = 'andrewwang@wish-machine.com'


def v(rel):
    """Short content hash for a URL query: Caddy sends no Cache-Control, so a changed file must get a new URL."""
    return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()[:8]


# ---------------------------------------------------------------- brand marks, taken from the brand files as drawn
logo = (REPO / 'brand/wish-machine-logo-long-on-dark.svg').read_text()
paths = re.findall(r'<path [^>]*/>', logo)
wish_letters, wish_star = paths[0], paths[1]
machine_inner = re.search(r'<g transform="translate\(2365 0\)">(.*)</g></svg>', logo).group(1)
# The home hero sets "Wish" and "Machine" as two drawings, so on a phone they can wrap onto two lines.
WISH = f'<svg class="wish" viewBox="11 -830 2155 846" aria-hidden="true">{wish_letters}{wish_star}</svg>'
MACHINE = f'<svg class="machine" viewBox="21 -830 3658 846" aria-hidden="true">{machine_inner}</svg>'
WORD = logo.replace('<svg xmlns="http://www.w3.org/2000/svg"', '<svg class="word" aria-hidden="true"', 1)
ICON_D = (REPO / 'brand/wish-machine-icon.svg').read_text().strip()


def mark(cls):
    """Icon D inline, with a class for its size; it is decoration next to text that names the company."""
    return ICON_D.replace('<svg xmlns="http://www.w3.org/2000/svg"', f'<svg class="{cls}" aria-hidden="true"', 1)


# ---------------------------------------------------------------- product icons, as the products ship them
ICONS = REPO / 'deploy/build/icons'


def icon_curve(p):
    """Curve's app icon, with its gradient id prefixed so two copies on a page do not collide."""
    s = (ICONS / 'curve.svg').read_text().strip()
    s = s.replace('id="t"', f'id="{p}t"').replace('url(#t)', f'url(#{p}t)')
    return s.replace('<svg xmlns="http://www.w3.org/2000/svg"', '<svg class="app" aria-hidden="true"', 1)


def icon_effable():
    """Effable's app icon, without its comments and its own label (the card's heading names it)."""
    s = (ICONS / 'effable.svg').read_text()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'\s+role="img" aria-label="Effable"', '', s)
    s = s.replace('<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"', '<svg class="app" viewBox="0 0 64 64" aria-hidden="true"', 1)
    return re.sub(r'>\s+<', '><', s).strip()


def icon_sparrow(p):
    """Sparrow's draft icon, with every id prefixed and its own label dropped."""
    s = (ICONS / 'sparrow-draft.svg').read_text()
    for i in ['d6c-torso', 'd6c-head', 'd6c-all', 'd6c-wing', 'glow', 'sky']:
        s = s.replace(f'id="{i}"', f'id="{p}{i}"').replace(f'url(#{i})', f'url(#{p}{i})')
    s = re.sub(r'\s+role="img" aria-label="Sparrow app icon"', '', s)
    s = s.replace('<svg xmlns="http://www.w3.org/2000/svg"', '<svg class="app" aria-hidden="true"', 1)
    return re.sub(r'>\s+<', '><', s).strip()


WSICON = '<img class="app" src="/assets/img/wishstar-icon.webp" width="160" height="160" alt="">'
# The address may break only after the @ on a narrow phone; the domain half never splits.
MAIL = 'andrewwang@<wbr><span>wish-machine.com</span>'
MAIL_LINK = f'<a href="mailto:{MAIL_TO}">{MAIL}</a>'
DOWN = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2.5v8M4.5 7.5 8 11l3.5-3.5M3 13.5h10" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# ---------------------------------------------------------------- pages
# Every word on the pages below is copied from content.md (cut where needed, never added to),
# except Brand, Privacy and Terms, which the brief asks for and words as short facts.
# {CONTENT.MD:3 "每条最多两句；不写副标题、说明句；不加这里没有的段落。需要更短可以删，不要加。"}
# [CONFIDENCE: CONFIRMED 100% — the copy file handed over with the brief]
home = f'''
<section class="hero">
<h1 class="logo"><span class="vh">Wish Machine</span>{WISH}{MACHINE}</h1>
<p class="lead">We make consumer apps and games.</p>
</section>
<div class="bento">
<article class="card grain curve">
<div class="art">{arts.curve('hc')}</div>
<div class="txt"><h2>Curve</h2><p>Let your AI message other people's AIs.</p><a class="btn" href="https://curve.wish-machine.com">Open Curve</a></div>
</article>
<article class="card grain wishstar full">
<div class="art">{arts.wishstar('hw')}</div>
<div class="txt"><h2><a class="stretch" href="/products/wishstar/">Wishstar</a></h2><p>A calm star map for iPhone.</p><p class="status">Coming soon</p></div>
</article>
<article class="card grain sparrow">
<div class="art">{arts.sparrow('hs')}</div>
<div class="txt"><h2>Sparrow</h2><p>A short prayer for your day, read aloud.</p><p class="status">In the works</p></div>
</article>
<article class="card grain effable">
<div class="art">{arts.effable('he')}</div>
<div class="txt"><h2>Effable</h2><p>Put your AI in your LinkedIn link.</p><a class="btn" href="https://effable.me">Join the waitlist</a></div>
</article>
<address class="card grain mail">
<p>Write to us at {MAIL_LINK}</p>
{arts.envelope()}
</address>
<article class="card grain factory">
<div class="txt"><p><a class="stretch" href="/about/">Built by a software factory that improves itself.</a></p></div>
<div class="art">{arts.factory('hf')}</div>
</article>
</div>'''

products = f'''
<div class="ph"><h1>Products</h1></div>
<div class="grid2">
<article class="card grain pc curve">
<div class="art">{arts.curve('pc', 'xMidYMin meet')}</div>
<div class="txt"><div class="name">{icon_curve('pci')}<h2>Curve</h2></div><p>Let your AI message other people's AIs.</p>
<ul class="tags"><li class="tag live">Live <span>early test</span></li><li class="tag">Web</li><li class="tag">MCP</li></ul>
<a class="btn" href="https://curve.wish-machine.com">Open Curve</a></div>
</article>
<article class="card grain pc wishstar full">
<div class="art">{arts.wishstar('pw')}</div>
<div class="txt"><div class="name">{WSICON}<h2><a class="stretch" href="/products/wishstar/">Wishstar</a></h2></div><p>A calm star map for iPhone.</p>
<ul class="tags"><li class="tag soon">Coming soon</li><li class="tag">iPhone</li><li class="tag">Apple Watch</li></ul></div>
</article>
<article class="card grain pc sparrow">
<div class="art">{arts.sparrow('ps')}</div>
<div class="txt"><div class="name">{icon_sparrow('psi')}<h2>Sparrow</h2></div><p>A short prayer for your day, read aloud.</p>
<ul class="tags"><li class="tag works">In the works</li><li class="tag">iPhone</li></ul></div>
</article>
<article class="card grain pc effable">
<div class="art">{arts.effable('pe')}</div>
<div class="txt"><div class="name">{icon_effable()}<h2>Effable</h2></div><p>Put your AI in your LinkedIn link.</p>
<ul class="tags"><li class="tag wait">Waitlist</li><li class="tag">Web</li></ul>
<a class="btn" href="https://effable.me">Join the waitlist</a></div>
</article>
</div>'''

wishstar = f'''
<p class="crumb"><a href="/products/">Products</a></p>
<section class="card grain wsh full">
<div class="art">{arts.wishstar('ww')}</div>
<div class="txt"><img class="app" src="/assets/img/wishstar-icon.webp" width="160" height="160" alt=""><h1>Wishstar</h1><p class="one">A calm star map for iPhone.</p>
<ul class="tags"><li class="tag soon">Coming soon</li><li class="tag">iPhone</li><li class="tag">Apple Watch</li></ul></div>
</section>
<div class="shots">
<figure class="card shot s1"><figcaption>Hold your phone up to see stars, planets and constellations.</figcaption><div class="scr"><img src="/assets/img/wishstar-sky.webp" width="500" height="842" loading="lazy" decoding="async" alt="Wishstar showing the sky with constellation lines"></div></figure>
<figure class="card shot s2"><figcaption>Tonight shows the one thing worth going out for.</figcaption><div class="scr"><img src="/assets/img/wishstar-tonight.webp" width="500" height="842" loading="lazy" decoding="async" alt="Wishstar Tonight screen"></div></figure>
<figure class="card shot s3"><figcaption>Saw a moving light? Wishstar finds the satellite.</figcaption><div class="scr"><img src="/assets/img/wishstar-identify.webp" width="500" height="768" loading="lazy" decoding="async" alt="Wishstar naming the International Space Station"></div></figure>
</div>
<div class="notes">
<div class="card note n1"><p>No ads. No subscription. No account.</p></div>
<div class="card note n2"><p>Free. Plus is a one-time $2.99.</p></div>
<div class="card note n3"><a href="/privacy/">Privacy</a><a href="/contact/">Support</a></div>
</div>'''

about = f'''
<div class="ph"><h1>Wish Machine, Inc.</h1></div>
<div class="about">
<section class="card grain how">
<div class="art">{arts.factory('af')}</div>
<ul class="steps"><li>{arts.g_machine()}AI agents build, test and ship each app.</li><li>{arts.g_loop()}Every build feeds back into the factory.</li><li>{arts.g_person()}People decide what ships.</li></ul>
</section>
<div class="card fact f1">{arts.ico_flag()}<p>Founded 2026</p></div>
<div class="card fact f2">{arts.ico_doc()}<p>Delaware C&nbsp;corporation</p></div>
<div class="card fact f3">{arts.ico_devices()}<p>Consumer apps and games for the web and iPhone</p></div>
</div>'''

contact = f'''
<div class="ph"><h1>Contact</h1></div>
<div class="contact">
<address class="card grain mail big">
<p>Write to us at {MAIL_LINK}</p>
{arts.envelope()}
</address>
<article class="card brandtile">{mark('mk')}<p><a class="stretch" href="/brand/">Press and brand: logos and icons</a></p></article>
</div>'''


def dl(href, label):
    """A download button for one brand file; same-origin, so the download attribute keeps the file's own name."""
    return f'<a class="btn" href="{href}" download>{DOWN}{label}</a>'


# Brand: the long wordmark and icon D, straight from the files already in brand/.
# {BRIEF #1322 "BRAND 页：长版字标和图标 D 的下载链接，文件就是仓库里现有的 BRAND/"} [CONFIDENCE: CONFIRMED 100% — mother's brief]
brand = f'''
<div class="ph"><h1>Brand</h1></div>
<div class="brand">
<section class="card bk on-dark">
<div class="stage"><img src="/brand/wish-machine-logo-long-on-dark.svg" width="6033" height="846" alt="Wish Machine logo, light letters for dark backgrounds"></div>
<div class="row"><h2>Logo on dark</h2><p class="dl">{dl('/brand/wish-machine-logo-long-on-dark.svg', 'SVG')}{dl('/brand/wish-machine-logo-long-on-dark.png', 'PNG')}</p></div>
</section>
<section class="card bk on-light">
<div class="stage"><img src="/brand/wish-machine-logo-long-on-light.svg" width="6033" height="846" alt="Wish Machine logo, dark letters for light backgrounds"></div>
<div class="row"><h2>Logo on light</h2><p class="dl">{dl('/brand/wish-machine-logo-long-on-light.svg', 'SVG')}{dl('/brand/wish-machine-logo-long-on-light.png', 'PNG')}</p></div>
</section>
<section class="card bk icon">
<div class="stage"><img src="/brand/wish-machine-icon.svg" width="1024" height="1024" alt="Wish Machine icon: a yellow star and a red dot"></div>
<div class="row"><h2>Icon</h2><p class="dl">{dl('/brand/wish-machine-icon.svg', 'SVG')}{dl('/brand/wish-machine-icon-square.svg', 'Square SVG')}{dl('/brand/wish-machine-icon-1024.png', 'PNG')}</p></div>
</section>
</div>'''


def legal(title, items):
    """A legal page: the title, the date, then one short statement per row."""
    rows = ''.join(f'<li>{i}</li>' for i in items)
    return f'''
<div class="ph"><h1>{title}</h1><p class="date">Last updated {UPDATED_TEXT}.</p></div>
<section class="card legal"><ul>{rows}</ul></section>'''


# Privacy: only what is checked to be true. The site sets no cookies and runs no scripts (the CSP below forbids
# scripts); Curve's and Effable's own policies answer 200 and Effable's says {"EFFABLE IS OPERATED BY WISH-MACHINE"}.
# {BRIEF #1322 "网站本身不用 COOKIE、不用统计、不追踪；各产品有自己的隐私政策" … "拿不准的事不要写"}
# [CONFIDENCE: CONFIRMED 95% — the brief's facts; Wishstar and Sparrow are not out yet, so they are not named]
privacy = legal('Privacy', [
    'This website uses no cookies, no analytics and no tracking.',
    '<a href="https://curve.wish-machine.com/privacy.html">Curve</a> and <a href="https://effable.me/privacy-policy">Effable</a> have their own privacy policies.',
    f'Write to us at {MAIL_LINK}',
])

# Terms: who runs the site, the as-is line in the words Curve's terms already use
# {CURVE.WISH-MACHINE.COM/TERMS.HTML "CURVE COMES AS IT IS, WITHOUT WARRANTIES, AND IT CAN CHANGE OR STOP."},
# what belongs to whom, and where the apps' own terms are. "Delaware corporation" is the legal form;
# "C corporation" is a tax status. No governing law or liability clause: those are decisions, not facts.
# [CONFIDENCE: INFERRED 80% — facts from content.md and the product sites; legal wording not reviewed by a lawyer]
terms = legal('Terms', [
    'wish-machine.com is run by Wish Machine, Inc., a Delaware corporation.',
    'The site comes as it is, without warranties, and it can change.',
    'The Wish Machine name, logo and icon, the app names and the pictures on this site belong to Wish Machine, Inc.',
    'iPhone and Apple Watch are trademarks of Apple Inc. LinkedIn is a trademark of LinkedIn Corporation.',
    '<a href="https://curve.wish-machine.com/terms.html">Curve</a> and <a href="https://effable.me/terms-of-service">Effable</a> have their own terms.',
    f'Write to us at {MAIL_LINK}',
])

# The 404 keeps the old page's words and drawing, in the new skin.
lost = f'''
<section class="card grain lost">
<div class="txt"><h1>This page is not here</h1><a class="btn" href="/">Go to the home page</a></div>
<div class="art">{arts.lost('nf')}</div>
</section>'''

# path (None: not a real address), file, <title>, description, nav section, body
PAGES = [
    ('/', 'index.html', 'Wish Machine', 'We make consumer apps and games.', 'home', home),
    ('/products/', 'products/index.html', 'Products | Wish Machine', 'Curve, Wishstar, Sparrow and Effable.', 'products', products),
    ('/products/wishstar/', 'products/wishstar/index.html', 'Wishstar | Wish Machine', 'A calm star map for iPhone.', 'products', wishstar),
    ('/about/', 'about/index.html', 'About | Wish Machine', 'Wish Machine, Inc. Founded 2026. Delaware C corporation. Consumer apps and games for the web and iPhone.', 'about', about),
    ('/contact/', 'contact/index.html', 'Contact | Wish Machine', f'Write to us at {MAIL_TO}', 'contact', contact),
    ('/brand/', 'brand/index.html', 'Brand | Wish Machine', 'The Wish Machine logo and icon, as SVG and PNG.', 'brand', brand),
    ('/privacy/', 'privacy/index.html', 'Privacy | Wish Machine', 'This website uses no cookies, no analytics and no tracking.', 'privacy', privacy),
    ('/terms/', 'terms/index.html', 'Terms | Wish Machine', 'The terms for wish-machine.com.', 'terms', terms),
    (None, '404.html', 'Page not found | Wish Machine', 'This page is not here.', '404', lost),
]

NAV = [('products', '/products/', 'Products'), ('about', '/about/', 'About'), ('contact', '/contact/', 'Contact')]

# The browser holds the pages to their own promise: nothing loads from anywhere but this site, and no script runs.
# The pages have no inline style or script (JSON-LD is data, not run), so 'self' is enough everywhere.
CSP = "default-src 'self'; script-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"

# Search engines read the company and the site name from this; only facts from content.md.
JSONLD = json.dumps({'@context': 'https://schema.org', '@graph': [
    {'@type': 'Organization', '@id': f'{SITE}/#org', 'name': 'Wish Machine, Inc.', 'alternateName': 'Wish Machine', 'url': f'{SITE}/',
     'logo': f'{SITE}/brand/wish-machine-icon-1024.png', 'email': MAIL_TO, 'foundingDate': '2026'},
    {'@type': 'WebSite', '@id': f'{SITE}/#site', 'name': 'Wish Machine', 'url': f'{SITE}/', 'publisher': {'@id': f'{SITE}/#org'}},
]}, separators=(',', ':'))


def page(path, title, desc, key, body, css_v, og_v):
    """One whole HTML document: shared head (meta, icons, fonts, CSS), header with the current section marked, footer.

    The current page's nav link gets aria-current="page"; on a page inside a section (Wishstar under Products)
    the section's link gets aria-current="true". The 404 page has no address of its own, so no canonical and noindex.
    """
    nav = ''.join(
        f'<a href="{href}"' + (f' aria-current="{"page" if path == href else "true"}"' if key == k else '') + f'>{label}</a>'
        for k, href, label in NAV)
    url = SITE + (path or '/')
    meta = f'<link rel="canonical" href="{url}">\n' if path else '<meta name="robots" content="noindex">\n'
    ld = f'<script type="application/ld+json">{JSONLD}</script>\n' if key == 'home' else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
{meta}<meta property="og:type" content="website">
<meta property="og:site_name" content="Wish Machine">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/og.png?v={og_v}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Wish Machine. We make consumer apps and games.">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#111814">
<meta name="color-scheme" content="dark">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/gabarito-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/instrument-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={css_v}">
{ld}</head>
<body{' class="is-home"' if key == 'home' else ''}>
<div class="wrap">
<header class="bar">
<a class="home" href="/" aria-label="Wish Machine home">{mark('mark')}{WORD}</a>
<nav class="nav" aria-label="Main">{nav}</nav>
</header>
<main>{body}
</main>
<footer class="foot">
<p>{mark('mk')}© 2026 Wish Machine, Inc.</p>
<nav aria-label="Footer"><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/brand/">Brand</a><a href="/contact/">Contact</a></nav>
</footer>
</div>
</body>
</html>
'''


def render():
    """Every generated file as {path relative to the repo root: text}."""
    css_v, og_v = v('assets/site.css'), v('assets/og.png')
    out = {file: page(path, title, desc, key, body, css_v, og_v) for path, file, title, desc, key, body in PAGES}
    urls = ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{UPDATED}</lastmod></url>\n' for p, *_ in PAGES if p)
    out['sitemap.xml'] = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    out['robots.txt'] = f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n'
    # RFC 9116 needs Contact and Expires, with Expires a full timestamp less than a year out: renew before 2027-12-10.
    # {RFC 9116 §2.5.5 "IT IS RECOMMENDED THAT THE VALUE OF THE "EXPIRES" FIELD BE LESS THAN A YEAR INTO THE FUTURE"}
    # [CONFIDENCE: SINGLE-SRC 90% — from the RFC as remembered, not re-read this session]
    out['.well-known/security.txt'] = (f'Contact: mailto:{MAIL_TO}\nExpires: 2027-12-10T00:00:00.000Z\n'
                                       f'Preferred-Languages: en\nCanonical: {SITE}/.well-known/security.txt\n')
    return out


def main():
    """Writes every file, or with --check lists the ones whose committed text differs and exits 1."""
    files = render()
    if '--check' in sys.argv:
        stale = [f for f, text in files.items() if not (REPO / f).exists() or (REPO / f).read_text() != text]
        for f in stale:
            print('differs:', f)
        print('ok' if not stale else f'{len(stale)} of {len(files)} files differ; run build.py')
        sys.exit(1 if stale else 0)
    for f, text in files.items():
        (REPO / f).parent.mkdir(parents=True, exist_ok=True)
        (REPO / f).write_text(text)
        print(f'{f:34} {len(text.encode()) // 1024:4} KB')


if __name__ == '__main__':
    main()
