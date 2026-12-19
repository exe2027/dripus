#!/usr/bin/env python3
"""DRIPUS arte final mapas frente B: Cumbres Heladas (map2/World3),
Ciudad Sumergida (map7/World8), Selva Oscura (map33/World34).

Solo datos, sin abrir cliente, sin tocar otros World ni Look.json.
- Repinta capa1/2 por zonas de diseno (aldeas sin blob de adoquin: nieve/selva
  dominante con sendero de piedra/tierra; Sumergida ciudad teal irregular con
  algas/coral/arena, sin grilla; templo Selva piedra con musgo).
- Texturas de tile pintadas multicapa 512x512 (periodicas) por slot.
- Lightmaps por bioma con charcos calidos/brillos donde van faroles/antorchas.
- Objetos: poda de tipos fuera de contexto identificados por nombre interno
  BMD (Object<N>.bmd, tipo t = Object{t+1}.bmd) y anade contexto seguro
  (pinos/rocas/faroles, coral/columnas, arboles/plantas/luces) sin bloquear
  NPC/portales/spawns (radios de exclusion de spawns.json).
- Minimapas en tono de bioma desde la capa1 nueva.
Respaldo previo en mapas-8/respaldo-antes-arte-final/b/ (solo primera vez).
Idempotente: todo se deriva del diseno (generar_mapas) + reglas estables por
tipo/posicion; una segunda corrida no cambia los archivos.
Aplica a ambas copias de Data (integrar_mapas.DATA_COPIES).
Correccion tras captura cliente real (18-dic): anillos de contexto en las
vistas de captura (aldea Cumbres 128,218; ciudad Sumergida 140,152 y coral
128,210; templo Selva 200,78), sendero/nieve y teal aclarados sin craquelado,
verde Selva oscurecido, bordes capa2 suavizados, columnas t20 gigantes de
Sumergida reducidas, Toran/muro/arboles que tapaban el templo podados.
Tile*.OZJ se escriben a 256x256 (512 satura el cliente).
"""
import hashlib, io, json, math, os, shutil, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.environ.get("DRIPUS_MAPAS", os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","mapas-8")))
from integrar_mapas import (DATA_COPIES, MAPAS, SLOT_FILES, bux, map_decrypt,
                            map_encrypt, ozj_bytes, pfbm, pnoise, read_obj,
                            voronoi, write_obj)
import generar_mapas as gen

S, T = 256, 512
Y, X = np.mgrid[0:S, 0:S].astype(np.float64)
BACKUP = os.path.join(MAPAS, "respaldo-antes-arte-final", "b")
PREVIEW_DIR = os.path.join(MAPAS, "capturas-arte-final")

# ------------------------------------------------------------------ util
def mix(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None] if np.ndim(t) else t
    return np.array(c1, float) * (1 - t) + np.array(c2, float) * t

def over(img, color, alpha):
    return mix(img, np.array(color, float), np.clip(alpha, 0, 1))

def base(seed, dark, light, contrast=1.7):
    n = pfbm(seed, (4, 8, 16, 32, 64), T)
    n2 = pfbm(seed + 500, (32, 64, 128), T)
    img = mix(dark, light, (n - 0.25) * contrast)
    return img * (0.9 + 0.2 * n2)[..., None], n, n2

def speckle(img, seed, color, count, rmin=1, rmax=3, alpha=0.5):
    """Puntos periodicos (con wrap) sobre la textura."""
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    col = tuple(color) + (int(alpha * 255),)
    for _ in range(count):
        x, y = rng.random(2) * T
        r = rng.uniform(rmin, rmax)
        for dx in (-T, 0, T):
            for dy in (-T, 0, T):
                dr.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=col)
    ov = np.asarray(ov).astype(float)
    return mix(img, ov[..., :3], ov[..., 3] / 255.0)

def strokes(img, seed, colors, count, length, width=2, alpha=0.55, curve=0.35):
    """Trazos cortos (hierba, agujas de pino, algas) periodicos."""
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for _ in range(count):
        x, y = rng.random(2) * T
        ang = rng.uniform(0, 2 * math.pi)
        ln = rng.uniform(length * 0.5, length)
        bend = rng.uniform(-curve, curve)
        pts = [(x + math.cos(ang + bend * s) * ln * s,
                y + math.sin(ang + bend * s) * ln * s) for s in (0, 0.5, 1.0)]
        col = tuple(colors[rng.integers(len(colors))]) + (int(alpha * 255),)
        for dx in (-T, 0, T):
            for dy in (-T, 0, T):
                dr.line([(px + dx, py + dy) for px, py in pts], fill=col, width=width)
    ov = np.asarray(ov).astype(float)
    return mix(img, ov[..., :3], ov[..., 3] / 255.0)

def leaves(img, seed, colors, count, size=26, alpha=0.85):
    """Hojas elipticas rotadas en capas (selva), periodicas."""
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for _ in range(count):
        x, y = rng.random(2) * T
        ln = rng.uniform(size * 0.6, size * 1.5)
        wd = ln * rng.uniform(0.32, 0.5)
        ang = rng.uniform(0, 2 * math.pi)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for s in np.linspace(0, 2 * math.pi, 10):
            ex, ey = math.cos(s) * ln / 2, math.sin(s) * wd / 2
            pts.append((x + ex * ca - ey * sa, y + ex * sa + ey * ca))
        col = tuple(colors[rng.integers(len(colors))]) + (int(alpha * 255),)
        for dx in (-T, 0, T):
            for dy in (-T, 0, T):
                dr.polygon([(px + dx, py + dy) for px, py in pts], fill=col)
        # nervio central
        tip = (x + ca * ln / 2, y + sa * ln / 2)
        tail = (x - ca * ln / 2, y - sa * ln / 2)
        dark = tuple(int(c * 0.55) for c in col[:3]) + (int(alpha * 200),)
        for dx in (-T, 0, T):
            for dy in (-T, 0, T):
                dr.line([(tail[0] + dx, tail[1] + dy), (tip[0] + dx, tip[1] + dy)],
                        fill=dark, width=2)
    ov = np.asarray(ov).astype(float)
    return mix(img, ov[..., :3], ov[..., 3] / 255.0)

def cracks(img, seed, color, count=26, alpha=0.5, width=2):
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    col = tuple(color) + (int(alpha * 255),)
    for _ in range(count):
        x, y = rng.random(2) * T
        ang = rng.uniform(0, 2 * math.pi)
        pts = [(x, y)]
        for _ in range(rng.integers(4, 9)):
            ang += rng.uniform(-0.7, 0.7)
            step = rng.uniform(14, 42)
            x, y = x + math.cos(ang) * step, y + math.sin(ang) * step
            pts.append((x, y))
        for dx in (-T, 0, T):
            for dy in (-T, 0, T):
                dr.line([(px + dx, py + dy) for px, py in pts], fill=col, width=width)
    ov = np.asarray(ov).astype(float)
    return mix(img, ov[..., :3], ov[..., 3] / 255.0)

def flagstones(seed, dark, light, joint, cells=6, joint_w=7.0, cover=None,
               cover_color=None, cover_alpha=0.75, crack_count=16,
               crack_alpha=0.4):
    """Losas irregulares grandes (Voronoi), juntas anchas del color dado,
    desgaste y cobertura parcial (nieve/arena/musgo) rompiendo la grilla."""
    edge, tone = voronoi(seed, cells, T)
    n = pfbm(seed + 7, (8, 16, 32, 64), T)
    n2 = pfbm(seed + 500, (32, 64, 128), T)
    img = mix(dark, light, 0.15 + tone * 0.6 + (n - 0.5) * 0.55)
    img *= (0.88 + 0.24 * n2)[..., None]
    # borde claro de desgaste en cada losa
    img = over(img, np.array(light) * 1.12, np.clip(1 - np.abs(edge - joint_w) / 5, 0, 1) * 0.35)
    # juntas
    img = over(img, joint, np.clip(1 - edge / joint_w, 0, 1) ** 1.4)
    img = cracks(img, seed + 21, tuple(int(c * 0.5) for c in dark),
                 crack_count, crack_alpha, 2)
    if cover is not None:
        m = np.clip((pfbm(seed + 33, (4, 8, 16), T) - cover) * 3.2, 0, 1) * cover_alpha
        img = over(img, cover_color, m)
        img = speckle(img, seed + 34, cover_color, 500, 2, 7, 0.35)
    return img

