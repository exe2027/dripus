#!/usr/bin/env python3
"""
DRIPUS — Shadow Knight HQ V2 (pintura digital dark-fantasy con aislamiento exacto por slot UV):
  - Usa uv_maps_hq_class02.npz para enmascarar cada slot (Helm, Armor, Pant, Glove, Boot),
    eliminando al 100% cualquier cruce entre islas (sin piel en hombro ni raya dorada en pelo).
  - Rostro masculino dark-fantasy pintado con sombreado suave Gaussiano (ojos proporcionados,
    cejas separadas naturales, nariz/pómulos/mandíbula esculpidos, barba de 2 días sutil).
  - Armadura de acero obsidiana/grafito cepillado + cuero negro carbón + carmesí sangre profundo
    + bronce-dorado envejecido (sin bandas amarillas planas) y sombreado cilíndrico 3D.
  - Manga blindada completa (sin brazos desnudos MU), pantalón carbón completo (sin taparrabos MU),
    manos y dedos en piel cálida limpia, botas blindadas con puntera definida legible en adoquines.
"""

import io
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
OUT_DIR = HERE / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
UPDATED_DIR = REPO / "MuMain" / "Data" / "Player" / "Updated"
PLAYER_BMD = REPO / "MuMain" / "Data" / "Player" / "player.bmd"
UV_MAPS_NPZ = REPO / "tools" / "bmd_debug" / "uv_maps_hq_class02.npz"
DEST_OZJ = REPO / "MuMain" / "Data" / "Player" / "skin_hq_class02.OZJ"

S = 1024
SLOTS = ("Helm", "Armor", "Pant", "Glove", "Boot")
XOR_KEY = bytes([0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
                 0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2])

# Paleta sobria dark-fantasy Shadow Knight (mockup aprobado)
BRONZE_DARK = (92, 66, 36)
BRONZE_MID  = (156, 122, 70)
BRONZE_HI   = (204, 170, 108)
CRIMSON_DK  = (72, 14, 22)
CRIMSON_MD  = (124, 22, 34)
CRIMSON_HI  = (192, 42, 54)


