#!/usr/bin/env python3
"""DRIPUS — Shadow Knight HQ V4 (2048x2048 MUX\\x02, SIN pixel art, rostro iluminado, botas oscuras).

Un solo comando: python piloto-sk-v4/ejecutar_sk_v4.py
"""
import ctypes
from ctypes import wintypes
import io
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageGrab

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
DATA = MUMAIN / "Data"
UPDATED_DIR = DATA / "Player" / "Updated"
PLAYER_BMD = DATA / "Player" / "player.bmd"
UV_MAPS_NPZ = ROOT / "tools" / "bmd_debug" / "uv_maps_hq_class02.npz"
DEST_OZJ = DATA / "Player" / "skin_hq_class02.OZJ"
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
EXE = MUMAIN / "Main.exe"

S = 2048
SLOTS = ("Helm", "Armor", "Pant", "Glove", "Boot")
XOR_KEY = bytes([0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
                 0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2])

# Paleta V4: contrastes grandes, limpios, sin ruido fino ni botas blancas
GOLD_DK = (96, 68, 32)
GOLD_MD = (188, 146, 78)
GOLD_HI = (238, 204, 134)
CRIM_DK = (76, 12, 20)
CRIM_MD = (156, 26, 38)
CRIM_HI = (228, 56, 68)
EDGE_WARM = np.array([154, 148, 152], dtype=np.float32)  # suave, no blanco frío

user32 = ctypes.windll.user32
user32.SetProcessDPIAware()


class RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long), ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


def smooth_noise(h: int, w: int, seed: int, freq: int = 8) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = rng.random((freq, freq), dtype=np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0


def soft_fbm(h: int, w: int, seed: int) -> np.ndarray:
    # Solo octavas bajas/medias -> cero ruido de 1px / cero efecto pixel art
    return (
        0.55 * smooth_noise(h, w, seed, 6)
        + 0.30 * smooth_noise(h, w, seed + 13, 14)
        + 0.15 * smooth_noise(h, w, seed + 29, 28)
    )


def _blur_arr(a: np.ndarray, radius: float) -> np.ndarray:
    im = Image.fromarray(np.clip(a * 255.0, 0, 255).astype(np.uint8), mode="L")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius=radius)), dtype=np.float32) / 255.0


def dilate_bool(mask: np.ndarray, iters: int = 10) -> np.ndarray:
    m = mask.copy()
    for _ in range(iters):
        n = m.copy()
        n[1:, :] |= m[:-1, :]
        n[:-1, :] |= m[1:, :]
        n[:, 1:] |= m[:, :-1]
        n[:, :-1] |= m[:, 1:]
        m = n
    return m


def shade_smooth_pbr(albedo: np.ndarray, height_01: np.ndarray,
                     metal_mask: np.ndarray | None = None,
                     normal_strength: float = 8.0,
                     ao_strength: float = 0.45,
                     spec_strength: float = 0.34,
                     edge_wear: float = 0.18,
                     max_luma: float | None = None) -> np.ndarray:
    # Suavizar mapa de altura antes de derivar -> biseles sedosos, cero aliasing
    h = _blur_arr(np.asarray(height_01, dtype=np.float32), 3.0)
    gy, gx = np.gradient(h)
    nx = -gx * normal_strength
    ny = -gy * normal_strength
    nz = np.ones_like(h)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv; ny *= inv; nz *= inv

    l1 = np.array([-0.38, -0.52, 0.76], dtype=np.float32); l1 /= np.linalg.norm(l1)
    l2 = np.array([+0.52, -0.22, 0.82], dtype=np.float32); l2 /= np.linalg.norm(l2)
    diff1 = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    diff2 = np.clip(nx * l2[0] + ny * l2[1] + nz * l2[2], 0.0, 1.0)

    hv = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32); hv /= np.linalg.norm(hv)
    spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0.0, 1.0) ** 14

    h_s = _blur_arr(h, 6.0)
    h_m = _blur_arr(h, 20.0)
    cavity = np.clip((h_m - h) * 2.8, 0.0, 1.0)
    ao = np.clip(1.0 - ao_strength * cavity, 0.42, 1.0)
    ridge = np.clip((h - h_s) * 3.8, 0.0, 1.0)
    if metal_mask is None:
        metal_mask = np.ones_like(h)

    light_rgb = (
        0.64
        + diff1[:, :, None] * np.array([0.50, 0.46, 0.42], dtype=np.float32)
        + diff2[:, :, None] * np.array([0.16, 0.19, 0.25], dtype=np.float32)
    )
    out = albedo.astype(np.float32) * light_rgb * ao[:, :, None]
    out += (spec * spec_strength * metal_mask)[:, :, None] * np.array([225.0, 210.0, 192.0], dtype=np.float32)
    ew = (ridge * edge_wear * metal_mask)[:, :, None]
    out = out * (1.0 - ew) + EDGE_WARM[None, None, :] * ew
    if max_luma is not None:
        luma = 0.299 * out[..., 0] + 0.587 * out[..., 1] + 0.114 * out[..., 2]
        scale = np.where(luma > max_luma, max_luma / np.maximum(luma, 1e-4), 1.0)
        out *= scale[..., None]
    return np.clip(out, 0, 255)


