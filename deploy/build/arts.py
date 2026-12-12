"""Flat illustrations for wish-machine.com (version A, made finer).

Every scene keeps a "must see" viewBox and lets its sky and ground run far past it,
so one drawing can fill a wide card, a tall card or a phone-width card.
Functions take an id prefix because the same scene can sit twice on one page.

WHY the extra layers: the brief asks for drawings that stay flat but read a little more solid
    {BRIEF #1322 "平涂色块上加一点点高光或暗部，让它更立体，但还是扁平画风"}
    [CONFIDENCE: CONFIRMED 100% — mother's brief, quoting the user's "make it more jinzhi and textured slightly"]
    Every shade or light is the palette's own darkest or lightest color laid over at low opacity,
    so no new color enters, and no shape of the original drawing moves.
"""

WHITE = '#f7fbf8'   # lightest tint of ink, used where the old site had #fff
CREAM = '#efdcbb'   # light tint of sun
CLAY = '#8a3d2d'    # deep shade of brick
CLAY2 = '#a34b37'   # mid shade of brick
MOSS2 = '#4e7d67'   # light shade of moss
DARK = '#17201b'    # the palette's darkest ink: the only color used for shade

STAR5 = 'M0-110 30-41 105-34 48 16 65 89 0 51-65 89-48 16-105-34-30-41Z'  # star from the wordmark
SPARK = 'M0-1C.14-.3.3-.14 1 0 .3.14.14.3 0 1-.14.3-.3.14-1 0-.3-.14-.14-.3 0-1Z'


def spark(x, y, s, fill='#f0c866'):
    """A four-point twinkle at (x, y), s units from center to tip."""
    return f'<path transform="translate({x} {y}) scale({s})" d="{SPARK}" fill="{fill}"/>'


def dots(pts, color, w):
    """Round dots (zero-length round-capped strokes) of diameter w, one path for many."""
    d = ''.join(f'M{x} {y}h0' for x, y in pts)
    return f'<path d="{d}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'


def svg(view, par, body, cls=''):
    """Wraps a scene; drawings are decoration, so screen readers skip them."""
    c = f' class="{cls}"' if cls else ''
    return f'<svg{c} viewBox="{view}" preserveAspectRatio="{par}" aria-hidden="true">{body}</svg>'


def shade(cid, shape, part, op=.1):
    """Darkens `part` of an object, cut to the object's own `shape` so the shade never spills over its edge.

    cid is the clipPath id (unique per scene copy); shape and part are SVG elements without fill.
    """
    return (f'<clipPath id="{cid}">{shape}</clipPath>'
            f'<g clip-path="url(#{cid})" fill="{DARK}" fill-opacity="{op}">{part}</g>')


def light(cid, shape, part, op=.09):
    """The same as shade(), with the palette's lightest white: a lit edge on a dark object."""
    return (f'<clipPath id="{cid}">{shape}</clipPath>'
            f'<g clip-path="url(#{cid})" fill="{WHITE}" fill-opacity="{op}">{part}</g>')