def smooth_noise(h: int, w: int, seed: int, freq: int = 16) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = rng.random((freq, freq), dtype=np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0


def fbm(h: int, w: int, seed: int) -> np.ndarray:
    return (
        0.48 * smooth_noise(h, w, seed, 8)
        + 0.30 * smooth_noise(h, w, seed + 11, 20)
        + 0.14 * smooth_noise(h, w, seed + 23, 48)
        + 0.08 * smooth_noise(h, w, seed + 37, 96)
    )


def dilate_bool(mask: np.ndarray, iters: int = 5) -> np.ndarray:
    m = mask.copy()
    for _ in range(iters):
        n = m.copy()
        n[1:, :] |= m[:-1, :]
        n[:-1, :] |= m[1:, :]
        n[:, 1:] |= m[:, :-1]
        n[:, :-1] |= m[:, 1:]
        m = n
    return m


def make_steel_arr(h=S, w=S, seed=11, dark=(26, 30, 38), hi=(82, 90, 106)) -> np.ndarray:
    n = fbm(h, w, seed)
    br = smooth_noise(h, max(4, w // 6), seed + 91, 48)
    br = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    t = np.clip(0.58 * n + 0.42 * br, 0.0, 1.0)
    c0 = np.array(dark, dtype=np.float32); c1 = np.array(hi, dtype=np.float32)
    return c0 + (c1 - c0) * t[:, :, None]


def make_leather_arr(h=S, w=S, seed=41, dark=(24, 21, 24), hi=(58, 50, 52)) -> np.ndarray:
    n = np.clip(0.62 * fbm(h, w, seed) + 0.38 * smooth_noise(h, w, seed + 53, 88), 0.0, 1.0)
    c0 = np.array(dark, dtype=np.float32); c1 = np.array(hi, dtype=np.float32)
    return c0 + (c1 - c0) * n[:, :, None]


def make_hair_arr(h, w, seed=77, dark=(14, 12, 16), mid=(38, 30, 32), hi=(84, 68, 60)) -> np.ndarray:
    yy, xx = np.meshgrid(np.linspace(0, 1, h), np.linspace(0, 1, w), indexing="ij")
    n1 = smooth_noise(h, w, seed, 12)
    n2 = smooth_noise(h, w, seed + 19, 40)
    wave = np.sin((xx * 32.0 + yy * 6.0 + n1 * 4.2) * math.pi) * 0.5 + 0.5
    fine = np.sin((xx * 90.0 - yy * 12.0 + n2 * 2.8) * math.pi) * 0.5 + 0.5
    sheen = np.exp(-((yy - 0.30) / 0.24) ** 2) * 0.42 + np.exp(-((yy - 0.72) / 22.0) ** 2) * 0.14
    t = np.clip(0.42 * wave + 0.28 * fine + 0.30 * n1 + sheen * 0.45 - 0.14, 0.0, 1.0)
    c0 = np.array(dark, dtype=np.float32); c1 = np.array(mid, dtype=np.float32); c2 = np.array(hi, dtype=np.float32)
    return np.where(t[:, :, None] < 0.56, c0 + (c1 - c0) * (t[:, :, None] / 0.56), c1 + (c2 - c1) * ((t[:, :, None] - 0.56) / 0.44))


def draw_rivets(dr: ImageDraw.ImageDraw, pts, r=4):
    for cx, cy in pts:
        dr.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=(14, 14, 18))
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BRONZE_MID)
        dr.ellipse([cx - r + 1, cy - r + 1, cx - r + 3, cy - r + 3], fill=BRONZE_HI)


def paint_layer_helm() -> Image.Image:
    """Rostro masculino dark-fantasy realista con sombreado Gaussiano + cabello oscuro nítido."""
    arr = make_hair_arr(S, S, seed=151)

    # Piel del rostro (x=725..1024, y=0..286) y cuello (x=902..998, y=248..448)
    fh, fw = 288, 299
    yy, xx = np.meshgrid(np.arange(fh), np.arange(fw), indexing="ij")
    nf = fbm(fh, fw, 121)
    # Luz principal suave sobre frente, puente nasal, pómulo y mentón
    l_fore = np.exp(-(((xx - 26) / 92.0) ** 2 + ((yy - 44) / 48.0) ** 2))
    l_cheek = np.exp(-(((xx - 84) / 68.0) ** 2 + ((yy - 142) / 44.0) ** 2))
    l_nose = np.exp(-(((xx - 8) / 18.0) ** 2 + ((yy - 118) / 46.0) ** 2))
    l_chin = np.exp(-(((xx - 18) / 44.0) ** 2 + ((yy - 228) / 34.0) ** 2))
    s_socket = np.exp(-(((xx - 78) / 66.0) ** 2 + ((yy - 98) / 28.0) ** 2))
    s_under_jaw = np.clip((yy - 216) / 56.0, 0.0, 1.0)
    s_temple = np.clip((xx - 148) / 92.0, 0.0, 1.0)
    s_cheek_hollow = np.exp(-(((xx - 122) / 54.0) ** 2 + ((yy - 184) / 38.0) ** 2))
    s_nose_side = np.exp(-(((xx - 36) / 22.0) ** 2 + ((yy - 132) / 36.0) ** 2))

    # Tono cálido realista de piel masculina curtida
    t = np.clip(0.42 + 0.24 * l_fore + 0.22 * l_cheek + 0.18 * l_nose + 0.16 * l_chin
                - 0.24 * s_socket - 0.20 * s_under_jaw - 0.24 * s_temple
                - 0.14 * s_cheek_hollow - 0.16 * s_nose_side + 0.06 * nf, 0.0, 1.0)
    c0 = np.array([116, 78, 62], dtype=np.float32)
    c1 = np.array([186, 138, 112], dtype=np.float32)
    c2 = np.array([228, 184, 156], dtype=np.float32)
    face = np.where(t[:, :, None] < 0.50, c0 + (c1 - c0) * (t[:, :, None] / 0.50), c1 + (c2 - c1) * ((t[:, :, None] - 0.50) / 0.50))

    # Barba suave de 2 días difuminada (sin corte geométrico duro!)
    stubble_m = (
        np.clip((yy - 196) / 26.0, 0.0, 1.0)
        * np.clip((268 - yy) / 22.0, 0.0, 1.0)
        * np.clip((185 - xx) / 38.0, 0.0, 1.0)
    )
    stub_n = smooth_noise(fh, fw, 303, 96)
    face = face * (1.0 - stubble_m[:, :, None] * (0.16 + 0.12 * stub_n[:, :, None]))
    arr[0:fh, 725:1024] = np.clip(face, 0, 255)

    # Cuello sombreado natural
    ny, nx = np.meshgrid(np.linspace(0, 1, 200), np.linspace(0, 1, 96), indexing="ij")
    nt = np.clip(0.54 - 0.28 * ny + 0.14 * np.sin(nx * math.pi), 0, 1)
    arr[248:448, 902:998] = c0 + (c1 - c0) * nt[:, :, None]

    # Sien/oreja/cabello suave sobre frente y laterales
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")

    # Capa de rasgos suaves (para difuminar con GaussianBlur -> aspecto pintado!)
    soft = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ds = ImageDraw.Draw(soft)
    # Sombra de fosa nasal y labio superior/inferior
    ds.ellipse([738, 146, 766, 166], fill=(86, 48, 40, 190))
    ds.ellipse([730, 182, 804, 194], fill=(124, 68, 62, 160))
    ds.ellipse([730, 192, 798, 204], fill=(168, 108, 96, 130))
    ds.line([(728, 193), (798, 193)], fill=(58, 28, 28, 210), width=4)
    # Sombra bajo labio inferior
    ds.ellipse([728, 202, 782, 214], fill=(92, 56, 48, 140))
    # Rubor/calidez muy sutil en mejilla y oreja
    ds.ellipse([782, 130, 868, 178], fill=(190, 120, 102, 48))
    ds.ellipse([964, 192, 1018, 266], fill=(176, 122, 98, 230))
    ds.ellipse([978, 208, 1006, 248], fill=(110, 68, 54, 210))
    # Ceja decidida/heroica (inclinada ligeramente hacia el entrecejo, mirada firme de caballero)
    ds.polygon([(744, 94), (784, 82), (834, 74), (874, 76), (872, 86), (834, 84), (786, 92), (746, 102)], fill=(30, 20, 18, 240))
    # Transición suave del nacimiento del pelo en la sien/frente
    ds.polygon([(725, 0), (1024, 0), (1024, 148), (945, 118), (908, 66), (855, 36), (785, 22), (725, 20)], fill=(22, 17, 20, 240))
    soft_blur = soft.filter(ImageFilter.GaussianBlur(radius=3.5))
    im = Image.alpha_composite(im.convert("RGBA"), soft_blur).convert("RGB")

    # Capa nítida de ojo proporcionado dark-fantasy (sin aspecto anime exagerado!)
    dr = ImageDraw.Draw(im)
    # Almendra ocular compacta y firme
    dr.polygon([(764, 106), (792, 96), (832, 96), (854, 104), (832, 114), (792, 115)], fill=(214, 206, 202), outline=(28, 18, 18), width=2)
    # Iris gris-acero oscuro
    dr.ellipse([795, 95, 825, 116], fill=(64, 80, 102), outline=(22, 26, 36), width=2)
    dr.ellipse([803, 100, 817, 112], fill=(14, 14, 18))
    dr.ellipse([804, 98, 810, 104], fill=(242, 240, 236))
    # Pestaña/párpado superior fino
    dr.line([(760, 106), (792, 95), (834, 95), (856, 104)], fill=(22, 14, 16), width=4)
    # Pliegue párpado superior muy sutil
    dr.line([(772, 88), (834, 88)], fill=(108, 70, 58), width=2)
    # Línea de unión de labios
    dr.line([(728, 193), (790, 193)], fill=(66, 34, 32), width=3)
    # Mechones sueltos en la sien
    for i in range(16):
        sx = 898 + i * 8
        col = (20, 16, 20) if i % 2 == 0 else (58, 46, 40)
        dr.line([(sx, 6), (sx + 8, 62 + (i % 4) * 20)], fill=col, width=3)

    return im


def paint_layer_armor() -> Image.Image:
    """Coraza obsidiana/acero oscuro con correas cruzadas, Gota de Rubí, hombrera, manga acolchada y espalda dorsal."""
    arr = make_steel_arr(S, S, seed=11, dark=(24, 28, 36), hi=(76, 84, 100))

    # Luz cilíndrica en pecho frontal (0..395, 0..356)
    yy, xx = np.meshgrid(np.arange(356), np.arange(395), indexing="ij")
    chest_cyl = 0.55 + 0.58 * np.exp(-((xx - 192) / 145.0) ** 2) * (0.75 + 0.35 * np.exp(-((yy - 135) / 110.0) ** 2))
    arr[:356, :395] = np.clip(arr[:356, :395] * chest_cyl[:, :, None], 0, 255)

    # Espalda dorsal limpia (395..670, 0..356)
    yyb, xxb = np.meshgrid(np.arange(356), np.arange(275), indexing="ij")
    back_cyl = (0.68 + 0.36 * np.exp(-(((xxb - 82) / 52.0) ** 2 + ((yyb - 125) / 74.0) ** 2))
                + 0.36 * np.exp(-(((xxb - 192) / 52.0) ** 2 + ((yyb - 125) / 74.0) ** 2))
                - 0.30 * np.exp(-((xxb - 136) / 11.0) ** 2))
    arr[:356, 395:670] = np.clip(arr[:356, 395:670] * back_cyl[:, :, None], 0, 255)

    # Cinturón (0..655, 354..420)
    arr[354:420, 0:655] = make_leather_arr(66, 655, seed=55, dark=(24, 18, 18), hi=(56, 38, 34))

    # Manga acolchada oscura (110..468, 625..1024) — ¡cero brazos desnudos MU!
    sl = make_leather_arr(399, 358, seed=41, dark=(24, 24, 30), hi=(62, 60, 70))
    yys, xxs = np.meshgrid(np.arange(399), np.arange(358), indexing="ij")
    quilt = np.abs(np.sin((xxs + yys) * 0.088)) * np.abs(np.sin((xxs - yys) * 0.088))
    cyl_arm = 0.72 + 0.42 * np.sin((xxs / 358.0) * math.pi)
    arr[625:1024, 110:468] = np.clip(sl * (0.72 + 0.36 * quilt[:, :, None]) * cyl_arm[:, :, None], 0, 255)

    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(im)

    # Pecho: escote, sisas, correas cruzadas, líneas de placa, GOTA DE RUBÍ
    dr.polygon([(110, 0), (192, 82), (274, 0), (254, 0), (192, 62), (130, 0)], fill=CRIMSON_DK)
    dr.line([(106, 0), (192, 84), (278, 0)], fill=BRONZE_MID, width=6)
    for x_side, dx_in in ((36, 1), (348, -1)):
        dr.line([(x_side, 0), (x_side + dx_in * 40, 130), (x_side + dx_in * 26, 354)], fill=BRONZE_MID, width=7)
        dr.line([(x_side + dx_in * 9, 0), (x_side + dx_in * 49, 130), (x_side + dx_in * 35, 354)], fill=CRIMSON_MD, width=4)
    # Correas de cuero cruzadas
    for a, b in (((68, 26), (310, 336)), ((316, 26), (74, 336))):
        dr.line([a, b], fill=(14, 12, 14), width=28)
        dr.line([a, b], fill=(48, 34, 30), width=20)
    draw_rivets(dr, [(105, 76), (138, 118), (246, 256), (278, 298), (278, 76), (246, 118), (138, 256), (105, 298)], r=4)
    for yp in (198, 272):
        dr.line([(82, yp), (302, yp)], fill=(14, 16, 22), width=5)
        dr.line([(82, yp + 4), (302, yp + 4)], fill=(116, 124, 142), width=2)
    # Emblema Gota de Rubí DRIPUS
    dr.polygon([(192, 116), (222, 168), (192, 214), (162, 168)], fill=(30, 22, 18), outline=BRONZE_HI, width=5)
    dr.polygon([(192, 128), (213, 170), (192, 202), (171, 170)], fill=CRIMSON_MD)
    dr.polygon([(192, 136), (205, 168), (192, 194), (179, 168)], fill=CRIMSON_HI)
    dr.polygon([(185, 145), (192, 164), (182, 168)], fill=(252, 192, 196))

    # Cinturón + hebilla bronce envejecido
    dr.rectangle([0, 354, 655, 360], fill=BRONZE_MID)
    dr.rectangle([0, 414, 655, 420], fill=BRONZE_MID)
    dr.rectangle([152, 360, 232, 414], outline=BRONZE_DARK, width=10)
    dr.rectangle([154, 362, 230, 412], outline=BRONZE_HI, width=5)
    dr.rectangle([166, 372, 218, 402], fill=(22, 18, 20))
    dr.line([(180, 387), (228, 387)], fill=BRONZE_HI, width=4)
    draw_rivets(dr, [(x, 387) for x in range(32, 640, 54) if not (138 <= x <= 248)], r=4)

    # Espalda dorsal
    dr.line([(466, 0), (508, 126), (492, 354)], fill=BRONZE_MID, width=6)
    dr.line([(608, 0), (566, 126), (582, 354)], fill=BRONZE_MID, width=6)
    dr.line([(532, 38), (532, 354)], fill=(12, 14, 18), width=6)
    dr.line([(538, 38), (538, 354)], fill=BRONZE_DARK, width=3)
    dr.line([(474, 148), (594, 148)], fill=BRONZE_MID, width=4)
    dr.line([(486, 246), (582, 246)], fill=CRIMSON_MD, width=4)
    # Tira vertical con hebilla (672..724, 0..295)
    dr.rectangle([672, 0, 724, 295], fill=(34, 26, 24), outline=BRONZE_MID, width=3)
    dr.rectangle([677, 98, 719, 146], outline=BRONZE_HI, width=4)
    draw_rivets(dr, [(698, y) for y in (26, 56, 82, 174, 206, 238, 270)], r=4)

    # Hombrera (352..556, 424..618) — acero obsidiana + esmalte carmesí + bronce envejecido
    dr.polygon([(354, 468), (456, 424), (556, 468), (528, 578), (456, 616), (384, 578)], fill=(34, 38, 48), outline=BRONZE_MID, width=8)
    dr.polygon([(388, 482), (456, 452), (524, 482), (504, 548), (456, 576), (408, 548)], fill=CRIMSON_DK, outline=BRONZE_MID, width=4)
    dr.polygon([(456, 468), (474, 514), (456, 558), (438, 514)], fill=CRIMSON_HI, outline=BRONZE_HI, width=3)
    draw_rivets(dr, [(376, 490), (536, 490), (404, 564), (508, 564)], r=4)

    # Faldón delantero corto (0..118, 730..1024) y ribetes de manga
    dr.rectangle([0, 730, 118, 1024], fill=(24, 22, 28), outline=BRONZE_MID, width=5)
    dr.rectangle([10, 742, 108, 1012], outline=CRIMSON_MD, width=4)
    dr.line([(59, 756), (59, 1002)], fill=BRONZE_MID, width=3)
    dr.line([(114, 650), (464, 650)], fill=BRONZE_MID, width=5)
    dr.line([(114, 998), (464, 998)], fill=BRONZE_MID, width=5)
    dr.line([(114, 824), (464, 824)], fill=CRIMSON_MD, width=4)
    return im


def paint_layer_glove() -> Image.Image:
    """Brazal blindado oscuro + mano y dedos en tono piel cálido limpio (cero halo gris)."""
    arr = make_steel_arr(S, S, seed=62, dark=(26, 30, 40), hi=(88, 96, 114))
    # Sombreado cilíndrico en brazal (x=0..190)
    yyb, xxb = np.meshgrid(np.arange(282), np.arange(190), indexing="ij")
    cyl = 0.72 + 0.44 * np.sin((yyb / 282.0) * math.pi)
    arr[418:700, 0:190] = np.clip(arr[418:700, 0:190] * cyl[:, :, None], 0, 255)

    # Mano y dedos piel cálida natural (x=190..365, y=418..700)
    yyh, xxh = np.meshgrid(np.arange(282), np.arange(175), indexing="ij")
    nh = fbm(282, 175, 73)
    c_hi = np.array([222, 174, 142], dtype=np.float32)
    c_md = np.array([184, 132, 102], dtype=np.float32)
    c_dk = np.array([134, 88, 68], dtype=np.float32)
    kn = np.exp(-(((xxh - 62) / 52.0) ** 2 + ((yyh - 140) / 88.0) ** 2))
    sh = np.clip(0.38 + 0.44 * kn + 0.20 * nh - 0.14 * (xxh / 175.0), 0, 1)
    skin = np.where(sh[:, :, None] > 0.46, c_md + (c_hi - c_md) * ((sh[:, :, None] - 0.46) / 0.54), c_dk + (c_md - c_dk) * (sh[:, :, None] / 0.46))
    fdiv = (
        np.exp(-((yyh - 86) / 4.2) ** 2)
        + np.exp(-((yyh - 134) / 4.2) ** 2)
        + np.exp(-((yyh - 184) / 4.2) ** 2)
        + np.exp(-((yyh - 230) / 4.2) ** 2)
    ) * np.clip((xxh - 52) / 34.0, 0.0, 1.0)
    skin *= (1.0 - 0.30 * np.clip(fdiv, 0, 1)[:, :, None])
    arr[418:700, 190:365] = np.clip(skin, 0, 255)

    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 424, 188, 694], outline=BRONZE_MID, width=5)
    dr.rectangle([12, 436, 176, 682], outline=CRIMSON_MD, width=4)
    for yb in (482, 540, 598, 652):
        dr.line([(16, yb), (172, yb)], fill=(16, 16, 22), width=6)
        dr.line([(16, yb + 4), (172, yb + 4)], fill=BRONZE_MID, width=3)
    draw_rivets(dr, [(36, y) for y in (460, 514, 570, 626)] + [(152, y) for y in (460, 514, 570, 626)], r=4)
    dr.rectangle([176, 420, 198, 698], fill=(38, 24, 24), outline=BRONZE_MID, width=3)
    return im


