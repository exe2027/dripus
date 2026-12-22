#!/usr/bin/env python3
"""Panel piedra oscura/dorado en la paleta muestreada de la barra delgada
aprobada (piedra casi negra cálida 26,20,14-56,40,27; dorado envejecido
150,120,80-180,145,100). Ninepatch 256x256, borde no estirable de 20px:
  @spritesheet ... { src: art/panel-piedra.tga;
    panel-piedra: 0px 0px 256px 256px;
    panel-piedra-inner: 20px 20px 216px 216px; }
Salida: tema-nuevo/art/panel-piedra.png + .OZT (write_ozt del cliente).
Sin assets MU/Webzen; no toca la barra aprobada (solo se muestreó su color).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "MuMain" / "tools" / "MapNameFont"))
from ozt import write_ozt, read_ozt  # noqa: E402

SS = 3
W = H = 256
B = 20  # borde ninepatch

# Paleta barra delgada aprobada
STONE_T = (38, 28, 18)
STONE_M = (26, 20, 14)
STONE_B = (14, 10, 6)
GOLD_DD = (62, 44, 18)
GOLD_D = (122, 90, 40)
GOLD = (168, 132, 66)
GOLD_L = (216, 182, 110)
GOLD_XL = (246, 226, 170)
RUBY_D = (96, 10, 20)
RUBY = (190, 24, 38)
RUBY_L = (240, 92, 100)


def stone(w, h, seed=7):
    rng = np.random.default_rng(seed)
    # degradado vertical cálido
    t = np.linspace(0, 1, h)[:, None, None]
    top = np.array(STONE_T, float)[None, None, :]
    mid = np.array(STONE_M, float)[None, None, :]
    bot = np.array(STONE_B, float)[None, None, :]
    img = np.where(t < 0.5, top + (mid - top) * (t * 2),
                   mid + (bot - mid) * ((t - 0.5) * 2))
    img = np.repeat(img, w, axis=1)
    # moteado hand-painted: manchas suaves a dos escalas
    for scale, amt in ((9, 13), (23, 9), (57, 6)):
        small = rng.normal(0, 1, (max(2, h // scale), max(2, w // scale)))
        m = np.asarray(Image.fromarray(
            ((small - small.min()) / (small.ptp() + 1e-9) * 255).astype(np.uint8)
        ).resize((w, h), Image.BICUBIC), float) / 255.0 - 0.5
        warm = np.array([1.0, 0.82, 0.55])
        img += m[:, :, None] * amt * 2 * warm[None, None, :]
    # grano fino
    img += rng.normal(0, 2.2, (h, w, 1)) * np.array([1.0, 0.85, 0.6])
    # viñeta: centro apenas más claro, bordes hundidos
    yy, xx = np.mgrid[0:h, 0:w]
    d = ((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) ** 0.5
    img *= (1.06 - 0.34 * d)[:, :, None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def main():
    img = stone(W * SS, H * SS).resize((W * SS, H * SS))
    d = ImageDraw.Draw(img, "RGBA")
    s = SS

    def rect(box, **kw):
        d.rectangle([v * s for v in box], **kw)

    def line(pts, fill, width=1):
        d.line([(x * s, y * s) for x, y in pts], fill=fill,
               width=max(1, round(width * s)), joint="curve")

    def poly(pts, fill, outline=None, width=1):
        d.polygon([(x * s, y * s) for x, y in pts], fill=fill)
        if outline:
            line(list(pts) + [pts[0]], outline, width)

    # marco dorado tallado: doble filete con bisel (luz arriba/izquierda,
    # sombra abajo/derecha), como el trim de la barra
    rect([0, 0, W - 1, H - 1], outline=GOLD_DD + (255,), width=2)
    rect([2, 2, W - 3, H - 3], outline=GOLD + (255,), width=2)
    line([(2, H - 3), (2, 2), (W - 3, 2)], GOLD_L + (255,), 1)      # luz
    line([(W - 3, 2), (W - 3, H - 3), (2, H - 3)], GOLD_DD + (255,), 1)
    rect([6, 6, W - 7, H - 7], outline=GOLD_D + (255,), width=1)
    rect([9, 9, W - 10, H - 10], outline=(10, 7, 4, 255), width=2)  # surco
    rect([12, 12, W - 13, H - 13], outline=GOLD_D + (200,), width=1)
    line([(12, H - 13), (12, 12), (W - 13, 12)], GOLD_L + (160,), 1)
    # sombra interior bajo el marco (panel hundido)
    for i in range(6):
        a = int(120 * (1 - i / 6))
        rect([13 + i, 13 + i, W - 14 - i, H - 14 - i],
             outline=(0, 0, 0, a), width=1)
    # rombos dorados en esquinas (dentro del borde de 20px)
    for cx, cy in ((10, 10), (W - 11, 10), (10, H - 11), (W - 11, H - 11)):
        poly([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)],
             GOLD + (255,), GOLD_DD + (255,), 1)
        poly([(cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)],
             GOLD_L + (255,))
    # gema rubí arriba al centro, como el minimapa y la barra
    cx, cy, r = W // 2, 10, 7
    poly([(cx, cy - r), (cx + r * 0.72, cy), (cx, cy + r), (cx - r * 0.72, cy)],
         RUBY + (255,), GOLD_L + (255,), 1)
    poly([(cx, cy - r), (cx + r * 0.72, cy), (cx, cy)], RUBY_L + (255,))
    poly([(cx, cy), (cx - r * 0.72, cy), (cx, cy + r)], RUBY_D + (255,))
    # rombo pequeño abajo al centro
    cx, cy = W // 2, H - 11
    poly([(cx, cy - 5), (cx + 5, cy), (cx, cy + 5), (cx - 5, cy)],
         GOLD + (255,), GOLD_DD + (255,), 1)

    img = img.resize((W, H), Image.LANCZOS)
    out = HERE.parent / "tema-nuevo" / "art"
    png = out / "panel-piedra.png"
    ozt = out / "panel-piedra.OZT"
    img.save(png)
    write_ozt(str(ozt), np.asarray(img))
    back = read_ozt(str(ozt))
    diff = np.abs(back.astype(int) - np.asarray(img, int)).max()
    print(f"{png} {img.size}  {ozt}  roundtrip maxdiff={diff}")
    assert diff <= 1, "roundtrip OZT no fiel"


if __name__ == "__main__":
    main()