# ---------------------------------------------------------------- Curve (from the current site)
def curve(p, par='xMaxYMin meet'):
    """Things people send (a file, a message, a photo, a video, a plan) flying into a box labeled "Friday dinner".

    Finer than A: each flying card has a darker lower edge (light from above), the box rim casts a band
    of shade on the box, the label sits on a soft shadow, and the cards share one corner radius (14).
    """
    file_d = 'M-32-52H8l30 30v68a6 6 0 0 1-6 6h-64a6 6 0 0 1-6-6v-92a6 6 0 0 1 6-6z'
    bubble_d = 'M-42-42h84a24 24 0 0 1 24 24v30a24 24 0 0 1-24 24h-50l-30 26v-26h-4a24 24 0 0 1-24-24v-30a24 24 0 0 1 24-24z'
    body = (
        # back of the box and its inside
        '<path d="M458 290h264l-14 40H472z" fill="#a34b37"/><path d="M472 330h236l27 42H445z" fill="#6f2f22"/>'
        # the swoosh the things fly along
        '<path d="M-900 262h480C-200 262-30 263 33 207 236 28 565 26 592 400" fill="none" stroke="#69bd96" stroke-width="74"/>'
        # already in the box: a photo card and a document
        f'<g transform="translate(518 348) rotate(-9)"><rect x="-46" y="-48" width="92" height="104" rx="12" fill="{CREAM}"/><circle r="34" fill="{WHITE}"/><circle r="25" fill="#bd5a44"/><circle cx="-9" cy="-8" r="5" fill="#f0c866"/><circle cx="9" cy="-2" r="6" fill="#7ecfa9"/></g>'
        '<g transform="translate(678 352) rotate(11)"><path d="M-36-50h44l28 28v76h-72z" fill="#f0c866"/><path d="M8-50l28 28H8z" fill="#bd5a44"/></g>'
        # dropping in: a dark card with two bars, lit along its top edge
        '<g class="it"><g transform="translate(600 334) rotate(5)"><rect x="-62" y="-46" width="124" height="96" rx="14" fill="#1b2520"/>'
        + light(f'{p}k', '<rect x="-62" y="-46" width="124" height="96" rx="14"/>', '<rect x="-62" y="-46" width="124" height="6"/>')
        + '<path d="M-40-20h80M-40 14h80" stroke="#2c4a3e" stroke-width="24" stroke-linecap="round"/><path d="M-40-20H6" stroke="#7ecfa9" stroke-width="24" stroke-linecap="round"/><path d="M-40 14h18" stroke="#4e7d67" stroke-width="24" stroke-linecap="round"/></g></g>'
        # the box front and its flaps; the rim shades a band of the front just below it
        '<path d="M445 372h290v260H445z" fill="#bd5a44"/>'
        f'<path d="M445 412h290v16H445z" fill="{DARK}" fill-opacity=".12"/>'
        '<path d="M445 372h290l15 40H430zM445 372l27-42-64-28-38 44zM735 372l-27-42 64-28 38 44z" fill="#cf6f58"/>'
        # the label, on a soft shadow
        f'<rect x="498" y="444" width="184" height="54" rx="12" fill="{DARK}" fill-opacity=".14"/>'
        f'<rect x="498" y="440" width="184" height="54" rx="12" fill="{CREAM}"/><text x="590" y="475" text-anchor="middle" font-family="Gabarito,sans-serif" font-weight="600" font-size="25" fill="#17201b">Friday dinner</text>'
        # flying: a file
        '<g class="it"><g transform="translate(54 172) rotate(-20) scale(.95)">'
        f'<path d="{file_d}" fill="#f0c866"/>'
        + shade(f'{p}f', f'<path d="{file_d}"/>', '<rect x="-40" y="42" width="80" height="12"/>')
        + '<path d="M8-52l30 30H8z" fill="#bd5a44"/></g></g>'
        # a message
        f'<g class="it"><g transform="translate(186 112) rotate(-12)"><path d="{bubble_d}" fill="{WHITE}"/>'
        + shade(f'{p}m', f'<path d="{bubble_d}"/>', '<rect x="-70" y="26" width="140" height="40"/>', .08)
        + '<path d="M-36-16h72M-36 8h42" stroke="#4e7d67" stroke-width="9" stroke-linecap="round"/></g></g>'
        # a photo
        f'<g class="it"><g transform="translate(330 84) rotate(2)"><rect x="-66" y="-54" width="132" height="108" rx="14" fill="{WHITE}"/>'
        + shade(f'{p}p', '<rect x="-66" y="-54" width="132" height="108" rx="14"/>', '<rect x="-66" y="46" width="132" height="8"/>', .08)
        + f'<rect x="-56" y="-44" width="112" height="88" rx="7" fill="#2c4a3e"/><circle cx="-26" cy="-20" r="11" fill="#f0c866"/><path d="M-56 24l26-28 22 22L16-26l40 46v17a7 7 0 0 1-7 7h-98a7 7 0 0 1-7-7z" fill="#4e7d67"/><path d="M16-26L2-10l7-2 7 6 7-5 8 2z" fill="{CREAM}"/></g></g>'
        # a video, lit along its top edge
        f'<g class="it"><g transform="translate(468 120) rotate(15)"><rect x="-64" y="-46" width="128" height="92" rx="14" fill="#17201b"/>'
        + light(f'{p}v', '<rect x="-64" y="-46" width="128" height="92" rx="14"/>', '<rect x="-64" y="-46" width="128" height="6"/>')
        + f'<circle cy="-6" r="25" fill="{WHITE}"/><path d="M-8-17l24 11L-8 5z" fill="#17201b" stroke="#17201b" stroke-width="3" stroke-linejoin="round"/><path d="M-46 31h92" stroke="#4e7d67" stroke-width="6" stroke-linecap="round"/><path d="M-46 31h38" stroke="#f0c866" stroke-width="6" stroke-linecap="round"/></g></g>'
        # a plan in the calendar
        f'<g class="it"><g transform="translate(568 222) rotate(16)"><rect x="-46" y="-42" width="92" height="92" rx="14" fill="{CREAM}"/>'
        + shade(f'{p}c', '<rect x="-46" y="-42" width="92" height="92" rx="14"/>', '<rect x="-46" y="40" width="92" height="10"/>')
        + '<path d="M-32-42h64a14 14 0 0 1 14 14v10h-92v-10a14 14 0 0 1 14-14z" fill="#bd5a44"/><path d="M-22-50v16M22-50v16" stroke="#17201b" stroke-width="8" stroke-linecap="round"/><path d="M-18 16-5 30 20 2" fill="none" stroke="#2c4a3e" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></g></g>'
    )
    return svg('186 0 594 540', par, body)