def make_smooth_plate(h=S, w=S, seed=11, dark=(26, 28, 36), hi=(68, 72, 86)):
    n = soft_fbm(h, w, seed)
    c0 = np.array(dark, dtype=np.float32)
    c1 = np.array(hi, dtype=np.float32)
    return c0 + (c1 - c0) * n[:, :, None], np.clip(0.45 + 0.30 * n, 0.0, 1.0)


def make_smooth_leather(h=S, w=S, seed=41, dark=(28, 22, 22), hi=(64, 46, 40)):
    n = soft_fbm(h, w, seed)
    c0 = np.array(dark, dtype=np.float32)
    c1 = np.array(hi, dtype=np.float32)
    return c0 + (c1 - c0) * n[:, :, None], np.clip(0.42 + 0.26 * n, 0.0, 1.0)


def make_smooth_hair(h=S, w=S, seed=77):
    yy, xx = np.meshgrid(np.linspace(0, 1, h), np.linspace(0, 1, w), indexing="ij")
    n1 = smooth_noise(h, w, seed, 8)
    n2 = smooth_noise(h, w, seed + 17, 18)
    clumps = np.sin((xx * 14.0 + yy * 3.0 + n1 * 2.8) * math.pi) * 0.5 + 0.5
    locks = np.sin((xx * 34.0 - yy * 6.0 + n2 * 2.0) * math.pi) * 0.5 + 0.5
    sheen = np.exp(-((yy - 0.30) / 0.22) ** 2) * 0.42
    t = np.clip(0.46 * clumps + 0.34 * locks + sheen - 0.12, 0.0, 1.0)
    c0 = np.array([22, 16, 18], dtype=np.float32)
    c1 = np.array([62, 42, 34], dtype=np.float32)
    c2 = np.array([124, 90, 68], dtype=np.float32)
    return np.where(t[:, :, None] < 0.55, c0 + (c1 - c0) * (t[:, :, None] / 0.55), c1 + (c2 - c1) * ((t[:, :, None] - 0.55) / 0.45))


def draw_bold_strap(dc, dh, a, b, width=54, col=(56, 34, 28)):
    dc.line([a, b], fill=(16, 12, 14), width=width + 14)
    dc.line([a, b], fill=col, width=width)
    dc.line([a, b], fill=(78, 50, 40), width=max(10, width - 22))
    dh.line([a, b], fill=32, width=width + 14)
    dh.line([a, b], fill=215, width=width)
    dh.line([a, b], fill=245, width=max(10, width - 22))
    # Bordes dorados suaves en vez de pespunte de 2px que pixela
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = max(math.hypot(dx, dy), 1.0)
    nx, ny = -dy / L, dx / L
    off = width * 0.42
    for sgn in (-1.0, 1.0):
        p0 = (a[0] + nx * off * sgn, a[1] + ny * off * sgn)
        p1 = (b[0] + nx * off * sgn, b[1] + ny * off * sgn)
        dc.line([p0, p1], fill=GOLD_MD, width=5)


def draw_bold_rivets(dc, dh, pts, r=14):
    for cx, cy in pts:
        dc.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], fill=(16, 12, 14))
        dc.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD_MD)
        dc.ellipse([cx - r + 4, cy - r + 4, cx - 2, cy - 2], fill=GOLD_HI)
        dh.ellipse([cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5], fill=45)
        dh.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)