def rock_tex(seed, dark, light, cap_color=None, cap=0.62):
    ridge = 1 - np.abs(2 * pfbm(seed + 31, (4, 8, 16, 32), T) - 1)
    n2 = pfbm(seed + 500, (32, 64, 128), T)
    img = mix(dark, light, ridge ** 1.5)
    img *= (0.82 + 0.36 * n2)[..., None]
    img = cracks(img, seed + 41, tuple(int(c * 0.45) for c in dark), 22, 0.5, 2)
    if cap_color is not None:
        m = np.clip((pfbm(seed + 43, (4, 8, 16), T) - cap) * 3.0, 0, 1) * 0.85
        img = over(img, cap_color, m)
    return img

def planks(seed, dark, light, moss=None):
    yy = np.mgrid[0:T, 0:T][0].astype(float)
    n = pfbm(seed, (4, 8, 16, 32), T)
    grain = 0.5 + 0.5 * np.sin(yy * 0.55 + n * 22)
    img = mix(dark, light, 0.25 + grain * 0.55 + (n - 0.5) * 0.4)
    joint = np.clip(1 - np.minimum(yy % 64, 64 - yy % 64) / 3.0, 0, 1)
    img = over(img, np.array(dark) * 0.45, joint * 0.9)
    # extremos de tabla desfasados
    xx = np.mgrid[0:T, 0:T][1].astype(float)
    ends = np.clip(1 - np.minimum((xx + (yy // 64) * 173) % 256,
                                  256 - (xx + (yy // 64) * 173) % 256) / 3.0, 0, 1)
    img = over(img, np.array(dark) * 0.5, ends * 0.8)
    if moss is not None:
        m = np.clip((pfbm(seed + 9, (8, 16, 32), T) - 0.55) * 2.6, 0, 1) * 0.6
        img = over(img, moss, m)
    return img

def finish_tex(img):
    return np.clip(img, 0, 255).astype(np.uint8)

# ------------------------------------------------------------- texturas
def tex_cumbres(slot, seed):
    if slot in (0, 9):  # nieve con brillo, sombras azules, huellas
        img, n, n2 = base(seed, (206, 224, 243), (249, 252, 255), 1.5)
        img = over(img, (178, 202, 233), np.clip((0.42 - n) * 1.6, 0, 0.38))
        img = speckle(img, seed + 1, (255, 255, 255), 2600, 0.7, 1.8, 0.8)
        img = speckle(img, seed + 2, (150, 182, 224), 500, 3, 9, 0.25)
        img = strokes(img, seed + 16, [(255, 255, 255), (214, 232, 250),
                                       (190, 212, 240)], 2400, 30, 3, 0.35)
        # huellas: pares de elipses azuladas en diagonal
        rng = np.random.default_rng(seed + 3)
        ov = Image.new("RGBA", (T, T), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        for k in range(26):
            x = (k * 37 + rng.uniform(-6, 6)) % T
            y = (k * 53 + rng.uniform(-6, 6)) % T
            side = 9 if k % 2 else -9
            for dx in (-T, 0, T):
                for dy in (-T, 0, T):
                    dr.ellipse([x + side + dx - 6, y + dy - 11, x + side + dx + 6, y + dy + 11],
                               fill=(140, 172, 218, 90))
        ov = np.asarray(ov).astype(float)
        img = mix(img, ov[..., :3], ov[..., 3] / 255.0)
        return finish_tex(img)
    if slot == 1:  # nieve en sombra / pisada
        img, n, n2 = base(seed, (188, 210, 236), (240, 248, 254), 1.6)
        img = over(img, (150, 180, 220), np.clip((0.4 - n) * 1.8, 0, 0.42))
        img = speckle(img, seed + 1, (255, 255, 255), 1500, 0.7, 1.6, 0.7)
        img = speckle(img, seed + 2, (140, 170, 214), 700, 4, 11, 0.3)
        return finish_tex(img)
    if slot == 2:  # hielo con grietas y burbujas
        img, n, n2 = base(seed, (74, 142, 196), (176, 224, 248), 1.6)
        ridge = 1 - np.abs(2 * pfbm(seed + 41, (8, 16, 32), T) - 1)
        img = over(img, (242, 252, 255), np.clip((ridge - 0.9) * 9, 0, 0.9))
        img = over(img, (52, 110, 168), np.clip((ridge - 0.965) * 22, 0, 0.8))
        img = cracks(img, seed + 5, (240, 250, 255), 30, 0.65, 2)
        img = speckle(img, seed + 6, (230, 246, 255), 900, 1, 3.5, 0.5)
        img = over(img, (244, 250, 255),
                   np.clip((pfbm(seed + 7, (4, 8), T) - 0.6) * 3.4, 0, 1) * 0.75)
        return finish_tex(img)
    if slot == 3:  # sendero: losas grandes gris-azul, juntas de nieve
        img = flagstones(seed, (122, 132, 146), (184, 192, 202), (238, 246, 254),
                         cells=5, joint_w=7, cover=0.52, cover_color=(244, 250, 255),
                         cover_alpha=0.62, crack_count=6, crack_alpha=0.22)
        img = speckle(img, seed + 8, (255, 255, 255), 900, 1, 3, 0.6)
        return finish_tex(img)
    if slot in (4, 10):
        return finish_tex(rock_tex(seed, (104, 116, 132), (172, 182, 196),
                                   cap_color=(238, 246, 255), cap=0.58))
    if slot == 5:  # agua de grieta con témpanos
        img, n, n2 = base(seed, (10, 52, 96), (40, 110, 160), 1.6)
        img = over(img, (220, 240, 252),
                   np.clip((pfbm(seed + 9, (8, 16), T) - 0.68) * 3.6, 0, 1) * 0.85)
        img = speckle(img, seed + 10, (180, 224, 248), 600, 1, 3, 0.5)
        return finish_tex(img)
    if slot == 6:
        img = planks(seed, (92, 76, 58), (150, 128, 98))
        img = over(img, (240, 248, 255),
                   np.clip((pfbm(seed + 11, (4, 8, 16), T) - 0.62) * 3, 0, 1) * 0.5)
        return finish_tex(img)
    if slot == 8:  # suelo de pinar nevado: agujas y piñas sobre nieve
        img, n, n2 = base(seed, (200, 220, 240), (248, 252, 255), 1.5)
        img = over(img, (52, 84, 66), np.clip((pfbm(seed + 12, (8, 16, 32), T) - 0.58) * 2.8, 0, 1) * 0.75)
        img = strokes(img, seed + 13, [(38, 66, 50), (64, 96, 70), (90, 70, 44)],
                      2600, 16, 2, 0.6)
        img = speckle(img, seed + 14, (96, 66, 40), 260, 2.5, 5, 0.8)
        img = speckle(img, seed + 15, (255, 255, 255), 1200, 0.7, 1.6, 0.7)
        return finish_tex(img)
    if slot == 12:
        img = flagstones(seed, (78, 86, 102), (132, 140, 156), (52, 58, 72),
                         cells=5, joint_w=6, cover=0.6, cover_color=(232, 242, 252),
                         cover_alpha=0.5, crack_count=8, crack_alpha=0.25)
        return finish_tex(img)
    return finish_tex(rock_tex(seed, (88, 98, 114), (150, 160, 176),
                               cap_color=(232, 242, 252), cap=0.64))

def caustics(img, seed, strength=0.35):
    edge, _ = voronoi(seed, 9, T)
    web = np.exp(-((edge - 3.0) / 2.2) ** 2)
    return over(img, (170, 236, 232), web * strength)

def tex_sumergida(slot, seed):
    if slot == 0:  # fondo marino: arena teal, algas, conchas, cáusticas
        img, n, n2 = base(seed, (40, 132, 136), (112, 196, 182), 1.6)
        yy, xx = np.mgrid[0:T, 0:T].astype(float)
        ripple = 0.5 + 0.5 * np.sin(xx * 0.11 + yy * 0.05 + n * 12)
        img = over(img, (178, 220, 196), ripple * 0.22)
        img = over(img, (30, 110, 74), np.clip((pfbm(seed + 3, (8, 16, 32), T) - 0.6) * 2.8, 0, 1) * 0.65)
        img = strokes(img, seed + 4, [(34, 128, 82), (58, 156, 96)], 1500, 22, 2, 0.5)
        img = speckle(img, seed + 5, (238, 220, 196), 420, 1.5, 4, 0.75)
        img = speckle(img, seed + 6, (232, 150, 140), 200, 1.5, 4, 0.7)
        return finish_tex(caustics(img, seed + 7, 0.3))
    if slot == 1:
        img, n, n2 = base(seed, (24, 92, 124), (64, 148, 160), 1.6)
        img = over(img, (18, 84, 66), np.clip((pfbm(seed + 3, (8, 16), T) - 0.62) * 2.8, 0, 1) * 0.6)
        img = speckle(img, seed + 5, (200, 220, 210), 260, 1.5, 3.5, 0.5)
        return finish_tex(caustics(img, seed + 7, 0.18))
    if slot == 2:  # ciudad teal irregular: losas + algas + arena + coral
        img = flagstones(seed, (78, 144, 146), (156, 202, 188), (56, 116, 112),
                         cells=5, joint_w=6, cover=0.54, cover_color=(196, 212, 182),
                         cover_alpha=0.55, crack_count=6, crack_alpha=0.2)
        img = over(img, (36, 122, 84), np.clip((pfbm(seed + 13, (8, 16, 32), T) - 0.6) * 2.8, 0, 1) * 0.55)
        img = speckle(img, seed + 14, (240, 150, 138), 380, 2, 6, 0.75)
        img = speckle(img, seed + 15, (246, 186, 120), 220, 1.5, 4, 0.7)
        img = speckle(img, seed + 16, (226, 232, 220), 500, 1, 3, 0.6)
        return finish_tex(caustics(img, seed + 17, 0.3))
    if slot in (3, 10):  # ruinas: losas rotas, más musgo/alga y arena
        img = flagstones(seed, (70, 128, 132), (142, 184, 172), (48, 104, 102),
                         cells=5, joint_w=8, cover=0.5, cover_color=(186, 204, 176),
                         cover_alpha=0.6, crack_count=8, crack_alpha=0.25)
        img = over(img, (30, 110, 76), np.clip((pfbm(seed + 13, (8, 16, 32), T) - 0.56) * 2.8, 0, 1) * 0.65)
        img = cracks(img, seed + 18, (30, 84, 86), 12, 0.3, 2)
        img = speckle(img, seed + 14, (238, 146, 134), 300, 2, 6, 0.7)
        return finish_tex(caustics(img, seed + 17, 0.16))
    if slot == 4:  # coral sobre roca teal
        img, n, n2 = base(seed, (56, 124, 128), (118, 176, 164), 1.6)
        img = over(img, (150, 120, 110), np.clip((n - 0.55) * 2.4, 0, 0.6))
        rng = np.random.default_rng(seed + 20)
        ov = Image.new("RGBA", (T, T), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        cols = [(244, 138, 140), (248, 170, 120), (238, 116, 150), (252, 200, 150)]
        def branch(x, y, ang, ln, w, depth):
            x2, y2 = x + math.cos(ang) * ln, y + math.sin(ang) * ln
            col = cols[rng.integers(len(cols))] + (235,)
            for dx in (-T, 0, T):
                for dy in (-T, 0, T):
                    dr.line([(x + dx, y + dy), (x2 + dx, y2 + dy)], fill=col, width=w)
                    dr.ellipse([x2 + dx - w, y2 + dy - w, x2 + dx + w, y2 + dy + w], fill=col)
            if depth > 0:
                branch(x2, y2, ang + rng.uniform(-0.9, -0.3), ln * 0.72, max(2, w - 2), depth - 1)
                branch(x2, y2, ang + rng.uniform(0.3, 0.9), ln * 0.72, max(2, w - 2), depth - 1)
        for _ in range(46):
            x, y = rng.random(2) * T
            branch(x, y, rng.uniform(0, 2 * math.pi), rng.uniform(26, 44), 7, 3)
        ov = np.asarray(ov).astype(float)
        img = mix(img, ov[..., :3], ov[..., 3] / 255.0)
        img = speckle(img, seed + 21, (255, 226, 190), 500, 1, 3, 0.7)
        return finish_tex(caustics(img, seed + 22, 0.2))
    if slot == 5:  # agua profunda
        img, n, n2 = base(seed, (4, 26, 56), (16, 62, 102), 1.6)
        img = speckle(img, seed + 23, (160, 220, 230), 700, 0.7, 1.8, 0.55)
        return finish_tex(caustics(img, seed + 24, 0.12))
    if slot == 6:
        img = planks(seed, (70, 74, 58), (118, 122, 94), moss=(40, 116, 80))
        return finish_tex(caustics(img, seed + 25, 0.15))
    if slot == 9:  # arena sumergida
        img, n, n2 = base(seed, (152, 192, 172), (216, 232, 204), 1.4)
        yy, xx = np.mgrid[0:T, 0:T].astype(float)
        ripple = 0.5 + 0.5 * np.sin(xx * 0.13 + yy * 0.04 + n * 10)
        img = over(img, (226, 238, 210), ripple * 0.3)
        img = speckle(img, seed + 26, (244, 226, 200), 600, 1.5, 4, 0.8)
        img = speckle(img, seed + 27, (238, 160, 146), 240, 1.5, 4, 0.7)
        img = strokes(img, seed + 28, [(44, 132, 88)], 700, 20, 2, 0.45)
        return finish_tex(caustics(img, seed + 29, 0.32))
    if slot == 12:
        img = flagstones(seed, (52, 92, 104), (104, 144, 148), (36, 72, 80),
                         cells=5, joint_w=7, cover=0.58, cover_color=(72, 146, 110),
                         cover_alpha=0.55, crack_count=8, crack_alpha=0.25)
        return finish_tex(img)
    img = rock_tex(seed, (62, 112, 120), (128, 168, 160), cap_color=(72, 150, 110), cap=0.6)
    img = speckle(img, seed + 30, (240, 152, 140), 240, 2, 5, 0.65)
    return finish_tex(caustics(img, seed + 31, 0.18))

def tex_selva(slot, seed):
    greens = [(26, 74, 36), (40, 100, 44), (58, 122, 52), (22, 62, 32), (76, 138, 62)]
    if slot == 0:  # selva: capas de hojas sobre tierra oscura
        img, n, n2 = base(seed, (20, 44, 26), (40, 78, 38), 1.6)
        img = leaves(img, seed + 1, greens, 900, 30, 0.8)
        img = leaves(img, seed + 2, [(66, 126, 58), (86, 148, 70)], 200, 22, 0.75)
        img = speckle(img, seed + 3, (170, 200, 130), 500, 1, 3, 0.3)
        return finish_tex(img)
    if slot == 1:  # selva oscura húmeda
        img, n, n2 = base(seed, (14, 36, 22), (30, 64, 34), 1.6)
        img = leaves(img, seed + 1, [(20, 60, 30), (32, 82, 38), (44, 98, 46)], 850, 30, 0.85)
        img = over(img, (70, 130, 70), np.clip((pfbm(seed + 4, (8, 16), T) - 0.64) * 3, 0, 1) * 0.45)
        img = speckle(img, seed + 5, (210, 240, 200), 420, 0.7, 1.8, 0.5)
        return finish_tex(img)
    if slot == 2:  # claro de hierba
        img, n, n2 = base(seed, (32, 76, 34), (64, 112, 50), 1.55)
        img = strokes(img, seed + 6, [(54, 116, 48), (76, 142, 62), (38, 90, 40)],
                      4200, 20, 2, 0.65)
        img = leaves(img, seed + 7, greens, 180, 24, 0.6)
        img = speckle(img, seed + 8, (250, 240, 170), 90, 1.5, 3.5, 0.85)
        img = speckle(img, seed + 9, (244, 170, 190), 60, 1.5, 3.5, 0.85)
        return finish_tex(img)
    if slot == 3:  # sendero de tierra húmeda con raíces y hojarasca
        img, n, n2 = base(seed, (84, 64, 42), (146, 118, 82), 1.6)
        img = over(img, (58, 44, 30), np.clip((0.42 - n) * 1.8, 0, 0.6))
        img = over(img, (92, 116, 110), np.clip((pfbm(seed + 10, (8, 16), T) - 0.68) * 3.4, 0, 1) * 0.55)
        img = cracks(img, seed + 11, (52, 38, 24), 20, 0.6, 4)
        img = leaves(img, seed + 12, [(120, 96, 48), (96, 120, 52), (140, 110, 60)], 320, 24, 0.7)
        img = speckle(img, seed + 13, (168, 158, 140), 500, 2, 6, 0.7)
        img = strokes(img, seed + 14, [(62, 118, 56)], 900, 18, 2, 0.5)
        return finish_tex(img)
    if slot == 4:  # suelo de aldea: tierra apisonada + piedras planas + musgo
        img = flagstones(seed, (82, 72, 54), (128, 116, 90), (54, 72, 44),
                         cells=5, joint_w=8, cover=0.56, cover_color=(60, 104, 52),
                         cover_alpha=0.5, crack_count=8, crack_alpha=0.25)
        img = leaves(img, seed + 15, [(110, 140, 66), (88, 118, 54)], 200, 22, 0.55)
        return finish_tex(img)
    if slot == 5:  # río oscuro con hojas flotando
        img, n, n2 = base(seed, (16, 62, 76), (44, 116, 122), 1.6)
        yy, xx = np.mgrid[0:T, 0:T].astype(float)
        wave = 0.5 + 0.5 * np.sin(xx * 0.16 + yy * 0.07 + n * 14)
        img = over(img, (150, 210, 204), np.clip((wave - 0.72) * 2.6, 0, 0.5))
        img = leaves(img, seed + 16, [(70, 130, 66), (96, 150, 74)], 120, 20, 0.8)
        img = speckle(img, seed + 17, (230, 246, 240), 500, 0.7, 2, 0.55)
        return finish_tex(img)
    if slot == 6:
        return finish_tex(planks(seed, (88, 68, 44), (142, 114, 76), moss=(58, 116, 58)))
    if slot in (7, 10):  # templo: piedra grande con musgo, sin grilla
        img = flagstones(seed, (74, 80, 66), (124, 128, 106), (38, 64, 38),
                         cells=5, joint_w=8, cover=0.52, cover_color=(54, 100, 50),
                         cover_alpha=0.65, crack_count=8, crack_alpha=0.3)
        img = over(img, (52, 88, 52), np.clip((pfbm(seed + 18, (8, 16, 32), T) - 0.56) * 2.8, 0, 1) * 0.6)
        img = leaves(img, seed + 19, [(92, 138, 64), (120, 110, 58)], 260, 24, 0.65)
        img = cracks(img, seed + 20, (40, 48, 36), 14, 0.35, 2)
        return finish_tex(img)
    if slot == 8:  # pantano
        img, n, n2 = base(seed, (36, 62, 38), (72, 104, 60), 1.6)
        img = over(img, (36, 66, 62), np.clip((pfbm(seed + 21, (8, 16), T) - 0.58) * 2.8, 0, 1) * 0.65)
        img = over(img, (120, 160, 92), np.clip((pfbm(seed + 22, (16, 32), T) - 0.66) * 3.2, 0, 1) * 0.5)
        img = strokes(img, seed + 23, [(76, 138, 72), (104, 164, 88)], 2200, 26, 2, 0.6)
        img = speckle(img, seed + 24, (220, 240, 200), 300, 0.7, 2, 0.45)
        return finish_tex(img)
    if slot == 12:
        img = flagstones(seed, (36, 44, 38), (76, 88, 74), (22, 34, 24),
                         cells=5, joint_w=7, cover=0.58, cover_color=(58, 108, 54),
                         cover_alpha=0.6)
        return finish_tex(img)
    img = rock_tex(seed, (66, 76, 62), (128, 138, 116), cap_color=(70, 122, 60), cap=0.58)
    img = leaves(img, seed + 25, greens, 140, 22, 0.55)
    return finish_tex(img)

TEX_FN = {3: tex_cumbres, 8: tex_sumergida, 34: tex_selva}

# ------------------------------------------------------- repintado capa1
def seg(x1, y1, x2, y2):
    return gen.seg_dist(x1, y1, x2, y2)

def repaint_cumbres(layer1):
    n = pfbm(2102, (8, 16, 32))
    n2 = pfbm(2202, (16, 32, 64))
    village = gen.blob(128, 228, 26, 0, 0.08)
    m = village < 1.0
    # nieve dominante, sombra y pinar en bordes
    layer1[m] = 0
    layer1[m & (n > 0.58)] = 1
    layer1[m & (village > 0.72) & (n2 > 0.6)] = 8
    # sendero de piedra solo: portal sur -> centro -> salida norte (valle),
    # ramales a NPC y salida oeste hacia portal Sumergida
    path = np.minimum(np.minimum(seg(128, 252, 128, 228), seg(128, 228, 127, 200)),
                      np.minimum(seg(120, 224, 138, 224), seg(128, 234, 96, 238)))
    path = np.minimum(path, seg(96, 238, 24, 236))
    layer1[path < 2.6] = 1                  # nieve pisada en todo el sendero
    layer1[(path < 1.25) & (village < 1.12)] = 3   # piedra solo en la aldea
    for cx, cy in [(120, 224), (138, 224), (128, 228)]:
        layer1[gen.dist(cx, cy) < 2.4] = 3  # plataformas NPC/centro
    return {"aldea_tiles": int(m.sum()),
            "sendero_piedra": int(((path < 1.25) & (village < 1.12)).sum())}

def repaint_sumergida(layer1):
    n = pfbm(2107, (8, 16, 32))
    n2 = pfbm(2207, (16, 32, 64))
    city = gen.blob(140, 150, 52, 8, 0.12)
    m = city < 1.0
    layer1[m] = 2
    layer1[m & (n > 0.58)] = 0              # fondo/algas entre losas
    layer1[m & (n2 > 0.66)] = 9             # bancos de arena
    layer1[m & (n2 > 0.78)] = 4             # coral invadiendo la ciudad
    layer1[m & (n < 0.34)] = 3              # losas de ruina dispersas
    # avenidas de ruina (antes grilla): solo donde el ruido no las rompe
    ruins = (np.abs((X - 140) % 26) < 3) | (np.abs((Y - 150) % 26) < 3)
    layer1[m & ruins & (n2 > 0.38)] = 3
    layer1[m & ruins & (n > 0.7)] = 9
    # cruz central y plaza: piedra teal con coral en anillo
    cross = (np.abs(X - 140) < 4.5) | (np.abs(Y - 150) < 4.5)
    layer1[m & cross] = 3
    layer1[m & cross & (n > 0.68)] = 9
    plaza = gen.dist(140, 150)
    layer1[plaza < 13] = 2
    layer1[(plaza >= 12) & (plaza < 17) & (n2 > 0.52)] = 4
    layer1[(plaza < 13) & (n > 0.74)] = 9
    # templo este: suelo de ruina irregular
    temple = gen.dist(215, 150) + (n - 0.5) * 7   # borde irregular, no circulo
    layer1[temple < 13] = 3
    layer1[(temple < 13) & (n > 0.6)] = 9
    layer1[(temple < 13) & (n2 > 0.72)] = 4
    layer1[(temple >= 13) & (temple < 16) & (n2 > 0.6)] = 4
    # plataformas NPC
    for cx, cy in [(128, 210), (150, 140)]:
        layer1[gen.dist(cx, cy) < 3.4] = 3
    return {"ciudad_tiles": int(m.sum())}

def repaint_selva(layer1):
    n = pfbm(2133, (8, 16, 32))
    n2 = pfbm(2233, (16, 32, 64))
    village = gen.blob(48, 128, 22, 0, 0.08)
    m = village < 1.0
    layer1[m] = 0                            # selva dominante
    layer1[m & (n > 0.52)] = 2               # claros de hierba
    layer1[m & (village > 0.74) & (n2 > 0.55)] = 1
    path = np.minimum(np.minimum(seg(12, 128, 48, 128), seg(48, 128, 72, 148)),
                      np.minimum(seg(40, 136, 56, 136), seg(48, 128, 48, 120)))
    layer1[path < 1.9] = 3                   # sendero de tierra
    layer1[(path < 1.15) & (village < 1.12)] = 4  # piedra solo en la aldea
    for cx, cy in [(48, 120), (56, 136), (40, 136), (48, 128)]:
        layer1[gen.dist(cx, cy) < 2.4] = 4
    # templo: piedra con musgo invadida por selva, sin losa-grilla
    temple = gen.blob(215, 55, 24, 0, 0.1)
    tm = temple < 1.0
    layer1[tm] = 7
    layer1[tm & (n > 0.54)] = 1              # musgo/selva sobre la piedra
    layer1[tm & (n > 0.68)] = 0
    layer1[tm & (n2 > 0.72)] = 3
    layer1[gen.dist(215, 55) < 8] = 10       # cámara central
    layer1[(gen.dist(215, 55) < 8) & (n > 0.7)] = 7
    tpath = seg(192, 82, 215, 55)
    layer1[tpath < 2.2] = 3
    layer1[(tpath < 1.15) & (temple < 1.12)] = 4
    return {"aldea_tiles": int(m.sum()), "templo_tiles": int(tm.sum())}

REPAINT = {3: repaint_cumbres, 8: repaint_sumergida, 34: repaint_selva}

# detalle capa2 por slot base: (slot detalle, umbral ruido, alpha máx)
DETAIL = {
    3: {0: (1, 0.56, 150), 1: (0, 0.58, 140), 2: (0, 0.6, 150), 3: (0, 0.52, 175),
        4: (0, 0.6, 150), 5: (2, 0.62, 120), 8: (0, 0.58, 140)},
    8: {0: (1, 0.56, 150), 1: (0, 0.58, 140), 2: (0, 0.54, 165), 3: (4, 0.62, 150),
        4: (0, 0.6, 130), 5: (1, 0.58, 120), 9: (0, 0.6, 140), 7: (0, 0.6, 130)},
    34: {0: (1, 0.56, 150), 1: (0, 0.58, 140), 2: (0, 0.58, 140), 3: (0, 0.56, 150),
         4: (0, 0.54, 160), 5: (0, 0.64, 110), 7: (1, 0.52, 175), 8: (1, 0.58, 140),
         10: (1, 0.56, 160)},
}

def detail_layers(world, layer1):
    noise = pfbm(900 + world, (8, 16, 32))
    noise2 = pfbm(1400 + world, (16, 32, 64))
    layer2 = layer1.copy()
    alpha = np.zeros((S, S))
    for base_slot, (det, thr, amax) in DETAIL[world].items():
        m = (layer1 == base_slot) & (noise > thr)
        layer2[m] = det
        # rampa ancha: el alpha crece en ~0.16 de ruido, no de golpe
        alpha[m] = np.clip((noise[m] - thr) / 0.16, 0, 1) * amax \
            * (0.65 + 0.5 * noise2[m])
    # blur periodico (wrap) del alpha: mata el zigzag de borde por tile
    pad = 8
    big = np.pad(alpha, pad, mode="wrap")
    blurred = np.asarray(Image.fromarray(
        np.clip(big, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(1.4))).astype(float)
    alpha = blurred[pad:-pad, pad:-pad]
    # donde el blur derrama alpha a tiles sin detalle, capa2 = detalle propio
    spill = (alpha > 6) & (layer2 == layer1)
    for base_slot, (det, thr, amax) in DETAIL[world].items():
        layer2[spill & (layer1 == base_slot)] = det
    return layer2, np.clip(alpha, 0, 255).astype(np.uint8)

# ------------------------------------------------------------- lightmaps
# posiciones de luz (deben coincidir con faroles/antorchas añadidos)
LIGHTS = {
    3: {"warm": [(120, 218), (136, 218), (120, 238), (136, 238), (128, 206),
                  (112, 228), (144, 228), (123, 212), (133, 212)],
        # faroles-candelabro t56; los dos ultimos en cuadro de la aldea (128,218)
        "fire": [(124, 233), (133, 222)],            # fogatas t66
        "cool": [(55, 205), (150, 28)]},             # lago y cima
    8: {"warm": [(124, 134), (156, 134), (124, 166), (156, 166),
                  (215, 142), (215, 158), (128, 204), (133, 145), (148, 160)],
        # brillo coral t40; los dos ultimos en cuadro de la ciudad (140,152)
        "fire": [],
        "cool": [(140, 150), (200, 70)]},
    34: {"warm": [(42, 122), (54, 122), (42, 134), (54, 134), (48, 128),
                   (208, 48), (222, 48), (208, 62), (222, 62), (215, 55),
                   (197, 71), (203, 70), (204, 86)],
        # antorchas t71; las tres ultimas en cuadro del templo (200,78)
         "fire": [],
         "cool": [(120, 118)]},                      # río
}

def pool(cx, cy, r):
    return np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * (r / 2.2) ** 2))

def lightmap(world, h):
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    slope = np.clip(1.0 - (gx * 1.1 + gy * 1.5), 0.72, 1.18)
    light = np.zeros((S, S, 3))
    if world == 3:      # frío azulado, nieve legible
        light[..., 0] = 172 * slope
        light[..., 1] = 196 * slope
        light[..., 2] = 230 * slope
        light[..., 2] += np.clip(1 - Y / 256, 0, 1) * 12
    elif world == 8:    # azul profundo, ciudad teal algo más clara
        light[..., 0] = 72 * slope
        light[..., 1] = 130 * slope
        light[..., 2] = 174 * slope
        city = np.clip(1 - gen.blob(140, 150, 52, 8, 0.12), 0, 1)
        light[..., 0] += city * 36; light[..., 1] += city * 54; light[..., 2] += city * 42
        deep = np.clip((0.3 - h) * 2.2, 0, 1)
        light *= (1 - deep[..., None] * 0.35)
    else:               # verde oscuro con dosel moteado
        dapple = pfbm(3133, (16, 32, 64))
        light[..., 0] = (52 + dapple * 36) * slope
        light[..., 1] = (90 + dapple * 42) * slope
        light[..., 2] = (56 + dapple * 24) * slope
        village = np.clip(1 - gen.blob(48, 128, 22, 0, 0.08), 0, 1)
        temple = np.clip(1 - gen.blob(215, 55, 24, 0, 0.1), 0, 1)
        for m in (village, temple):
            light[..., 0] += m * 22; light[..., 1] += m * 26; light[..., 2] += m * 10
    for x, y in LIGHTS[world]["warm"]:
        w = pool(x, y, 12 if world != 8 else 15)
        if world == 8:  # brillo coral rosado/naranja
            light[..., 0] += w * 150; light[..., 1] += w * 72; light[..., 2] += w * 66
        else:
            light[..., 0] += w * 152; light[..., 1] += w * 94; light[..., 2] += w * 34
    for x, y in LIGHTS[world]["fire"]:
        w = pool(x, y, 14)
        light[..., 0] += w * 200; light[..., 1] += w * 96; light[..., 2] += w * 22
    for x, y in LIGHTS[world]["cool"]:
        w = pool(x, y, 20)
        light[..., 0] += w * 26; light[..., 1] += w * 54; light[..., 2] += w * 88
    return np.clip(light, 0, 255).astype(np.uint8)

# --------------------------------------------------------------- objetos
# Nombres internos BMD verificados descifrando cabeceras (tipo t=Object{t+1}):
# World3/Object3 (nieve): 0/75 árbol invierno, 4 colina nieve, 5/6 piedra,
#  11 acantilado, 14 cerca madera, 15-18/33/34/61-63 muros castillo, 19 aurora,
#  21/64 tronos, 22/23/25/35-38/42-45/50/80/94/95/97/101 interior,
#  56 candelabro, 58/59 señal, 66 fogata, 67 muñeco nieve, 68-70 roca nieve,
#  71/72 trineo, 73 silla piedra, 76-82 partes de casa/tejado, 83-85 banderas,
#  86/88/90 puerta/pilar, 91/100 caja pose, 92/93 hielo, 98/99 tejado castillo,
#  103 perro trineo, 105-109 boda, 110/111 puerta hielo.
# World8/Object8 (sumergido): 0-2 roca, 3/4 estrella mar, 5/6 coral,
#  7-10 pulpo (cabeza/patas), 11-19 partes barco, 20 columna roca, 22 burbuja,
#  23/34 muro defensivo, 24/25 alga, 26 coral seta, 27/28 manojo coral,
#  29/30 piedra, 31/33 hierba marina, 32 señal, 35-37 calaveras,
#  38 luz solar, 39 caja pose, 40 luz.
# World34/Object34 (selva): 0 treeange, 2/3 árboles, 4/5/6/24 planos charca,
#  8/9 muro Aida, 11-14 estructuras madera/árbol, 16 boss, 17-19 muro mundo,
#  20-22 rocas, 23 Toran, 25/28 cascada, 26/27/29 flores, 30/71 flor luz,
#  31/44 estatua, 32 CliTree, 33-40 piezas ida (escala 10-16), 41 luz solar,
#  42/43 piedra ida, 45-48 Myobi (lápidas), 49 idabo, 52/53 plantas,
#  54/55 ataúd, 56-60/62/63/67 cajas humo/niebla/fuego, 61 arma Aida,
#  64 rama, 65/66 snake grande, 68/69 huesos, 70 skullghost, 75 song,
#  77/78 snake21/22 (el gusano de la aldea).
PRUNE_ALL = {
    3: {15, 16, 17, 18, 19, 20, 21, 22, 23, 25, 33, 34, 35, 36, 37, 38, 42, 43,
        44, 45, 50, 61, 62, 63, 64, 76, 77, 78, 79, 80, 81, 82, 86, 87, 88, 90,
        91, 94, 95, 96, 97, 98, 99, 100, 101, 105, 106, 107, 108, 109},
    8: {7, 8, 9, 10, 23, 34, 38, 39, 40},
    34: {0, 17, 18, 19, 33, 34, 35, 36, 37, 38, 39, 40, 41, 49, 56, 57, 58, 59,
         60, 62, 63, 65, 66, 67, 75, 77, 78},
}

def pos_hash(x, y):
    return (int(round(x * 10)) * 73856093 ^ int(round(y * 10)) * 19349663) % 997

def prune_rule(world, t, x, y):
    """True = podar. Reglas estables por tipo/zona (idempotentes)."""
    if t in PRUNE_ALL[world]:
        # el brillo coral t40 anadido por este script (posiciones LIGHTS) queda
        if world == 8 and t == 40 and any(
                math.hypot(x - lx, y - ly) < 1.5 for lx, ly in LIGHTS[8]["warm"]):
            return False
        return True
    if world == 3:
        if t == 14 and math.hypot(x - 128, y - 228) > 34:   # cerca solo aldea
            return True
        if t in (83, 84, 85) and math.hypot(x - 128, y - 228) > 30:
            return True
        if t in (12, 13):                                    # puentes sueltos
            return True
        if t in (110, 111) and math.hypot(x - 150, y - 20) > 26:
            return True
        if t == 2 and math.hypot(x - 128, y - 228) > 30:    # estatua ciervo
            return True
        if t in (39, 67, 103) and math.hypot(x - 128, y - 228) > 34:
            return True
    elif world == 8:
        if 11 <= t <= 19 and math.hypot(x - 55, y - 160) > 27 \
                and math.hypot(x - 200, y - 70) > 24:       # barco solo pecio
            return True
        if t == 22 and pos_hash(x, y) % 3 != 0:              # burbujas 1/3
            return True
        if t in (24, 25) and math.hypot(x - 140, y - 150) < 34 \
                and pos_hash(x, y) % 2 == 0:                 # algas ralas en ciudad
            return True
        if t == 20 and math.hypot(x - 140, y - 150) < 30:    # columnas fuera plaza
            return True
        if t in (35, 36, 37) and math.hypot(x - 215, y - 150) > 30 \
                and math.hypot(x - 200, y - 70) > 28 \
                and math.hypot(x - 140, y - 118) > 24:       # calaveras en contexto
            return True
        if t == 32 and math.hypot(x - 140, y - 150) > 56 \
                and math.hypot(x - 128, y - 238) > 22:
            return True
    else:
        river = float(gen.path_dist([(120, 0), (100, 60), (140, 115),
                                     (110, 175), (150, 255)])[int(round(y)), int(round(x))])
        swamp = math.hypot(x - 215, y - 215)
        village = math.hypot(x - 48, y - 128)
        temple = math.hypot(x - 215, y - 55)
        if t == 23 and math.hypot(x - 200, y - 78) < 13:     # Toran gigante
            return True
        if t in (8, 9) and math.hypot(x - 200, y - 78) < 6:  # muro sobre el paso
            return True
        if t == 2 and math.hypot(x - 200, y - 78) < 7.5:     # troncos en cuadro
            return True
        if t in (6, 24) and river > 11 and swamp > 46:       # planos charca
            return True
        if t in (4, 5) and river > 13 and swamp > 48:
            return True
        if t in (8, 9) and temple > 32 and village > 30:     # muros Aida
            return True
        if t in (42, 43) and temple > 34 and math.hypot(x - 115, y - 205) > 27:
            return True
        if t in (11, 12, 13) and village > 30 and temple > 32:
            return True
        if t in (25, 28) and river > 12:                     # cascadas al río
            return True
        if t == 16 and temple > 30:
            return True
        if t in (31, 44, 61, 70) and temple > 32:
            return True
        if t in (54, 55, 68, 69) and temple > 34 and swamp > 44:
            return True
        if t == 10 and village > 30 and temple > 32:
            return True
    return False

# adiciones explícitas: (tipo, x, y, ángulo, escala, dz sobre hb*1.5)
EXPLICIT = {
    3: ([(56, x, y, 0, 1.25, 128) for x, y in LIGHTS[3]["warm"]] +
        [(66, 124, 233, 0, 1.2, 0), (67, 121, 235, 40, 1.0, -30),
         (71, 133, 235, -30, 1.0, 18), (73, 120, 230, 90, 1.0, 0),
         (73, 128, 237, 180, 1.0, 0), (3, 116, 222, 0, 1.0, 0),
         (3, 140, 232, 0, 1.0, 0), (58, 128, 202, 180, 1.0, -18),
         (59, 104, 238, 90, 1.0, -14), (85, 118, 214, 0, 1.0, 8),
         (85, 138, 214, 0, 1.0, 8), (93, 62, 198, 20, 1.1, -26),
         (93, 48, 214, -40, 0.9, -26), (5, 114, 242, 0, 1.2, -8),
         (6, 142, 242, 0, 1.2, -8),
         # anillo aldea vista captura (128,218): fogata/pinos/rocas a 5-12 tiles
         (66, 133, 222, 0, 1.15, 0),
         (0, 119, 211, 20, 0.95, -14), (0, 137, 211, -30, 0.95, -14),
         (0, 117, 220, 60, 0.9, -14), (0, 140, 219, -60, 0.9, -14),
         (0, 122, 209, 110, 0.9, -14), (0, 134, 209, -110, 0.9, -14),
         (68, 124, 220, 0, 1.0, -4), (69, 132, 220, 40, 1.0, -4),
         (5, 131, 211, 0, 1.1, -10),
         # valle vista captura (128,140)
         (0, 120, 133, 30, 1.0, -14), (0, 137, 136, -40, 1.0, -14),
         (75, 119, 147, 0, 1.0, 0),
         (68, 133, 147, 0, 1.0, -4), (69, 122, 141, 70, 1.0, -4)]),
    8: ([(40, x, y, 0, 0.75, 235) for x, y in LIGHTS[8]["warm"]] +
        [(20, 104, 118, 10, 0.85, 195), (20, 176, 118, -20, 0.85, 195),
         (20, 104, 182, 30, 0.85, 195), (20, 176, 182, 0, 0.85, 195),
         (20, 205, 138, 15, 0.8, 195), (20, 225, 162, -15, 0.8, 195),
         (32, 132, 196, 180, 1.0, -16), (32, 196, 150, 90, 1.0, -16),
         (29, 118, 128, 0, 1.1, -30), (30, 162, 172, 40, 1.1, -30),
         # anillo ciudad vista captura (140,152): coral/estrellas/columnas chicas
         (5, 131, 143, 20, 1.0, -4), (6, 147, 146, -30, 1.0, -4),
         (26, 133, 159, 0, 1.0, 14), (27, 146, 163, 40, 0.9, 10),
         (3, 136, 160, 0, 1.1, 0), (4, 145, 143, 30, 1.0, 0),
         (20, 131, 152, 10, 0.5, 110), (20, 150, 158, -20, 0.5, 110),
         (20, 140, 142, 30, 0.5, 110),
         # anillo coral vista captura (128,210), NPC en el centro
         (5, 121, 204, -20, 1.0, -4), (6, 135, 205, 50, 1.0, -4),
         (3, 122, 216, 0, 1.1, 0), (4, 134, 216, 60, 1.0, 0),
         (20, 120, 210, 0, 0.5, 110), (20, 136, 211, -30, 0.5, 110)]),
    34: ([(30, x, y, 0, 1.5, 6) for x, y in LIGHTS[34]["warm"][:5]] +
         [(71, x, y, 0, 1.5, 0) for x, y in LIGHTS[34]["warm"][5:]] +
         [(45, 206, 44, 20, 1.1, -10), (46, 224, 44, -20, 1.1, -4),
          (47, 206, 66, 160, 1.1, 0), (48, 224, 66, -160, 1.1, 0),
          (23, 44, 118, 0, 1.6, 0), (23, 60, 140, 0, 1.6, 0),
          (52, 38, 140, 0, 1.6, 14), (53, 58, 118, 0, 1.6, 16),
          (21, 36, 116, 30, 0.55, -20), (22, 62, 136, -30, 0.55, -20),
         # anillo templo vista captura (200,78): columnas/lapidas
         (43, 193, 71, 20, 0.75, 0), (43, 207, 71, -20, 0.75, 0),
         (43, 208, 85, 160, 0.75, 0),
         (45, 195, 73, 15, 1.0, -10), (46, 205, 73, -15, 1.0, -4),
         (47, 193, 86, 150, 1.0, 0), (48, 206, 82, -150, 1.0, -20)]),
}
# zonas despejadas alrededor de adiciones explícitas grandes (radio, tipos que quedan)
CLEAR = {3: [(124, 233, 3.0)], 8: [], 34: [(48, 128, 2.6), (215, 55, 2.6)]}

def scatter_specs(world, layer1, att, hb):
    """(tipo, cantidad, máscara de tiles, escala, dz) determinista."""
    slope = np.hypot(np.gradient(hb, axis=1), np.gradient(hb, axis=0))
    walk = (att == 0) | (att == 1)
    n = pfbm(4100 + world, (8, 16, 32))
    if world == 3:
        village = gen.blob(128, 228, 26, 0, 0.08)
        return [
            (0, 90, ((layer1 == 8) | ((layer1 == 0) & (n > 0.6))) & (village > 0.8), (0.9, 1.25), -14),
            (75, 26, (layer1 == 8) & (village > 0.9), (0.9, 1.15), 0),
            (68, 34, ((layer1 == 4) | (slope > 14)) & (village > 0.85), (0.8, 1.15), -4),
            (69, 30, ((layer1 == 4) | (layer1 == 1)) & (village > 0.85), (0.8, 1.1), -4),
            (5, 40, (layer1 == 0) & walk, (0.9, 1.5), -10),
            (93, 22, (layer1 == 2) | (layer1 == 5), (0.8, 1.2), -26),
            (0, 16, (village >= 0.78) & (village < 1.25), (0.85, 1.1), -14),
        ]
    if world == 8:
        city = gen.blob(140, 150, 52, 8, 0.12)
        return [
            (5, 60, ((layer1 == 4) | (layer1 == 0)) & (city > 0.55), (0.8, 1.2), -4),
            (6, 60, ((layer1 == 4) | (layer1 == 0)) & (city > 0.55), (0.8, 1.2), -4),
            (26, 34, (layer1 == 0) | (layer1 == 9), (0.8, 1.1), 14),
            (27, 20, (layer1 == 4) & (city > 0.8), (0.8, 1.0), 10),
            (31, 50, (layer1 == 0) | (layer1 == 9), (0.9, 1.4), 0),
            (33, 50, (layer1 == 0) | (layer1 == 1), (0.9, 1.4), 0),
            (3, 26, layer1 == 9, (0.9, 1.2), 0),
            (29, 22, (city >= 0.85) & (city < 1.2), (0.9, 1.3), -30),
            (5, 18, (city >= 0.7) & (city < 1.0) & (layer1 != 2), (0.7, 1.0), -4),
        ]
    village = gen.blob(48, 128, 22, 0, 0.08)
    temple = gen.blob(215, 55, 24, 0, 0.1)
    trail = gen.path_dist([(48, 128), (110, 120), (165, 85), (215, 55)])
    return [
        (3, 130, ((layer1 == 0) | (layer1 == 1)) & (village > 0.85) & (temple > 0.9) & (trail > 6), (0.85, 1.25), -8),
        (2, 100, ((layer1 == 0) | (layer1 == 2)) & (village > 0.8) & (temple > 0.95) & (trail > 5), (0.9, 1.4), 0),
        (52, 100, ((layer1 == 0) | (layer1 == 2) | (layer1 == 8)) & (trail > 4), (1.2, 2.0), 14),
        (53, 80, ((layer1 == 0) | (layer1 == 1) | (layer1 == 8)) & (trail > 4), (1.2, 2.0), 16),
        (26, 22, (layer1 == 0) | (layer1 == 2), (0.7, 1.0), 112),
        (30, 42, ((layer1 == 0) | (layer1 == 1)) & (trail > 5), (1.1, 1.7), 6),
        (20, 16, ((layer1 == 9) | (slope > 13)) & (village > 0.9) & (temple > 0.95), (0.5, 0.8), -30),
        (3, 14, (village >= 0.8) & (village < 1.3), (0.85, 1.1), -8),
        (52, 16, (temple >= 0.75) & (temple < 1.15), (1.3, 1.9), 14),
    ]

def patch_objects(world, recs, layer1, att, hb, avoid):
    explicit_keys = {(t, round(x), round(y)) for t, x, y, *_ in EXPLICIT[world]}
    kept, pruned, shrunk = [], {}, 0
    for r in recs:
        t, x, y = r[0], r[1] / 100.0, r[2] / 100.0
        if (t, round(x), round(y)) in explicit_keys:
            kept.append(r)  # lo anadido por este script queda (idempotencia)
        elif prune_rule(world, t, x, y) or \
                any(math.hypot(x - cx, y - cy) < rad and t not in (30, 56, 66, 71)
                    for cx, cy, rad in CLEAR[world]):
            pruned[t] = pruned.get(t, 0) + 1
        else:
            if world == 8 and t == 20 and r[7] > 0.551 \
                    and math.hypot(x - 128, y - 210) < 22:
                # columna-roca gigante junto al NPC coral: escala 0.55 y z
                # proporcional para que la base siga en el suelo
                ground = float(hb[int(round(y)), int(round(x))] * 1.5)
                r = r[:3] + (ground + (r[3] - ground) * (0.55 / r[7]),) \
                    + r[4:7] + (0.55,)
                shrunk += 1
            kept.append(r)
    have = {(r[0], round(r[1] / 100), round(r[2] / 100)) for r in kept}
    occupied = [(r[1] / 100.0, r[2] / 100.0) for r in kept]
    added = []

    def try_add(t, x, y, ang, scale, dz, min_dist=2.0):
        # 1 = anadido, 2 = ya estaba (cuenta como colocado: idempotencia),
        # 0 = rechazado
        key = (t, round(x), round(y))
        if key in have:
            return 2
        if any(math.hypot(x - ax, y - ay) < ar for ax, ay, ar in avoid):
            return 0
        if any(math.hypot(x - ox, y - oy) < min_dist for ox, oy in occupied):
            return 0
        z = float(hb[int(round(y)), int(round(x))] * 1.5) + dz
        added.append((t, x * 100.0, y * 100.0, z, 0.0, 0.0, float(ang), float(scale)))
        have.add(key)
        occupied.append((x, y))
        return 1

    for t, x, y, ang, scale, dz in EXPLICIT[world]:
        try_add(t, x, y, ang, scale, dz, min_dist=1.2)
    rng = np.random.default_rng(7000 + world)
    for t, count, mask, (smin, smax), dz in scatter_specs(world, layer1, att, hb):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0:
            continue
        order = rng.permutation(len(xs))
        placed = 0
        for idx in order:
            if placed >= count:
                break
            x = float(xs[idx]) + rng.uniform(-0.4, 0.4)
            y = float(ys[idx]) + rng.uniform(-0.4, 0.4)
            if not (3 <= x < 253 and 3 <= y < 253):
                continue
            if try_add(t, x, y, rng.uniform(0, 360), rng.uniform(smin, smax), dz,
                       min_dist=2.6):
                placed += 1  # anadido o ya presente: misma secuencia al re-correr
    return kept + added, pruned, len(added), shrunk

# -------------------------------------------------------------- minimapa
MINI_PALETTE = {
    3: {0: (232, 242, 252), 1: (196, 218, 240), 2: (140, 198, 232), 3: (128, 136, 148),
        4: (132, 144, 160), 5: (52, 110, 164), 6: (140, 118, 90), 7: (84, 94, 112),
        8: (96, 140, 122), 9: (240, 248, 255), 10: (118, 130, 146), 11: (76, 86, 104),
        12: (58, 64, 80), 13: (76, 86, 104)},
    8: {0: (48, 138, 136), 1: (24, 96, 122), 2: (96, 142, 140), 3: (78, 118, 122),
        4: (204, 132, 130), 5: (12, 54, 98), 6: (116, 118, 92), 7: (70, 118, 120),
        8: (48, 92, 102), 9: (172, 198, 170), 10: (88, 132, 130), 11: (62, 106, 112),
        12: (40, 74, 88), 13: (48, 92, 102)},
    34: {0: (44, 104, 52), 1: (30, 78, 40), 2: (84, 140, 66), 3: (138, 112, 78),
         4: (132, 120, 94), 5: (44, 112, 122), 6: (128, 104, 72), 7: (112, 118, 94),
         8: (62, 94, 58), 9: (110, 118, 100), 10: (126, 130, 110), 11: (96, 106, 90),
         12: (58, 70, 60), 13: (80, 92, 78)},
}

def minimap(world, layer1, h, light):
    rgb = np.zeros((S, S, 3), float)
    for slot, color in MINI_PALETTE[world].items():
        rgb[layer1 == slot] = color
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    shade = np.clip(1.0 - (gx * 1.6 + gy * 2.2), 0.62, 1.3)
    rgb *= shade[..., None]
    rgb *= (0.72 + light.astype(float) / 255.0 * 0.45)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    img = img.resize((1024, 1024), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.7))
    arr = np.asarray(img).astype(np.uint8)
    bgra = np.dstack([arr[..., 2], arr[..., 1], arr[..., 0],
                      np.full((1024, 1024), 255, np.uint8)])
    hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", 1024, 1024, 32, 8)
    tga = hdr + bgra[::-1].tobytes()
    return b"\x00\x00\x02\x00" + tga, tga, img

# ------------------------------------------------------------------ main
MAP_INFO = {
    3: ("02-cumbres-heladas", gen.mapa2, (128, 228)),
    8: ("03-ciudad-sumergida", gen.mapa3, (128, 238)),
    34: ("04-selva-oscura", gen.mapa4, (48, 128)),
}
FILES = lambda w: ([f"EncTerrain{w}.map", f"EncTerrain{w}.obj", "TerrainLight.OZJ",
                    "mini_map.OZT", "mini_map.tga"] +
                   [f"{s}.OZJ" for s in SLOT_FILES])

def backup(world, name, data_idx, src):
    dst = os.path.join(BACKUP, f"data{data_idx}", f"World{world}", name)
    if os.path.exists(src) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

def main():
    spawns = json.load(open(os.path.join(MAPAS, "spawns.json"), encoding="utf-8"))
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    report, previews = {}, []
    for world, (slug, fn, arrival) in MAP_INFO.items():
        (h, _walk, _rgb), _ = fn()
        base_dir = os.path.join(DATA_COPIES[0], f"World{world}")
        plain = map_decrypt(open(os.path.join(base_dir, f"EncTerrain{world}.map"), "rb").read())
        assert plain[1] == world and len(plain) == 2 + 3 * S * S, (world, len(plain))
        layer1 = np.frombuffer(plain[2:2 + S * S], dtype=np.uint8).reshape(S, S).copy()
        before = {int(k): int(v) for k, v in zip(*np.unique(layer1, return_counts=True))}
        att_plain = bux(map_decrypt(open(os.path.join(base_dir, f"EncTerrain{world}.att"), "rb").read()))
        att = np.frombuffer(att_plain[4:4 + S * S], dtype=np.uint8).reshape(S, S).copy()
        hb = np.frombuffer(open(os.path.join(base_dir, "TerrainHeight.OZB"), "rb").read()
                           [1084:1084 + S * S], dtype=np.uint8).reshape(S, S).astype(float)
        info = REPAINT[world](layer1)
        layer2, alpha = detail_layers(world, layer1)
        after = {int(k): int(v) for k, v in zip(*np.unique(layer1, return_counts=True))}
        textures = [TEX_FN[world](slot, 3000 + world * 131 + slot * 101) for slot in range(14)]
        light = lightmap(world, h)
        mini_ozt, mini_tga, mini_img = minimap(world, layer1, h, light)
        sp = spawns[slug]
        avoid = [(p["x"], p["y"], 5) for p in sp["npc"]]
        avoid += [(p["x"], p["y"], 6) for p in sp["portales"]]
        avoid += [(z["x"], z["y"], 7 if z["zona"].startswith("Boss") else 6)
                  for z in sp["zonas_spawn"]]
        avoid += [(arrival[0], arrival[1], 6)]
        ver, mp, recs = read_obj(os.path.join(base_dir, f"EncTerrain{world}.obj"))
        recs2, pruned, n_added, shrunk = patch_objects(world, recs, layer1, att, hb, avoid)
        outputs = {
            f"EncTerrain{world}.map": map_encrypt(
                bytes([0, world]) + layer1.tobytes() + layer2.tobytes() + alpha.tobytes()),
            f"EncTerrain{world}.obj": write_obj(ver, mp, recs2),
            "TerrainLight.OZJ": ozj_bytes(light),
            "mini_map.OZT": mini_ozt, "mini_map.tga": mini_tga,
        }
        for slot, tex in enumerate(textures):
            # 512 satura el cliente: se pinta a 512 y se escribe a 256
            small = np.asarray(Image.fromarray(tex).resize((256, 256),
                                                           Image.LANCZOS))
            outputs[f"{SLOT_FILES[slot]}.OZJ"] = ozj_bytes(small)
        changed = {}
        for i, base in enumerate(DATA_COPIES):
            folder = os.path.join(base, f"World{world}")
            for name, data in outputs.items():
                path = os.path.join(folder, name)
                backup(world, name, i, path)
                old = open(path, "rb").read() if os.path.exists(path) else b""
                if hashlib.sha256(old).digest() != hashlib.sha256(data).digest():
                    changed[name] = changed.get(name, 0) + 1
                    with open(path, "wb") as f:
                        f.write(data)
        report[slug] = {
            "world": world, "repintado": info,
            "slots_antes": before, "slots_despues": after,
            "objetos_antes": len(recs), "objetos_despues": len(recs2),
            "podados": int(sum(pruned.values())),
            "podados_por_tipo": {int(k): int(v) for k, v in sorted(pruned.items())},
            "anadidos": n_added, "columnas_reducidas": shrunk,
            "archivos_cambiados_por_copia": changed,
        }
        print(slug, json.dumps(report[slug], ensure_ascii=False))
        previews.append((slug, world, layer1, layer2, alpha, textures, light, mini_img))
    make_preview(previews)
    with open(os.path.join(PREVIEW_DIR, "reporte-b.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("OK arte final B ->", os.path.join(PREVIEW_DIR, "preview-b.png"))

def ground_crop(layer1, layer2, alpha, textures, light, cx, cy, tiles=44, px=15):
    """Render del suelo tal como se compone: textura por tile + capa2 + luz."""
    x0 = int(np.clip(cx - tiles // 2, 0, S - tiles))
    y0 = int(np.clip(cy - tiles // 2, 0, S - tiles))
    blocks = {}
    def block(slot, gx, gy):
        key = (slot, gx % 8, gy % 8)
        if key not in blocks:
            tex = textures[slot][(gy % 8) * 64:(gy % 8 + 1) * 64,
                                 (gx % 8) * 64:(gx % 8 + 1) * 64]
            blocks[key] = np.asarray(Image.fromarray(tex).resize(
                (px, px), Image.BILINEAR)).astype(float)
        return blocks[key]
    out = np.zeros((tiles * px, tiles * px, 3))
    for ty in range(tiles):
        for tx in range(tiles):
            gy, gx = y0 + ty, x0 + tx
            base = block(layer1[gy, gx], gx, gy)
            a = alpha[gy, gx] / 255.0
            tile = base * (1 - a) + block(layer2[gy, gx], gx, gy) * a
            tile *= np.clip(light[gy, gx].astype(float) / 255.0 * 1.3, 0, 1.15)
            out[ty * px:(ty + 1) * px, tx * px:(tx + 1) * px] = tile
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def make_preview(previews):
    crops = {3: (128, 218), 8: (140, 152), 34: (54, 128)}
    crops2 = {3: (128, 140), 8: (128, 210), 34: (200, 78)}
    labels = {3: "CUMBRES HELADAS  aldea captura | valle captura",
              8: "CIUDAD SUMERGIDA  ciudad captura | coral captura",
              34: "SELVA OSCURA  aldea captura | templo captura"}
    row_h, mini_w, crop_w = 800, 400, 660
    sheet = Image.new("RGB", (mini_w + crop_w * 2 + 24, row_h * 3 + 8), (18, 20, 26))
    dr = ImageDraw.Draw(sheet)
    for i, (slug, world, layer1, layer2, alpha, textures, light, mini_img) in enumerate(previews):
        y = i * row_h + 4
        sheet.paste(mini_img.resize((mini_w, mini_w), Image.BILINEAR), (4, y + 58))
        dr.text((10, y + 8), labels[world], fill=(240, 232, 210))
        dr.text((10, y + 28), "minimapa | suelo compuesto (textura+capa2+luz)",
                fill=(170, 178, 190))
        for j, (cx, cy) in enumerate([crops[world], crops2[world]]):
            crop = ground_crop(layer1, layer2, alpha, textures, light, cx, cy)
            sheet.paste(crop.resize((crop_w, crop_w), Image.BILINEAR),
                        (mini_w + 12 + j * crop_w, y + 58))
        # tira de texturas usadas
        used = sorted(set(layer1.ravel().tolist()))
        for k, slot in enumerate(used[:9]):
            tex = Image.fromarray(textures[slot]).resize((64, 64), Image.BILINEAR)
            sheet.paste(tex, (mini_w + 12 + k * 68, y + row_h - 72))
            dr.text((mini_w + 16 + k * 68, y + row_h - 88), f"s{slot}", fill=(200, 205, 215))
    sheet.save(os.path.join(PREVIEW_DIR, "preview-b.png"))

if __name__ == "__main__":
    main()