# ---------------------------------------------------------------- Sparrow (from the current site)
def sparrow(p, par='xMidYMax meet'):
    """A sparrow on a branch at night, the moon behind it, a lit window below.

    Finer than A: the moon turns away from the light on its lower right, and each leaf has a shaded half.
    """
    b, h, w = f'{p}b', f'{p}h', f'{p}w'
    leaf = 'M0 0c-13-9-16-28-4-43C10-32 13-12 0 0z'
    leaf_half = 'M0 0-4-43C10-32 13-12 0 0z'  # base to tip along the midrib, back down the right edge
    leaves = [(30, 355, -16), (252, 345, 48), (340, 327, -20), (344, 326, 44)]
    body = (
        f'<clipPath id="{b}"><ellipse cx="114" cy="144" rx="68" ry="55" transform="rotate(-14 114 144)"/></clipPath>'
        f'<clipPath id="{h}"><circle cx="150" cy="94" r="46"/></clipPath>'
        f'<clipPath id="{w}"><path d="M118 108c28 6 36 34 18 56-20 22-56 26-88 18 8-30 34-68 70-74z"/></clipPath>'
        f'<clipPath id="{p}m"><circle cx="306" cy="146" r="62"/></clipPath>'
        '<path d="M-900-1200H1300V470H-900z" fill="#2c4a3e"/>'
        # the moon: shade everything, then lay the lit disc back over all but a crescent on the lower right
        '<circle cx="306" cy="146" r="62" fill="#efdcbb"/>'
        f'<g clip-path="url(#{p}m)"><circle cx="306" cy="146" r="62" fill="{DARK}" fill-opacity=".1"/><circle cx="298" cy="138" r="62" fill="#efdcbb"/></g>'
        '<path d="M297 128a11 11 0 1 1-22 0 11 11 0 0 1 22 0zM339 166a15 15 0 1 1-30 0 15 15 0 0 1 30 0zM324 116a6 6 0 1 1-12 0 6 6 0 0 1 12 0zM289 166a7 7 0 1 1-14 0 7 7 0 0 1 14 0z" fill="#dcc69f"/>'
        + dots([(52, 112), (206, 104), (362, 262), (66, 30), (-64, 102), (452, 120), (318, -4), (120, -80), (-150, 40), (560, 60), (620, 220), (-240, 180)], CREAM, 8)
        + dots([(134, 82), (104, 150), (30, 212), (232, 32), (372, 40), (272, 258), (-22, 196), (-110, 230), (430, 210), (504, 172), (500, 92), (-90, 20), (22, -10), (168, -6), (280, -90), (40, -110),
                (60, -170), (210, -220), (350, -160), (130, -300), (300, -290), (20, -360), (250, -380), (380, -330), (90, -460), (330, -470), (180, -540), (-180, -120), (560, -60), (-60, -260), (470, -240)], CREAM, 6)
        + '<path d="M292 420v-38l26-22 26 22v38z" fill="#17201b"/><path d="M310 383h16v15h-16z" fill="#f0c866"/>'
        '<path d="M-900 480V446H-200c70 0 140-14 200-36 80-30 170-26 250-6s110 6 150-14c40-20 100-18 200-18H1300V480z" fill="#4e7d67"/>'
        '<path d="M-900 900V474H-200c70 0 140-2 200-20 110-34 200 2 290-8s80-18 110-20c60-4 140 4 200 14H1300V900H-900z" fill="#1f372e"/>'
        '<path d="M-900 388L-220 372c80-6 140-4 210-16 100-18 220 0 420-50 20-5 36-12 50-20-12 14-30 23-48 28-182 54-322 38-422 60-70 12-130 10-210 18L-900 410z" fill="#17201b"/>'
        # leaves, each with its right half in shade
        + '<g fill="#7ecfa9">' + ''.join(f'<path d="{leaf}" transform="translate({x} {y}) rotate({a})"/>' for x, y, a in leaves) + '</g>'
        + f'<g fill="{DARK}" fill-opacity=".16">' + ''.join(f'<path d="{leaf_half}" transform="translate({x} {y}) rotate({a})"/>' for x, y, a in leaves) + '</g>'
        + '<g transform="translate(34 138)">'
        '<path d="M118 190v24m-9 1 9-2 9 1M148 188v23m-9 1 9-2 9 0" fill="none" stroke="#f0c866" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M74 158 22 186q-8 6-2 13l9 9q6 5 14 0l53-32z" fill="#6f2f22"/>'
        '<ellipse cx="114" cy="144" rx="68" ry="55" transform="rotate(-14 114 144)" fill="#dcc69f"/>'
        f'<g clip-path="url(#{b})"><circle cx="58" cy="110" r="72" fill="#a34b37"/><ellipse cx="150" cy="170" rx="54" ry="38" fill="#efdcbb"/></g>'
        f'<g clip-path="url(#{w})"><path d="M40 100h120v96H40z" fill="#8a3d2d"/><path d="M118 104c32 4 42 30 28 48-16-12-38-20-58-20 8-12 18-22 30-28z" fill="#bd5a44"/><path d="M84 134c22-4 46 4 64 20" fill="none" stroke="#efdcbb" stroke-width="8"/><path d="M72 155c22-3 46 3 64 15M62 167c22-3 46 3 64 13M52 178c20-3 42 1 60 9" fill="none" stroke="#5c261b" stroke-width="4" stroke-linecap="round"/></g>'
        f'<g transform="rotate(-16 140 120)"><circle cx="150" cy="94" r="46" fill="#dcc69f"/><g clip-path="url(#{h})"><path d="M110 152c2-34 18-64 44-74 18-7 34-6 46 2V40H96z" fill="#bd5a44"/><ellipse cx="163" cy="110" rx="27" ry="21" fill="#fff6e4"/><ellipse cx="150" cy="114" rx="9" ry="7" fill="#e8a48c"/><path d="M200 100c-14 0-20 8-22 18s-8 14-14 18l10 12 30-20z" fill="#17201b"/></g><path d="M190 101l27-1c-7 8-17 11-27 9z" fill="#c9963a"/><path d="M188 87c11-1 22 6 29 13l-28 2z" fill="#f0c866"/><circle cx="168" cy="89" r="9" fill="#17201b"/><circle cx="165" cy="86" r="3" fill="#f7fbf8"/></g>'
        '</g>'
    )
    return svg('0 60 400 420', par, body)