def paint_layer_pant() -> Image.Image:
    """Pantalón completo de combate color carbón-obsidiana con faldón corto y rodilleras de acero."""
    arr = make_leather_arr(S, S, seed=85, dark=(22, 24, 32), hi=(64, 68, 82))
    arr[580:725, 610:1024] = make_leather_arr(145, 414, seed=81, dark=(28, 22, 26), hi=(62, 50, 52))
    # Pliegues y sombreado cilíndrico de muslos
    yyp, xxp = np.meshgrid(np.arange(299), np.arange(414), indexing="ij")
    folds = 0.22 * np.sin(xxp * 0.068 + yyp * 0.015) + 0.12 * np.cos(xxp * 0.14 - yyp * 0.03)
    cyl = 0.78 + 0.34 * np.sin(((xxp % 207) / 207.0) * math.pi)
    arr[725:1024, 610:1024] = np.clip(arr[725:1024, 610:1024] * (0.94 + folds[:, :, None]) * cyl[:, :, None], 0, 255)

    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(im)
    dr.line([(610, 590), (1024, 590)], fill=BRONZE_MID, width=5)
    dr.line([(610, 718), (1024, 718)], fill=BRONZE_MID, width=6)
    dr.line([(610, 708), (1024, 708)], fill=CRIMSON_MD, width=4)
    draw_rivets(dr, [(x, 654) for x in range(645, 1005, 58)], r=4)
    dr.line([(790, 725), (790, 1024)], fill=CRIMSON_MD, width=5)
    dr.line([(799, 725), (799, 1024)], fill=BRONZE_MID, width=3)
    dr.line([(925, 725), (925, 1024)], fill=(14, 16, 22), width=5)
    # Rodilleras sobrias de acero oscuro
    dr.rounded_rectangle([710, 938, 875, 998], radius=14, fill=(52, 58, 72), outline=BRONZE_MID, width=4)
    dr.rounded_rectangle([890, 938, 1012, 998], radius=14, fill=(52, 58, 72), outline=BRONZE_MID, width=4)
    return im