def paint_helm_v4() -> Image.Image:
    """Rostro iluminado cálido, suave y heroico (cero ruido, cero sombras sucias, cero cicatriz espejo)."""
    arr = make_smooth_hair(S, S, seed=151)
    # Coordenadas x2 respecto a V3 1024
    fh, fw = 576, 598
    yy, xx = np.meshgrid(np.arange(fh), np.arange(fw), indexing="ij")
    nf = soft_fbm(fh, fw, 121)
    l_fore = np.exp(-(((xx - 52) / 180.0) ** 2 + ((yy - 88) / 90.0) ** 2))
    l_brow = np.exp(-(((xx - 132) / 120.0) ** 2 + ((yy - 152) / 34.0) ** 2))
    l_cheek = np.exp(-(((xx - 172) / 136.0) ** 2 + ((yy - 284) / 84.0) ** 2))
    l_nose = np.exp(-(((xx - 12) / 36.0) ** 2 + ((yy - 244) / 96.0) ** 2))
    l_chin = np.exp(-(((xx - 32) / 82.0) ** 2 + ((yy - 456) / 62.0) ** 2))
    s_socket = np.exp(-(((xx - 156) / 110.0) ** 2 + ((yy - 204) / 48.0) ** 2))
    s_jaw = np.clip((yy - 460) / 120.0, 0.0, 1.0)
    s_temple = np.clip((xx - 320) / 210.0, 0.0, 1.0)

    # Tono claramente ILUMINADO y cálido (base 0.62 en vez de 0.40)
    t = np.clip(0.60 + 0.22 * l_fore + 0.16 * l_brow + 0.22 * l_cheek + 0.18 * l_nose + 0.14 * l_chin
                - 0.16 * s_socket - 0.14 * s_jaw - 0.18 * s_temple + 0.05 * nf, 0.0, 1.0)
    c0 = np.array([154, 108, 86], dtype=np.float32)
    c1 = np.array([218, 170, 138], dtype=np.float32)
    c2 = np.array([248, 212, 184], dtype=np.float32)
    face = np.where(t[:, :, None] < 0.5, c0 + (c1 - c0) * (t[:, :, None] / 0.5), c1 + (c2 - c1) * ((t[:, :, None] - 0.5) / 0.5))
    arr[0:fh, 1450:2048] = np.clip(face, 0, 255)

    # Cuello cálido suave
    ny, nx = np.meshgrid(np.linspace(0, 1, 400), np.linspace(0, 1, 192), indexing="ij")
    nm = np.clip(0.62 - 0.20 * ny + 0.18 * np.sin(nx * math.pi), 0, 1)
    arr[496:896, 1804:1996] = c0 + (c1 - c0) * nm[:, :, None]

    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    soft = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ds = ImageDraw.Draw(soft)
    # Labios suaves, nariz, ceja firme y línea suave del pelo
    ds.ellipse([1476, 296, 1532, 332], fill=(120, 72, 60, 165))
    ds.ellipse([1456, 364, 1608, 392], fill=(166, 98, 88, 165))
    ds.ellipse([1456, 386, 1592, 412], fill=(208, 142, 128, 155))
    ds.polygon([(1488, 188), (1568, 160), (1672, 148), (1756, 152), (1748, 176), (1668, 170), (1572, 186), (1492, 206)], fill=(42, 28, 24, 240))
    ds.ellipse([1928, 384, 2036, 532], fill=(206, 154, 126, 235))
    ds.ellipse([1956, 416, 2012, 496], fill=(148, 98, 78, 200))
    ds.polygon([(1450, 0), (2048, 0), (2048, 280), (1890, 224), (1812, 130), (1710, 72), (1570, 44), (1450, 40)], fill=(30, 22, 24, 240))
    im = Image.alpha_composite(im.convert("RGBA"), soft.filter(ImageFilter.GaussianBlur(radius=8.0))).convert("RGB")

    dr = ImageDraw.Draw(im)
    # Ojo expresivo suave
    dr.polygon([(1528, 212), (1584, 190), (1664, 190), (1708, 208), (1664, 228), (1584, 230)], fill=(238, 232, 228), outline=(42, 28, 28), width=5)
    dr.ellipse([1590, 190, 1650, 232], fill=(72, 108, 142), outline=(28, 34, 48), width=5)
    dr.ellipse([1604, 198, 1636, 226], fill=(18, 20, 26))
    dr.ellipse([1606, 195, 1620, 209], fill=(255, 252, 248))
    dr.line([(1516, 212), (1584, 188), (1670, 188), (1714, 208)], fill=(30, 20, 20), width=9)
    dr.line([(1456, 386), (1576, 386)], fill=(112, 56, 54), width=6)
    dr.line([(1456, 174), (1464, 284)], fill=(255, 232, 208), width=8)
    # Mechones anchos suaves en la sien
    for i in range(10):
        sx = 1790 + i * 24
        col = (34, 24, 24) if i % 2 == 0 else (92, 64, 50)
        dr.line([(sx, 8), (sx + 18, 130 + (i % 3) * 38)], fill=col, width=10)
    return im.filter(ImageFilter.GaussianBlur(radius=0.8))


