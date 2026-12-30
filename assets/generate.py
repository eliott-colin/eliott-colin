"""Génère assets/terminal.svg. Usage : python3 assets/generate.py"""
from html import escape
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).parent
BG, FG, MID, DIM, TEXT = "#070b09", "#4dffa0", "#2aa86a", "#14452e", "#d3e8dc"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
W, H = 1000, 540

INFO = [
    ("Rôle", "Étudiant en informatique"),
    ("Focus", "Web, mobile, jeux"),
    ("GitHub", "depuis février 2024"),
    None,
    ("Langages", "TypeScript, JavaScript, Python, PHP"),
    ("Front", "React, Next.js, React Native"),
    ("Back", "Node.js, Express, Supabase"),
    ("Outils", "Git, Docker, Vercel, Expo"),
    None,
    ("Web", "eliott-colin.vercel.app"),
    ("LinkedIn", "in/eliott-colin"),
    ("X", "@eliott_dev_"),
]

out, t = [], .9


def shade(row):
    """Masses sombres en retrait, reliefs du visage et de la capuche lumineux."""
    tone = lambda c: "#1f7a50" if c == "@" else "#35c47d" if c in "%#" else "#a8ffd2"
    return "".join(f'<tspan fill="{k}">{escape("".join(g))}</tspan>' for k, g in groupby(row, tone))


def line(x, y, inner, size=17, extra=""):
    out.append(f'<text class="l" style="animation-delay:{t:.2f}s" x="{x}" y="{y}" font-size="{size}" {extra}>{inner}</text>')


out.append(f'<text x="36" y="80" font-size="17" fill="{TEXT}"><tspan fill="{FG}">eliott@github</tspan> ~ $ <tspan class="l" style="animation-delay:.5s">neofetch</tspan></text>')
art = (HERE / "avatar.txt").read_text(encoding="utf-8").splitlines()
for i, row in enumerate(art):
    body = row.lstrip()
    if body:
        x = 28 + (len(row) - len(body)) * 6.6
        line(f"{x:.1f}", 84 + i * 11.6, shade(body), 11, f'fill="{FG}" textLength="{len(body)*6.6:.1f}" lengthAdjust="spacingAndGlyphs"')
    t += .035

y, t = 128, 1.2
line(480, y, f'eliott<tspan fill="{TEXT}">@</tspan>github', 24, f'fill="{FG}" font-weight="700"')
y += 18
out.append(f'<path class="l" style="animation-delay:{t}s" stroke="{MID}" stroke-dasharray="7 4" d="M480 {y}H940"/>')
y += 30
for item in INFO:
    if item is None:
        y += 14
        continue
    t += .1
    line(480, y, f'{escape(item[0])}<tspan x="590" fill="{TEXT}" font-weight="400">{escape(item[1])}</tspan>', 17, f'fill="{FG}" font-weight="700"')
    y += 25
t += .2
y += 4
for i, c in enumerate((DIM, "#1d7049", MID, "#3bd486", FG, TEXT)):
    out.append(f'<path class="l" style="animation-delay:{t:.2f}s" fill="{c}" d="M{480+i*34} {y}h34v18h-34z"/>')
line(36, H - 20, f'<tspan fill="{FG}">eliott@github</tspan> ~ $ <tspan class="c" fill="{FG}">█</tspan>', 17, f'fill="{TEXT}"')

label = "Eliott Colin. " + ". ".join(f"{k} : {v}" for k, v in filter(None, INFO))
(HERE / "terminal.svg").write_text(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(label)}">
<style>text{{font-family:{FONT}}}
.l{{animation:l .01s both}}@keyframes l{{from{{opacity:0}}}}
.c{{animation:c 1.1s steps(1) infinite}}@keyframes c{{50%{{opacity:0}}}}
.s{{animation:s 7s linear infinite}}@keyframes s{{from{{transform:translateY(-120px)}}to{{transform:translateY({H}px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><radialGradient id="v" cx=".45" cy=".5" r=".75"><stop stop-color="#0d1c14"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<linearGradient id="b" x2="0" y2="1"><stop stop-color="{FG}" stop-opacity="0"/><stop offset=".5" stop-color="{FG}" stop-opacity=".06"/><stop offset="1" stop-color="{FG}" stop-opacity="0"/></linearGradient>
<pattern id="p" width="3" height="3" patternUnits="userSpaceOnUse"><path fill="#000" opacity=".22" d="M0 0h3v1H0z"/></pattern>
<filter id="g" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="1.8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="r"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>
<g clip-path="url(#r)"><path fill="url(#v)" d="M0 0h{W}v{H}H0z"/><path fill="#0f1a14" d="M0 0h{W}v40H0z"/>
<circle cx="24" cy="20" r="6" fill="{DIM}"/><circle cx="44" cy="20" r="6" fill="{MID}"/><circle cx="64" cy="20" r="6" fill="{FG}"/>
<text x="{W//2}" y="25" text-anchor="middle" font-size="14" fill="#7f9c8c">eliott-colin / README</text>
<g filter="url(#g)">{"".join(out)}</g>
<path class="s" fill="url(#b)" d="M0 0h{W}v120H0z"/><path fill="url(#p)" d="M0 40h{W}v{H-40}H0z"/></g>
<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="11.500" fill="none" stroke="#1d3a2b" stroke-width="1.5"/>
</svg>
""", encoding="utf-8")