def paint_layer_boot() -> Image.Image:
    """Botas blindadas con sombreado cilíndrico realista, correas con hebilla bronce y puntera nítida."""
    arr = make_steel_arr(S, S, seed=94, dark=(28, 32, 44), hi=(104, 114, 136))
    # Sombreado cilíndrico vertical en espinillera (x=420..660)
    yy, xx = np.meshgrid(np.arange(424), np.arange(260), indexing="ij")
    cyl = 0.68 + 0.56 * np.sin((xx / 260.0) * math.pi)
    arr[600:1024, 420:680] = np.clip(arr[600:1024, 420:680] * cyl[:, :, None], 0, 255)
    # Brillo sutil en empeine/puntera para lectura clara sobre los adoquines oscuros
    yybt, xxbt = np.meshgrid(np.arange(116), np.arange(250), indexing="ij")
    toe_hi = 0.42 * np.exp(-(((xxbt - 155) / 68.0) ** 2 + ((yybt - 54) / 36.0) ** 2))
    arr[908:1024, 430:680] = np.clip(arr[908:1024, 430:680] * (0.94 + toe_hi[:, :, None] * 1.35), 0, 255)

    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(im)
    # Cuello superior de bota sobrio en bronce envejecido y carmesí profundo (¡no banda amarilla chillona!)
    dr.rectangle([416, 602, 620, 622], fill=BRONZE_DARK)
    dr.line([(416, 604), (620, 604)], fill=BRONZE_HI, width=3)
    dr.line([(416, 622), (620, 622)], fill=BRONZE_MID, width=3)
    dr.rectangle([416, 624, 620, 642], fill=CRIMSON_DK)
    # Correas de cuero con hebillas bronce
    for yb in (732, 816, 898):
        dr.rectangle([438, yb, 624, yb + 22], fill=(38, 26, 24), outline=BRONZE_MID, width=2)
        dr.rectangle([504, yb - 2, 542, yb + 24], fill=BRONZE_MID, outline=(32, 22, 14), width=2)
    # Greba central
    dr.line([(526, 646), (526, 945)], fill=(158, 168, 190), width=4)
    dr.line([(531, 646), (531, 945)], fill=(20, 22, 30), width=3)
    # Puntera de acero cepillado y suela definida
    dr.polygon([(562, 926), (674, 962), (678, 1006), (562, 1006)], fill=(88, 96, 114), outline=BRONZE_HI, width=4)
    dr.line([(578, 946), (664, 974)], fill=(206, 214, 232), width=3)
    dr.rectangle([438, 1004, 678, 1023], fill=(16, 14, 18), outline=BRONZE_DARK, width=2)
    return im