def paint_armor_v4() -> Image.Image:
    """Placas grandes, limpias y biseladas con oro bruñido, tela carmesí y gran Gota de Rubí."""
    alb, hmap = make_smooth_plate(S, S, seed=11, dark=(26, 28, 38), hi=(66, 70, 86))
    metal = np.ones((S, S), dtype=np.float32)

    # Pectorales y dorsal con volumen liso amplio
    yy, xx = np.meshgrid(np.arange(712), np.arange(790), indexing="ij")
    pec_l = np.exp(-(((xx - 268) / 136.0) ** 2 + ((yy - 236) / 124.0) ** 2))
    pec_r = np.exp(-(((xx - 500) / 136.0) ** 2 + ((yy - 236) / 124.0) ** 2))
    sternum = np.exp(-((xx - 384) / 26.0) ** 2) * (yy < 420)
    hmap[:712, :790] = np.clip(0.34 + 0.50 * (pec_l + pec_r) + 0.24 * sternum, 0, 1)

    yyb, xxb = np.meshgrid(np.arange(712), np.arange(550), indexing="ij")
    trap_l = np.exp(-(((xxb - 164) / 108.0) ** 2 + ((yyb - 224) / 136.0) ** 2))
    trap_r = np.exp(-(((xxb - 384) / 108.0) ** 2 + ((yyb - 224) / 136.0) ** 2))
    spine = np.exp(-((xxb - 274) / 22.0) ** 2)
    hmap[:712, 790:1340] = np.clip(0.38 + 0.46 * (trap_l + trap_r) - 0.30 * spine, 0, 1)

    # Cinturón de cuero liso
    bl_a, bl_h = make_smooth_leather(132, 1310, seed=55, dark=(36, 22, 20), hi=(74, 48, 38))
    alb[708:840, 0:1310] = bl_a; hmap[708:840, 0:1310] = 0.55; metal[708:840, 0:1310] = 0.25

    # Manga con pliegues anchos de tela carmesí-oscura y cuero (NO rombos chicos)
    sl_a, sl_h = make_smooth_leather(798, 716, seed=41, dark=(32, 26, 32), hi=(70, 56, 62))
    yys, xxs = np.meshgrid(np.arange(798), np.arange(716), indexing="ij")
    bicep = np.exp(-(((xxs - 356) / 210.0) ** 2 + ((yys - 330) / 190.0) ** 2))
    folds = 0.22 * np.sin(yys * 0.032) + 0.14 * np.cos(xxs * 0.025)
    alb[1250:2048, 220:936] = np.clip(sl_a * (0.85 + 0.28 * bicep[:, :, None] + 0.22 * folds[:, :, None]), 0, 255)
    hmap[1250:2048, 220:936] = np.clip(0.35 + 0.38 * bicep + 0.25 * folds, 0, 1)
    metal[1250:2048, 220:936] = 0.18

    # Faldón delantero carmesí con borde oro
    sk_a, _ = make_smooth_leather(588, 240, seed=71, dark=CRIM_DK, hi=CRIM_MD)
    alb[1460:2048, 0:240] = sk_a; hmap[1460:2048, 0:240] = 0.52; metal[1460:2048, 0:240] = 0.15

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)

    # Gorjal carmesí + borde dorado ANCHO legible de lejos
    dc.polygon([(208, 0), (384, 178), (560, 0), (508, 0), (384, 128), (260, 0)], fill=CRIM_MD)
    dc.line([(208, 0), (384, 178), (560, 0)], fill=GOLD_MD, width=22)
    dh.line([(208, 0), (384, 178), (560, 0)], fill=252, width=22)

    for xs, dxi in ((68, 1), (700, -1)):
        dc.line([(xs, 0), (xs + dxi * 84, 260), (xs + dxi * 56, 708)], fill=GOLD_MD, width=24)
        dc.line([(xs + dxi * 22, 0), (xs + dxi * 106, 260), (xs + dxi * 78, 708)], fill=CRIM_MD, width=14)
        dh.line([(xs, 0), (xs + dxi * 84, 260), (xs + dxi * 56, 708)], fill=248, width=24)

    # 3 lames grandes y limpias (no 5 rayas finas)
    for yp in (396, 520, 628):
        dc.line([(140, yp), (628, yp)], fill=(14, 14, 18), width=14)
        dc.line([(140, yp + 14), (628, yp + 14)], fill=GOLD_MD, width=8)
        dh.line([(140, yp), (628, yp)], fill=24, width=18)
        dh.line([(140, yp + 20), (628, yp + 20)], fill=240, width=12)

    draw_bold_strap(dc, dh, (132, 48), (624, 672), width=52)
    draw_bold_strap(dc, dh, (636, 48), (144, 672), width=52)
    draw_bold_rivets(dc, dh, [(192, 128), (576, 128), (196, 608), (572, 608)], r=14)

    # Gran emblema Gota de Rubí en pecho (muy legible en gameplay)
    dc.polygon([(384, 206), (470, 344), (384, 456), (298, 344)], fill=(28, 20, 16), outline=GOLD_HI, width=16)
    dc.polygon([(384, 232), (446, 344), (384, 430), (322, 344)], fill=CRIM_MD)
    dc.polygon([(384, 248), (422, 338), (384, 412), (346, 338)], fill=CRIM_HI)
    dc.polygon([(362, 272), (384, 326), (348, 342)], fill=(255, 214, 214))
    dh.polygon([(384, 206), (470, 344), (384, 456), (298, 344)], fill=255)

    # Cinturón + hebilla oro ancha
    dc.rectangle([0, 708, 1310, 728], fill=GOLD_MD); dh.rectangle([0, 708, 1310, 728], fill=248)
    dc.rectangle([0, 820, 1310, 840], fill=GOLD_MD); dh.rectangle([0, 820, 1310, 840], fill=248)
    dc.rectangle([296, 716, 472, 832], outline=GOLD_HI, width=22)
    dc.rectangle([332, 744, 436, 804], fill=CRIM_DK)
    dh.rectangle([296, 716, 472, 832], outline=255, width=22)

    # Espalda dorsal limpia y heroica
    dc.line([(928, 0), (1012, 252), (980, 708)], fill=GOLD_MD, width=22)
    dc.line([(1220, 0), (1136, 252), (1168, 708)], fill=GOLD_MD, width=22)
    dh.line([(928, 0), (1012, 252), (980, 708)], fill=246, width=22)
    dh.line([(1220, 0), (1136, 252), (1168, 708)], fill=246, width=22)
    for yb in (250, 416, 580):
        dc.line([(944, yb), (1204, yb)], fill=(14, 16, 22), width=14)
        dc.line([(944, yb + 12), (1204, yb + 12)], fill=CRIM_MD if yb == 416 else GOLD_MD, width=10)
        dh.line([(944, yb), (1204, yb)], fill=24, width=16)
    dc.polygon([(1074, 232), (1126, 336), (1074, 432), (1022, 336)], fill=CRIM_MD, outline=GOLD_HI, width=10)
    dh.polygon([(1074, 232), (1126, 336), (1074, 432), (1022, 336)], fill=255)
    draw_bold_strap(dc, dh, (1396, 4), (1396, 588), width=76)

    # Hombrera 3 placas grandes limpias
    for pad, col_f, col_o, hv in (
        (0, (34, 36, 46), GOLD_MD, 195),
        (54, CRIM_DK, GOLD_HI, 225),
        (110, (44, 46, 58), GOLD_MD, 245),
    ):
        pts = [(708 + pad, 936 + pad * 0.4), (912, 848 + pad * 0.7), (1112 - pad, 936 + pad * 0.4),
               (1056 - pad * 0.7, 1156 - pad * 0.7), (912, 1232 - pad * 0.8), (768 + pad * 0.7, 1156 - pad * 0.7)]
        dc.polygon(pts, fill=col_f, outline=col_o, width=16)
        dh.polygon(pts, fill=hv, outline=255, width=16)
    dc.polygon([(912, 936), (956, 1028), (912, 1120), (868, 1028)], fill=CRIM_HI, outline=GOLD_HI, width=8)

    # Bandas gruesas en manga y marco de faldón
    for ym in (1296, 1528, 1776, 1992):
        dc.rectangle([220, ym - 22, 936, ym + 22], fill=(40, 42, 54), outline=GOLD_MD, width=8)
        dh.rectangle([220, ym - 22, 936, ym + 22], fill=236, outline=255, width=8)
    dc.rectangle([10, 1470, 228, 2036], outline=GOLD_HI, width=16)
    dc.line([(119, 1510), (119, 2000)], fill=GOLD_MD, width=10)

    shaded = shade_smooth_pbr(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=metal, normal_strength=8.5, ao_strength=0.45, spec_strength=0.35, edge_wear=0.22
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def paint_glove_v4() -> Image.Image:
    alb, hmap = make_smooth_plate(S, S, seed=62, dark=(28, 30, 40), hi=(68, 72, 86))
    metal = np.ones((S, S), dtype=np.float32)
    yyh, xxh = np.meshgrid(np.arange(564), np.arange(350), indexing="ij")
    kn = np.exp(-(((xxh - 124) / 100.0) ** 2 + ((yyh - 280) / 180.0) ** 2))
    c_hi = np.array([236, 190, 158], dtype=np.float32)
    c_md = np.array([196, 146, 114], dtype=np.float32)
    c_dk = np.array([144, 98, 74], dtype=np.float32)
    sh = np.clip(0.50 + 0.36 * kn - 0.14 * (xxh / 350.0), 0, 1)
    skin = np.where(sh[:, :, None] > 0.5, c_md + (c_hi - c_md) * ((sh[:, :, None] - 0.5) / 0.5), c_dk + (c_md - c_dk) * (sh[:, :, None] / 0.5))
    alb[836:1400, 380:730] = skin
    hmap[836:1400, 380:730] = 0.45 + 0.30 * kn
    metal[836:1400, 380:730] = 0.0

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)
    dc.rectangle([4, 848, 372, 1388], outline=GOLD_MD, width=16); dh.rectangle([4, 848, 372, 1388], outline=248, width=16)
    dc.rectangle([28, 872, 348, 1364], outline=CRIM_MD, width=12)
    draw_bold_strap(dc, dh, (112, 848), (112, 1388), width=38)
    draw_bold_strap(dc, dh, (268, 848), (268, 1388), width=38)
    dc.rectangle([352, 840, 404, 1396], fill=CRIM_DK, outline=GOLD_HI, width=10)
    shaded = shade_smooth_pbr(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=metal, normal_strength=7.5, ao_strength=0.40, spec_strength=0.30, edge_wear=0.18
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def paint_pant_v4() -> Image.Image:
    alb, hmap = make_smooth_leather(S, S, seed=85, dark=(26, 26, 34), hi=(62, 64, 78))
    metal = np.full((S, S), 0.16, dtype=np.float32)
    ta, th = make_smooth_plate(290, 828, seed=81, dark=(30, 26, 32), hi=(66, 56, 60))
    alb[1160:1450, 1220:2048] = ta; hmap[1160:1450, 1220:2048] = 0.55; metal[1160:1450, 1220:2048] = 0.55

    yyp, xxp = np.meshgrid(np.arange(598), np.arange(828), indexing="ij")
    folds = 0.24 * np.sin(xxp * 0.028 + yyp * 0.010)
    quad = 0.36 * np.sin(((xxp % 414) / 414.0) * math.pi)
    alb[1450:2048, 1220:2048] = np.clip(alb[1450:2048, 1220:2048] * (0.86 + 0.34 * folds[:, :, None] + 0.28 * quad[:, :, None]), 0, 255)
    hmap[1450:2048, 1220:2048] = np.clip(0.36 + 0.30 * folds + 0.34 * quad, 0, 1)

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)
    dc.line([(1220, 1176), (2048, 1176)], fill=GOLD_MD, width=16)
    dc.line([(1220, 1432), (2048, 1432)], fill=GOLD_HI, width=18)
    dc.line([(1220, 1404), (2048, 1404)], fill=CRIM_MD, width=14)
    draw_bold_rivets(dc, dh, [(x, 1308) for x in range(1300, 2010, 164)], r=14)
    draw_bold_strap(dc, dh, (1230, 1636), (2040, 1636), width=42)
    dc.line([(1584, 1450), (1584, 2048)], fill=CRIM_MD, width=14)
    dc.line([(1602, 1450), (1602, 2048)], fill=GOLD_MD, width=8)
    # Rodilleras oscuras con ribete dorado (no plata brillante)
    for bx in ([1416, 1868, 1752, 2004], [1776, 1868, 2028, 2004]):
        dc.rounded_rectangle(bx, radius=28, fill=(42, 44, 54), outline=GOLD_MD, width=12)
        dh.rounded_rectangle(bx, radius=28, fill=236, outline=255, width=12)

    shaded = shade_smooth_pbr(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=metal, normal_strength=8.0, ao_strength=0.45, spec_strength=0.28, edge_wear=0.16,
        max_luma=132.0
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def paint_boot_v4() -> Image.Image:
    """BOTAS OSCURAS (obsidiana/carbón + correas café cuero + ribete oro cálido). CERO blanco/plata!"""
    alb, hmap = make_smooth_plate(S, S, seed=94, dark=(18, 18, 24), hi=(48, 46, 54))
    yy, xx = np.meshgrid(np.arange(848), np.arange(520), indexing="ij")
    cyl = np.sin((xx / 520.0) * math.pi)
    hmap[1200:2048, 840:1360] = np.clip(0.28 + 0.50 * cyl, 0, 1)

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)
    # Cuello de bota oro cálido + banda carmesí oscura
    dc.rectangle([832, 1204, 1240, 1252], fill=GOLD_DK)
    dc.line([(832, 1208), (1240, 1208)], fill=GOLD_MD, width=10)
    dc.rectangle([832, 1254, 1240, 1296], fill=CRIM_DK)
    # 3 correas anchas de cuero oscuro con hebilla bronce oscura
    for yb in (1456, 1628, 1792):
        draw_bold_strap(dc, dh, (876, yb + 24), (1248, yb + 24), width=46, col=(48, 28, 22))
        dc.rectangle([1004, yb - 4, 1088, yb + 52], fill=GOLD_DK, outline=GOLD_MD, width=8)
        dh.rectangle([1004, yb - 4, 1088, yb + 52], fill=240)
    # Cresta central en bronce oscuro (NO línea blanca/azul!)
    dc.line([(1052, 1296), (1052, 1890)], fill=(78, 62, 42), width=12)
    dh.line([(1052, 1296), (1052, 1890)], fill=230, width=14)
    # Puntera de acero carbón oscuro con borde oro tenue
    dc.polygon([(1116, 1848), (1348, 1920), (1356, 2008), (1116, 2008)], fill=(40, 38, 46), outline=GOLD_DK, width=12)
    dh.polygon([(1116, 1848), (1348, 1920), (1356, 2008), (1116, 2008)], fill=225, outline=242, width=12)
    dc.rectangle([876, 2004, 1356, 2046], fill=(12, 12, 16), outline=(54, 42, 28), width=6)

    # CLAMP estricto de luminancia a <= 92 -> IMPOSIBLE que las botas salgan blancas bajo Enhanced!
    shaded = shade_smooth_pbr(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=np.full((S, S), 0.35, dtype=np.float32),
        normal_strength=7.0, ao_strength=0.45, spec_strength=0.14, edge_wear=0.10,
        max_luma=92.0,
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def build_v4_texture() -> Image.Image:
    sm_1k = np.load(UV_MAPS_NPZ)["slot"]
    slot_map = np.asarray(
        Image.fromarray(sm_1k.astype(np.int16) + 1).resize((S, S), Image.NEAREST),
        dtype=np.int16,
    ) - 1
    out, _ = make_smooth_plate(S, S, seed=1, dark=(22, 22, 28), hi=(42, 42, 52))
    layers = [
        (0, paint_helm_v4()),
        (1, paint_armor_v4()),
        (2, paint_pant_v4()),
        (3, paint_glove_v4()),
        (4, paint_boot_v4()),
    ]
    for si, lay in layers:
        m = dilate_bool(slot_map == si, iters=12)
        la = np.asarray(lay, dtype=np.float32)
        out[m] = la[m]
    for si, lay in layers:
        m = dilate_bool(slot_map == si, iters=2)
        la = np.asarray(lay, dtype=np.float32)
        out[m] = la[m]
    # Suavizado anti-aliasing final muy sutil sobre bordes
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB").filter(ImageFilter.GaussianBlur(radius=0.45))


def write_ozj_mux2(im: Image.Image, dst: Path, use_mux2: bool = True):
    bio = io.BytesIO()
    im.convert("RGB").save(bio, format="JPEG", quality=94, subsampling=0)
    jpg = bio.getvalue()
    if use_mux2:
        hdr = b"MUX\x02" + jpg[4:24]
    else:
        hdr = jpg[:24]
    dst.write_bytes(hdr + jpg)
    print(f"[OZJ] {dst.name} ({dst.stat().st_size // 1024} KB, size={im.size}, mux2={use_mux2})", flush=True)


# --- Captura en cliente real ---
def find_win(pid):
    found = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, _):
        if not user32.IsWindowVisible(hwnd): return True
        wpid = wintypes.DWORD(); user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid:
            r = RECT(); user32.GetWindowRect(hwnd, ctypes.byref(r))
            if r.right - r.left >= 400 and r.bottom - r.top >= 300:
                found.append((hwnd, (r.left, r.top, r.right, r.bottom)))
        return True
    user32.EnumWindows(cb, 0)
    return found[0] if found else None


