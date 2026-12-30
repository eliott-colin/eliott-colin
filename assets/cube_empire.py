"""Compose une carte de cube-empire à partir des sprites du jeu et l'enregistre en niveaux de gris.

Usage : python3 assets/cube_empire.py <chemin du dépôt cube-empire>, puis python3 assets/cybergreen.py
Sortie : assets/cube-empire.txt, une image par bloc, un caractère par cellule ("." = vide, 0 à 5 = ton, "w" = eau).
"""
import struct
import sys
import zlib
from functools import lru_cache
from pathlib import Path

SPRITES = Path(sys.argv[1]) / "assets" / "sprites"
W, H, TILE = 122, 104, 40          # cellules ; TILE = largeur d'une case
SW, SH, AX, AY, SRC = 320, 480, 160, 320, 256   # SPRITE_META du jeu
SS = 3                           # suréchantillonnage

# Sprites de chaque case, du sol vers le haut ; None marque le brouillard à dissiper.
LAND = {
    (0, 0): ["terrain/forest_2"], (1, 0): ["terrain/forest_0", "overlay/trees_0"], (2, 0): ["terrain/water_0"],
    (0, 1): ["terrain/mountain_1"], (1, 1): ["terrain/field_0", "city/sylvains_l4"], (2, 1): ["terrain/water_1", "unit/sylvains_boat"],
    (0, 2): None, (1, 2): ["terrain/field_1"], (2, 2): ["terrain/field_2"],
}
HIDDEN = ["terrain/field_0", "overlay/ruin"]
WARRIOR = "unit/sylvains_warrior"
# Un tour : position du guerrier (abscisse de case, sur la rangée avant), brouillard levé ou non.
STORY = [(2, False), (2, False), (1.5, False), (1, False), (1, True), (.5, True), (0, True), (0, True)]


@lru_cache(None)
def load(key):
    """Décode un PNG RGBA 8 bits non entrelacé en (luminance, alpha)."""
    data = (SPRITES / f"{key}.png").read_bytes()
    pos, idat = 8, b""
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        if kind == b"IHDR":
            assert struct.unpack(">IIBBBBB", data[pos + 8:pos + 21]) == (SW, SH, 8, 6, 0, 0, 0), key
        if kind == b"IDAT":
            idat += data[pos + 8:pos + 8 + size]
        pos += size + 12
    raw, stride, prev, rows = zlib.decompress(idat), SW * 4, bytearray(SW * 4), []
    for y in range(SH):
        kind, row = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a, b, c = (row[i - 4] if i > 3 else 0), prev[i], (prev[i - 4] if i > 3 else 0)
            if kind == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                add = a if pa <= pb and pa <= pc else b if pb <= pc else c
            else:
                add = (0, a, b, (a + b) // 2)[kind]
            row[i] = (row[i] + add) & 255
        rows.append(row)
        prev = row
    return [[((.3 * r[x] + .59 * r[x + 1] + .11 * r[x + 2]) / 255, r[x + 3] / 255) for x in range(0, stride, 4)] for r in rows]


def tone(key, v):
    """Ton de 0 à 5, contrasté par famille : sols discrets, reliefs et constructions lumineux."""
    if key.startswith("terrain/water") and v > .085:
        return "w"
    return str(min(5, int(6 * level(key, v))))


def level(key, v):
    kind = key.split("/")[1].split("_")[0]
    if kind in ("field", "forest"):
        return .4 if v > (.3 if kind == "field" else .2) else .2 if v > .13 else .05
    if kind == "water":
        return 0
    if kind == "fog":
        return .2 if v > .2 else 0
    if kind == "mountain":
        return v * 1.6
    if kind == "trees":
        return v * 1.35
    return v * 2.1


def stamp(canvas, key, cx, cy, scale):
    k = SRC / TILE / scale
    land = key.startswith("terrain/")
    img, shape = load(key), {}
    for y in range(H):
        for x in range(W):
            lum = cover = 0
            for j in range(SS):
                for i in range(SS):
                    u, v = int(AX + (x + (i + .5) / SS - cx) * k), int(AY + (y + (j + .5) / SS - cy) * k)
                    if 0 <= u < SW and 0 <= v < SH:
                        l, a = img[v][u]
                        # Les ombres portées sont semi-transparentes : seul le volume est conservé.
                        if a > .8:
                            lum, cover = lum + l, cover + 1
            if cover >= SS * SS / 2:
                shape[x, y] = tone(key, lum / cover)
    if not land:   # liseré noir pour détacher les objets du sol
        for x, y in shape:
            for n in ((x + 1, y), (x - 1, y), (x, y - 1), (x, y + 1)):
                if n not in shape:
                    canvas[n] = "0"
    canvas.update(shape)


def frame(step, clear):
    canvas = {}
    for (tx, ty) in sorted(LAND, key=lambda t: (t[0] + t[1], t[0])):
        cx, cy = W / 2 + (tx - ty) * TILE / 2, 44 + (tx + ty) * TILE / 4
        layers = LAND[tx, ty] or (HIDDEN if clear else ["terrain/fog"])
        for key in layers:
            stamp(canvas, key, cx, cy, 1 if key.startswith("terrain/") else 1.4 if "city/" in key else .95)
    cx, cy = W / 2 + (step - 2) * TILE / 2, 44 + (step + 2) * TILE / 4
    stamp(canvas, WARRIOR, cx, cy - (3 if step % 1 else 0), 1.2)
    return "\n".join("".join(canvas.get((x, y), ".") for x in range(W)) for y in range(H))


(Path(__file__).parent / "cube-empire.txt").write_text("\n\n".join(frame(*s) for s in STORY) + "\n", encoding="utf-8")