def build_shadow_knight_texture() -> Image.Image:
    # Cargar máscaras exactas por slot para aislar 100% cada isla UV
    slot_map = np.load(UV_MAPS_NPZ)["slot"]

    # Base segura de acero obsidiana oscuro
    out = make_steel_arr(S, S, seed=1, dark=(20, 22, 28), hi=(42, 46, 56))
    layers = [
        (0, paint_layer_helm()),
        (1, paint_layer_armor()),
        (2, paint_layer_pant()),
        (3, paint_layer_glove()),
        (4, paint_layer_boot()),
    ]
    # Primero pegar dilatado (4px) para cubrir bordes de muestreo bilineal, luego núcleo exacto encima
    for si, lay_im in layers:
        m_dil = dilate_bool(slot_map == si, iters=6)
        la = np.asarray(lay_im, dtype=np.float32)
        out[m_dil] = la[m_dil]
    for si, lay_im in layers:
        m_exact = dilate_bool(slot_map == si, iters=1)
        la = np.asarray(lay_im, dtype=np.float32)
        out[m_exact] = la[m_exact]

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def write_ozj(im: Image.Image, dst: Path, quality: int = 94):
    bio = io.BytesIO()
    im.convert("RGB").save(bio, format="JPEG", quality=quality, optimize=True)
    jpg = bio.getvalue()
    dst.write_bytes(jpg[:24] + jpg)
    chk = Image.open(io.BytesIO(dst.read_bytes()[24:]))
    assert chk.size == im.size
    print(f"[OZJ] {dst.name} ({dst.stat().st_size // 1024} KB, size={chk.size}, 24B hdr OK)", flush=True)


