"""Génère assets/hero.svg et assets/cards/*.svg. Usage : python3 assets/cybergreen.py"""
from html import escape
from math import cos, exp, hypot, pi, sin
from pathlib import Path
from random import Random

HERE = Path(__file__).parent
BG, INK, LIME, GREEN, DEEP, PALE, CYAN = "#050805", "#0a1204", "#a4ff2b", "#39e639", "#0d3b14", "#efffd9", "#46e8dc"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"

BAYER = [[0]]
for _ in range(3):
    n = len(BAYER)
    BAYER = [[4 * BAYER[y % n][x % n] + ((0, 2), (3, 1))[y // n][x // n] for x in range(2 * n)] for y in range(2 * n)]

# Alphabet runique : (chasse, tracés) sur une grille de 4 x 6.
RUNES = {
    "A": (4, [[(0, 6.2), (2, 0), (4, 6.2)], [(.7, 4.2), (3.4, 3.8)]]),
    "B": (3.8, [[(0, -.3), (0, 6.4)], [(0, 0), (3.3, 1.4), (0, 2.8), (3.8, 4.5), (0, 6)]]),
    "C": (3.8, [[(3.8, .1), (.4, 1.6), (0, 4.2), (3.8, 6)]]),
    "D": (3.8, [[(0, -.3), (0, 6.4)], [(0, 0), (3.4, 1.5), (3.8, 3.9), (0, 6)]]),
    "E": (3.7, [[(0, -.4), (0, 6.4)], [(0, .2), (3.6, -.3)], [(0, 3.1), (2.9, 2.6)], [(0, 6), (3.8, 5.5)]]),
    "H": (3.8, [[(0, -.3), (0, 6.3)], [(3.8, -.4), (3.8, 6.4)], [(0, 3.3), (3.8, 2.7)]]),
    "I": (.4, [[(.2, -.4), (.2, 6.5)]]),
    "K": (3.7, [[(0, -.4), (0, 6.4)], [(3.6, 0), (0, 3.3), (3.8, 6.3)]]),
    "L": (3.4, [[(0, -.4), (0, 6), (3.6, 5.5)]]),
    "M": (4.6, [[(0, 6.3), (.3, 0), (2.3, 3.6), (4.3, 0), (4.6, 6.3)]]),
    "N": (3.8, [[(0, 6.4), (0, 0), (3.8, 6), (3.8, -.4)]]),
    "O": (4, [[(2, 0), (0, 2.8), (2, 6), (4, 3.1), (2, 0)]]),
    "P": (3.6, [[(0, -.3), (0, 6.4)], [(0, 0), (3.7, 1.6), (0, 3.4)]]),
    "R": (3.7, [[(0, -.3), (0, 6.4)], [(0, 0), (3.7, 1.6), (0, 3.4), (3.8, 6.3)]]),
    "S": (3.6, [[(3.7, .1), (.2, 1.8), (3.6, 4.1), (0, 6.1)]]),
    "T": (3.8, [[(-.1, .3), (4, -.2)], [(1.9, 0), (1.9, 6.5)]]),
    "U": (3.7, [[(0, -.3), (.3, 5), (1.9, 6), (3.5, 4.9), (3.7, -.4)]]),
    "X": (3.8, [[(0, 0), (3.8, 6.2)], [(3.8, -.2), (0, 6)]]),
    "Y": (3.8, [[(0, 0), (1.9, 3)], [(3.9, -.3), (1.9, 3), (1.9, 6.4)]]),
    "-": (2.4, [[(0, 3.4), (2.4, 3)]]),
}
RUNES["É"] = (3.7, RUNES["E"][1] + [[(1.3, -1.2), (2.7, -2.2)]])

# Monogramme EC : une hampe, le E brisé à gauche, le C anguleux à droite.
MONOGRAM = [[(0, -1.6), (0, 11)], [(1.7, -.2), (-2.6, 1.9), (-.7, 2.9), (-2.7, 4.7), (0, 5.6)],
            [(2.9, 3.6), (.3, 5.2), (.5, 7.2), (3.6, 9.2)]]


def layout(text, gap=1.25):
    """Tracés d'un mot, en unités de grille."""
    x, strokes = 0, []
    for c in text:
        advance, glyph = RUNES[c]
        strokes += [[(x + px, py) for px, py in s] for s in glyph]
        x += advance + gap
    return strokes


def poly(strokes, k):
    return "".join("M" + "L".join(f"{x * k:.1f} {y * k:.1f}" for x, y in s) for s in strokes)


def brush(strokes, k, width, seed):
    """Pinceau sec : brins parallèles irréguliers, plus quelques éclaboussures aux extrémités."""
    rnd, core, dry, dots = Random(seed), [], [], []
    for s in strokes:
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            x0, y0, x1, y1 = x0 * k, y0 * k, x1 * k, y1 * k
            d = hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / d, (y1 - y0) / d
            for i in range(9):
                off = (i / 8 - .5) * width
                edge = abs(i - 4) / 4
                a, b = -rnd.uniform(0, .5) * width, d + rnd.uniform(-.1, .9) * width
                if edge > .6:
                    a, b = rnd.uniform(-.3, .25) * d * .6, d * rnd.uniform(.6, 1.08)
                wob = rnd.uniform(-.09, .09) * width
                mid = (a + b) / 2
                p = [(x0 + ux * t - uy * o, y0 + uy * t + ux * o) for t, o in ((a, off), (mid, off + wob), (b, off))]
                (dry if edge > .6 else core).append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p))
            for _ in range(3):
                t, o = d + rnd.uniform(0, 1.6) * width, rnd.gauss(0, .7) * width
                dots.append(f"M{x0 + ux * t - uy * o:.1f} {y0 + uy * t + ux * o:.1f}h.1")
    return (f'<g stroke-linecap="round" stroke-linejoin="round"><path stroke-width="{width / 5:.1f}" d="{"".join(core)}"/>'
            f'<path stroke-width="{width / 9:.1f}" d="{"".join(dry)}{"".join(dots)}"/></g>')


def runs(w, h, on):
    """Tracé compact des cellules allumées : un segment horizontal par suite contiguë."""
    d = []
    for y in range(h):
        x = 0
        while x < w:
            if on(x, y):
                s = x
                while x < w and on(x, y):
                    x += 1
                d.append(f"M{s} {y}.5h{x - s}")
            else:
                x += 1
    return "".join(d)


def dither(w, h, lum):
    return runs(w, h, lambda x, y: lum(x, y) > (BAYER[y % 8][x % 8] + .5) / 64)


def frames(paths, seconds, colour):
    n = len(paths)
    return "".join(f'<path class="f" style="animation-delay:{i * seconds / n - seconds:.2f}s" stroke="{colour}" d="{d}"/>'
                   for i, d in enumerate(paths))


def svg(w, h, label, body, seconds=3, n=12, defs="", bg=BG, edge="#24481a", scan=.2):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<style>text{{font-family:{FONT}}}path{{fill:none}}
.f{{opacity:0;animation:f {seconds}s step-end infinite}}.f:first-of-type,#k{{opacity:1}}@keyframes f{{0%{{opacity:1}}{100 / n:.3f}%,to{{opacity:0}}}}
.n{{animation:n 5s ease-in-out infinite}}@keyframes n{{50%{{opacity:.55}}}}
.o{{animation:o 24s linear infinite}}@keyframes o{{to{{transform:rotate(360deg)}}}}
.c{{animation:c 1.2s step-end infinite}}@keyframes c{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="14"/></clipPath>
<pattern id="p" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.500" fill="#000" opacity="{scan}"/></pattern>{defs}</defs>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{bg}"/>{body}<rect width="{w}" height="{h}" fill="url(#p)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="13.500" fill="none" stroke="{edge}"/>
</svg>
"""


# --- Bandeau -----------------------------------------------------------------

def tower(rnd, base, top, y1, H, rows, cols, lit, face, light):
    """Tour en contre-plongée : façade fuyante et fenêtres allumées au hasard."""
    (a, b), (c, d) = base, top
    at = lambda u, v: ((a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v, H + (y1 - H) * v)
    w = []
    for r in range(rows):
        v = 1 - (1 - r / rows) ** 1.25
        for i in range(cols):
            if rnd.random() < lit:
                (x, y), (x2, _) = at((i + .2) / cols, v), at((i + .8) / cols, v)
                w.append(f"M{x:.1f} {y:.1f}H{x2:.1f}")
    return (f'<path style="fill:{face}" d="M{a} {H}L{c} {y1}H{d}L{b} {H}z"/>'
            f'<path stroke="{light}" stroke-width="2.200" d="{"".join(w)}"/>')


def hero():
    W, H, C = 1000, 540, 4
    gw, gh = W // C, H // C
    rnd = Random(7)

    # Ville
    body = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    for base, top, y1, rows, cols, lit in (((150, 300), (215, 292), 235, 34, 9, .28), ((800, 1010), (760, 880), 60, 52, 11, .4),
                                           ((330, 470), (385, 462), 165, 40, 8, .3), ((-60, 130), (30, 128), 70, 48, 10, .3)):
        body += tower(rnd, base, top, y1, H, rows, cols, lit, "#061a09", "#1d7a26")
    body += tower(rnd, (500, 690), (548, 622), 62, H, 60, 9, .5, "#08260c", "#39b92f")
    beam = "M500 540L548 62L560 40H610L622 62L690 540M548 62H622M560 40L585 14L610 40"
    body += f'<path class="n" filter="url(#glow)" stroke="{GREEN}" stroke-width="3" d="{beam}"/><path stroke="{LIME}" stroke-width="1.500" d="{beam}"/>'
    body += f'<rect width="{W}" height="{H}" fill="url(#shade)"/>'

    # Portrait
    art = [r for r in (HERE / "avatar.txt").read_text(encoding="utf-8").splitlines() if r.strip()]
    level = {"@": .05, "%": .3, "#": .52, "*": .75, "+": .9, "=": .97, "-": 1, ":": 1}
    sx, sy = 2.15, 3.75
    ox, oy = gw - 113, gh - len(art) * sy + 1

    def char(cx, cy):
        if 0 <= cy < len(art) and 0 <= cx < len(art[cy]):
            return level.get(art[cy][cx])

    def portrait(x, y):
        """Luminance interpolée du portrait, None hors de la silhouette."""
        fx, fy = (x - ox) / sx, (y - oy) / sy
        if fx < 0 or fy < 0 or char(int(fx), int(min(fy, len(art) - 1))) is None:
            return None
        fx, fy = fx - .5, fy - .5
        x0, y0 = int(fx // 1), int(fy // 1)
        total = weight = 0
        for j in (0, 1):
            for i in (0, 1):
                v, k = char(x0 + i, y0 + j), (1 - abs(fx - x0 - i)) * (1 - abs(fy - y0 - j))
                if v is not None:
                    total, weight = total + v * k, weight + k
        return total / weight if weight else .05

    face = {(x, y): portrait(x, y) for y in range(gh) for x in range(gw)}
    mass = runs(gw, gh, lambda x, y: face[x, y] is not None)
    body += (f'<g transform="scale({C})"><path class="n" filter="url(#halo)" stroke="{GREEN}" d="{mass}"/><path stroke="{BG}" stroke-width="1.100" d="{mass}"/>'
             f'<path stroke="url(#skin)" d="{dither(gw, gh, lambda x, y: face[x, y] or 0)}"/></g>')

    # Viseur sur le visage
    tx, ty = (ox + 32 * sx) * C, (oy + 12.5 * sy) * C
    body += (f'<g transform="translate({tx:.0f} {ty:.0f})" stroke="{CYAN}" fill="none"><circle r="46" stroke-width="2"/>'
             f'<g class="o"><circle r="58" stroke-width="5" stroke-dasharray="46 45.100"/></g>'
             f'<path stroke-width="2" d="M-84 0H-30M30 0H84M0-84V-30M0 30V84"/></g>')

    # Monogramme et nom au pinceau, avec halo néon
    def neon(x, y, strokes, k, width, seed, colour):
        return (f'<g transform="translate({x} {y})"><path class="n" filter="url(#glow)" stroke="{GREEN}" stroke-width="{width * 1.3:.1f}" d="{poly(strokes, k)}"/>'
                f'<g stroke="{colour}">{brush(strokes, k, width, seed)}</g></g>')
    body += neon(138, 104, MONOGRAM, 32, 17, 3, LIME)
    body += neon(282, 128, layout("ELIOTT"), 14, 11, 5, PALE)
    body += neon(282, 262, layout("COLIN"), 14, 11, 9, PALE)
    body += (f'<text x="280" y="412" font-size="23" fill="{PALE}">Étudiant en informatique</text>'
             f'<text x="280" y="446" font-size="23" fill="{LIME}">Software Engineer<tspan class="c"> █</tspan></text>')

    defs = f"""<radialGradient id="sky" cx=".58" cy=".25" r=".75"><stop stop-color="#1f8a2b"/><stop offset=".45" stop-color="{DEEP}"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<linearGradient id="shade"><stop stop-color="{BG}" stop-opacity=".88"/><stop offset=".5" stop-color="{BG}" stop-opacity=".62"/><stop offset=".68" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<linearGradient id="skin" gradientUnits="userSpaceOnUse" x1="0" y1="20" x2="0" y2="{gh}"><stop stop-color="{LIME}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<filter id="glow" filterUnits="userSpaceOnUse" x="-200" y="-150" width="1200" height="800"><feGaussianBlur stdDeviation="11"/></filter>
<filter id="halo" filterUnits="userSpaceOnUse" x="0" y="0" width="{gw}" height="{gh}"><feGaussianBlur stdDeviation="4"/></filter>"""
    (HERE / "hero.svg").write_text(
        svg(W, H, "Eliott Colin, étudiant en informatique, Software Engineer", body, defs=defs), encoding="utf-8")


# --- Cartes projets : une forme tramée animée par projet ---------------------
# Chaque fonction renvoie la luminance en (x, y), dans [-1, 1], à la phase p de [0, 1[.

def books(x, y, p):
    spines = ((.62, .5), (.8, .95), (.55, .3), (.9, .7), (.7, 1), (.84, .4))
    i = int((x + .9) / .3)
    if not (-.9 <= x < .9) or (x + .9) % .3 > .25:
        return 1 if .8 < y < .87 and abs(x) < .98 else 0
    height, tone = spines[i]
    lift = .22 * max(0, sin(2 * pi * p)) if i == 3 else 0
    top = .76 - height * 1.6 - lift
    if top + .16 < y < top + .24:
        return 0
    return tone if top < y < .76 - lift else (1 if .8 < y < .87 else 0)


def buddy(x, y, p):
    """Mascotte en pixels, qui cligne des yeux."""
    ax = abs(x)
    ears = .42 < ax < .66 and -.8 < y <= -.5
    body = ax < .8 and -.5 < y < .45
    legs = (.18 < ax < .34 or .5 < ax < .66) and .45 <= y < .75
    eyes = .26 < ax < .46 and (-.1 if .7 < p < .8 else -.28) < y < .02
    if eyes or not (ears or body or legs):
        return 0
    return .5 + .5 * (.5 + .5 * cos(3 * (x + y) - 2 * pi * p))


def bag(x, y, p):
    if abs(hypot(x / .36, (y + .3) / .5) - 1) < .16 and y < -.3:
        return 1
    if not (-.3 <= y < .85 and abs(x) < .6 + .12 * y):
        return 0
    if abs(abs(x) - .36) < .06 and y < -.14:
        return 0
    s = (x + y * .5 + 1.4 - p * 2.8)
    return .28 + .3 * (y + .3) + .8 * exp(-(s / .22) ** 2)


def ball(x, y, p):
    y += .12 * abs(sin(2 * pi * p)) - .04
    r = hypot(x, y)
    if r > .84:
        return 0
    if r < .16:
        return 1
    if r < .28 or abs(y) < .07:
        return 0
    shade = max(0, 1 - hypot(x + .3, y + .38) / 1.35)
    return .2 + .85 * shade if y < 0 else .12 + .3 * shade


def ranks(x, y, p):
    i = int((x + .9) / .36)
    if not (-.9 <= x < .9) or (x + .9) % .36 > .29:
        return 0
    h = (.55, 1.05, 1.55, .8, .35)[i] * (.86 + .14 * sin(2 * pi * p + i * 1.7))
    top = .84 - h
    return 0 if not top < y < .84 else 1 if y < top + .1 else .75 - .55 * (y - top) / h


TONES = {"0": "#071207", "1": "#14451a", "2": "#23802a", "3": "#4fc22b", "4": LIME, "5": PALE, "w": "#157f78"}


def empire(seconds):
    """Carte de cube-empire, préparée par cube_empire.py à partir des sprites du jeu.

    Les cellules fixes sont tracées une seule fois ; chaque image ne contient que ce qui change."""
    maps = [b.split("\n") for b in (HERE / "cube-empire.txt").read_text(encoding="utf-8").strip().split("\n\n")]
    w, h, n = len(maps[0][0]), len(maps[0]), len(maps)
    fixed = {(x, y) for y in range(h) for x in range(w) if len({m[y][x] for m in maps}) == 1}

    def paint(m, keep):
        return "".join(f'<path stroke="{colour}" d="{d}"/>' for c, colour in TONES.items()
                       if (d := runs(w, h, lambda x, y: m[y][x] == c and keep(x, y))))
    out = f'<g stroke-width="1.060">{paint(maps[0], lambda x, y: (x, y) in fixed)}'
    for i, m in enumerate(maps):
        out += (f'<g class="f"{" id=" + chr(34) + "k" + chr(34) if i == 0 else ""} style="animation-delay:{i * seconds / n - seconds:.2f}s">'
                f'{paint(m, lambda x, y: (x, y) not in fixed)}</g>')
    return out + "</g>", n


def moire(x, y):
    return sin(.42 * y + 2.6 * sin(.07 * x + .05 * y) + 1.8 * sin(.13 * y - .06 * x)) > .25


def rings(x, y):
    return int(hypot(x - 109, y - 35) / 2.5) % 3 == 0


def bits(x, y):
    """Colonnes de 0 et de 1 en chiffres 3x5."""
    c, r = x // 5, y // 7
    digit = ("111101101101111", "010110010010111")[(c * c * 7 + r * r * 3 + c * r * 5 + r) // 3 % 2]
    return x % 5 < 3 and y % 7 < 5 and (c * 5 + r * 3) % 7 > 1 and digit[y % 7 * 3 + x % 5] == "1"


CARDS = [
    ("cube-empire", ["CUBE-", "EMPIRE"], ["Jeu de stratégie 4X sur", "une planète carrée,", "contre l'IA ou en ligne"], "Expo, TypeScript, Supabase", None, moire),
    ("booklist", ["BOOKLIST"], ["Suivi de lecture", "personnel, connecté", "à Open Library"], "Next.js, TypeScript, Redis", books, moire),
    ("claude-buddy-skin", ["CLAUDE-", "BUDDY-SKIN"], ["Mod Claude Code : un logo", "ASCII ou braille animé", "à l'accueil"], "TypeScript", buddy, bits),
    ("archetype", ["ARCHETYPE"], ["Boutique e-commerce", "front-end, avec panier", "et chatbot"], "React, Vite", bag, moire),
    ("clickemon", ["CLICKÉMON"], ["Clicker Pokémon,", "jouable en ligne"], "React", ball, rings),
    ("maxeur", ["MAXEUR"], ["Bot Discord de points", "et de classement"], "Python", ranks, bits),
]


def cards():
    W, H, C, G = 410, 210, 3, 48
    (HERE / "cards").mkdir(exist_ok=True)
    for i, (slug, title, desc, stack, shape, texture) in enumerate(CARDS):
        # Alternance en damier : une carte noire, une carte lime.
        dark = i in (0, 3, 4)
        bg, ink, text, soft, tint = (BG, LIME, PALE, "#7fd14a", "#1b4a17") if dark else (LIME, INK, INK, "#234d08", "#7fdc1c")
        body = f'<g transform="scale({C})"><path stroke="{tint}" d="{runs(W // C + 1, H // C, lambda x, y: x > 82 + 3 * (y // 9 * 5 % 4) and texture(x, y))}"/></g>'
        if shape:
            seconds, N = 3, 12
            pic = [[[shape((x + .5) / G * 2 - 1, (y + .5) / G * 2 - 1, p / N) for x in range(G)] for y in range(G)] for p in range(N)]
            body += '<g transform="translate(252 33) scale(3)">'
            # Fond plein derrière la forme, pour la détacher de la texture.
            body += frames([runs(G, G, lambda x, y, f=f: f[y][x] > 0) for f in pic], seconds, bg)
            body += "<g>" + frames([dither(G, G, lambda x, y, f=f: f[y][x]) for f in pic], seconds, ink) + "</g></g>"
        else:
            seconds = 7
            drawing, N = empire(seconds)
            body += f'<g transform="translate(230 24) scale(1.45)">{drawing}</g>'
        y = 26
        for part in title:
            body += (f'<path transform="translate(24 {y})" stroke="{ink}" stroke-width="3.600" stroke-linejoin="bevel" d="{poly(layout(part), 3.6)}"/>')
            y += 31
        y += 16
        for row in desc:
            body += f'<text x="22" y="{y}" font-size="14" font-weight="{400 if dark else 600}" fill="{text}">{escape(row)}</text>'
            y += 20
        body += f'<text x="22" y="{H - 18}" font-size="13" font-weight="{400 if dark else 600}" fill="{soft}">{escape(stack)}</text>'
        (HERE / "cards" / f"{slug}.svg").write_text(
            svg(W, H, f"{slug} : {' '.join(desc)}. {stack}", body, seconds, N, bg=bg, scan=.2 if dark else .05), encoding="utf-8")


if __name__ == "__main__":
    hero()
    cards()
