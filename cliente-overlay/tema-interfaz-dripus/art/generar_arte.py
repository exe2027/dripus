#!/usr/bin/env python3
"""Arte propio del tema DRIPUS (frente interfaz): marcos ornamentados de orbes,
anillo de minimapa circular y emblema. Todo se dibuja por codigo (sin material
Webzen); salida .OZT (contenedor 4 bytes + TGA 32-bit que lee el cliente) + PNG
de revision. Uso: python generar_arte.py [carpeta_destino]"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
DEST = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE

GOLD_D = (74, 54, 18)
GOLD = (181, 141, 58)
GOLD_M = (214, 176, 86)
GOLD_L = (248, 221, 146)
GOLD_H = (255, 246, 214)
RUBY = (176, 22, 30)
RUBY_L = (255, 120, 104)
SAPPHIRE = (22, 72, 176)
SAPPHIRE_L = (120, 188, 255)
SS = 4  # supermuestreo


def write_ozt(path: Path, rgba: np.ndarray) -> None:
    h, w = rgba.shape[:2]
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 8)
    bgra = np.ascontiguousarray(rgba[::-1][..., [2, 1, 0, 3]], np.uint8)
    footer = struct.pack("<II", 0, 0) + b"TRUEVISION-XFILE.\x00"
    path.write_bytes(b"\x00\x00\x02\x00" + header + bgra.tobytes() + footer)


def save(name: str, img: Image.Image) -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    img = img.convert("RGBA")
    write_ozt(DEST / f"{name}.OZT", np.asarray(img))
    img.save(DEST / f"{name}.png")
    print(f"{name}: {img.size}")


def grad_ring(d: ImageDraw.ImageDraw, c: int, r_out: int, r_in: int, steps: int = 14) -> None:
    """Anillo metalico con degradado radial simulado por anillos concentricos."""
    for i in range(steps):
        t = i / max(1, steps - 1)
        r = r_out - (r_out - r_in) * t
        # luz arriba-izquierda: mezcla oro oscuro -> medio -> claro -> oscuro
        k = np.sin(t * np.pi)
        col = tuple(int(GOLD_D[j] + (GOLD_L[j] - GOLD_D[j]) * (0.25 + 0.75 * k)) for j in range(3))
        d.ellipse([c - r, c - r, c + r, c + r], outline=col + (255,), width=max(1, int((r_out - r_in) / steps) + 1))


def gem(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, base, light) -> None:
    pts = [(cx, cy - r), (cx + r * 0.74, cy), (cx, cy + r), (cx - r * 0.74, cy)]
    d.polygon(pts, fill=base + (255,), outline=GOLD_L + (255,))
    d.polygon([(cx, cy - r), (cx + r * 0.74, cy), (cx, cy)], fill=light + (235,))
    d.line(pts + [pts[0]], fill=GOLD_H + (255,), width=max(2, int(r * 0.16)))


def orb(name: str, accent, accent_l) -> None:
    S = 256 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r_out = int(124 * SS)
    r_in = int(93 * SS)
    # halo exterior y anillo principal
    d.ellipse([c - r_out, c - r_out, c + r_out, c + r_out], outline=(8, 10, 14, 255), width=r_out - int(93 * SS))
    grad_ring(d, c, r_out, int(112 * SS))
    d.ellipse([c - int(116 * SS), c - int(116 * SS), c + int(116 * SS), c + int(116 * SS)],
              outline=GOLD_H + (170,), width=int(1.6 * SS))
    d.ellipse([c - int(103 * SS), c - int(103 * SS), c + int(103 * SS), c + int(103 * SS)],
              outline=(30, 22, 10, 255), width=int(5 * SS))
    # perlas/remaches dorados alrededor
    for ang in range(0, 360, 15):
        x = c + 108 * SS * np.cos(np.radians(ang))
        y = c + 108 * SS * np.sin(np.radians(ang))
        rr = (3.0 if ang % 45 else 4.6) * SS
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=GOLD_M + (255,), outline=GOLD_H + (255,), width=int(SS * 0.8))
    # garras/hojas ornamentales en 8 direcciones
    for ang in range(0, 360, 45):
        a = np.radians(ang)
        bx, by = c + 117 * SS * np.cos(a), c + 117 * SS * np.sin(a)
        nx, ny = -np.sin(a), np.cos(a)
        tipx, tipy = c + 128 * SS * np.cos(a), c + 128 * SS * np.sin(a)
        d.polygon([(bx + nx * 7 * SS, by + ny * 7 * SS), (tipx, tipy),
                   (bx - nx * 7 * SS, by - ny * 7 * SS)], fill=GOLD + (255,), outline=GOLD_D + (255,))
    # gemas principales arriba/abajo y acentos laterales
    for ang, size in ((90, 13), (270, 10), (0, 11), (180, 11)):
        a = np.radians(ang)
        gx, gy = c + 109 * SS * np.cos(a), c + 109 * SS * np.sin(a)
        gem(d, gx, gy, size * SS, accent, accent_l)
    for ang in (45, 135, 225, 315):
        a = np.radians(ang)
        gx, gy = c + 109 * SS * np.cos(a), c + 109 * SS * np.sin(a)
        gem(d, gx, gy, 6.5 * SS, accent, accent_l)
    out = img.resize((256, 256), Image.LANCZOS)
    save(name, out)


def minimap_frame() -> None:
    S = 256 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r_out = int(125 * SS)
    r_in = int(108 * SS)
    d.ellipse([c - r_out, c - r_out, c + r_out, c + r_out], outline=(6, 8, 12, 255), width=r_out - r_in)
    grad_ring(d, c, r_out, r_in)
    d.ellipse([c - int(113 * SS), c - int(113 * SS), c + int(113 * SS), c + int(113 * SS)],
              outline=GOLD_H + (160,), width=int(1.4 * SS))
    d.ellipse([c - int(107 * SS), c - int(107 * SS), c + int(107 * SS), c + int(107 * SS)],
              outline=(26, 20, 10, 255), width=int(4 * SS))
    for ang in range(0, 360, 10):
        a = np.radians(ang)
        ln = 6 if ang % 30 == 0 else 3
        x0, y0 = c + 112 * SS * np.cos(a), c + 112 * SS * np.sin(a)
        x1, y1 = c + (112 + ln) * SS * np.cos(a), c + (112 + ln) * SS * np.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=(GOLD_L if ang % 30 == 0 else GOLD) + (255,), width=int(1.8 * SS))
    # puntas cardinales (diamantes) norte rojo, resto dorado
    for ang, col, lcol, size in ((270, RUBY, RUBY_L, 13), (90, GOLD, GOLD_L, 10), (0, GOLD, GOLD_L, 9), (180, GOLD, GOLD_L, 9)):
        a = np.radians(ang)
        gx, gy = c + 118 * SS * np.cos(a), c + 118 * SS * np.sin(a)
        gem(d, gx, gy, size * SS, col, lcol)
    save("minimapa-marco", img.resize((256, 256), Image.LANCZOS))


def emblem() -> None:
    S = 128 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = 56 * SS
    d.ellipse([c - r, c - r, c + r, c + r], fill=(14, 18, 26, 255), outline=GOLD + (255,), width=int(4 * SS))
    d.ellipse([c - r + 6 * SS, c - r + 6 * SS, c + r - 6 * SS, c + r - 6 * SS], outline=GOLD_L + (180,), width=int(1.2 * SS))
    # gota Dripus estilizada
    drop = [(c, c - 34 * SS), (c + 22 * SS, c + 6 * SS), (c + 16 * SS, c + 26 * SS), (c, c + 34 * SS),
            (c - 16 * SS, c + 26 * SS), (c - 22 * SS, c + 6 * SS)]
    d.polygon(drop, fill=RUBY + (255,), outline=GOLD_L + (255,))
    d.polygon([(c, c - 24 * SS), (c + 12 * SS, c + 4 * SS), (c - 2 * SS, c + 12 * SS), (c - 10 * SS, c + 2 * SS)], fill=RUBY_L + (220,))
    save("emblema-dripus", img.resize((128, 128), Image.LANCZOS))


def marker_hero() -> None:
    S = 32 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # flecha/estrella carmesi con filo dorado (jugador)
    pts = [(c, c - 11 * SS), (c + 5 * SS, c - 2 * SS), (c + 11 * SS, c + 1 * SS),
           (c + 4 * SS, c + 4 * SS), (c, c + 11 * SS), (c - 4 * SS, c + 4 * SS),
           (c - 11 * SS, c + 1 * SS), (c - 5 * SS, c - 2 * SS)]
    d.polygon(pts, fill=RUBY + (255,))
    d.line(pts + [pts[0]], fill=GOLD_H + (255,), width=int(1.6 * SS))
    d.ellipse([c - 3 * SS, c - 3 * SS, c + 3 * SS, c + 3 * SS], fill=GOLD_H + (255,))
    save("marcador-heroe", img.resize((32, 32), Image.LANCZOS))


def marker_npc() -> None:
    S = 32 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = 9 * SS
    d.ellipse([c - r - 2 * SS, c - r - 2 * SS, c + r + 2 * SS, c + r + 2 * SS], fill=GOLD_D + (255,))
    d.ellipse([c - r - 1 * SS, c - r - 1 * SS, c + r + 1 * SS, c + r + 1 * SS], fill=GOLD_L + (255,))
    d.ellipse([c - r, c - r, c + r, c + r], fill=(34, 150, 68, 255))
    d.ellipse([c - 5 * SS, c - 5 * SS, c + 2 * SS, c + 1 * SS], fill=(170, 255, 170, 235))
    save("marcador-npc", img.resize((32, 32), Image.LANCZOS))


def marker_portal() -> None:
    S = 32 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(c, c - 11 * SS), (c + 9 * SS, c), (c, c + 11 * SS), (c - 9 * SS, c)]
    d.polygon(pts, fill=(24, 70, 164, 255), outline=GOLD_H + (255,))
    d.line(pts + [pts[0]], fill=GOLD_H + (255,), width=int(1.8 * SS))
    d.polygon([(c, c - 8 * SS), (c + 4 * SS, c), (c, c + 3 * SS), (c - 4 * SS, c)], fill=(130, 205, 255, 240))
    save("marcador-portal", img.resize((32, 32), Image.LANCZOS))


def close_map() -> None:
    S = 40 * SS
    c = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = 17 * SS
    d.ellipse([c - r, c - r, c + r, c + r], fill=(70, 14, 10, 255), outline=GOLD + (255,), width=int(2.6 * SS))
    d.ellipse([c - r + 3 * SS, c - r + 3 * SS, c + r - 3 * SS, c + r - 3 * SS],
              outline=GOLD_L + (175,), width=int(1.0 * SS))
    d.line([(c - 6 * SS, c - 6 * SS), (c + 6 * SS, c + 6 * SS)], fill=GOLD_H + (255,), width=int(3.2 * SS))
    d.line([(c + 6 * SS, c - 6 * SS), (c - 6 * SS, c + 6 * SS)], fill=GOLD_H + (255,), width=int(3.2 * SS))
    save("cerrar-mapa", img.resize((40, 40), Image.LANCZOS))


if __name__ == "__main__":
    orb("orbe-vida", RUBY, RUBY_L)
    orb("orbe-mana", SAPPHIRE, SAPPHIRE_L)
    minimap_frame()
    emblem()
    marker_hero()
    marker_npc()
    marker_portal()
    close_map()