# --- Prevalidación con player.bmd Action 1 ---
def euler_quat(a):
    sr, sp, sy = math.sin(a[0] / 2), math.sin(a[1] / 2), math.sin(a[2] / 2)
    cr, cp, cy = math.cos(a[0] / 2), math.cos(a[1] / 2), math.cos(a[2] / 2)
    return np.array([sr * cp * cy - cr * sp * sy, cr * sp * cy + sr * cp * sy,
                     cr * cp * sy - sr * sp * cy, cr * cp * cy + sr * sp * sy], dtype=np.float64)


def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], dtype=np.float64)


def qrot(q, v):
    qv = np.asarray(q[:3], dtype=np.float64); v = np.asarray(v, dtype=np.float64)
    t = 2.0 * np.cross(qv, v)
    return v + q[3] * t + np.cross(qv, t)


def decrypt_bmd12(path: Path) -> bytes:
    raw = path.read_bytes()
    if raw[:4] == b"BMD\x0a": return raw
    enc_size = struct.unpack_from("<I", raw, 4)[0]
    src = raw[8:8 + enc_size]; dec = bytearray(enc_size); mk = 0x5E
    for i in range(enc_size):
        dec[i] = ((src[i] ^ XOR_KEY[i % 16]) - mk) & 0xFF
        mk = (src[i] + 0x3D) & 0xFF
    return b"BMD\x0a" + bytes(dec)