# ---------------------------------------------------------------- Wishstar (new): dusk hills, a phone held up shows the night sky
def wishstar(p, par='xMaxYMax meet'):
    """Dusk over red hills; a phone held up from below the card edge shows the constellation the sky only hints at.

    Finer than A: the planet has a shaded side and the phone a lit left edge.
    """
    scr = f'{p}s'
    rot = 'rotate(-8 352 270)'
    handle = [(160, 80), (214, 92), (266, 130)]
    bowl = [(318, 214), (322, 282), (384, 276), (380, 206)]
    sky_line = 'M' + ' '.join(f'{x} {y}' for x, y in handle + [bowl[0]])
    scr_line = 'M266 130 ' + ' '.join(f'{x} {y}' for x, y in bowl) + ' 318 214'
    body = (
        f'<clipPath id="{scr}"><rect x="297" y="143" width="110" height="300" rx="18" transform="translate(-14 0) {rot}"/></clipPath>'
        '<path d="M-1600-1200H2000V420H-1600z" fill="#bd5a44"/>'
        # far stars, also out in the bleed for wide cards
        + dots([(24, 118), (104, 22), (300, 90), (410, 118), (150, 168), (20, 190), (-40, 40), (-110, 110), (-180, 20), (-260, 92), (-330, 36), (-420, 118),
                (-500, 58), (-580, 128), (-650, 40), (-760, 96), (-860, 30), (20, -40), (140, -60), (270, -30), (380, -70), (-80, -80), (-220, -50), (-380, -20),
                (-520, -90), (-700, -40), (470, 40), (540, 110)], CREAM, 4)
        + spark(-150, 64, 7) + spark(-360, 96, 6) + spark(-560, 44, 8) + spark(-760, 120, 6) + spark(200, -50, 7) + spark(-60, -40, 6) + spark(430, -20, 6)
        # moon
        + f'<circle cx="56" cy="56" r="26" fill="{CREAM}"/><circle cx="68" cy="47" r="22" fill="#bd5a44"/>'
        # satellite and its trail
        + f'<path d="M150 56 230 28" stroke="{CREAM}" stroke-width="3" stroke-linecap="round" stroke-dasharray="7 10"/>'
        + f'<g transform="translate(244 23) rotate(-19)"><rect x="-5" y="-5" width="10" height="10" rx="2" fill="{WHITE}"/><rect x="-19" y="-3.5" width="11" height="7" rx="1.5" fill="#f0c866"/><rect x="8" y="-3.5" width="11" height="7" rx="1.5" fill="#f0c866"/></g>'
        # planet, its lower right in shade, between the back and front halves of its ring
        + f'<g transform="translate(386 56) rotate(-16)"><path d="M-30 0a30 9 0 0 1 60 0" fill="none" stroke="{CREAM}" stroke-width="5"/><circle r="14" fill="#f0c866"/>'
        + f'<clipPath id="{p}pl"><circle r="14"/></clipPath><g clip-path="url(#{p}pl)"><circle r="14" fill="{DARK}" fill-opacity=".16"/><circle cx="-4" cy="-4" r="14" fill="#f0c866"/></g>'
        + f'<path d="M-30 0a30 9 0 0 0 60 0" fill="none" stroke="{CREAM}" stroke-width="5"/></g>'
        # handle of the dipper, in the sky
        + f'<g transform="translate(-14 0) {rot}"><path d="{sky_line}" fill="none" stroke="{CREAM}" stroke-width="3.5" stroke-linecap="round" stroke-dasharray=".1 9"/>'
        + ''.join(spark(x, y, 11) for x, y in handle) + '</g>'
        # hills
        + f'<path d="M-1600 440V140C-1200 128-860 160-560 146S-180 120 20 146C90 155 150 176 220 182S330 176 440 168C760 140 1200 170 2000 150V440Z" fill="{CLAY2}"/>'
        + f'<path d="M-1600 440V170C-1200 160-800 190-420 180S-80 186 60 204C140 214 210 210 290 226S400 252 520 246C900 226 1300 236 2000 226V440Z" fill="{CLAY}"/>'
        # phone held up from below the card edge, lit along its left side
        + f'<g transform="translate(-14 0) {rot}"><rect x="290" y="136" width="124" height="320" rx="26" fill="#17201b"/>'
        + light(f'{p}ph', '<rect x="290" y="136" width="124" height="320" rx="26"/>', '<rect x="290" y="136" width="5" height="320"/>', .12)
        + '<rect x="297" y="143" width="110" height="300" rx="18" fill="#1f372e"/></g>'
        + f'<g clip-path="url(#{scr})"><g transform="translate(-14 0) {rot}">'
        + dots([(312, 168), (392, 172), (350, 236), (306, 330), (398, 318), (360, 340)], MOSS2, 5)
        + f'<path d="{scr_line}" fill="none" stroke="#f0c866" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>'
        + ''.join(spark(x, y, 11) for x, y in bowl)
        + f'<circle cx="380" cy="206" r="17" fill="none" stroke="{WHITE}" stroke-width="2.5"/>'
        + '<rect x="334" y="150" width="36" height="10" rx="5" fill="#17201b"/>'
        + '<rect x="305" y="366" width="94" height="44" rx="12" fill="#17201b"/>'
        + spark(322, 388, 7)
        + f'<path d="M336 382h46M336 395h30" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/><path d="M336 395h30" stroke="#a3b3aa" stroke-width="5" stroke-linecap="round"/>'
        + '</g></g>'
        # a nearer hill, shown only when the text sits below the drawing (phone width), so the phone rises from behind it
        + f'<path class="fh" d="M-1600 460V336C-700 334 0 342 180 336S318 298 446 320C800 340 1400 330 2000 334V460Z" fill="{CLAY}"/>'
    )
    return svg('0 0 420 360', par, body)


