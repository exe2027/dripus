#!/usr/bin/env python3
"""
DRIPUS — Shadow Knight HQ V3 (ALTA DEFINICIÓN PBR-BAKED):
  Atiende el juicio de Sebastián: mayor definición y contraste en cuerpo y armadura sobre
  la misma plantilla HQ (Updated/*Class02.bmd, 1407 tris, capas separadas intactas):
    - Motor PBR-baked (heightmap -> normales tangentes -> luz clave cálida + rim fría +
      oclusión ambiental en grietas/costuras + edge-wear metálico en biseles de placa).
    - Pecho y espalda: lames superpuestos, gorjal, pectorales con cresta, abdominales
      articulados, cota de malla en uniones, correas de cuero con doble costura y hebillas,
      remaches en relieve, filigrana bronce grabada y Gota de Rubí facetada con reflejo.
    - Hombrera y mangas: 3 lames escalonados con desgaste de borde; musculatura sombreada
      (deltoides/bíceps) bajo cuero acolchado con costuras en rombo y bandas de acero.
    - Guantes y manos: brazales articulados con doble correa, nudilleras y manos limpias
      con tendones, pliegues y separación nítida de dedos (vacías, cero halo gris).
    - Pantalón: escarcelas remachadas, pliegues profundos de tela, sombreado muscular de
      muslos, correas de muslera, costuras bronce-carmesí y rodilleras multicapa.
    - Botas: grebas con cresta central pulida, 3 correas con pespuntes y hebillas 3D,
      placas de tobillo, puntera biselada con edge-wear y suela estriada gruesa.
    - Rostro y cabello: retrato dark-fantasy nítido con arco superciliar esculpido, ojos
      firmes con iris/pupila/brillo, cicatriz sutil de batalla, barba corta texturizada y
      cabello con mechones individuales, raíces oscuras y reflejos.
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

BRONZE_DK  = (78, 56, 30)
BRONZE_MD  = (168, 130, 74)
BRONZE_HI  = (232, 198, 132)
CRIMSON_DK = (62, 10, 18)
CRIMSON_MD = (138, 22, 34)
CRIMSON_HI = (224, 52, 64)
STEEL_EDGE = np.array([174, 186, 208], dtype=np.float32)


def smooth_noise(h: int, w: int, seed: int, freq: int = 16) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = rng.random((freq, freq), dtype=np.float32)
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255.0


def fbm(h: int, w: int, seed: int) -> np.ndarray:
    return (
        0.44 * smooth_noise(h, w, seed, 8)
        + 0.28 * smooth_noise(h, w, seed + 11, 24)
        + 0.16 * smooth_noise(h, w, seed + 23, 56)
        + 0.12 * smooth_noise(h, w, seed + 37, 112)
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


def _blur_arr(a: np.ndarray, radius: float) -> np.ndarray:
    im = Image.fromarray(np.clip(a * 255.0, 0, 255).astype(np.uint8), mode="L")
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius=radius)), dtype=np.float32) / 255.0


def shade_with_heightmap(albedo: np.ndarray, height_01: np.ndarray,
                         metal_mask: np.ndarray | None = None,
                         normal_strength: float = 11.0,
                         ao_strength: float = 0.62,
                         spec_strength: float = 0.52,
                         edge_wear: float = 0.36) -> np.ndarray:
    """Hornea iluminación direccional PBR simplificada (key cálida + rim fría + AO de grietas + edge wear)
    directamente sobre el albedo a partir del mapa de altura 0..1.
    """
    h = np.asarray(height_01, dtype=np.float32)
    gy, gx = np.gradient(h)
    nx = -gx * normal_strength
    ny = -gy * normal_strength
    nz = np.ones_like(h)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv_len; ny *= inv_len; nz *= inv_len

    # Luz clave frontal-superior izquierda (cálida) + contorno derecha (fría)
    l1 = np.array([-0.42, -0.56, 0.71], dtype=np.float32); l1 /= np.linalg.norm(l1)
    l2 = np.array([+0.55, -0.25, 0.79], dtype=np.float32); l2 /= np.linalg.norm(l2)
    diff1 = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    diff2 = np.clip(nx * l2[0] + ny * l2[1] + nz * l2[2], 0.0, 1.0)

    # Half-vector specular (view = 0, 0, 1)
    hv = l1 + np.array([0.0, 0.0, 1.0], dtype=np.float32); hv /= np.linalg.norm(hv)
    spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0.0, 1.0) ** 18

    # AO local: zonas más hundidas que su vecindario quedan oscuras
    h_blur_s = _blur_arr(h, 3.0)
    h_blur_m = _blur_arr(h, 9.0)
    cavity = np.clip((h_blur_m - h) * 3.4, 0.0, 1.0)
    ao = np.clip(1.0 - ao_strength * cavity, 0.28, 1.0)

    # Curvatura convexa -> edge wear metálico nítido en bordes biselados de placas
    ridge = np.clip((h - h_blur_s) * 4.8, 0.0, 1.0)
    if metal_mask is None:
        metal_mask = np.ones_like(h)

    light_rgb = (
        0.56
        + diff1[:, :, None] * np.array([0.60, 0.56, 0.52], dtype=np.float32)
        + diff2[:, :, None] * np.array([0.18, 0.22, 0.30], dtype=np.float32)
    )
    out = albedo.astype(np.float32) * light_rgb * ao[:, :, None]
    out += (spec * spec_strength * metal_mask)[:, :, None] * np.array([230.0, 224.0, 214.0], dtype=np.float32)
    out = out * (1.0 - (ridge * edge_wear * metal_mask)[:, :, None]) + STEEL_EDGE[None, None, :] * (ridge * edge_wear * metal_mask)[:, :, None]
    return np.clip(out, 0, 255)


def make_steel_albedo(h=S, w=S, seed=11, dark=(26, 30, 40), hi=(88, 98, 118)):
    n = fbm(h, w, seed)
    br = smooth_noise(h, max(4, w // 7), seed + 91, 64)
    br = np.asarray(Image.fromarray((br * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    scratches = smooth_noise(h, w, seed + 149, 128)
    t = np.clip(0.52 * n + 0.36 * br + 0.12 * scratches, 0.0, 1.0)
    c0 = np.array(dark, dtype=np.float32); c1 = np.array(hi, dtype=np.float32)
    return c0 + (c1 - c0) * t[:, :, None], np.clip(0.45 + 0.35 * n + 0.20 * scratches, 0.0, 1.0)


def make_leather_albedo(h=S, w=S, seed=41, dark=(22, 18, 22), hi=(62, 50, 50)):
    n1 = fbm(h, w, seed)
    pores = smooth_noise(h, w, seed + 53, 120)
    t = np.clip(0.60 * n1 + 0.40 * pores, 0.0, 1.0)
    c0 = np.array(dark, dtype=np.float32); c1 = np.array(hi, dtype=np.float32)
    return c0 + (c1 - c0) * t[:, :, None], np.clip(0.42 + 0.28 * pores, 0.0, 1.0)


def make_chainmail(h, w, period=12):
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    row = (yy // (period // 2)) % 2
    fx = ((xx + row * (period // 2)) % period) / float(period) - 0.5
    fy = (yy % period) / float(period) - 0.5
    r = np.sqrt(fx * fx + fy * fy)
    ring = np.exp(-((r - 0.33) / 0.095) ** 2)
    col = np.array([22, 24, 30], dtype=np.float32)[None, None, :] + ring[:, :, None] * np.array([82, 88, 102], dtype=np.float32)
    return col, np.clip(0.22 + 0.68 * ring, 0.0, 1.0)


def make_hair_layer(h, w, seed=77):
    yy, xx = np.meshgrid(np.linspace(0, 1, h), np.linspace(0, 1, w), indexing="ij")
    n1 = smooth_noise(h, w, seed, 12)
    n2 = smooth_noise(h, w, seed + 19, 44)
    n3 = smooth_noise(h, w, seed + 33, 96)
    clumps = np.sin((xx * 24.0 + yy * 5.0 + n1 * 4.5) * math.pi) * 0.5 + 0.5
    strands = np.sin((xx * 98.0 - yy * 11.0 + n2 * 3.4) * math.pi) * 0.5 + 0.5
    micro = np.sin((xx * 185.0 + n3 * 2.2) * math.pi) * 0.5 + 0.5
    sheen = np.exp(-((yy - 0.28) / 0.20) ** 2) * 0.45 + np.exp(-((yy - 0.70) / 0.18) ** 2) * 0.22
    t = np.clip(0.38 * clumps + 0.32 * strands + 0.18 * micro + sheen * 0.48 - 0.18, 0.0, 1.0)
    c0 = np.array([10, 8, 12], dtype=np.float32)
    c1 = np.array([38, 28, 30], dtype=np.float32)
    c2 = np.array([104, 82, 70], dtype=np.float32)
    rgb = np.where(t[:, :, None] < 0.55, c0 + (c1 - c0) * (t[:, :, None] / 0.55), c1 + (c2 - c1) * ((t[:, :, None] - 0.55) / 0.45))
    return rgb, np.clip(0.25 + 0.55 * clumps + 0.20 * strands, 0.0, 1.0)


def draw_stitched_strap(dr_c, dr_h, a, b, width=26, col_leather=(46, 30, 26), col_stitch=(198, 162, 104)):
    dr_c.line([a, b], fill=(12, 10, 12), width=width + 6)
    dr_c.line([a, b], fill=col_leather, width=width)
    dr_h.line([a, b], fill=30, width=width + 6)
    dr_h.line([a, b], fill=215, width=width)
    dr_h.line([a, b], fill=240, width=max(4, width - 10))
    # Doble costura pespunteada
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = max(math.hypot(dx, dy), 1.0)
    nx, ny = -dy / L, dx / L
    off = width * 0.36
    steps = max(2, int(L / 14))
    for i in range(1, steps):
        t0 = i / steps
        t1 = min(1.0, (i + 0.45) / steps)
        for sgn in (-1.0, 1.0):
            p0 = (a[0] + dx * t0 + nx * off * sgn, a[1] + dy * t0 + ny * off * sgn)
            p1 = (a[0] + dx * t1 + nx * off * sgn, a[1] + dy * t1 + ny * off * sgn)
            dr_c.line([p0, p1], fill=col_stitch, width=2)


def draw_rivets_3d(dr_c, dr_h, pts, r=5):
    for cx, cy in pts:
        dr_c.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=(12, 10, 14))
        dr_c.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BRONZE_MD)
        dr_c.ellipse([cx - r + 1, cy - r + 1, cx - r + 3, cy - r + 3], fill=BRONZE_HI)
        dr_h.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=40)
        dr_h.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)


def paint_layer_helm() -> Image.Image:
    """Retrato dark-fantasy de alta definición: musculatura facial, cejas firmes, ojos nítidos,
    cicatriz sutil de batalla, barba corta texturizada y cabello con mechones definidos.
    """
    arr, hmap = make_hair_layer(S, S, seed=151)

    fh, fw = 288, 299
    yy, xx = np.meshgrid(np.arange(fh), np.arange(fw), indexing="ij")
    nf = fbm(fh, fw, 121)
    # Relieve facial marcado (frente, arco superciliar, pómulo, puente nasal, mandíbula)
    l_fore = np.exp(-(((xx - 26) / 86.0) ** 2 + ((yy - 44) / 42.0) ** 2))
    l_brow = np.exp(-(((xx - 66) / 56.0) ** 2 + ((yy - 76) / 14.0) ** 2))
    l_cheek = np.exp(-(((xx - 86) / 62.0) ** 2 + ((yy - 142) / 36.0) ** 2))
    l_nose = np.exp(-(((xx - 6) / 16.0) ** 2 + ((yy - 122) / 44.0) ** 2))
    l_chin = np.exp(-(((xx - 16) / 38.0) ** 2 + ((yy - 228) / 28.0) ** 2))
    s_socket = np.exp(-(((xx - 78) / 56.0) ** 2 + ((yy - 102) / 22.0) ** 2))
    s_hollow = np.exp(-(((xx - 122) / 46.0) ** 2 + ((yy - 182) / 32.0) ** 2))
    s_jaw = np.clip((yy - 218) / 52.0, 0.0, 1.0)
    s_temple = np.clip((xx - 145) / 88.0, 0.0, 1.0)
    s_nose_side = np.exp(-(((xx - 34) / 18.0) ** 2 + ((yy - 134) / 34.0) ** 2))

    t = np.clip(0.40 + 0.25 * l_fore + 0.20 * l_brow + 0.26 * l_cheek + 0.22 * l_nose + 0.18 * l_chin
                - 0.28 * s_socket - 0.18 * s_hollow - 0.24 * s_jaw - 0.26 * s_temple
                - 0.18 * s_nose_side + 0.08 * nf, 0.0, 1.0)
    c0 = np.array([104, 68, 54], dtype=np.float32)
    c1 = np.array([186, 136, 108], dtype=np.float32)
    c2 = np.array([236, 192, 162], dtype=np.float32)
    face = np.where(t[:, :, None] < 0.50, c0 + (c1 - c0) * (t[:, :, None] / 0.50), c1 + (c2 - c1) * ((t[:, :, None] - 0.50) / 0.50))

    # Barba corta texturizada (folículos sutiles, sin bloque plano)
    stubble_m = np.clip((yy - 196) / 24.0, 0.0, 1.0) * np.clip((268 - yy) / 20.0, 0.0, 1.0) * np.clip((188 - xx) / 38.0, 0.0, 1.0)
    pores = smooth_noise(fh, fw, 303, 140)
    face *= (1.0 - stubble_m[:, :, None] * (0.14 + 0.24 * (pores[:, :, None] > 0.58)))
    arr[0:fh, 725:1024] = np.clip(face, 0, 255)

    # Cuello con musculatura esternocleidomastoidea sombreada
    ny, nx = np.meshgrid(np.linspace(0, 1, 200), np.linspace(0, 1, 96), indexing="ij")
    neck_m = np.clip(0.46 - 0.28 * ny + 0.22 * np.sin(nx * math.pi) + 0.16 * np.exp(-((nx - 0.35 + ny * 0.25) / 0.14) ** 2), 0, 1)
    arr[248:448, 902:998] = c0 + (c1 - c0) * neck_m[:, :, None]

    # Sombreado suave de cabello y rostro (solo en zona de piel no quemar con metal)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    soft = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ds = ImageDraw.Draw(soft)
    ds.ellipse([738, 148, 766, 166], fill=(78, 42, 36, 205))
    ds.ellipse([728, 182, 804, 194], fill=(116, 62, 58, 175))
    ds.ellipse([728, 192, 796, 205], fill=(166, 106, 94, 145))
    ds.line([(728, 193), (796, 193)], fill=(52, 24, 24, 225), width=4)
    ds.ellipse([728, 204, 780, 216], fill=(82, 48, 42, 155))
    # Pómulo limpio sin cicatriz simétrica duplicada; ceja heroica firme separada del centro nasal
    ds.polygon([(744, 94), (784, 80), (836, 73), (878, 76), (874, 87), (834, 84), (786, 92), (746, 102)], fill=(26, 18, 16, 245))
    # Oreja y nacimiento suave del pelo
    ds.ellipse([964, 192, 1018, 266], fill=(170, 118, 94, 235))
    ds.ellipse([978, 208, 1006, 248], fill=(104, 62, 48, 215))
    ds.polygon([(725, 0), (1024, 0), (1024, 150), (945, 118), (906, 66), (855, 36), (785, 22), (725, 20)], fill=(18, 14, 18, 245))
    im = Image.alpha_composite(im.convert("RGBA"), soft.filter(ImageFilter.GaussianBlur(radius=3.0))).convert("RGB")

    dr = ImageDraw.Draw(im)
    # Ojo firme, iris acero-ámbar brillante y contorno oscuro nítido
    dr.polygon([(764, 106), (792, 95), (832, 95), (854, 104), (832, 114), (792, 115)], fill=(216, 210, 206), outline=(22, 14, 16), width=2)
    dr.ellipse([795, 95, 825, 116], fill=(56, 82, 112), outline=(18, 22, 32), width=2)
    dr.ellipse([801, 99, 819, 113], fill=(12, 12, 16))
    dr.ellipse([803, 97, 810, 104], fill=(250, 248, 244))
    dr.line([(758, 106), (792, 94), (835, 94), (857, 104)], fill=(18, 12, 14), width=4)
    dr.line([(770, 86), (836, 86)], fill=(96, 60, 48), width=2)
    dr.line([(728, 193), (788, 193)], fill=(58, 28, 28), width=3)
    # Brillo del puente nasal y labio inferior
    dr.line([(728, 86), (732, 142)], fill=(244, 208, 182), width=3)
    dr.line([(734, 198), (770, 198)], fill=(218, 158, 142), width=2)
    # Mechones individuales definidos en sien y frente
    for i in range(18):
        sx = 894 + i * 7
        col = (14, 11, 14) if i % 3 == 0 else ((56, 44, 38) if i % 3 == 1 else (92, 74, 62))
        dr.line([(sx, 4), (sx + 9, 58 + (i % 4) * 20)], fill=col, width=3)
    return im


def paint_layer_armor() -> Image.Image:
    """Coraza V3 de alto relieve PBR-baked: lames, pectorales, abdominales, cota de malla,
    correas con doble costura, hombrera de 3 placas, mangas musculares acolchadas y espalda dorsal.
    """
    alb, hmap = make_steel_albedo(S, S, seed=11, dark=(18, 20, 28), hi=(64, 70, 86))
    metal = np.ones((S, S), dtype=np.float32)

    # 1. Cota de malla en zonas laterales de torso y unión de hombro/axila
    cm_a, cm_h = make_chainmail(356, 395, period=12)
    alb[:356, :395] = cm_a * 0.28 + alb[:356, :395] * 0.72
    hmap[:356, :395] = 0.25 * cm_h + 0.75 * hmap[:356, :395]

    # 2. Musculatura pectoral + quilla central + lames abdominales en relieve (x=0..395, y=0..356)
    yy, xx = np.meshgrid(np.arange(356), np.arange(395), indexing="ij")
    pec_l = np.exp(-(((xx - 134) / 62.0) ** 2 + ((yy - 118) / 56.0) ** 2))
    pec_r = np.exp(-(((xx - 250) / 62.0) ** 2 + ((yy - 118) / 56.0) ** 2))
    sternum = np.exp(-((xx - 192) / 10.0) ** 2) * (yy < 200)
    abs_l = np.exp(-(((xx - 156) / 36.0) ** 2 + ((yy - 255) / 58.0) ** 2))
    abs_r = np.exp(-(((xx - 228) / 36.0) ** 2 + ((yy - 255) / 58.0) ** 2))
    hmap[:356, :395] = np.clip(hmap[:356, :395] * 0.45 + 0.48 * (pec_l + pec_r) + 0.28 * sternum + 0.26 * (abs_l + abs_r), 0, 1)

    # 3. Espalda dorsal articulada: omóplatos + hendidura espinal + placas lumbares (x=395..670, y=0..356)
    yyb, xxb = np.meshgrid(np.arange(356), np.arange(275), indexing="ij")
    trap_l = np.exp(-(((xxb - 82) / 48.0) ** 2 + ((yyb - 112) / 64.0) ** 2))
    trap_r = np.exp(-(((xxb - 192) / 48.0) ** 2 + ((yyb - 112) / 64.0) ** 2))
    lat_l = np.exp(-(((xxb - 88) / 44.0) ** 2 + ((yyb - 235) / 58.0) ** 2))
    lat_r = np.exp(-(((xxb - 186) / 44.0) ** 2 + ((yyb - 235) / 58.0) ** 2))
    spine_dip = np.exp(-((xxb - 137) / 9.0) ** 2)
    hmap[:356, 395:670] = np.clip(0.32 + 0.50 * (trap_l + trap_r) + 0.32 * (lat_l + lat_r) - 0.34 * spine_dip, 0, 1)

    # 4. Cinturón de cuero granulado (0..655, 354..420)
    bl_a, bl_h = make_leather_albedo(66, 655, seed=55, dark=(26, 18, 18), hi=(64, 42, 36))
    alb[354:420, 0:655] = bl_a; hmap[354:420, 0:655] = bl_h * 0.6 + 0.25; metal[354:420, 0:655] = 0.25

    # 5. Manga musculada acolchada (deltoides/bíceps sombreados + diamantes en relieve + malla!)
    sl_a, sl_h = make_leather_albedo(399, 358, seed=41, dark=(20, 22, 28), hi=(66, 68, 82))
    yys, xxs = np.meshgrid(np.arange(399), np.arange(358), indexing="ij")
    diamond = np.abs(np.sin((xxs + yys) * 0.095)) * np.abs(np.sin((xxs - yys) * 0.095))
    bicep = np.exp(-(((xxs - 178) / 96.0) ** 2 + ((yys - 165) / 88.0) ** 2))
    deltoid = np.exp(-(((xxs - 178) / 108.0) ** 2 + ((yys - 60) / 52.0) ** 2))
    alb[625:1024, 110:468] = sl_a * (0.70 + 0.42 * diamond[:, :, None] + 0.28 * (bicep + deltoid)[:, :, None])
    hmap[625:1024, 110:468] = np.clip(0.20 + 0.48 * diamond + 0.34 * (bicep + deltoid) + 0.16 * sl_h, 0, 1)
    metal[625:1024, 110:468] = 0.22

    # 6. Faldón corto delantero con grano de cuero oscuro (0..120, 730..1024)
    sk_a, sk_h = make_leather_albedo(294, 120, seed=71, dark=(22, 18, 24), hi=(56, 46, 52))
    alb[730:1024, 0:120] = sk_a; hmap[730:1024, 0:120] = 0.45 + 0.35 * sk_h; metal[730:1024, 0:120] = 0.30

    # Dibujar placas, ranuras de lames, correas pespunteadas, remaches y filigrana
    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)

    # Gorjal y escote carmesí/bronce
    dc.polygon([(104, 0), (192, 86), (280, 0), (254, 0), (192, 62), (130, 0)], fill=CRIMSON_DK)
    dc.line([(104, 0), (192, 86), (280, 0)], fill=BRONZE_MD, width=8)
    dh.line([(104, 0), (192, 86), (280, 0)], fill=250, width=8)
    # Bordes de sisas blindados
    for xs, dxi in ((34, 1), (350, -1)):
        dc.line([(xs, 0), (xs + dxi * 42, 130), (xs + dxi * 28, 354)], fill=BRONZE_MD, width=9)
        dc.line([(xs + dxi * 10, 0), (xs + dxi * 52, 130), (xs + dxi * 38, 354)], fill=CRIMSON_MD, width=5)
        dh.line([(xs, 0), (xs + dxi * 42, 130), (xs + dxi * 28, 354)], fill=248, width=9)
    # Ranuras de lames pectorales y abdominales (¡cero torso plano!)
    for yp in (148, 198, 242, 286, 326):
        dc.line([(72, yp), (312, yp)], fill=(12, 14, 18), width=5)
        dc.line([(72, yp + 5), (312, yp + 5)], fill=BRONZE_MD, width=2)
        dh.line([(72, yp), (312, yp)], fill=20, width=7)
        dh.line([(72, yp + 7), (312, yp + 7)], fill=235, width=4)
    # Correas cruzadas pespunteadas + remaches 3D
    draw_stitched_strap(dc, dh, (66, 24), (312, 336), width=28)
    draw_stitched_strap(dc, dh, (318, 24), (72, 336), width=28)
    draw_rivets_3d(dc, dh, [(96, 64), (132, 108), (252, 260), (286, 304), (288, 64), (252, 108), (132, 260), (98, 304)], r=5)
    # Emblema GOTA DE RUBÍ facetada en relieve
    dc.polygon([(192, 110), (228, 168), (192, 218), (156, 168)], fill=(26, 20, 16), outline=BRONZE_HI, width=7)
    dc.polygon([(192, 122), (216, 168), (192, 206), (168, 168)], fill=CRIMSON_MD)
    dc.polygon([(192, 128), (206, 166), (192, 198), (178, 166)], fill=CRIMSON_HI)
    dc.polygon([(183, 140), (192, 162), (178, 168)], fill=(255, 206, 208))
    dh.polygon([(192, 110), (228, 168), (192, 218), (156, 168)], fill=255)
    # Cinturón + hebilla bronce 3D
    dc.rectangle([0, 354, 655, 362], fill=BRONZE_MD); dh.rectangle([0, 354, 655, 362], fill=245)
    dc.rectangle([0, 412, 655, 420], fill=BRONZE_MD); dh.rectangle([0, 412, 655, 420], fill=245)
    dc.rectangle([148, 358, 236, 416], outline=BRONZE_DK, width=12)
    dc.rectangle([152, 362, 232, 412], outline=BRONZE_HI, width=6)
    dc.rectangle([166, 372, 218, 402], fill=(18, 16, 20))
    dc.line([(180, 387), (230, 387)], fill=BRONZE_HI, width=5)
    dh.rectangle([148, 358, 236, 416], outline=255, width=12)
    draw_rivets_3d(dc, dh, [(x, 387) for x in range(28, 642, 48) if not (134 <= x <= 252)], r=4)

    # Espalda dorsal articulada (395..668, 0..354)
    dc.line([(464, 0), (506, 126), (490, 354)], fill=BRONZE_MD, width=8)
    dc.line([(610, 0), (568, 126), (584, 354)], fill=BRONZE_MD, width=8)
    dh.line([(464, 0), (506, 126), (490, 354)], fill=245, width=8)
    dh.line([(610, 0), (568, 126), (584, 354)], fill=245, width=8)
    for yb in (96, 152, 208, 264, 314):
        dc.line([(472, yb), (602, yb)], fill=(14, 16, 22), width=5)
        dc.line([(472, yb + 5), (602, yb + 5)], fill=CRIMSON_MD if yb == 208 else BRONZE_MD, width=3)
        dh.line([(472, yb), (602, yb)], fill=20, width=7)
        dh.line([(472, yb + 7), (602, yb + 7)], fill=235, width=4)
    dc.line([(532, 34), (532, 354)], fill=(10, 12, 16), width=8)
    dc.line([(538, 34), (538, 354)], fill=BRONZE_MD, width=3)
    dh.line([(532, 34), (532, 354)], fill=15, width=8)
    draw_rivets_3d(dc, dh, [(492, y) for y in (122, 178, 234, 290)] + [(582, y) for y in (122, 178, 234, 290)], r=4)
    # Tira vertical trasera con hebilla
    draw_stitched_strap(dc, dh, (698, 2), (698, 294), width=42)
    dc.rectangle([676, 98, 720, 148], outline=BRONZE_HI, width=5); dh.rectangle([676, 98, 720, 148], outline=255, width=6)
    draw_rivets_3d(dc, dh, [(698, y) for y in (28, 60, 178, 212, 246, 278)], r=4)

    # Hombrera escalonada en 3 capas (352..556, 424..618)
    for pad, col_f, col_o, hv in (
        (0, (30, 34, 44), BRONZE_MD, 195),
        (22, CRIMSON_DK, BRONZE_HI, 225),
        (46, (38, 42, 54), BRONZE_MD, 245),
    ):
        pts = [(354 + pad, 468 + pad * 0.4), (456, 424 + pad * 0.7), (556 - pad, 468 + pad * 0.4),
               (528 - pad * 0.7, 578 - pad * 0.7), (456, 616 - pad * 0.8), (384 + pad * 0.7, 578 - pad * 0.7)]
        dc.polygon(pts, fill=col_f, outline=col_o, width=6)
        dh.polygon(pts, fill=hv, outline=255, width=6)
    dc.polygon([(456, 468), (476, 514), (456, 560), (436, 514)], fill=CRIMSON_HI, outline=BRONZE_HI, width=3)
    draw_rivets_3d(dc, dh, [(376, 490), (536, 490), (402, 564), (510, 564), (456, 442)], r=4)

    # Bandas de acero y correas en la manga muscular + faldón delantero
    for ym in (648, 760, 882, 996):
        dc.rectangle([110, ym - 10, 468, ym + 10], fill=(38, 42, 52), outline=BRONZE_MD, width=3)
        dh.rectangle([110, ym - 10, 468, ym + 10], fill=235, outline=255, width=3)
    dc.line([(114, 822), (464, 822)], fill=CRIMSON_MD, width=6)
    draw_rivets_3d(dc, dh, [(x, 760) for x in range(145, 455, 62)] + [(x, 882) for x in range(145, 455, 62)], r=4)

    dc.rectangle([4, 734, 114, 1018], outline=BRONZE_MD, width=7); dh.rectangle([4, 734, 114, 1018], outline=250, width=7)
    dc.rectangle([14, 746, 104, 1006], outline=CRIMSON_MD, width=5)
    dc.line([(59, 756), (59, 1000)], fill=BRONZE_HI, width=4); dh.line([(59, 756), (59, 1000)], fill=245, width=5)
    draw_rivets_3d(dc, dh, [(24, y) for y in (770, 845, 920, 988)] + [(94, y) for y in (770, 845, 920, 988)], r=4)

    shaded = shade_with_heightmap(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=metal, normal_strength=11.5, ao_strength=0.64, spec_strength=0.52, edge_wear=0.38
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def paint_layer_glove() -> Image.Image:
    """Brazales articulados con doble correa/remaches + manos limpias con tendones y dedos marcados."""
    alb, hmap = make_steel_albedo(S, S, seed=62, dark=(26, 30, 42), hi=(94, 104, 126))
    metal = np.ones((S, S), dtype=np.float32)

    # Sombreado cilíndrico del brazal (x=0..192)
    yyb, xxb = np.meshgrid(np.arange(282), np.arange(190), indexing="ij")
    hmap[418:700, 0:190] = 0.25 + 0.52 * np.sin((yyb / 282.0) * math.pi) + 0.18 * hmap[418:700, 0:190]

    # Piel cálida natural con tendones, nudillos marcados y separación de dedos (x=190..365)
    yyh, xxh = np.meshgrid(np.arange(282), np.arange(175), indexing="ij")
    nh = fbm(282, 175, 73)
    c_hi = np.array([228, 178, 146], dtype=np.float32)
    c_md = np.array([186, 132, 102], dtype=np.float32)
    c_dk = np.array([124, 78, 60], dtype=np.float32)
    kn = np.exp(-(((xxh - 62) / 48.0) ** 2 + ((yyh - 140) / 88.0) ** 2))
    tendons = (
        np.exp(-((yyh - 62) / 6.0) ** 2) + np.exp(-((yyh - 110) / 6.0) ** 2)
        + np.exp(-((yyh - 160) / 6.0) ** 2) + np.exp(-((yyh - 208) / 6.0) ** 2)
    ) * np.clip(1.0 - xxh / 120.0, 0.0, 1.0)
    sh = np.clip(0.36 + 0.44 * kn + 0.18 * tendons + 0.16 * nh - 0.15 * (xxh / 175.0), 0, 1)
    skin = np.where(sh[:, :, None] > 0.46, c_md + (c_hi - c_md) * ((sh[:, :, None] - 0.46) / 0.54), c_dk + (c_md - c_dk) * (sh[:, :, None] / 0.46))
    fdiv = (
        np.exp(-((yyh - 86) / 3.8) ** 2) + np.exp(-((yyh - 134) / 3.8) ** 2)
        + np.exp(-((yyh - 184) / 3.8) ** 2) + np.exp(-((yyh - 230) / 3.8) ** 2)
    ) * np.clip((xxh - 46) / 30.0, 0.0, 1.0)
    skin *= (1.0 - 0.38 * np.clip(fdiv, 0, 1)[:, :, None])
    alb[418:700, 190:365] = skin
    hmap[418:700, 190:365] = np.clip(0.45 + 0.25 * kn + 0.22 * tendons - 0.30 * fdiv, 0, 1)
    metal[418:700, 190:365] = 0.0  # piel mate sin desgaste metálico!

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)
    dc.rectangle([2, 424, 186, 694], outline=BRONZE_MD, width=6); dh.rectangle([2, 424, 186, 694], outline=248, width=6)
    dc.rectangle([12, 434, 176, 684], outline=CRIMSON_MD, width=4)
    for yb in (476, 532, 588, 644):
        dc.line([(14, yb), (174, yb)], fill=(12, 12, 16), width=6)
        dc.line([(14, yb + 5), (174, yb + 5)], fill=BRONZE_HI, width=3)
        dh.line([(14, yb), (174, yb)], fill=20, width=7)
        dh.line([(14, yb + 7), (174, yb + 7)], fill=242, width=4)
    draw_stitched_strap(dc, dh, (54, 424), (54, 694), width=18)
    draw_stitched_strap(dc, dh, (132, 424), (132, 694), width=18)
    draw_rivets_3d(dc, dh, [(54, y) for y in (454, 504, 560, 616, 670)] + [(132, y) for y in (454, 504, 560, 616, 670)], r=4)
    # Muñequera reforzada y nudilleras metálicas finas en dorso de mano
    dc.rectangle([176, 420, 200, 698], fill=(38, 22, 22), outline=BRONZE_HI, width=3); dh.rectangle([176, 420, 200, 698], fill=240)
    for yk in (468, 518, 568, 618):
        dc.ellipse([212, yk - 7, 232, yk + 7], fill=(78, 84, 98), outline=BRONZE_MD, width=2)
        dh.ellipse([212, yk - 7, 232, yk + 7], fill=255)

    shaded = shade_with_heightmap(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=metal, normal_strength=10.0, ao_strength=0.58, spec_strength=0.48, edge_wear=0.35
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def paint_layer_pant() -> Image.Image:
    """Escarcelas remachadas + pantalón con pliegues profundos, musculatura de muslos, correas y rodilleras."""
    alb, hmap = make_leather_albedo(S, S, seed=85, dark=(20, 22, 30), hi=(66, 72, 90))
    metal = np.full((S, S), 0.25, dtype=np.float32)

    # Escarcelas superiores (580..725, 610..1024)
    ta, th = make_steel_albedo(145, 414, seed=81, dark=(28, 24, 30), hi=(76, 68, 76))
    alb[580:725, 610:1024] = ta; hmap[580:725, 610:1024] = 0.42 + 0.35 * th; metal[580:725, 610:1024] = 0.72

    # Pliegues profundos de tela + volumen muscular en muslos (725..1024, 610..1024)
    yyp, xxp = np.meshgrid(np.arange(299), np.arange(414), indexing="ij")
    folds = 0.30 * np.sin(xxp * 0.068 + yyp * 0.022) + 0.18 * np.cos(xxp * 0.14 - yyp * 0.038)
    quad = 0.44 * np.sin(((xxp % 207) / 207.0) * math.pi)
    alb[725:1024, 610:1024] = np.clip(alb[725:1024, 610:1024] * (0.86 + 0.42 * folds[:, :, None] + 0.34 * quad[:, :, None]), 0, 255)
    hmap[725:1024, 610:1024] = np.clip(0.32 + 0.36 * folds + 0.42 * quad, 0, 1)

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)
    dc.line([(610, 588), (1024, 588)], fill=BRONZE_MD, width=6); dh.line([(610, 588), (1024, 588)], fill=248, width=6)
    dc.line([(610, 718), (1024, 718)], fill=BRONZE_HI, width=7); dh.line([(610, 718), (1024, 718)], fill=252, width=7)
    dc.line([(610, 706), (1024, 706)], fill=CRIMSON_MD, width=5)
    for xv in range(692, 1000, 82):
        dc.line([(xv, 594), (xv, 712)], fill=(14, 14, 18), width=5); dh.line([(xv, 594), (xv, 712)], fill=20, width=6)
    draw_rivets_3d(dc, dh, [(x, 654) for x in range(650, 1005, 82)], r=5)
    # Correas de cuero en muslera + costuras carmesí/bronce
    draw_stitched_strap(dc, dh, (615, 818), (1020, 818), width=20)
    dc.line([(790, 725), (790, 1024)], fill=CRIMSON_MD, width=6)
    dc.line([(800, 725), (800, 1024)], fill=BRONZE_MD, width=3); dh.line([(800, 725), (800, 1024)], fill=235, width=4)
    dc.line([(925, 725), (925, 1024)], fill=(12, 14, 20), width=6); dh.line([(925, 725), (925, 1024)], fill=25, width=6)
    # Rodilleras de acero multicapa
    for bx in ([708, 934, 876, 1002], [888, 934, 1014, 1002]):
        dc.rounded_rectangle(bx, radius=16, fill=(56, 64, 80), outline=BRONZE_HI, width=5)
        dh.rounded_rectangle(bx, radius=16, fill=245, outline=255, width=5)
        dc.rounded_rectangle([bx[0] + 10, bx[1] + 10, bx[2] - 10, bx[3] - 10], radius=10, outline=CRIMSON_MD, width=3)

    shaded = shade_with_heightmap(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        metal_mask=metal, normal_strength=11.0, ao_strength=0.62, spec_strength=0.45, edge_wear=0.34
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def paint_layer_boot() -> Image.Image:
    """Grebas blindadas con cresta central brillante, 3 correas con hebillas 3D, puntera biselada y suela gruesa."""
    alb, hmap = make_steel_albedo(S, S, seed=94, dark=(20, 23, 32), hi=(84, 92, 112))
    yy, xx = np.meshgrid(np.arange(424), np.arange(260), indexing="ij")
    cyl = np.sin((xx / 260.0) * math.pi)
    ridge = np.exp(-((xx - 110) / 14.0) ** 2)
    hmap[600:1024, 420:680] = np.clip(0.18 + 0.56 * cyl + 0.28 * ridge, 0, 1)
    # Puntera iluminada legible sobre los adoquines oscuros
    yybt, xxbt = np.meshgrid(np.arange(116), np.arange(250), indexing="ij")
    toe_hi = 0.44 * np.exp(-(((xxbt - 158) / 62.0) ** 2 + ((yybt - 52) / 34.0) ** 2))
    alb[908:1024, 430:680] = np.clip(alb[908:1024, 430:680] * (0.94 + toe_hi[:, :, None] * 1.45), 0, 255)

    im_c = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    im_h = Image.fromarray(np.clip(hmap * 255, 0, 255).astype(np.uint8), mode="L")
    dc, dh = ImageDraw.Draw(im_c), ImageDraw.Draw(im_h)
    dc.rectangle([416, 602, 620, 624], fill=BRONZE_DK); dh.rectangle([416, 602, 620, 624], fill=240)
    dc.line([(416, 604), (620, 604)], fill=BRONZE_HI, width=4)
    dc.line([(416, 624), (620, 624)], fill=BRONZE_MD, width=4)
    dc.rectangle([416, 626, 620, 646], fill=CRIMSON_DK); dh.rectangle([416, 626, 620, 646], fill=185)
    for yb in (728, 814, 896):
        draw_stitched_strap(dc, dh, (438, yb + 12), (624, yb + 12), width=22)
        dc.rectangle([502, yb - 2, 544, yb + 26], fill=BRONZE_MD, outline=BRONZE_HI, width=3)
        dh.rectangle([502, yb - 2, 544, yb + 26], fill=255)
    # Cresta vertical de la espinillera
    dc.line([(526, 646), (526, 945)], fill=(186, 198, 222), width=5); dh.line([(526, 646), (526, 945)], fill=255, width=7)
    dc.line([(533, 646), (533, 945)], fill=(16, 18, 26), width=4); dh.line([(533, 646), (533, 945)], fill=35, width=4)
    # Puntera biselada de acero y suela estriada gruesa
    dc.polygon([(558, 924), (674, 960), (678, 1004), (558, 1004)], fill=(96, 106, 128), outline=BRONZE_HI, width=5)
    dh.polygon([(558, 924), (674, 960), (678, 1004), (558, 1004)], fill=248, outline=255, width=5)
    dc.line([(574, 946), (664, 974)], fill=(224, 232, 246), width=4)
    dc.rectangle([438, 1002, 678, 1023], fill=(14, 14, 18), outline=BRONZE_MD, width=2)
    for tx in range(446, 674, 18):
        dc.line([(tx, 1008), (tx, 1022)], fill=(48, 44, 48), width=3)

    shaded = shade_with_heightmap(
        np.asarray(im_c, dtype=np.float32),
        np.asarray(im_h, dtype=np.float32) / 255.0,
        normal_strength=12.0, ao_strength=0.62, spec_strength=0.58, edge_wear=0.42
    )
    return Image.fromarray(shaded.astype(np.uint8), mode="RGB")


def build_shadow_knight_texture() -> Image.Image:
    slot_map = np.load(UV_MAPS_NPZ)["slot"]
    out, _ = make_steel_albedo(S, S, seed=1, dark=(18, 20, 26), hi=(38, 42, 52))
    layers = [
        (0, paint_layer_helm()),
        (1, paint_layer_armor()),
        (2, paint_layer_pant()),
        (3, paint_layer_glove()),
        (4, paint_layer_boot()),
    ]
    for si, lay_im in layers:
        m_dil = dilate_bool(slot_map == si, iters=6)
        la = np.asarray(lay_im, dtype=np.float32)
        out[m_dil] = la[m_dil]
    for si, lay_im in layers:
        m_exact = dilate_bool(slot_map == si, iters=1)
        la = np.asarray(lay_im, dtype=np.float32)
        out[m_exact] = la[m_exact]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def write_ozj(im: Image.Image, dst: Path, quality: int = 95):
    bio = io.BytesIO()
    im.convert("RGB").save(bio, format="JPEG", quality=quality, optimize=True)
    jpg = bio.getvalue()
    dst.write_bytes(jpg[:24] + jpg)
    chk = Image.open(io.BytesIO(dst.read_bytes()[24:]))
    assert chk.size == im.size
    print(f"[OZJ] {dst.name} ({dst.stat().st_size // 1024} KB, size={chk.size}, 24B hdr OK)", flush=True)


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
        off = 52; vw = []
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
        (16, 12, "FRENTE (HQ V3 PBR + Action 1)"), (416, 12, "PERFIL (HQ V3 PBR + Action 1)"), (816, 12, "ESPALDA (HQ V3 PBR + Action 1)"),
        (16, 532, "ZOOM ROSTRO / CABELLO"), (416, 532, "ZOOM TORSO / MANOS"), (816, 532, "ZOOM PANTALON / BOTAS / PIES"),
    ):
        dr.text((lx, ly), txt, fill=(238, 204, 132))
    im.save(out_png)
    print(f"[PREVAL] {out_png} ({out_png.stat().st_size // 1024} KB)", flush=True)


def main():
    tex = build_shadow_knight_texture()
    out_png = OUT_DIR / "dripus_sk_hq_1024.png"
    tex.save(out_png)
    write_ozj(tex, DEST_OZJ, quality=95)
    render_prevalidation(tex, OUT_DIR / "prevalidacion_sk_repintado.png")


if __name__ == "__main__":
    main()