def parse_player_fk(path: Path, action_idx: int = 1):
    d = decrypt_bmd12(path)
    nm, nb, na = struct.unpack_from("<hhh", d, 36)
    p = 42
    for _ in range(nm):
        nv, nn, nt, ntr, _ = struct.unpack_from("<hhhhh", d, p)
        p += 10 + nv * 16 + nn * 20 + nt * 8 + ntr * 64 + 32
    acts = []
    for _ in range(na):
        k, lk = struct.unpack_from("<hB", d, p); p += 3
        if lk and k > 0: p += k * 12
        acts.append((k, lk))
    bones = []
    for b in range(nb):
        if d[p]: p += 1; bones.append((True, -2, None, None)); continue
        p += 1; parent, = struct.unpack_from("<h", d, p + 32); p += 34
        pos0 = np.zeros(3); rot0 = np.zeros(3)
        for ai, (k, _) in enumerate(acts):
            if k > 0:
                if ai == action_idx:
                    pos0 = np.array(struct.unpack_from("<3f", d, p))
                    rot0 = np.array(struct.unpack_from("<3f", d, p + k * 12))
                p += k * 24
        bones.append((False, parent, pos0, rot0))
    wpos = [np.zeros(3) for _ in range(nb)]
    wrot = [np.array([0., 0., 0., 1.]) for _ in range(nb)]
    for i, (dm, par, lp, lr) in enumerate(bones):
        if dm: continue
        q = euler_quat(lr)
        if par < 0: wpos[i], wrot[i] = lp, q
        else: wpos[i], wrot[i] = wpos[par] + qrot(wrot[par], lp), qmul(wrot[par], q)
    return wpos, wrot