# ---------------------------------------------------------------- Effable (new): a profile card whose link talks back
def effable(p, par='xMidYMid meet'):
    """A profile card whose link answers in chat bubbles.

    Finer than A: the card and both bubbles sit on soft shadows straight below them (light from above).
    """
    card, av = f'{p}c', f'{p}a'
    rot = 'rotate(-5 180 145)'
    talk = 'M262 30h108a22 22 0 0 1 22 22v24a22 22 0 0 1-22 22h-74l-36 26 8-26h-6a22 22 0 0 1-22-22v-24a22 22 0 0 1 22-22z'
    reply = 'M300 132h60a18 18 0 0 1 18 18v10a18 18 0 0 1-18 18h-60a18 18 0 0 1-18-18v-10a18 18 0 0 1 18-18z'
    body = (
        f'<clipPath id="{card}"><rect x="70" y="58" width="220" height="174" rx="20"/></clipPath>'
        f'<clipPath id="{av}"><circle cx="116" cy="110" r="26"/></clipPath>'
        f'<g transform="{rot}">'
        f'<rect x="70" y="68" width="220" height="174" rx="20" fill="{DARK}" fill-opacity=".1"/>'
        '<rect x="70" y="58" width="220" height="174" rx="20" fill="#17201b"/>'
        f'<rect x="70" y="58" width="220" height="54" fill="#2c4a3e" clip-path="url(#{card})"/>'
        '<circle cx="116" cy="110" r="32" fill="#17201b"/><circle cx="116" cy="110" r="26" fill="#7ecfa9"/>'
        f'<g clip-path="url(#{av})" fill="#2c4a3e"><circle cx="116" cy="103" r="9.5"/><ellipse cx="116" cy="133" rx="18" ry="14"/></g>'
        '<rect x="92" y="156" width="104" height="13" rx="6.5" fill="#eaf2ed"/>'
        '<rect x="92" y="177" width="72" height="9" rx="4.5" fill="#a3b3aa"/>'
        '<rect x="92" y="198" width="134" height="24" rx="12" fill="#bd5a44"/>'
        '<g transform="translate(107 210) rotate(-45)" fill="none" stroke="#f7fbf8" stroke-width="2.6"><rect x="-9.5" y="-3.6" width="11" height="7.2" rx="3.6"/><rect x="-1.5" y="-3.6" width="11" height="7.2" rx="3.6"/></g>'
        '<path d="M124 210h86" stroke="#e8a48c" stroke-width="5" stroke-linecap="round"/>'
        '</g>'
        # the reply comes out of the link
        f'<path d="{talk}" transform="translate(0 7)" fill="{DARK}" fill-opacity=".1"/>'
        f'<path d="{talk}" fill="#f0c866"/>'
        '<g fill="#17201b"><circle cx="286" cy="64" r="7"/><circle cx="314" cy="64" r="7"/><circle cx="342" cy="64" r="7"/></g>'
        f'<path d="{reply}" transform="translate(0 6)" fill="{DARK}" fill-opacity=".1"/>'
        f'<path d="{reply}" fill="#bd5a44"/>'
        '<path d="M300 150h42M300 162h26" stroke="#f7fbf8" stroke-width="6" stroke-linecap="round"/>'
        + spark(390, 30, 11, '#bd5a44') + spark(48, 54, 8, '#f0c866') + spark(316, 212, 8, '#4e7d67')
    )
    return svg('0 0 420 260', par, body)