def client_rect(hwnd):
    r = RECT(); user32.GetClientRect(hwnd, ctypes.byref(r))
    tl = wintypes.POINT(0, 0); br = wintypes.POINT(r.right, r.bottom)
    user32.ClientToScreen(hwnd, ctypes.byref(tl)); user32.ClientToScreen(hwnd, ctypes.byref(br))
    return (tl.x, tl.y, br.x, br.y)


def click_rel(hwnd, rx, ry):
    user32.SetForegroundWindow(hwnd)
    x0, y0, x1, y1 = client_rect(hwnd)
    x, y = int(x0 + (x1 - x0) * rx), int(y0 + (y1 - y0) * ry)
    user32.SetCursorPos(x, y); time.sleep(0.22)
    user32.mouse_event(2, 0, 0, 0, 0); time.sleep(0.10); user32.mouse_event(4, 0, 0, 0, 0)


def press_vk(vk):
    user32.keybd_event(vk, 0, 0, 0); time.sleep(0.08); user32.keybd_event(vk, 0, 2, 0)


def type_text(s):
    for ch in s:
        vk = user32.VkKeyScanW(ord(ch)) & 0xFF
        press_vk(vk); time.sleep(0.04)


def scroll_zoom(hwnd, notches=12):
    x0, y0, x1, y1 = client_rect(hwnd)
    user32.SetCursorPos((x0 + x1) // 2, (y0 + y1) // 2); time.sleep(0.12)
    for _ in range(notches):
        user32.mouse_event(0x0800, 0, 0, 120, 0); time.sleep(0.07)


def latest_log():
    cands = [
        Path.home() / "AppData/Roaming/MuMain/MuMain-8c941458/MuError.log",
        Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/MuError.log",
    ]
    ex = [p for p in cands if p.exists()]
    return max(ex, key=lambda p: p.stat().st_mtime) if ex else cands[0]


def wait_token(tok, off, timeout=50):
    t0 = time.time()
    acc = ""
    while time.time() - t0 < timeout:
        lp = latest_log()
        if lp.exists():
            sz = lp.stat().st_size
            if sz < off: off = 0
            if sz > off:
                acc += lp.read_bytes()[off:].decode("utf-8", errors="ignore")
                off = sz
                if tok in acc: return True
        time.sleep(0.5)
    return False


def grab(hwnd, path: Path):
    user32.ShowWindow(hwnd, 9); user32.BringWindowToTop(hwnd); user32.SetForegroundWindow(hwnd)
    time.sleep(0.35)
    r = RECT(); user32.GetWindowRect(hwnd, ctypes.byref(r))
    bbox = (max(0, r.left), max(0, r.top), r.right, r.bottom)
    ImageGrab.grab(bbox=bbox).save(path)
    print(f"CAPTURED {path.name}", flush=True)


def reset_test0dk():
    sql = """
    UPDATE data."Character"
    SET "PositionX" = 132, "PositionY" = 122,
        "CurrentMapId" = (SELECT "Id" FROM config."GameMapDefinition" WHERE "Number" = 0 LIMIT 1)
    WHERE "Name" = 'test0Dk';
    """
    subprocess.run(["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu"], input=sql.encode("utf-8"), capture_output=True)


def capture_live(label="v4"):
    reset_test0dk()
    subprocess.run(["taskkill", "/F", "/IM", "Main.exe"], capture_output=True)
    time.sleep(1.0)
    lp = latest_log()
    start_off = lp.stat().st_size if lp.exists() else 0
    proc = subprocess.Popen([str(EXE)], cwd=str(MUMAIN), env=os.environ.copy())
    try:
        info = None
        for _ in range(40):
            time.sleep(1.0)
            info = find_win(proc.pid)
            if info: break
        if not info: raise RuntimeError("No apareció Main.exe")
        hwnd, _ = info
        if not wait_token("Success Receive Server List", start_off, 55):
            raise RuntimeError("No se recibió server list")
        time.sleep(3.0)
        off_conn = latest_log().stat().st_size
        # El botón "Dripus" está centrado en (0.50, 0.515); tras abrir, la columna de canales
        # se mueve a la derecha y Dripus-1 queda en (0.61, 0.415). Reintentar hasta conectar.
        connected = False
        for attempt in range(4):
            click_rel(hwnd, 0.50, 0.515); time.sleep(1.5)
            click_rel(hwnd, 0.61, 0.415)
            if wait_token("[ReceiveServerConnect]", off_conn, 8):
                connected = True
                break
            print(f"  Retry login group/channel ({attempt+1})...", flush=True)
            click_rel(hwnd, 0.40, 0.515); time.sleep(1.4)
            click_rel(hwnd, 0.61, 0.415)
            if wait_token("[ReceiveServerConnect]", off_conn, 8):
                connected = True
                break
        if not connected:
            raise RuntimeError("No se conectó a Dripus-1")
        time.sleep(2.4)
        off_login = latest_log().stat().st_size
        click_rel(hwnd, 0.50, 0.600); time.sleep(0.35); type_text("test0")
        click_rel(hwnd, 0.50, 0.648); time.sleep(0.35); type_text("test0")
        click_rel(hwnd, 0.468, 0.778); time.sleep(1.0); press_vk(0x0D)
        if not wait_token("Character scene init success.", off_login, 45):
            raise RuntimeError("No llegó Character scene init success.")
        time.sleep(3.5)
        grab(hwnd, OUT_DIR / f"{label}_seleccion.png")

        off_w = latest_log().stat().st_size
        click_rel(hwnd, 0.22, 0.65); time.sleep(1.0)
        click_rel(hwnd, 0.87, 0.91); time.sleep(0.4); press_vk(0x0D)
        wait_token("World 1 loaded", off_w, 45)
        time.sleep(4.0)
        scroll_zoom(hwnd, 12); time.sleep(0.8)
        grab(hwnd, OUT_DIR / f"{label}_mundo_frente.png")

        # Caminar un paso al sur-este y girar cámara/personaje para ver espalda
        click_rel(hwnd, 0.56, 0.62); time.sleep(1.8)
        grab(hwnd, OUT_DIR / f"{label}_mundo_espalda.png")

        # Inventario limpio via clic botón INV (sin tocar Esc!)
        click_rel(hwnd, 0.842, 0.068); time.sleep(1.2)
        grab(hwnd, OUT_DIR / f"{label}_inventario.png")
        click_rel(hwnd, 0.842, 0.068); time.sleep(0.6)

        # Ventana M (8 mapas) via tecla M directa (sin Esc!)
        press_vk(0x4D); time.sleep(1.2)
        grab(hwnd, OUT_DIR / f"{label}_ventana_m_8_mapas.png")
        press_vk(0x4D); time.sleep(0.4)

        # Chequear si hubo error decodificando skin_hq_class02.OZJ en log
        log_tail = latest_log().read_bytes()[start_off:].decode("utf-8", errors="ignore")
        bad = [l for l in log_tail.splitlines() if "skin_hq_class02" in l.lower() and ("error" in l.lower() or "fail" in l.lower())]
        return bad
    finally:
        time.sleep(0.6)
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=5)
            except Exception: proc.kill()