def render_prevalidation(tex_im: Image.Image, out_png: Path):
    wpos, wrot = parse_player_fk(PLAYER_BMD, action_idx=1)
    tex = np.asarray(tex_im.convert("RGB"), dtype=np.float32) / 255.0
    th, tw, _ = tex.shape
    all_tris = []
    for slot in SLOTS:
        d = decrypt_bmd12(UPDATED_DIR / f"{slot}Class02.bmd")
        nv, nn, nt, ntr, _ = struct.unpack_from("<hhhhh", d, 42)
        off = 52
        vw = []
        for _ in range(nv):
            node, _, x, y, z = struct.unpack_from("<hh3f", d, off); off += 16
            vw.append(wpos[node] + qrot(wrot[node], (x, y, z)))
        off += nn * 20
        uvs = [struct.unpack_from("<2f", d, off + i * 8) for i in range(nt)]; off += nt * 8
        for i in range(ntr):
            _, _, v0, v1, v2, _, _, _, _, _, t0, t1, t2, _ = struct.unpack_from("<BB4h4h4h", d, off + i * 64)
            all_tris.append((vw[v0], vw[v1], vw[v2], uvs[t0], uvs[t1], uvs[t2]))

    def raster_panel(pw, ph, ang_deg, scale, target_z):
        ang = math.radians(ang_deg); ca, sa = math.cos(ang), math.sin(ang)
        zbuf = np.full((ph, pw), -1e9, dtype=np.float32)
        img = np.full((ph, pw, 3), (0.09, 0.09, 0.12), dtype=np.float32)
        for p0, p1, p2, uv0, uv1, uv2 in all_tris:
            def prj(p):
                rx = p[0] * ca - p[1] * sa; ry = p[0] * sa + p[1] * ca
                return (pw * 0.5 + rx * scale, ph * 0.5 - (p[2] - target_z) * scale, -ry)
            s0, s1, s2 = prj(p0), prj(p1), prj(p2)
            x0 = max(0, int(math.floor(min(s0[0], s1[0], s2[0]))))
            x1 = min(pw - 1, int(math.ceil(max(s0[0], s1[0], s2[0]))))
            y0 = max(0, int(math.floor(min(s0[1], s1[1], s2[1]))))
            y1 = min(ph - 1, int(math.ceil(max(s0[1], s1[1], s2[1]))))
            if x0 > x1 or y0 > y1: continue
            den = (s1[1] - s2[1]) * (s0[0] - s2[0]) + (s2[0] - s1[0]) * (s0[1] - s2[1])
            if abs(den) < 1e-4: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            w0 = ((s1[1] - s2[1]) * (gx - s2[0]) + (s2[0] - s1[0]) * (gy - s2[1])) / den
            w1 = ((s2[1] - s0[1]) * (gx - s2[0]) + (s0[0] - s2[0]) * (gy - s2[1])) / den
            w2 = 1.0 - w0 - w1
            m = (w0 >= -0.001) & (w1 >= -0.001) & (w2 >= -0.001)
            if not m.any(): continue
            zs = w0[m] * s0[2] + w1[m] * s1[2] + w2[m] * s2[2]
            ys, xs = gy[m], gx[m]
            u = zs > zbuf[ys, xs]
            if not u.any(): continue
            ys, xs, zs = ys[u], xs[u], zs[u]
            uw0, uw1, uw2 = w0[m][u], w1[m][u], w2[m][u]
            uu = np.clip((uw0 * uv0[0] + uw1 * uv1[0] + uw2 * uv2[0]) * (tw - 1), 0, tw - 1).astype(np.int32)
            vv = np.clip((uw0 * uv0[1] + uw1 * uv1[1] + uw2 * uv2[1]) * (th - 1), 0, th - 1).astype(np.int32)
            zbuf[ys, xs] = zs; img[ys, xs] = tex[vv, uu]
        return img

    row1 = np.concatenate([raster_panel(400, 520, a, 2.45, 95.0) for a in (0, 90, 180)], axis=1)
    row2 = np.concatenate([
        raster_panel(400, 420, 0, 8.2, 169.0),
        raster_panel(400, 420, 0, 4.6, 114.0),
        raster_panel(400, 420, 0, 4.2, 42.0),
    ], axis=1)
    im = Image.fromarray((np.clip(np.concatenate([row1, row2], axis=0), 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for lx, ly, txt in (
        (16, 12, "FRENTE (HQ V2 + Action 1)"), (416, 12, "PERFIL (HQ V2 + Action 1)"), (816, 12, "ESPALDA (HQ V2 + Action 1)"),
        (16, 532, "ZOOM ROSTRO / CABELLO"), (416, 532, "ZOOM TORSO / MANOS"), (816, 532, "ZOOM PANTALON / BOTAS / PIES"),
    ):
        dr.text((lx, ly), txt, fill=(238, 204, 132))
    im.save(out_png)
    print(f"[PREVAL] {out_png} ({out_png.stat().st_size // 1024} KB)", flush=True)


def main():
    tex = build_shadow_knight_texture()
    out_png = OUT_DIR / "dripus_sk_hq_1024.png"
    tex.save(out_png)
    write_ozj(tex, DEST_OZJ, quality=94)
    render_prevalidation(tex, OUT_DIR / "prevalidacion_sk_repintado.png")


if __name__ == "__main__":
    main()