# ---------------------------------------------------------------- the factory (new): a wish machine that feeds its own output back in
def factory(p, par='xMidYMax meet'):
    """A machine turns wishes into apps and games on a belt; an arrow carries them back into its hopper.

    Finer than A: the machine body is lit along its top and shaded along its bottom.
    """
    teeth = ''.join(f'<rect x="-3.5" y="-20" width="7" height="10" rx="2" transform="rotate({a})"/>' for a in range(0, 360, 45))
    box = '<rect x="58" y="66" width="146" height="104" rx="18"/>'
    body = (
        f'<path d="M292 152C306 96 300 36 240 20C204 10 170 14 148 30" fill="none" stroke="{MOSS2}" stroke-width="12" stroke-linecap="round"/>'
        f'<path d="M132 22 158 22 140 48z" fill="{MOSS2}" stroke="{MOSS2}" stroke-width="6" stroke-linejoin="round"/>'
        '<path d="M92 44h76l-12 26h-52z" fill="#cf6f58"/>'
        '<rect x="58" y="66" width="146" height="104" rx="18" fill="#bd5a44"/>'
        + light(f'{p}t', box, '<rect x="58" y="66" width="146" height="9"/>', .14)
        + shade(f'{p}u', box, '<rect x="58" y="158" width="146" height="12"/>', .14)
        + f'<circle cx="100" cy="116" r="28" fill="{CREAM}"/>'
        f'<g transform="translate(100 116)" fill="#2c4a3e"><circle r="14"/>{teeth}</g><circle cx="100" cy="116" r="5" fill="{CREAM}"/>'
        f'<path transform="translate(166 124) rotate(10) scale(.21)" d="{STAR5}" fill="#f0c866" stroke="#f0c866" stroke-width="26" stroke-linejoin="round"/>'
        '<circle cx="150" cy="84" r="5" fill="#7ecfa9"/><circle cx="166" cy="84" r="5" fill="#f0c866"/><circle cx="182" cy="84" r="5" fill="#17201b"/>'
        f'<path d="M204 128h16v26h-16z" fill="{CLAY2}"/>'
        '<rect x="72" y="166" width="20" height="16" rx="4" fill="#17201b"/><rect x="170" y="166" width="20" height="16" rx="4" fill="#17201b"/>'
        '<rect x="198" y="158" width="104" height="16" rx="8" fill="#17201b"/>'
        + dots([(210, 166), (230, 166), (250, 166), (270, 166), (290, 166)], MOSS2, 7)
        + '<rect x="208" y="118" width="22" height="38" rx="5" fill="#17201b"/><rect x="211" y="123" width="16" height="28" rx="2.5" fill="#7ecfa9"/>'
        f'<rect x="236" y="128" width="34" height="28" rx="5" fill="{WHITE}"/><path d="M241 128h24a5 5 0 0 1 5 5v3h-34v-3a5 5 0 0 1 5-5z" fill="#f0c866"/><path d="M242 144h20M242 150h12" stroke="{MOSS2}" stroke-width="3" stroke-linecap="round"/>'
        '<path d="M282 136h12a10 10 0 0 1 10 10v0a10 10 0 0 1-10 10h-12a10 10 0 0 1-10-10v0a10 10 0 0 1 10-10z" fill="#f0c866"/>'
        '<path d="M281 141v10M276 146h10" stroke="#17201b" stroke-width="2.6" stroke-linecap="round"/><circle cx="296" cy="143" r="2.2" fill="#bd5a44"/><circle cx="296" cy="150" r="2.2" fill="#17201b"/>'
    )
    return svg('40 0 272 186', par, body)


