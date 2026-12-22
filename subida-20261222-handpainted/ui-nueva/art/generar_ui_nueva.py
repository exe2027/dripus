#!/usr/bin/env python3
"""Arte UI propio Dripus: oscuro/dorado hand-painted estilo LoL, 100% PIL+numpy.
Sin assets MU/Webzen. Salida PNG con alfa + .OZT (mismo contenedor que usa
art/generar_arte.py del tema: tools/MapNameFont/ozt.py:write_ozt = 4 bytes +
TGA 32-bit sin comprimir BGRA bottom-up + footer TRUEVISION).
NO escribe en el tema ni en el cliente: solo en esta carpeta.

Ninepatch sugerido (margenes que no se estiran):
  panel-ninepatch 512x512 -> 76 px por lado
  tooltip-frame   448x288 -> 56 px por lado
  botones         384x112 -> 48 px lados, 40 px arriba/abajo
  barra-xp       1024x64  -> 72 px lados, 24 px arriba/abajo
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
# ui-nueva/art -> openmu-test/MuMain/tools/MapNameFont (solo lectura del modulo)
sys.path.insert(0, str(HERE.parents[1] / "MuMain" / "tools" / "MapNameFont"))
from ozt import write_ozt, read_ozt  # noqa: E402

SS = 3  # supersampling: se dibuja a 3x y se reduce (bordes pintados, no vectoriales duros)

# Paleta
INK = (8, 10, 14)
STONE_D = (16, 20, 27)
STONE = (27, 33, 43)
STONE_L = (46, 56, 70)
GOLD_DD = (74, 54, 18)
GOLD_D = (122, 90, 34)
GOLD = (201, 162, 75)
GOLD_L = (243, 214, 138)
GOLD_XL = (255, 240, 196)
RUBY_D = (96, 10, 20)
RUBY = (190, 24, 38)
RUBY_L = (240, 92, 100)
CRIM_D = (70, 8, 16)
CRIM = (138, 18, 30)
CRIM_L = (205, 52, 60)


def A(c, a=255):
    return tuple(c) + (a,)


class D:
    """ImageDraw con coordenadas en px finales, escaladas por SS."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA") if img.mode == "RGBA" else ImageDraw.Draw(img)

    def _p(self, pts):
        if isinstance(pts[0], (int, float)):
            return [v * SS for v in pts]
        return [(x * SS, y * SS) for x, y in pts]

    def line(self, pts, fill, width=1, joint=None):
        self.d.line(self._p(pts), fill=fill, width=max(1, round(width * SS)), joint=joint)

    def rect(self, box, fill=None, outline=None, width=1):
        self.d.rectangle(self._p(box), fill=fill, outline=outline,
                         width=max(1, round(width * SS)))

    def rrect(self, box, r, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(self._p(box), radius=r * SS, fill=fill,
                                 outline=outline, width=max(1, round(width * SS)))

    def ellipse(self, box, fill=None, outline=None, width=1):
        self.d.ellipse(self._p(box), fill=fill, outline=outline,
                       width=max(1, round(width * SS)))

    def poly(self, pts, fill=None, outline=None, width=1):
        self.d.polygon(self._p(pts), fill=fill)
        if outline:
            self.line(list(pts) + [pts[0]], outline, width, joint="curve")

    def arc(self, box, a0, a1, fill, width=1):
        self.d.arc(self._p(box), a0, a1, fill=fill, width=max(1, round(width * SS)))

    def pieslice(self, box, a0, a1, fill=None, outline=None, width=1):
        self.d.pieslice(self._p(box), a0, a1, fill=fill, outline=outline,
                        width=max(1, round(width * SS)))


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def finish(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- materiales
def mottle(w, h, seed, scale=26):
    """Ruido de baja frecuencia (manchas pintadas) en [-1,1]."""
    rng = np.random.default_rng(seed)
    small = rng.normal(0, 1, (max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    im = Image.fromarray(((small - small.min()) / (np.ptp(small) + 1e-6) * 255).astype(np.uint8))
    im = im.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
    return (np.asarray(im).astype(np.float32) / 127.5 - 1)


def material(w, h, top, mid, bot, seed=1, mottle_amt=14, grain=5, diag=0.35):
    """Degradado vertical+diagonal con manchas y grano: base hand-painted."""
    W, H = w * SS, h * SS
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(0, 1, W)[None, :]
    t = np.clip(y * (1 - diag) + x * diag * 0.6 + (1 - y) * diag * 0.4 - diag * 0.2, 0, 1)
    top, mid, bot = [np.array(c, np.float32) for c in (top, mid, bot)]
    col = np.where(t[..., None] < 0.5,
                   top + (mid - top) * (t[..., None] * 2),
                   mid + (bot - mid) * ((t[..., None] - 0.5) * 2))
    col += mottle(W, H, seed)[..., None] * mottle_amt
    col += mottle(W, H, seed + 50, scale=7)[..., None] * mottle_amt * 0.45
    rng = np.random.default_rng(seed + 99)
    col += rng.normal(0, grain, (H, W, 1))
    rgba = np.dstack([np.clip(col, 0, 255), np.full((H, W), 255)]).astype(np.uint8)
    return Image.fromarray(rgba)


def brush(img, seed, n=90, alpha=16, light=True, dark=True):
    """Pinceladas cortas semitransparentes sobre el material (recortadas luego por alfa)."""
    w, h = img.size[0] // SS, img.size[1] // SS
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = D(ov)
    for _ in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        ln, ang = rng.uniform(14, 70), rng.uniform(-0.5, 0.5) + (0 if rng.random() < .7 else math.pi / 2)
        c = (255, 244, 214) if (light and rng.random() < .5) else (0, 0, 0)
        if c == (0, 0, 0) and not dark:
            c = (255, 244, 214)
        d.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))],
               A(c, int(rng.uniform(alpha * .4, alpha))), width=rng.uniform(2, 6))
    ov = ov.filter(ImageFilter.GaussianBlur(SS * 1.2))
    img.alpha_composite(ov)
    return img