def make_comparison_sheet():
    # Comparativa ANTES (V3 guardada en paquete-muse-validacion/out/02_seleccion_sk_hq_v3.png si existe) vs V4
    sel_v4 = Image.open(OUT_DIR / "v4_seleccion.png").convert("RGB")
    mun_v4 = Image.open(OUT_DIR / "v4_mundo_frente.png").convert("RGB")
    w, h = sel_v4.size
    # Zoom al Shadow Knight (slot 1, izquierda)
    crop_v4_sel = sel_v4.crop((int(w * 0.14), int(h * 0.45), int(w * 0.31), int(h * 0.90))).resize((420, 620), Image.LANCZOS)
    crop_v4_mun = mun_v4.crop((int(w * 0.38), int(h * 0.28), int(w * 0.62), int(h * 0.72))).resize((520, 620), Image.LANCZOS)

    sheet = Image.new("RGB", (980, 680), (14, 16, 22))
    sheet.paste(crop_v4_sel, (20, 40))
    sheet.paste(crop_v4_mun, (450, 40))
    dr = ImageDraw.Draw(sheet)
    dr.text((20, 12), "SK HQ V4 (2048x2048 MUX\\x02 + Enhanced 16x/8x) - SELECCION", fill=(238, 204, 132))
    dr.text((450, 12), "SK HQ V4 - PLAZA VALLE DE LAS QUESTS (BOTAS OSCURAS)", fill=(238, 204, 132))
    sheet.save(OUT_DIR / "v4_zoom_validacion.png")
    print("OK hoja zoom ->", OUT_DIR / "v4_zoom_validacion.png", flush=True)


def main():
    print("=== Generando textura Shadow Knight HQ V4 (2048x2048 MUX\\x02) ===", flush=True)
    tex = build_v4_texture()
    tex.save(OUT_DIR / "dripus_sk_v4_2048.png")
    write_ozj_mux2(tex, DEST_OZJ, use_mux2=True)

    print("\n=== Capturando Shadow Knight V4 en cliente real ===", flush=True)
    errs = capture_live("v4")
    if errs:
        print("WARN MUX\\x02 tuvo errores -> fallback a 1024x1024 OZJ estándar:", errs, flush=True)
        tex_1k = tex.resize((1024, 1024), Image.LANCZOS)
        write_ozj_mux2(tex_1k, DEST_OZJ, use_mux2=False)
        capture_live("v4")
    make_comparison_sheet()
    print("\n=== OK SK V4 COMPLETADO ===", flush=True)


if __name__ == "__main__":
    main()