# ---------------------------------------------------------------- the envelope (from the current site)
def envelope(p='en'):
    """An open envelope with a letter in it. Finer than A: the front flap casts a thin shade on the letter."""
    return ('<svg class="env" viewBox="0 0 160 110" aria-hidden="true"><path d="M8 44 80 2l72 42v66H8z" fill="#a34b37"/>'
            f'<rect x="24" y="14" width="112" height="90" rx="8" fill="{WHITE}"/><path d="M42 36h76M42 54h48" stroke="#4e7d67" stroke-width="7" stroke-linecap="round"/>'
            + shade(p, '<rect x="24" y="14" width="112" height="90" rx="8"/>', '<path d="M8 36l72 44 72-44v8l-72 44-72-44z"/>', .12)
            + '<path d="M8 44l72 44 72-44v66H8z" fill="#bd5a44"/></svg>')


# ---------------------------------------------------------------- small pictures for About
def ico_flag():
    """Founded: a flag with the star, planted on a hill."""
    return ('<svg class="pic" viewBox="0 0 64 64" aria-hidden="true">'
            '<path d="M6 58c6-10 16-14 26-14s20 4 26 14z" fill="#2c4a3e"/>'
            '<path d="M22 10v38" stroke="#17201b" stroke-width="5" stroke-linecap="round"/>'
            '<path d="M24 10h26l-6 9 6 9H24z" fill="#bd5a44"/>'
            f'<path transform="translate(35 19) rotate(10) scale(.055)" d="{STAR5}" fill="#f0c866" stroke="#f0c866" stroke-width="40" stroke-linejoin="round"/></svg>')


def ico_doc():
    """Incorporated: a certificate with a ribbon seal."""
    return ('<svg class="pic" viewBox="0 0 64 64" aria-hidden="true">'
            f'<rect x="10" y="4" width="38" height="52" rx="7" fill="{CREAM}"/>'
            '<path d="M18 16h22M18 25h22M18 34h14" stroke="#4e7d67" stroke-width="4" stroke-linecap="round"/>'
            '<path d="M38 50l-5 12 7-3 4 6 3-13zM52 50l5 12-7-3-4 6-3-13z" fill="#a34b37"/>'
            '<circle cx="45" cy="46" r="12" fill="#bd5a44"/>'
            f'<path transform="translate(45 46.5) rotate(10) scale(.055)" d="{STAR5}" fill="#f0c866" stroke="#f0c866" stroke-width="40" stroke-linejoin="round"/></svg>')