def mask_from(w, h, draw_fn, blur=0):
    m = Image.new("L", (w * SS, h * SS), 0)
    draw_fn(D(m))
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur * SS))
    return m


def apply_mask(img, mask):
    a = np.asarray(img).copy()
    a[..., 3] = (a[..., 3].astype(np.float32) * np.asarray(mask) / 255).astype(np.uint8)
    return Image.fromarray(a)


def chamfer(box, c):
    x0, y0, x1, y1 = box
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c),
            (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def inset(box, i):
    return [box[0] + i, box[1] + i, box[2] - i, box[3] - i]


# ---------------------------------------------------------------- ornamentos
def gem(d, cx, cy, r, setting=True):
    """Gema rubi facetada en engaste dorado."""
    if setting:
        d.poly([(cx, cy - r * 1.28), (cx + r * .95, cy), (cx, cy + r * 1.28), (cx - r * .95, cy)],
               fill=A(GOLD_D), outline=A(GOLD_XL), width=1.4)
        d.poly([(cx, cy - r * 1.28), (cx + r * .95, cy), (cx, cy)], fill=A(GOLD))
    d.poly([(cx, cy - r), (cx + r * .72, cy), (cx, cy + r), (cx - r * .72, cy)],
           fill=A(RUBY_D), outline=A((40, 4, 8)), width=1)
    d.poly([(cx, cy - r), (cx + r * .72, cy), (cx, cy)], fill=A(RUBY_L))
    d.poly([(cx, cy - r), (cx, cy), (cx - r * .72, cy)], fill=A(RUBY))
    d.poly([(cx, cy), (cx + r * .72, cy), (cx, cy + r)], fill=A((150, 16, 28)))
    d.line([(cx - r * .28, cy - r * .55), (cx - r * .05, cy - r * .28)], A((255, 220, 220), 235), 2.2)


def diamond(d, cx, cy, r, fill=GOLD_L):
    d.poly([(cx, cy - r), (cx + r * .7, cy), (cx, cy + r), (cx - r * .7, cy)],
           fill=A(fill), outline=A(GOLD_DD), width=1)
    d.poly([(cx, cy - r), (cx + r * .7, cy), (cx, cy)], fill=A(GOLD_XL))


def carved_corner(d, x, y, sx, sy, s=64):
    """Esquina tallada: doble escuadra dorada, voluta, hoja diagonal y remaches.
    (x,y)=esquina interior del marco; sx,sy hacia el centro del panel."""
    # escuadras escalonadas con sombra
    for off, col, wd in [(0, INK, 7), (0, GOLD_D, 5), (7, GOLD, 3), (13, GOLD_DD, 2), (16, GOLD_L, 1.6)]:
        d.line([(x + sx * off, y + sy * (s - off * .4)), (x + sx * off, y + sy * off),
                (x + sx * (s - off * .4), y + sy * off)], A(col), wd, joint="curve")
    # voluta (espiral) en el codo
    cx, cy = x + sx * 24, y + sy * 24
    for r, col, wd in [(15, GOLD_D, 4.5), (10.5, GOLD, 3.5), (6, GOLD_L, 2.5)]:
        d.arc([cx - r, cy - r, cx + r, cy + r], 0, 300, A(col), wd)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=A(GOLD_XL))
    # hoja / garra diagonal hacia el interior
    tip = (x + sx * s * .92, y + sy * s * .92)
    b1 = (x + sx * 30, y + sy * 12)
    b2 = (x + sx * 12, y + sy * 30)
    mid = (x + sx * s * .55, y + sy * s * .38)
    mid2 = (x + sx * s * .38, y + sy * s * .55)
    d.poly([b1, mid, tip, mid2, b2], fill=A(GOLD_D), outline=A(GOLD_XL), width=1.4)
    d.line([(x + sx * 20, y + sy * 20), tip], A(GOLD_L), 2)
    # remaches al final de cada brazo
    diamond(d, x + sx * s, y + sy * 3, 6)
    diamond(d, x + sx * 3, y + sy * s, 6)