def ico_devices():
    """What we make: a browser window, a phone and a game pad."""
    return ('<svg class="pic" viewBox="0 0 64 64" aria-hidden="true">'
            f'<rect x="4" y="8" width="42" height="32" rx="6" fill="{WHITE}"/><path d="M10 8h30a6 6 0 0 1 6 6v3H4v-3a6 6 0 0 1 6-6z" fill="#f0c866"/>'
            '<path d="M11 25h18M11 32h11" stroke="#4e7d67" stroke-width="3.5" stroke-linecap="round"/>'
            '<rect x="38" y="20" width="22" height="40" rx="6" fill="#17201b"/><rect x="41.5" y="25" width="15" height="30" rx="2.5" fill="#7ecfa9"/>'
            '<path d="M14 44h14a9 9 0 0 1 0 18H14a9 9 0 0 1 0-18z" fill="#bd5a44"/>'
            '<path d="M14 48.5v9M9.5 53h9" stroke="#f7fbf8" stroke-width="2.8" stroke-linecap="round"/><circle cx="28" cy="51" r="2.2" fill="#f0c866"/><circle cx="28" cy="57" r="2.2" fill="#f7fbf8"/></svg>')


def g_machine():
    """Bullet glyph: the machine."""
    return ('<svg class="g" viewBox="0 0 32 32" aria-hidden="true"><rect x="3" y="7" width="26" height="21" rx="6" fill="#bd5a44"/><path d="M10 3h12l-2 4h-8z" fill="#cf6f58"/>'
            f'<path transform="translate(16 18) rotate(10) scale(.055)" d="{STAR5}" fill="#f0c866" stroke="#f0c866" stroke-width="40" stroke-linejoin="round"/></svg>')


def g_loop():
    """Bullet glyph: the loop back into the factory."""
    return ('<svg class="g" viewBox="0 0 32 32" aria-hidden="true"><path d="M25 18a9 9 0 1 1-3-9.8" fill="none" stroke="#2c4a3e" stroke-width="4.5" stroke-linecap="round"/>'
            '<path d="M18 4l9 3-5 8z" fill="#2c4a3e" stroke="#2c4a3e" stroke-width="2" stroke-linejoin="round"/></svg>')


def g_person():
    """Bullet glyph: a person."""
    return ('<svg class="g" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="10" r="6" fill="#bd5a44"/><path d="M5 29a11 10 0 0 1 22 0z" fill="#2c4a3e"/></svg>')


# ---------------------------------------------------------------- the 404 page (from the old 404.html): a wish machine whose star fell out
def lost(p, par='xMidYMax meet'):
    """The old 404 drawing: a wish machine with an empty globe; its star lies on the ground.

    Finer than the old one: a glint on the glass globe and a shaded right side on the base.
    """
    body = (
        '<path d="M170 300h180l44 180H126z" fill="#bd5a44"/>'
        f'<path d="M300 300h50l44 180h-62z" fill="{DARK}" fill-opacity=".1"/>'
        '<rect x="152" y="290" width="216" height="34" rx="12" fill="#cf6f58"/>'
        '<rect x="222" y="0" width="76" height="34" rx="12" fill="#bd5a44"/><circle cx="260" cy="160" r="146" fill="#2c4a3e"/>'
        f'<path d="M158 123A108 108 0 0 1 223 58" fill="none" stroke="{WHITE}" stroke-opacity=".14" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M190 100h0M316 190h0" stroke="{CREAM}" stroke-width="8" stroke-linecap="round"/>'
        f'<path d="M262 66h0M340 118h0M172 186h0M246 236h0" stroke="{CREAM}" stroke-width="6" stroke-linecap="round"/>'
        '<rect x="206" y="372" width="108" height="62" rx="14" fill="#17201b"/>'
        f'<path transform="translate(72 424) rotate(-10) scale(.5)" d="{STAR5}" fill="#f0c866" stroke="#f0c866" stroke-width="26" stroke-linejoin="round"/>'
    )
    return svg('0 0 460 480', par, body)