def frame_border(d, box, cham=16):
    """Marco dorado triple con bisel (sombra fuera, luz dentro)."""
    d.poly(chamfer(box, cham), outline=A(INK), width=6)
    d.poly(chamfer(inset(box, 3), cham - 2), outline=A(GOLD_D), width=4.5)
    d.poly(chamfer(inset(box, 7), cham - 4), outline=A(GOLD), width=3)
    d.poly(chamfer(inset(box, 11), cham - 6), outline=A(GOLD_L), width=1.6)
    d.poly(chamfer(inset(box, 15), cham - 8), outline=A((58, 46, 22)), width=2.4)
    # luz arriba / sombra abajo (bisel pintado)
    x0, y0, x1, y1 = box
    d.line([(x0 + cham, y0 + 5), (x1 - cham, y0 + 5)], A(GOLD_XL, 200), 2)
    d.line([(x0 + cham, y1 - 5), (x1 - cham, y1 - 5)], A((30, 20, 6), 220), 2.4)


def stone_panel_base(w, h, seed, cham=16, seams=True):
    img = material(w, h, STONE_L, STONE, (12, 15, 20), seed=seed, mottle_amt=13)
    if seams:  # juntas de losa tenues, solo textura
        d = D(img)
        for yy in range(72, h, 72):
            d.line([(0, yy), (w, yy)], A((0, 0, 0), 70), 2)
            d.line([(0, yy + 2), (w, yy + 2)], A((190, 210, 235), 26), 1.4)
        for row in range(h // 72 + 1):
            off = 72 if row % 2 else 0
            for xx in range(off, w, 144):
                d.line([(xx, row * 72), (xx, min(h, (row + 1) * 72))], A((0, 0, 0), 60), 2)
    brush(img, seed + 7, n=int(w * h / 2600), alpha=13)
    # vineta interior
    yy, xx = np.mgrid[0:h * SS, 0:w * SS]
    dist = np.sqrt(((xx / SS - w / 2) / (w * .62)) ** 2 + ((yy / SS - h / 2) / (h * .62)) ** 2)
    f = np.clip(1 - .34 * np.clip(dist - .45, 0, 1) ** 1.4, .6, 1)
    a = np.asarray(img).astype(np.float32)
    a[..., :3] *= f[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return apply_mask(img, mask_from(w, h, lambda d: d.poly(chamfer([1, 1, w - 2, h - 2], cham), fill=255)))


# ---------------------------------------------------------------- piezas
def panel():
    w = h = 512
    img = stone_panel_base(w, h, seed=11, cham=20)
    d = D(img)
    frame_border(d, [4, 4, w - 5, h - 5], cham=18)
    for x, y, sx, sy in [(10, 10, 1, 1), (w - 11, 10, -1, 1), (10, h - 11, 1, -1), (w - 11, h - 11, -1, -1)]:
        carved_corner(d, x, y, sx, sy, s=72)
    gem(d, w // 2, 13, 17)
    gem(d, w // 2, h - 14, 13)
    diamond(d, 13, h // 2, 9)
    diamond(d, w - 14, h // 2, 9)
    return finish(img, w, h)


def tooltip():
    w, h = 448, 288
    img = stone_panel_base(w, h, seed=23, cham=14, seams=False)
    d = D(img)
    frame_border(d, [4, 4, w - 5, h - 5], cham=13)
    for x, y, sx, sy in [(10, 10, 1, 1), (w - 11, 10, -1, 1), (10, h - 11, 1, -1), (w - 11, h - 11, -1, -1)]:
        carved_corner(d, x, y, sx, sy, s=50)
    # divisor de titulo con rombo central (zona de titulo ~52px)
    d.line([(56, 54), (w // 2 - 20, 54)], A(GOLD_D), 2.6)
    d.line([(w // 2 + 20, 54), (w - 56, 54)], A(GOLD_D), 2.6)
    d.line([(56, 57), (w // 2 - 20, 57)], A(GOLD_L, 160), 1.2)
    d.line([(w // 2 + 20, 57), (w - 56, 57)], A(GOLD_L, 160), 1.2)
    diamond(d, w // 2, 55, 10)
    gem(d, w // 2, 13, 12)
    return finish(img, w, h)


def button(kind):
    w, h = 384, 112
    if kind == "carmesi":
        img = material(w, h, (226, 84, 84), CRIM, CRIM_D, seed=31, mottle_amt=12, diag=.25)
    else:
        img = material(w, h, (58, 68, 82), STONE, (13, 16, 21), seed=37, mottle_amt=12, diag=.25)
    brush(img, 41 if kind == "carmesi" else 43, n=70, alpha=15)
    img = apply_mask(img, mask_from(w, h, lambda d: d.poly(chamfer([1, 1, w - 2, h - 2], 18), fill=255)))
    d = D(img)
    # brillo superior tipo cristal pintado
    sheen = canvas(w, h)
    sd = D(sheen)
    sd.poly([(26, 8), (w - 60, 8), (w - 130, 44), (60, 44)], fill=A((255, 255, 255), 46))
    img.alpha_composite(sheen.filter(ImageFilter.GaussianBlur(6 * SS)))
    d = D(img)
    frame_border(d, [4, 4, w - 5, h - 5], cham=17)
    for x, y, sx, sy in [(10, 10, 1, 1), (w - 11, 10, -1, 1), (10, h - 11, 1, -1), (w - 11, h - 11, -1, -1)]:
        carved_corner(d, x, y, sx, sy, s=38)
    if kind == "carmesi":
        diamond(d, 30, h // 2, 8)
        diamond(d, w - 31, h // 2, 8)
    else:
        gem(d, w // 2, 12, 11)
        diamond(d, 30, h // 2, 7)
        diamond(d, w - 31, h // 2, 7)
    return finish(img, w, h)


def slot():
    w = h = 160
    img = canvas(w, h)
    d = D(img)
    # banda oscura del marco (centro transparente para el icono)
    d.poly(chamfer([3, 3, w - 4, h - 4], 14), fill=A(STONE_D))
    d.poly(chamfer([21, 21, w - 22, h - 22], 8), fill=(0, 0, 0, 0))
    # recortar centro de verdad
    a = np.asarray(img).copy()
    inner = mask_from(w, h, lambda dd: dd.poly(chamfer([21, 21, w - 22, h - 22], 8), fill=255))
    a[..., 3] = np.minimum(a[..., 3], 255 - np.asarray(inner))
    img = Image.fromarray(a)
    d = D(img)
    frame_border(d, [4, 4, w - 5, h - 5], cham=13)
    # bisel interior: sombra arriba-izq, luz abajo-der (hueco hundido)
    d.poly(chamfer([20, 20, w - 21, h - 21], 8), outline=A((0, 0, 0), 235), width=3.4)
    d.line([(28, h - 21), (w - 28, h - 21)], A(GOLD_L, 190), 2)
    d.line([(w - 21, 28), (w - 21, h - 28)], A(GOLD, 170), 2)
    for x, y, sx, sy in [(8, 8, 1, 1), (w - 9, 8, -1, 1), (8, h - 9, 1, -1), (w - 9, h - 9, -1, -1)]:
        carved_corner(d, x, y, sx, sy, s=34)
    gem(d, w // 2, 11, 9)
    return finish(img, w, h)


def ring_shading(d, c, r_out, r_in, seed=5):
    """Anillo dorado pintado por arcos con luz arriba-izquierda."""
    rng = np.random.default_rng(seed)
    for r, wd in [(r_out, 5), ((r_out + r_in) / 2, r_out - r_in - 6), (r_in + 3, 4)]:
        for ang in range(0, 360, 4):
            # luz segun direccion (arriba-izq brillante, abajo-der oscuro)
            lum = .5 + .5 * math.cos(math.radians(ang - 225))
            base = np.array(GOLD_DD) + (np.array(GOLD_XL) - np.array(GOLD_DD)) * (lum ** 1.6)
            base = np.clip(base + rng.normal(0, 7, 3), 0, 255)
            d.arc([c - r, c - r, c + r, c + r], ang, ang + 5, A(tuple(base.astype(int))), wd)


def minimap():
    w = h = 384
    c = w / 2
    img = canvas(w, h)
    d = D(img)
    # banda de piedra entre anillos
    d.ellipse([c - 178, c - 178, c + 178, c + 178], fill=A(STONE_D))
    d.ellipse([c - 150, c - 150, c + 150, c + 150], fill=(0, 0, 0, 0))
    a = np.asarray(img).copy()
    inner = mask_from(w, h, lambda dd: dd.ellipse([c - 150, c - 150, c + 150, c + 150], fill=255))
    a[..., 3] = np.minimum(a[..., 3], 255 - np.asarray(inner))
    img = Image.fromarray(a)
    d = D(img)
    ring_shading(d, c, 182, 152, seed=53)
    # muescas cardinales / ticks en la banda
    for ang in range(0, 360, 15):
        big = ang % 90 == 0
        r1, r2 = (158, 176) if big else (164, 174)
        x1, y1 = c + r1 * math.cos(math.radians(ang)), c + r1 * math.sin(math.radians(ang))
        x2, y2 = c + r2 * math.cos(math.radians(ang)), c + r2 * math.sin(math.radians(ang))
        d.line([(x1, y1), (x2, y2)], A(GOLD_XL if big else GOLD, 235), 3.4 if big else 2)
    # puas cardinales
    for ang in (0, 90, 180, 270):
        bx, by = c + 176 * math.cos(math.radians(ang)), c + 176 * math.sin(math.radians(ang))
        tx, ty = c + 196 * math.cos(math.radians(ang)), c + 196 * math.sin(math.radians(ang))
        px, py = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        d.poly([(bx + px * 11, by + py * 11), (tx, ty), (bx - px * 11, by - py * 11)],
               fill=A(GOLD_D), outline=A(GOLD_XL), width=1.6)
        d.line([(bx, by), (tx, ty)], A(GOLD_L), 2.2)
    d.ellipse([c - 152, c - 152, c + 152, c + 152], outline=A(GOLD_L), width=2.6)
    d.ellipse([c - 149, c - 149, c + 149, c + 149], outline=A((0, 0, 0), 220), width=2)
    gem(d, c, 22, 19)
    diamond(d, c, h - 24, 11)
    diamond(d, 24, c, 9)
    diamond(d, w - 24, c, 9)
    return finish(img, w, h)


def claw(d, cx, cy, ang_deg, length=74, spread=30):
    """Garra de dragon estilizada: 3 talones curvos agarrando hacia el centro.
    ang_deg = direccion desde el centro hacia la garra."""
    ang = math.radians(ang_deg)
    ux, uy = math.cos(ang), math.sin(ang)      # hacia fuera
    px, py = -uy, ux                            # perpendicular
    # nudillo / base escamosa
    bx, by = cx + ux * 6, cy + uy * 6
    d.ellipse([bx - 21, by - 21, bx + 21, by + 21], fill=A(GOLD_D), outline=A(GOLD_XL), width=2)
    d.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=A(GOLD), outline=A(GOLD_DD), width=1.6)
    d.arc([bx - 17, by - 17, bx + 17, by + 17], ang_deg - 120, ang_deg + 120, A(GOLD_L), 3)
    for off, ln, wd in [(-spread, length * .82, 13), (0, length, 16), (spread, length * .82, 13)]:
        # talon: poligono curvo de la base (fuera) a la punta (hacia el centro)
        rootx, rooty = cx + px * off * .55 + ux * 10, cy + py * off * .55 + uy * 10
        tipx = cx - ux * ln + px * off * 1.15
        tipy = cy - uy * ln + py * off * 1.15
        m1x = cx - ux * ln * .45 + px * (off * .9 + wd * .55)
        m1y = cy - uy * ln * .45 + py * (off * .9 + wd * .55)
        m2x = cx - ux * ln * .45 + px * (off * .9 - wd * .55)
        m2y = cy - uy * ln * .45 + py * (off * .9 - wd * .55)
        d.poly([(rootx + px * wd * .5, rooty + py * wd * .5), (m1x, m1y), (tipx, tipy),
                (m2x, m2y), (rootx - px * wd * .5, rooty - py * wd * .5)],
               fill=A(GOLD_D), outline=A((46, 32, 8)), width=1.8)
        # filo de luz por el lomo del talon
        d.line([(rootx, rooty), (cx - ux * ln * .5 + px * off * .95,
                                 cy - uy * ln * .5 + py * off * .95), (tipx, tipy)],
               A(GOLD_XL, 230), 2.6)


def orb():
    w = h = 320
    c = w / 2
    img = canvas(w, h)
    d = D(img)
    ring_shading(d, c, 138, 112, seed=61)
    d.ellipse([c - 112, c - 112, c + 112, c + 112], outline=A((0, 0, 0), 200), width=2.4)
    d.ellipse([c - 140, c - 140, c + 140, c + 140], outline=A(INK), width=3)
    # remaches entre garras
    for ang in range(0, 360, 30):
        x, y = c + 125 * math.cos(math.radians(ang)), c + 125 * math.sin(math.radians(ang))
        d.ellipse([x - 4.5, y - 4.5, x + 4.5, y + 4.5], fill=A(GOLD_L), outline=A(GOLD_DD), width=1.2)
    # 4 garras diagonales agarrando el orbe (centro transparente)
    for ang in (45, 135, 225, 315):
        gx, gy = c + 128 * math.cos(math.radians(ang)), c + 128 * math.sin(math.radians(ang))
        claw(d, gx, gy, ang, length=58, spread=26)
    # cuernos superiores + gema frontal (dragon estilizado)
    for s in (-1, 1):
        d.poly([(c + s * 16, 34), (c + s * 62, 2), (c + s * 70, 6), (c + s * 34, 44), (c + s * 22, 48)],
               fill=A(GOLD_D), outline=A(GOLD_XL), width=1.8)
        d.line([(c + s * 24, 40), (c + s * 62, 8)], A(GOLD_L), 2.4)
    gem(d, c, 30, 17)
    diamond(d, c, h - 26, 11)
    return finish(img, w, h)


def xp_bar():
    w, h = 1024, 64
    img = material(w, h, (44, 40, 74), (24, 22, 46), (10, 10, 24), seed=67, mottle_amt=9, diag=.15)
    brush(img, 71, n=80, alpha=12)
    img = apply_mask(img, mask_from(w, h, lambda d: d.poly(chamfer([1, 1, w - 2, h - 2], 12), fill=255)))
    d = D(img)
    # carril interior hundido (donde va el relleno XP del cliente)
    d.poly(chamfer([46, 17, w - 47, h - 18], 7), fill=A((12, 12, 30), 235), outline=A((0, 0, 0), 230), width=2.6)
    d.line([(54, h - 18), (w - 54, h - 18)], A((150, 140, 255), 120), 1.8)
    # muescas cada 10%
    for i in range(1, 10):
        x = 46 + (w - 92) * i / 10
        d.line([(x, 20), (x, 30)], A(GOLD_L, 200), 2.2)
        d.line([(x, h - 31), (x, h - 21)], A(GOLD_L, 160), 2.2)
    frame_border(d, [4, 4, w - 5, h - 5], cham=11)
    # tapas ornamentadas con gema
    for cx in (30, w - 30):
        d.poly([(cx, 6), (cx + 17, h // 2), (cx, h - 7), (cx - 17, h // 2)],
               fill=A(GOLD_D), outline=A(GOLD_XL), width=1.8)
        gem(d, cx, h // 2, 12, setting=False)
    diamond(d, w // 2, 9, 8)
    diamond(d, w // 2, h - 10, 8)
    return finish(img, w, h)


def light_streak():
    w, h = 1024, 192
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    core = np.exp(-((yy - cy) / 7.0) ** 2) * np.exp(-((xx - cx) / (w * .34)) ** 2)
    halo = np.exp(-((yy - cy) / 30.0) ** 2) * np.exp(-((xx - cx) / (w * .44)) ** 2)
    wide = np.exp(-((yy - cy) / 72.0) ** 2) * np.exp(-((xx - cx) / (w * .5)) ** 4)
    a = np.clip(core * 1.15 + halo * .55 + wide * .3, 0, 1)
    # ventana suave: alfa 0 en los bordes (sin rectangulo visible al componer)
    win = (np.sin(np.pi * xx / w) ** 1.5) * (np.sin(np.pi * yy / h) ** 1.2)
    a = a * win
    col = (np.array([255, 226, 150], np.float32) * halo[..., None]
           + np.array([255, 250, 235], np.float32) * core[..., None]
           + np.array([201, 150, 60], np.float32) * wide[..., None])
    col = np.clip(col / np.maximum(a[..., None], 1e-3), 0, 255)
    img = Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(73)
    for _ in range(46):  # chispas a lo largo de la franja
        x = rng.normal(cx, w * .26); y = rng.normal(cy, 26)
        r = rng.uniform(1, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 190, int(rng.uniform(90, 230))))
    return img


def particle():
    w = h = 128
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (xx - 64) / 64, (yy - 64) / 64
    r = np.sqrt(dx ** 2 + dy ** 2)
    glow = np.exp(-(r / .42) ** 2)
    star = np.exp(-(np.abs(dx) / .045)) * np.exp(-(np.abs(dy) / .85)) \
        + np.exp(-(np.abs(dy) / .045)) * np.exp(-(np.abs(dx) / .85))
    diag = (np.exp(-(np.abs(dx - dy) / .05)) + np.exp(-(np.abs(dx + dy) / .05))) \
        * np.exp(-(r / .55) ** 2) * .45
    a = np.clip(glow * .8 + star * .95 + diag, 0, 1)
    col = np.clip(np.array([255, 214, 120], np.float32) * (0.75 + .45 * a[..., None]), 0, 255)
    col = np.where(a[..., None] > .82, np.array([255, 252, 240], np.float32), col)
    return Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8))


PIECES = {
    "panel-ninepatch": panel,
    "btn-carmesi": lambda: button("carmesi"),
    "btn-piedra-dorado": lambda: button("piedra"),
    "marco-slot-habilidad": slot,
    "marco-minimapa": minimap,
    "marco-orbe-garras": orb,
    "franja-luz-logo": light_streak,
    "particula-dorada": particle,
    "tooltip-frame": tooltip,
    "barra-xp": xp_bar,
}


def contact_sheet(imgs):
    """Hoja 1024x1024 sobre fondo oscuro tipo juego, con etiquetas."""
    W = H = 1024
    sheet = Image.new("RGBA", (W, H), (18, 22, 30, 255))
    # damero tenue para ver el alfa
    d0 = ImageDraw.Draw(sheet)
    for yy in range(0, H, 32):
        for xx in range(0, W, 32):
            if (xx // 32 + yy // 32) % 2:
                d0.rectangle([xx, yy, xx + 31, yy + 31], fill=(23, 28, 38, 255))
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    cells = [  # (nombre, x, y, ancho_max, alto_max)
        ("panel-ninepatch", 24, 24, 330, 330),
        ("tooltip-frame", 378, 24, 330, 250),
        ("marco-minimapa", 732, 24, 268, 268),
        ("marco-orbe-garras", 378, 300, 240, 240),
        ("marco-slot-habilidad", 640, 316, 170, 170),
        ("particula-dorada", 806, 316, 130, 130),
        ("btn-carmesi", 24, 386, 330, 100),
        ("btn-piedra-dorado", 24, 516, 330, 100),
        ("franja-luz-logo", 24, 648, 640, 120),
        ("barra-xp", 24, 800, 976, 64),
    ]
    d = ImageDraw.Draw(sheet, "RGBA")
    for name, x, y, mw, mh in cells:
        im = imgs[name]
        s = min(mw / im.width, mh / im.height)
        thumb = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        # fondo de prueba detras de marcos con centro transparente
        if name in ("marco-minimapa", "marco-orbe-garras", "marco-slot-habilidad"):
            # fondo de prueba SOLO dentro del hueco transparente de cada marco
            frac = {"marco-minimapa": 150 / 384, "marco-orbe-garras": 112 / 320}[name] \
                if "slot" not in name else None
            if frac:
                r = thumb.width * frac
                cx, cy = x + thumb.width / 2, y + thumb.height / 2
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 30, 40, 255))
            else:
                i = thumb.width * 21 / 160
                d.rectangle([x + i, y + i, x + thumb.width - i, y + thumb.height - i],
                            fill=(90, 60, 160, 255))
        sheet.alpha_composite(thumb, (x, y))
        d.text((x + 2, y + mh + 4), f"{name} {im.width}x{im.height}", font=font, fill=(243, 214, 138, 255))
    d.text((24, 950), "Dripus UI nueva - oscuro/dorado hand-painted (PIL, sin assets MU/Webzen)",
           font=font, fill=(220, 226, 238, 255))
    return sheet


def main():
    imgs = {}
    for name, fn in PIECES.items():
        img = fn().convert("RGBA")
        assert max(img.size) <= 1024, (name, img.size)
        img.save(HERE / f"{name}.png")
        write_ozt(HERE / f"{name}.OZT", np.asarray(img))
        back = read_ozt(HERE / f"{name}.OZT")
        assert np.array_equal(back, np.asarray(img)), f"OZT roundtrip difiere: {name}"
        imgs[name] = img
        print(f"{name}.png/.OZT {img.width}x{img.height}  png={(HERE / f'{name}.png').stat().st_size}B "
              f"ozt={(HERE / f'{name}.OZT').stat().st_size}B  alpha[{np.asarray(img)[...,3].min()}-{np.asarray(img)[...,3].max()}]")
    sheet = contact_sheet(imgs)
    sheet.save(HERE / "hoja-contacto.png")
    print("hoja-contacto.png", sheet.size)


if __name__ == "__main__":
    main()
