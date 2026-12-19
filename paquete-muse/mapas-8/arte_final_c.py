#!/usr/bin/env python3
"""DRIPUS arte final frente C: Desierto de Ceniza (mapa 8, World9),
Volcan Infernal (mapa 38, World39) y moods Look.json de los 8 mapas.

Solo datos, sin abrir cliente y sin tocar otros World:
- Texturas de tile pintadas multicapa 512x512 (14 slots por mapa; el cliente
  repite la textura cada 8 tiles a 512, ver FaceTexture 64/Width).
- Repintado de tiles: el blob de campamento/fortaleza deja de dominar
  (arena/ceniza dominante, piedra solo plaza/sendero), oasis con pasto en
  slot 2 (hojas 3D TileGrass03.OZT), detalle capa 2 con manchas grandes.
- Lightmaps 256: atardecer calido / oasis fresco / faroles campamento;
  volcan oscuro con resplandor de lava derivado de los tiles de lava.
- Objetos: poda fuera de contexto (cristal/maquina/tuberias Kanturu en
  Volcan, engranajes en Desierto, tipos sin .bmd) y anadidos seguros
  (palmeras/rocas/columnas/banderas; muros/acantilados/brillos de lava)
  sin bloquear NPC/portales/spawns (la caminabilidad .att no se toca).
- Look.json: mood por mapa 0/2/7/33/8/10/38/1, Capital nocturno preservado
  (shadeCool/dynamicGain recortados al rango valido del cliente 0.5/2.0,
  antes 0.55/2.2 fuera de rango), resto de mapas intacto.
- Minimapas regenerados desde tiles+lightmap finales.

Idempotente: todo deriva del respaldo mapas-8/respaldo-antes-arte-final/c/
(creado en la primera corrida, nunca sobrescrito) salvo Look.json, que se
relee en cada corrida y solo se le fijan las 8 entradas Dripus (para no
pisar frentes A/B). Aplica a ambas copias de Data.
Hoja de revision: mapas-8/capturas-arte-final/preview-c.png

Correccion tras captura cliente real (18-dic): campamento desierto vacio y
arena quemada (lightmap/mood bajados, objetos grandes cerca de (64,212),
borde oasis suavizado capa2), fortaleza volcan casi negra y vista lava con
muros azules tipo0 sin lava (mood/lightmap/texturas aclarados, poda por zona
en (140,190), charcos/canal crust cerca fortaleza/arena/vista). Las texturas
Tile*.OZJ se instalan a 256 (pintadas a 512 y reescaladas al instalar).
"""
import io, json, math, os, shutil, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.environ.get("DRIPUS_MAPAS", os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","mapas-8")))
from integrar_mapas import (DATA_COPIES, MAPAS, SLOT_FILES, bux, map_decrypt,
                            map_encrypt, ozj_bytes, pfbm, pnoise, read_obj,
                            voronoi, write_obj)
import generar_mapas as gen

BACKUP = os.path.join(MAPAS, "respaldo-antes-arte-final", "c")
PREVIEW_DIR = os.path.join(MAPAS, "capturas-arte-final")
S = 256
T = 512  # tamano textura tile
Y, X = np.mgrid[0:S, 0:S].astype(np.float64)

# ---------------------------------------------------------------- respaldo
def backup_once(src, tag):
    if not os.path.exists(src):
        return None
    dst = os.path.join(BACKUP, tag, os.path.basename(src))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        shutil.copy2(src, dst)
    return dst

def install(world, name, data):
    for i, base in enumerate(DATA_COPIES):
        folder = os.path.join(base, f"World{world}")
        os.makedirs(folder, exist_ok=True)
        # sin respaldo aqui: process() respalda antes de pisar; respaldar en
        # install contaminaria el respaldo con archivos nuevos en la 2a corrida
        with open(os.path.join(folder, name), "wb") as f:
            f.write(data)

def original(world, name):
    """Bytes originales (respaldo de la primera corrida) de data0."""
    p = os.path.join(BACKUP, f"data0/World{world}", name)
    if os.path.exists(p):
        return open(p, "rb").read()
    return open(os.path.join(DATA_COPIES[0], f"World{world}", name), "rb").read()

# ------------------------------------------------------------ pintura 512
def mix(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.asarray(c1, float) * (1 - t) + np.asarray(c2, float) * t

def ramp3(dark, mid, light, v):
    v = np.clip(v, 0, 1)
    lo = mix(dark, mid, v * 2)
    hi = mix(mid, light, v * 2 - 1)
    return np.where((v < 0.5)[..., None], lo, hi)

def base(seed, dark, mid, light, contrast=1.0):
    n = 0.55 * pfbm(seed, (3, 6, 12, 24), T) + 0.45 * pfbm(seed + 77, (16, 32, 64, 128), T)
    v = np.clip(0.5 + (n - 0.5) * 1.7 * contrast, 0, 1)
    img = ramp3(dark, mid, light, v)
    grain = pnoise(seed + 9, 256, T)
    img *= (0.96 + 0.08 * grain)[..., None]
    return img, n

def speckle(img, seed, color, thresh=0.86, strength=0.55, cells=192):
    sp = pnoise(seed, cells, T)
    return mix(img, color, np.clip((sp - thresh) * 6, 0, 1) * strength)

def pebbles(img, seed, dark, light, count_cells=26, amt=0.5):
    edge, tone = voronoi(seed, count_cells, T)
    stone = (edge > 2.2) & (tone > 0.72)
    img = mix(img, light, stone * amt)
    img = mix(img, dark, ((edge <= 1.4) & (tone > 0.72)) * 0.45)
    return img

def ripples(img, seed, kx, ky, amp=0.16, warp=5.0):
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float64)
    w = pfbm(seed, (4, 8, 16), T)
    ph = 2 * math.pi * (kx * xx + ky * yy) / T + (w - 0.5) * warp
    crest = 0.5 + 0.5 * np.sin(ph)
    img *= (1 - amp + 2 * amp * crest ** 1.6)[..., None]          # cresta clara
    img *= (1 - amp * 0.9 * np.clip(1 - crest * 2.2, 0, 1))[..., None]  # sombra tras cresta
    return img

def slabs(seed, dark, mid, light, joint, cells=5, crack=0.35):
    img, n = base(seed, dark, mid, light, 0.8)
    edge, tone = voronoi(seed + 3, cells, T)
    img = mix(img, ramp3(dark, mid, light, tone), 0.34)
    worn = np.clip(1 - edge / 9.0, 0, 1) * np.clip(edge / 2.5, 0, 1)
    img = mix(img, light, worn * 0.22)                            # borde desgastado
    img = mix(img, joint, np.clip(1 - edge / 1.9, 0, 1) * 0.88)   # junta irregular
    ridge = 1 - np.abs(2 * pfbm(seed + 31, (6, 12, 24), T) - 1)
    img = mix(img, joint, np.clip((ridge - 0.94) * 14, 0, 1) * crack)  # grietas
    img = speckle(img, seed + 5, dark, 0.88, 0.4)
    img = speckle(img, seed + 6, light, 0.9, 0.3)
    return img

def strata(seed, dark, mid, light, bands=9):
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float64)
    w = pfbm(seed, (3, 6, 12), T)
    band = 0.5 + 0.5 * np.sin(2 * math.pi * bands * yy / T + (w - 0.5) * 15)
    step = np.floor(band * 4) / 4
    img, n = base(seed + 1, dark, mid, light, 0.9)
    img = mix(img, ramp3(dark, mid, light, step), 0.32)
    img *= (0.93 + 0.14 * band)[..., None]
    ridge = 1 - np.abs(2 * pfbm(seed + 41, (8, 16, 32), T) - 1)
    img = mix(img, np.asarray(dark) * 0.6, np.clip((ridge - 0.93) * 13, 0, 1) * 0.6)
    img = speckle(img, seed + 7, light, 0.9, 0.25)
    return img

def planks(seed, dark, mid, light, rows=7, char=0.0):
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float64)
    n = pfbm(seed, (8, 16, 32, 64), T)
    grain = 0.5 + 0.5 * np.sin(2 * math.pi * (yy * rows * 3) / T + n * 22)
    img = ramp3(dark, mid, light, np.clip(0.25 + grain * 0.5 + (n - 0.5) * 0.5, 0, 1))
    joint = ((yy * rows / T) % 1) < (2.5 / (T / rows))
    img = mix(img, np.asarray(dark) * 0.55, joint * 0.9)
    seam = ((xx + (np.floor(yy * rows / T) % 2) * T / 2) % (T / 2)) < 2.5
    img = mix(img, np.asarray(dark) * 0.6, seam * 0.8)
    if char:
        img = mix(img, (18, 16, 16), np.clip((pfbm(seed + 3, (4, 8, 16), T) - 0.45) * 2, 0, 1) * char)
    return img

def grass_tex(seed, dark, mid, light, dry):
    img, n = base(seed, dark, mid, light, 1.0)
    # mechones: ruido estirado vertical (hojas), periodico en x
    blades = pnoise(seed + 11, 256, T)
    blades = np.asarray(Image.fromarray((blades * 255).astype(np.uint8))
                        .resize((T, T // 4), Image.BILINEAR)
                        .resize((T, T), Image.BILINEAR)).astype(float) / 255
    img = mix(img, light, np.clip((blades - 0.52) * 3.0, 0, 1) * 0.42)
    img = mix(img, dark, np.clip((0.45 - blades) * 3.0, 0, 1) * 0.42)
    img = mix(img, dry, np.clip((pfbm(seed + 21, (4, 8), T) - 0.62) * 2.6, 0, 1) * 0.45)
    img = speckle(img, seed + 13, light, 0.9, 0.35)
    return img

def water_tex(seed, dark, mid, light):
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float64)
    n = pfbm(seed, (4, 8, 16), T)
    wave = 0.5 + 0.5 * np.sin(2 * math.pi * (3 * xx + 7 * yy) / T + n * 16)
    img = ramp3(dark, mid, light, np.clip(0.2 + wave * 0.55 + (n - 0.5) * 0.5, 0, 1))
    ridge = 1 - np.abs(2 * pfbm(seed + 51, (8, 16, 32), T) - 1)
    img = mix(img, (150, 210, 225), np.clip((ridge - 0.93) * 11, 0, 1) * 0.38)  # causticas
    img = speckle(img, seed + 17, (220, 245, 250), 0.93, 0.5)                  # espuma
    return img

def lava_crust(seed, bright=1.0):
    edge, tone = voronoi(seed, 6, T)
    img, n = base(seed + 1, (34, 28, 28), (66, 50, 46), (104, 78, 64), 0.9)
    img = mix(img, ramp3((30, 24, 24), (62, 46, 42), (98, 74, 60), tone), 0.5)
    glow = np.clip(1 - edge / 10.0, 0, 1)
    img = mix(img, (214, 74, 14), glow ** 1.6 * 0.95 * bright)
    img = mix(img, (252, 160, 36), np.clip(1 - edge / 4.5, 0, 1) ** 1.4 * bright)
    img = mix(img, (255, 226, 140), np.clip(1 - edge / 2.0, 0, 1) * 0.95 * bright)
    img = speckle(img, seed + 19, (255, 140, 40), 0.92, 0.6 * bright)
    return img

def lava_bright(seed):
    yy, xx = np.mgrid[0:T, 0:T].astype(np.float64)
    n = pfbm(seed, (3, 6, 12), T)
    flow = 0.5 + 0.5 * np.sin(2 * math.pi * (2 * xx + 5 * yy) / T + n * 30)
    img = ramp3((140, 36, 8), (226, 96, 18), (250, 178, 54),
                np.clip(0.15 + flow * 0.7 + (n - 0.5) * 0.6, 0, 1))
    img = mix(img, (255, 238, 170), np.clip((pfbm(seed + 61, (8, 16, 32), T) - 0.66) * 3, 0, 1) * 0.8)
    crust = np.clip((pfbm(seed + 71, (6, 12), T) - 0.62) * 3.2, 0, 1)
    img = mix(img, (40, 30, 28), crust * 0.85)
    return img

def ash_tex(seed, dark, mid, light, ember=0.0):
    img, n = base(seed, dark, mid, light, 0.85)
    img = ripples(img, seed + 2, 4, 9, amp=0.04, warp=10)
    img = speckle(img, seed + 23, np.asarray(dark) * 0.6, 0.84, 0.5)
    img = speckle(img, seed + 29, light, 0.9, 0.3)
    img = pebbles(img, seed + 37, np.asarray(dark) * 0.7, light, 30, amt=0.4)
    if ember:
        img = speckle(img, seed + 43, (255, 120, 30), 0.94, ember)
    return img

def sand_tex(seed, dark, mid, light, ash=0.0):
    img, n = base(seed, dark, mid, light, 0.9)
    img = ripples(img, seed + 2, 6, 13, amp=0.045, warp=13)
    img = ripples(img, seed + 4, 2, 4, amp=0.04, warp=6)      # duna grande
    img = pebbles(img, seed + 37, np.asarray(dark) * 0.75, light, 34, amt=0.3)
    img = speckle(img, seed + 23, np.asarray(dark) * 0.8, 0.88, 0.35)
    if ash:
        img = mix(img, (96, 86, 80), np.clip((pfbm(seed + 53, (3, 6), T) - 0.55) * 2.4, 0, 1) * ash)
    return img

def finish_tex(img):
    return np.clip(img, 0, 255).astype(np.uint8)

# slot -> (nombre, imagen 512)
def desert_textures():
    return {
        0: ("arena dunas", finish_tex(sand_tex(8100, (138, 104, 66), (182, 146, 96), (216, 182, 130), ash=0.25))),
        1: ("arena ceniza oscura", finish_tex(sand_tex(8200, (104, 84, 62), (146, 120, 88), (188, 158, 116), ash=0.55))),
        2: ("pasto oasis", finish_tex(grass_tex(8300, (22, 68, 32), (44, 112, 50), (92, 158, 76), (138, 128, 70)))),
        3: ("campamento arena apisonada", finish_tex(ash_tex(8400, (112, 90, 62), (152, 124, 88), (188, 158, 116)))),
        4: ("roca desierto estratos", finish_tex(strata(8500, (110, 82, 58), (162, 126, 90), (214, 178, 134), bands=8))),
        5: ("agua oasis azul profundo", finish_tex(water_tex(8600, (6, 44, 78), (14, 92, 128), (30, 122, 152)))),
        6: ("madera campamento", finish_tex(planks(8700, (84, 60, 38), (132, 98, 62), (178, 142, 96), rows=7))),
        7: ("ruinas losas irregulares", finish_tex(slabs(8800, (122, 102, 76), (172, 148, 112), (218, 192, 150), (96, 80, 60), cells=5))),
        8: ("sendero piedra arena", finish_tex(slabs(8900, (104, 86, 64), (150, 128, 96), (196, 170, 130), (84, 70, 52), cells=8, crack=0.25))),
        9: ("cresta duna clara", finish_tex(sand_tex(9000, (164, 130, 88), (206, 170, 120), (224, 192, 144), ash=0.12))),
        10: ("losa ruina clara", finish_tex(slabs(9100, (140, 120, 92), (190, 168, 130), (232, 210, 170), (110, 94, 70), cells=4))),
        11: ("roca canon sombra", finish_tex(strata(9200, (78, 60, 48), (120, 96, 72), (168, 140, 106), bands=11))),
        12: ("arena humeda oasis", finish_tex(sand_tex(9300, (92, 76, 54), (130, 110, 78), (168, 146, 106), ash=0.1))),
        13: ("ceniza negra", finish_tex(ash_tex(9400, (52, 46, 44), (84, 76, 72), (122, 112, 104)))),
    }

def volcan_textures():
    return {
        0: ("ceniza volcanica oscura", finish_tex(ash_tex(38100, (54, 48, 50), (88, 78, 78), (128, 114, 110), ember=0.25))),
        1: ("ceniza clara arena piedra", finish_tex(ash_tex(38200, (84, 74, 70), (122, 108, 100), (164, 148, 138), ember=0.15))),
        2: ("arena piedra oscura", finish_tex(slabs(38300, (68, 58, 60), (106, 90, 86), (148, 130, 120), (44, 36, 38), cells=5, crack=0.5))),
        3: ("fortaleza piedra oscura", finish_tex(slabs(38400, (80, 72, 74), (120, 108, 106), (164, 150, 144), (52, 46, 48), cells=4, crack=0.3))),
        4: ("basalto", finish_tex(strata(38500, (44, 42, 48), (78, 74, 82), (122, 116, 124), bands=13))),
        5: ("lava crust", finish_tex(lava_crust(38600, 1.0))),
        6: ("madera quemada", finish_tex(planks(38700, (40, 32, 28), (76, 60, 48), (116, 94, 72), rows=7, char=0.9))),
        7: ("lava brillante", finish_tex(lava_bright(38800))),
        8: ("sendero ceniza compactada", finish_tex(slabs(38900, (88, 76, 70), (128, 112, 102), (168, 152, 136), (62, 52, 48), cells=9, crack=0.2))),
        9: ("ceniza rojiza", finish_tex(ash_tex(39000, (58, 38, 32), (92, 60, 46), (130, 92, 70), ember=0.5))),
        10: ("basalto claro borde", finish_tex(slabs(39100, (76, 70, 74), (116, 108, 112), (160, 150, 148), (52, 48, 52), cells=7))),
        11: ("roca lava enfriada", finish_tex(strata(39200, (26, 24, 28), (52, 48, 54), (88, 82, 90), bands=6))),
        12: ("tierra brasas", finish_tex(ash_tex(39300, (36, 27, 26), (66, 44, 36), (102, 70, 52), ember=0.95))),
        13: ("obsidiana oscura", finish_tex(slabs(39400, (24, 24, 34), (48, 48, 66), (86, 88, 116), (16, 16, 24), cells=8, crack=0.15))),
    }

# hojas 3D (TileGrass01/02/03.OZT = pasto del slot 0/1/2, TGA BGRA + cabecera)
def blade_texture(seed, height, colors, density=0.5, width=256):
    rng = np.random.default_rng(seed)
    img = np.zeros((height, width, 4), np.uint8)  # RGBA
    n = int(width * density)
    for _ in range(n):
        x = rng.integers(0, width)
        h = int(height * rng.uniform(0.45, 1.0))
        lean = rng.integers(-6, 7)
        c = colors[rng.integers(0, len(colors))]
        for i in range(h):
            t = i / max(h - 1, 1)
            xx = int(x + lean * t * t) % width
            yy = height - 1 - i
            shade = 0.55 + 0.65 * t
            img[yy, xx, :3] = np.clip(np.asarray(c) * shade, 0, 255)
            img[yy, xx, 3] = 255
            if t < 0.5 and rng.random() < 0.6:
                img[yy, (xx + 1) % width, :3] = np.clip(np.asarray(c) * shade * 0.85, 0, 255)
                img[yy, (xx + 1) % width, 3] = 255
    bgra = np.dstack([img[..., 2], img[..., 1], img[..., 0], img[..., 3]])
    hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", width, height, 32, 8)
    return b"\x00\x00\x02\x00" + hdr + bgra[::-1].tobytes()

# ------------------------------------------------------------- tiles
def read_layers(world):
    plain = map_decrypt(original(world, f"EncTerrain{world}.map"))
    l1 = np.frombuffer(plain[2:2 + 65536], np.uint8).reshape(S, S).copy()
    l2 = np.frombuffer(plain[2 + 65536:2 + 131072], np.uint8).reshape(S, S).copy()
    al = np.frombuffer(plain[2 + 131072:2 + 196608], np.uint8).reshape(S, S).copy()
    attp = bux(map_decrypt(original(world, f"EncTerrain{world}.att")))
    att = np.frombuffer(attp[4:4 + 65536], np.uint8).reshape(S, S).copy()
    return l1, l2, al, att

def dilate(mask, it=1):
    m = mask.copy()
    for _ in range(it):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m

def detail(l1, l2, al, base_slot, det_slot, noise, lo=0.58, max_alpha=150):
    m = (l1 == base_slot) & (noise > lo) & (al == 0)
    l2[m] = det_slot
    al[m] = np.clip((noise[m] - lo) * 520, 0, max_alpha).astype(np.uint8)
    return int(m.sum())

def repaint_desert(l1, l2, al, att):
    stats = {}
    n_big = gen.fbm(801, (4, 8, 16))
    n_med = gen.fbm(802, (8, 16, 32))
    # oasis: pasto slot7 -> slot2 (hojas 3D verdes), ruinas slot2 -> slot7
    oasis = l1 == 7
    ruins = l1 == 2
    l1[oasis] = 2
    l1[ruins] = 7
    l2[oasis] = 2; al[oasis] = 0          # alpha 0 = hojas 3D visibles
    l2[ruins] = 7; al[ruins] = 0
    stats["oasis_pasto_a_slot2"] = int(oasis.sum())
    stats["ruinas_a_slot7"] = int(ruins.sum())
    # suavizar el borde del oasis: mayoria 3x3 quita dientes zigzag del blob
    region = gen.dist(90, 150) < 48
    for _ in range(2):
        grass = (l1 == 2).astype(int)
        cnt = sum(np.roll(np.roll(grass, dy, 0), dx, 1)
                  for dy in (-1, 0, 1) for dx in (-1, 0, 1)) - grass
        remove = (l1 == 2) & region & (cnt <= 2)
        add = (l1 != 2) & (l1 != 5) & region & (cnt >= 6)
        l1[remove] = 12; l2[remove] = 12; al[remove] = 0
        l1[add] = 2; l2[add] = 2; al[add] = 0
        stats["oasis_suavizado"] = stats.get("oasis_suavizado", 0) + int(remove.sum() + add.sum())
    # anillo de arena humeda alrededor del agua + transiciones alpha capa2
    water = l1 == 5
    wet = dilate(water, 2) & ~water & (l1 != 2)
    l1[wet] = 12; l2[wet] = 12; al[wet] = 0
    shore = dilate(water, 1) & (l1 == 2)          # pasto pegado al agua
    l1[shore] = 12; l2[shore] = 2; al[shore] = 110   # arena humeda con tinte verde
    fringe = dilate(water, 2) & (l1 == 2)         # segunda fila de pasto
    l2[fringe] = 12; al[fringe] = 55
    edge_out = dilate(l1 == 2, 1) & np.isin(l1, [0, 1, 12]) & (al == 0)
    l2[edge_out] = 2; al[edge_out] = 55           # fleco verde sobre la arena
    water_edge = water & dilate(~water, 1)
    l2[water_edge] = 12; al[water_edge] = 65      # orilla arenosa en el agua
    stats["arena_humeda_oasis"] = int(wet.sum())
    stats["oasis_orilla_alpha"] = int(shore.sum() + fringe.sum() + edge_out.sum() + water_edge.sum())
    # campamento: el blob slot3 domina -> arena dominante, piedra solo centro
    camp = gen.blob(60, 215, 24, 0, 0.08)
    blob3 = l1 == 3
    center = blob3 & (camp < 0.42)
    path_ns = blob3 & (np.abs(X - 60) <= 2) & (Y > 196)
    path_ew = blob3 & (np.abs(Y - 215) <= 2)
    keep = center | path_ns | path_ew
    outer = blob3 & ~keep
    l1[outer & (n_big > 0.5)] = 0
    l1[outer & (n_big <= 0.5)] = 1
    l2[outer] = l1[outer]; al[outer] = 0
    stats["campamento_a_arena"] = int(outer.sum())
    stats["campamento_piedra_centro"] = int(keep.sum())
    # sendero de piedra del campamento al portal sur y al herrero
    sendero = (np.abs(X - 60) <= 1) & (Y >= 215) & (Y <= 248) & (att != 4)
    sendero |= (gen.seg_dist(60, 215, 68, 222) <= 1.2) & (att != 4)
    l1[sendero] = 8; l2[sendero] = 8; al[sendero] = 0
    stats["sendero_campamento"] = int(sendero.sum())
    # ruinas: losas claras en el interior, arena invadiendo bordes
    inner = (l1 == 7) & (gen.blob(128, 42, 34, 0, 0.12) < 0.55) & (n_med > 0.55)
    l1[inner] = 10; l2[inner] = 10; al[inner] = 0
    stats["ruinas_losa_clara"] = int(inner.sum())
    # manchas de ceniza sobre la arena (desierto de CENIZA)
    ash = np.isin(l1, [0, 1]) & (gen.fbm(803, (3, 6)) > 0.68)
    l1[ash] = 13; l2[ash] = 13; al[ash] = 0
    stats["manchas_ceniza"] = int(ash.sum())
    # detalle capa 2 en manchas grandes (rompe repeticion)
    stats["det_cresta"] = detail(l1, l2, al, 0, 9, n_big, 0.67, 110)
    stats["det_arena_oscura"] = detail(l1, l2, al, 0, 1, n_med, 0.66, 120)
    stats["det_ceniza_en_oscura"] = detail(l1, l2, al, 1, 13, n_big, 0.62, 130)
    stats["det_roca_sombra"] = detail(l1, l2, al, 4, 11, n_med, 0.58, 150)
    stats["det_arena_en_roca"] = detail(l1, l2, al, 4, 1, n_big, 0.68, 110)
    stats["det_arena_en_ruinas"] = detail(l1, l2, al, 7, 0, n_med, 0.62, 130)
    stats["det_arena_en_sendero"] = detail(l1, l2, al, 8, 0, n_med, 0.60, 140)
    stats["det_arena_en_camp"] = detail(l1, l2, al, 3, 0, n_med, 0.62, 90)
    stats["det_humeda_en_pasto"] = 0  # pasto con alpha pierde hojas: no tocar
    return stats

def repaint_volcan(l1, l2, al, att):
    stats = {}
    n_big = gen.fbm(3801, (4, 8, 16))
    n_med = gen.fbm(3802, (8, 16, 32))
    # fortaleza: el blob slot3 domina -> ceniza dominante, piedra solo plaza
    fort = gen.blob(215, 235, 24, 0, 0.08)
    blob3 = l1 == 3
    center = blob3 & (fort < 0.45)
    path_ns = blob3 & (np.abs(X - 215) <= 2)
    path_ew = blob3 & (np.abs(Y - 235) <= 2)
    keep = center | path_ns | path_ew
    outer = blob3 & ~keep
    l1[outer & (n_big > 0.48)] = 1
    l1[outer & (n_big <= 0.48)] = 0
    l2[outer] = l1[outer]; al[outer] = 0
    stats["fortaleza_a_ceniza"] = int(outer.sum())
    stats["fortaleza_piedra_plaza"] = int(keep.sum())
    # arena: piedra solo centro, ceniza/brasas en el borde
    arena = gen.blob(205, 200, 40, 0, 0.1)
    blob2 = l1 == 2
    a_outer = blob2 & (arena >= 0.62)
    l1[a_outer & (n_big > 0.55)] = 12
    l1[a_outer & (n_big <= 0.55) & (n_big > 0.38)] = 1
    l1[a_outer & (n_big <= 0.38)] = 0
    l2[a_outer] = l1[a_outer]; al[a_outer] = 0
    stats["arena_borde_a_ceniza"] = int(a_outer.sum())
    # brasas alrededor de la lava (tiles caminables pegados a lava)
    lava = np.isin(l1, [5, 7])
    ember = dilate(lava, 3) & ~lava & np.isin(l1, [0, 1, 4]) & (att != 4) & (n_med > 0.38)
    l1[ember] = 12; l2[ember] = 12; al[ember] = 0
    stats["brasas_junto_lava"] = int(ember.sum())
    # lava visible cerca de fortaleza/arena: solo tiles YA bloqueados se
    # repintan como charco de lava (no se crea suelo caminable de lava)
    near_fort = (gen.dist(215, 235) < 34) & (att == 4) & ~lava
    near_arena = (gen.dist(205, 200) < 48) & (att == 4) & ~lava
    pools = (near_fort | near_arena) & (n_med > 0.42)
    l1[pools & (n_med > 0.62)] = 7
    l1[pools & (n_med <= 0.62)] = 5
    l2[pools] = l1[pools]; al[pools] = 0
    stats["charcos_lava_bloqueados"] = int(pools.sum())
    # canal de crust de lava (caminable, es costra) al este de la arena y
    # al sureste de la fortaleza: la lava se ve en las vistas principales
    canal = gen.path_dist([(238, 168), (244, 200), (240, 232)])
    chan = (canal <= 3.4) & np.isin(l1, [0, 1, 12]) & (att == 0)
    l1[chan] = 5; l2[chan] = 5; al[chan] = 0
    hot = chan & (canal <= 1.5) & (n_med > 0.45)
    l1[hot] = 7; l2[hot] = 7
    stats["canal_crust_lava"] = int(chan.sum())
    stats["canal_lava_brillante"] = int(hot.sum())
    # charcos de crust visibles desde fortaleza (214,228) y arena (205,200):
    # sur/oeste de la fortaleza y flancos entre arena y fortaleza
    pools_c = np.zeros((S, S), bool)
    for cx, cy, r, sd in [(198, 240, 6, 3), (232, 246, 4.5, 4), (191, 224, 5, 5),
                          (188, 213, 6, 6), (223, 213, 6, 7),
                          (206, 242, 5, 8), (199, 230, 4.5, 9), (230, 232, 4, 10),
                          (190, 206, 5, 11), (220, 206, 5, 12)]:
        pools_c |= gen.blob(cx, cy, r, sd) < 1
    pools_c &= (att != 4) & np.isin(l1, [0, 1, 2, 3, 8, 12])  # fortaleza es safezone att=1
    l1[pools_c] = 5; l2[pools_c] = 5; al[pools_c] = 0
    core = pools_c & (n_med > 0.52)
    l1[core] = 7; l2[core] = 7
    stats["charcos_crust_fortaleza_arena"] = int(pools_c.sum())
    stats["charcos_nucleo_brillante"] = int(core.sum())
    # rio de crust por la vista (140,190), tras podar los muros azules
    rio = gen.path_dist([(126, 170), (134, 184), (142, 198), (150, 212)])
    rio_m = (rio <= 2.6) & np.isin(l1, [0, 1, 12]) & (att == 0)
    l1[rio_m] = 5; l2[rio_m] = 5; al[rio_m] = 0
    rio_hot = rio_m & (rio <= 1.1) & (n_med > 0.45)
    l1[rio_hot] = 7; l2[rio_hot] = 7
    stats["rio_crust_vista_140_190"] = int(rio_m.sum())
    # detalle capa 2
    stats["det_ceniza_rojiza"] = detail(l1, l2, al, 0, 9, n_big, 0.60, 140)
    stats["det_brasas"] = detail(l1, l2, al, 0, 12, n_med, 0.68, 130)
    stats["det_ceniza_oscura"] = detail(l1, l2, al, 1, 0, n_med, 0.62, 130)
    stats["det_basalto_en_roca"] = detail(l1, l2, al, 4, 11, n_med, 0.56, 150)
    stats["det_ceniza_en_arena"] = detail(l1, l2, al, 2, 0, n_med, 0.60, 140)
    stats["det_ceniza_en_fort"] = detail(l1, l2, al, 3, 1, n_med, 0.58, 150)
    stats["det_ceniza_en_sendero"] = detail(l1, l2, al, 8, 0, n_med, 0.60, 140)
    stats["det_obsidiana"] = detail(l1, l2, al, 4, 13, n_big, 0.70, 120)
    return stats

# ---------------------------------------------------------- lightmaps
def pool(cx, cy, r):
    return np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * (r / 2.2) ** 2))

def blur_rgb(img, r):
    return np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
                      .filter(ImageFilter.GaussianBlur(r))).astype(float)

CAMP_LANTERNS = [(52, 206), (68, 206), (52, 224), (68, 224), (60, 198), (60, 234),
                 (44, 215), (76, 215), (85, 138)]
FORT_LANTERNS = [(206, 226), (224, 226), (206, 244), (224, 244), (215, 218),
                 (198, 235), (232, 235)]

def softcap(light, knee):
    over = np.maximum(light - knee, 0)
    return np.minimum(light, knee) + over * 0.35

def lightmap_desert(l1):
    (h, walk, rgb), _ = gen.mapa5()
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    slope = np.clip(1.0 - (gx * 1.5 + gy * 2.0), 0.62, 1.22)  # sol bajo oeste
    # atardecer calido, no lavado: base ambar contenida
    light = np.zeros((S, S, 3))
    light[..., 0] = 158 * slope
    light[..., 1] = 120 * slope
    light[..., 2] = 86 * slope
    # sombras de duna mas frias (lado este)
    shade = np.clip((gx * 2.2), 0, 0.5)
    light[..., 0] -= shade * 46; light[..., 1] -= shade * 26; light[..., 2] += shade * 16
    # canon este en sombra
    canyon = gen.path_dist([(215, 0), (200, 70), (225, 140), (205, 210), (220, 255)])
    w = np.clip(1 - canyon / 30, 0, 1)
    light *= (1 - w[..., None] * 0.28)
    light[..., 2] += w * 14
    # oasis fresco: verde-azul, agua con brillo
    oasis = gen.blob(85, 150, 30, 11)
    w = np.clip(1 - oasis, 0, 1) ** 1.5
    light[..., 0] = light[..., 0] * (1 - w * 0.42) + 84 * w
    light[..., 1] = light[..., 1] * (1 - w * 0.25) + 122 * w
    light[..., 2] = light[..., 2] * (1 - w * 0.1) + 112 * w
    water = (l1 == 5).astype(float)
    light += blur_rgb(np.dstack([water * 10, water * 30, water * 38]), 3)
    # ruinas norte: luz rasante fria suave
    w = np.clip(1 - gen.blob(128, 42, 34, 0, 0.12), 0, 1)
    light[..., 0] -= w * 18; light[..., 2] += w * 20
    # campamento: faroles calidos + fragua del herrero
    for x, y in CAMP_LANTERNS:
        w = pool(x, y, 12)
        light[..., 0] += w * 40; light[..., 1] += w * 22; light[..., 2] += w * 6
    w = pool(68, 222, 13)  # herrero
    light[..., 0] += w * 52; light[..., 1] += w * 22; light[..., 2] += w * 4
    return np.clip(softcap(light, 200), 0, 255).astype(np.uint8)

def lightmap_volcan(l1):
    (h, walk, rgb), _ = gen.mapa7()
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    slope = np.clip(1.0 - (gx * 1.3 + gy * 1.7), 0.68, 1.18)
    # base ceniza calida legible (antes casi negra en cliente con mood bajo)
    light = np.zeros((S, S, 3))
    light[..., 0] = 112 * slope
    light[..., 1] = 98 * slope
    light[..., 2] = 92 * slope
    # resplandor de lava: emision desde tiles 5/7 difuminada
    lava = np.isin(l1, [5, 7]).astype(float)
    bright = (l1 == 7).astype(float)
    emit = np.dstack([lava * 190 + bright * 65, lava * 74 + bright * 46, lava * 16])
    light += blur_rgb(emit, 4) * 0.5
    light += blur_rgb(emit, 12) * 0.22
    # crater: nucleo incandescente
    w = pool(72, 66, 34)
    light[..., 0] += w * 120; light[..., 1] += w * 40; light[..., 2] += w * 6
    # fortaleza: faroles + fragua
    for x, y in FORT_LANTERNS:
        w = pool(x, y, 12)
        light[..., 0] += w * 56; light[..., 1] += w * 32; light[..., 2] += w * 10
    w = pool(208, 230, 14)  # herrero de la fortaleza
    light[..., 0] += w * 70; light[..., 1] += w * 30; light[..., 2] += w * 6
    # resplandor calido general fortaleza/arena (charcos de lava cercanos)
    w = pool(215, 235, 30)
    light[..., 0] += w * 20; light[..., 1] += w * 10; light[..., 2] += w * 4
    w = pool(205, 200, 34)
    light[..., 0] += w * 40; light[..., 1] += w * 20; light[..., 2] += w * 6
    # arena de Balgass: braseros perimetrales
    for ang in range(0, 360, 45):
        x = 205 + 20 * math.cos(math.radians(ang)); y = 200 + 20 * math.sin(math.radians(ang))
        w = pool(x, y, 16)
        light[..., 0] += w * 62; light[..., 1] += w * 28; light[..., 2] += w * 6
    return np.clip(softcap(light, 225), 0, 255).astype(np.uint8)

# ------------------------------------------------------------ minimapa
def minimap(l1, l2, al, light, textures, tone_div=200.0, tone_lo=0.45, tone_hi=1.25):
    means = np.zeros((14, 3))
    for slot, (name, img) in textures.items():
        means[slot] = img.reshape(-1, 3).mean(0)
    base = means[l1]
    det = means[l2]
    a = (al.astype(float) / 255)[..., None]
    rgb = base * (1 - a) + det * a
    tone = np.clip(light.astype(float) / tone_div, tone_lo, tone_hi)
    rgb = np.clip(rgb * tone, 0, 255).astype(np.uint8)
    mini = Image.fromarray(rgb).resize((1024, 1024), Image.BILINEAR)
    mini = mini.filter(ImageFilter.GaussianBlur(0.7))
    arr = np.asarray(mini).astype(np.uint8)
    bgra = np.dstack([arr[..., 2], arr[..., 1], arr[..., 0],
                      np.full((1024, 1024), 255, np.uint8)])
    hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", 1024, 1024, 32, 8)
    tga = hdr + bgra[::-1].tobytes()
    return b"\x00\x00\x02\x00" + tga, tga

# ------------------------------------------------------------- objetos
def height_grid(world):
    raw = original(world, "TerrainHeight.OZB")
    return np.frombuffer(raw[1084:1084 + 65536], np.uint8).reshape(S, S).astype(float)

def avoid_points(slug):
    spawns = json.load(open(os.path.join(MAPAS, "spawns.json"), encoding="utf-8"))[slug]
    pts = [(p["x"], p["y"], 6) for p in spawns["npc"] + spawns["portales"]]
    pts += [(z["x"], z["y"], 7) for z in spawns["zonas_spawn"]]
    return pts

def prune_and_add(world, slug, l1, att, prune_types, additions, prune_zones=()):
    """additions: [(tipo, x, y, ang, escala)] ya filtradas por el llamador.
    Devuelve (recs, stats). Deriva siempre del .obj original del respaldo."""
    ver, mp, recs = read_obj_from_bytes(original(world, f"EncTerrain{world}.obj"))
    objdir = os.path.join(DATA_COPIES[0], f"Object{world}")
    kept, pruned = [], {}
    for r in recs:
        t = r[0]
        missing = not os.path.exists(os.path.join(objdir, f"Object{t + 1:02d}.bmd"))
        zoned = any(t in zt and math.hypot(r[1] / 100 - zx, r[2] / 100 - zy) <= zr
                    for zt, zx, zy, zr in prune_zones)
        if t in prune_types or missing or zoned:
            key = f"tipo{t}" + ("_zona" if zoned and t not in prune_types
                                else "_sin_bmd" if missing and t not in prune_types else "")
            pruned[key] = pruned.get(key, 0) + 1
        else:
            kept.append(r)
    hb = height_grid(world)
    have = {(r[0], round(r[1] / 100), round(r[2] / 100)) for r in kept}
    added = {}
    for t, x, y, ang, scale in additions:
        xi, yi = int(round(x)), int(round(y))
        if (t, xi, yi) in have or not (3 <= xi < 253 and 3 <= yi < 253):
            continue
        z = float(hb[yi, xi] * 1.5)
        kept.append((t, xi * 100.0, yi * 100.0, z, 0.0, 0.0, float(ang), float(scale)))
        have.add((t, xi, yi))
        added[f"tipo{t}"] = added.get(f"tipo{t}", 0) + 1
    return ver, mp, kept, {"antes": len(recs), "despues": len(kept),
                            "podados": pruned, "anadidos": added}

def read_obj_from_bytes(raw):
    plain = map_decrypt(raw)
    ver, mp, cnt = struct.unpack_from("<BBH", plain, 0)
    recs = [struct.unpack_from("<h3f3ff", plain, 4 + i * 30) for i in range(cnt)]
    return ver, mp, recs

def ring_candidates(cx, cy, r, step_deg, jitter, seed):
    rng = np.random.default_rng(seed)
    out = []
    for ang in range(0, 360, step_deg):
        a = math.radians(ang + rng.uniform(-jitter, jitter))
        rr = r + rng.uniform(-jitter / 3, jitter / 3)
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a), -ang))
    return out

def filter_candidates(cands, l1, att, avoid, allowed_slots=None, need_walk=True):
    out = []
    for x, y, ang in cands:
        xi, yi = int(round(x)), int(round(y))
        if not (4 <= xi < 252 and 4 <= yi < 252):
            continue
        if need_walk and att[yi, xi] == 4:
            continue
        if allowed_slots is not None and int(l1[yi, xi]) not in allowed_slots:
            continue
        if any(math.hypot(x - ax, y - ay) < r for ax, ay, r in avoid):
            continue
        out.append((x, y, ang))
    return out

def desert_additions(l1, att):
    avoid = avoid_points("05-desierto-ceniza")
    adds = []
    # palmeras/arboles del oasis (tipos tree_* de Object9) en el borde verde
    cands = ring_candidates(85, 150, 19, 24, 6, 810) + ring_candidates(85, 150, 24, 36, 6, 811)
    cands = filter_candidates(cands, l1, att, avoid, allowed_slots={0, 1, 2, 12})
    for i, (x, y, ang) in enumerate(cands[:14]):
        adds.append(([15, 16, 17, 18, 19][i % 5], x, y, ang, 1.0 + (i % 3) * 0.15))
    # columnas de ruinas (col.jpg)
    cands = filter_candidates(ring_candidates(128, 42, 24, 45, 4, 812), l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:8]):
        adds.append((9 if i % 2 else 10, x, y, ang + 90, 1.0))
    # rocas (ston.jpg) en campamento, ruinas y canon
    spots = (ring_candidates(60, 215, 20, 40, 5, 813) + ring_candidates(128, 42, 30, 50, 5, 814)
             + [(206, 96, 20), (222, 168, 70), (198, 196, 10), (232, 120, 40)])
    cands = filter_candidates(spots, l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:16]):
        adds.append(([44, 45, 47, 51][i % 4], x, y, ang, 0.9 + (i % 3) * 0.2))
    # campamento legible cerca de la vista (64,212): en Object9 no hay carpa
    # ni barril seguros; se usan banderas grandes, columnas, estatuas,
    # ataudes-caja (casket), rocas y arboles, lejos de NPC (60,208)/(68,222)
    camp = [(48, 54, 204, 0, 2.2), (49, 74, 204, 0, 2.2),
            (49, 54, 220, 0, 2.2), (48, 74, 220, 0, 2.2),      # banderas
            (9, 57, 201, 0, 1.25), (10, 71, 201, 0, 1.25),     # columnas entrada
            (68, 52, 214, 90, 1.1), (69, 76, 214, -90, 1.1),   # estatuas
            (52, 57, 217, 30, 1.6), (55, 59, 219, -20, 1.6),   # cajas/ataudes
            (58, 71, 217, -30, 1.6), (52, 73, 215, 15, 1.6),
            (44, 51, 208, 40, 1.7), (45, 77, 208, -40, 1.7),   # rocas
            (51, 64, 226, 0, 1.7), (44, 58, 228, 20, 1.4),
            (17, 47, 220, 0, 1.35), (19, 81, 220, 0, 1.35)]    # arboles
    adds += camp
    # brillo de faroles del campamento (light01), mas grande y cerca
    for x, y in CAMP_LANTERNS + [(56, 212), (72, 212)]:
        adds.append((82, x, y, 0, 1.8))
    return adds

def volcan_additions(l1, att):
    avoid = avoid_points("07-volcan-infernal")
    adds = []
    walls = [18, 19, 20, 23, 24, 26]
    # muros de la fortaleza (Mcanwall) en el perimetro, hueco al norte (entrada)
    cands = [(x, y, a) for x, y, a in ring_candidates(215, 235, 14, 30, 3, 3810)
             if not (abs(x - 215) < 5 and y < 235)]
    cands = filter_candidates(cands, l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:10]):
        adds.append((walls[i % len(walls)], x, y, ang + 90, 1.25))
    # muros/columnas de la arena
    cands = filter_candidates(ring_candidates(205, 200, 30, 30, 4, 3811), l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:10]):
        adds.append((walls[(i + 2) % len(walls)], x, y, ang + 90, 1.15))
    # cercas de la fortaleza (ming_fence), dentro del encuadre (214,228)
    cands = [(x, y, a) for x, y, a in ring_candidates(215, 235, 11, 45, 4, 3812)
             if not (abs(x - 215) < 4 and y < 235)]
    cands = filter_candidates(cands, l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:7]):
        adds.append(([72, 73, 74][i % 3], x, y, ang + 90, 1.3))
    # rocas/acantilados en arena, fortaleza y crater (sin tipo0: es el muro
    # azul de maquina de la vista (140,190), filas x=137/145 escala 2.48)
    spots = (ring_candidates(205, 200, 34, 36, 6, 3813) + ring_candidates(215, 235, 18, 45, 5, 3814)
             + ring_candidates(72, 66, 26, 45, 5, 3815) + [(150, 196, 30), (170, 214, 80), (188, 226, 10)])
    cands = filter_candidates(spots, l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:22]):
        adds.append(([1, 2, 4, 79][i % 4], x, y, ang, 1.15 + (i % 3) * 0.3))
    # rocas en el borde interior de la arena (vista 205,200 no vacia)
    cands = filter_candidates(ring_candidates(205, 200, 16, 60, 4, 3816), l1, att, avoid)
    for i, (x, y, ang) in enumerate(cands[:6]):
        adds.append(([1, 2, 4, 79][i % 4], x, y, ang, 1.4))
    # sillas junto a la fragua (cho_chair)
    adds.append((3, 204, 238, 45, 1.2))
    adds.append((3, 226, 232, -45, 1.2))
    adds.append((3, 209, 243, 0, 1.2))
    adds.append((3, 219, 243, 0, 1.2))
    return adds

# ------------------------------------------------------------- Look.json
# mood: base/figures/background/sun/shadeCool/brightScale/dynamicGain/shadowKeep
# rangos del cliente: base/figures 0.2-1 (figures>=base), background/sun 0-1,
# shadeCool 0-0.5, brightScale 0.3-1, dynamicGain 0.5-2, shadowKeep 0-1.5
MOODS = {
    0: ("Valle de las Quests — Capital", "outdoor",
        {"mood.base": 0.34, "mood.figures": 0.52, "mood.background": 0.34,
         "mood.sun": 0.22, "mood.shadeCool": 0.5, "mood.brightScale": 0.72,
         "mood.dynamicGain": 2.0}),  # nocturno plaza, recortado a rango valido
    2: ("Cumbres Heladas", "outdoor",
        {"mood.base": 0.52, "mood.figures": 0.68, "mood.background": 0.55,
         "mood.sun": 0.55, "mood.shadeCool": 0.42, "mood.brightScale": 0.82,
         "mood.dynamicGain": 1.4, "mood.shadowKeep": 0.9}),
    7: ("Ciudad Sumergida", "underwater",
        {"mood.base": 0.42, "mood.figures": 0.60, "mood.background": 0.38,
         "mood.sun": 0.30, "mood.shadeCool": 0.48, "mood.brightScale": 0.70,
         "mood.dynamicGain": 1.8}),
    33: ("Selva Oscura", "outdoorDense",
         {"mood.base": 0.40, "mood.figures": 0.58, "mood.background": 0.36,
          "mood.sun": 0.38, "mood.shadeCool": 0.28, "mood.brightScale": 0.74,
          "mood.dynamicGain": 1.9}),
    8: ("Desierto de Ceniza", "outdoor",
        {"mood.base": 0.50, "mood.figures": 0.66, "mood.background": 0.48,
         "mood.sun": 0.50, "mood.shadeCool": 0.05, "mood.brightScale": 0.76,
         "mood.dynamicGain": 1.6, "mood.shadowKeep": 1.0}),  # bajado: arena quemada
    10: ("Islas del Cielo", "sky",
         {"mood.base": 0.72, "mood.figures": 0.82, "mood.background": 0.78,
          "mood.sun": 0.75, "mood.shadeCool": 0.18, "mood.brightScale": 0.95,
          "mood.dynamicGain": 1.3}),
    38: ("Volcán Infernal", "outdoor",
         {"mood.base": 0.52, "mood.figures": 0.68, "mood.background": 0.45,
          "mood.sun": 0.40, "mood.shadeCool": 0.08, "mood.brightScale": 0.85,
          "mood.dynamicGain": 1.8, "mood.shadowKeep": 0.8}),  # subido: fortaleza negra
    1: ("Mazmorra del Inframundo", "enclosed",
        {"mood.base": 0.30, "mood.figures": 0.48, "mood.background": 0.26,
         "mood.sun": 0.20, "mood.shadeCool": 0.35, "mood.brightScale": 0.66,
         "mood.dynamicGain": 2.0}),
}

def apply_look():
    changed = []
    for i, base in enumerate(DATA_COPIES):
        look = os.path.join(base, "Render", "Look.json")
        if not os.path.exists(look):
            continue
        backup_once(look, f"data{i}/Render")
        data = json.load(open(look, encoding="utf-8"))
        for entry in data.get("maps", []):
            maps = entry.get("maps", [])
            if len(maps) == 1 and maps[0] in MOODS:
                name, env, mood = MOODS[maps[0]]
                entry["name"] = name
                entry["environment"] = env
                for k in list(entry):
                    if k.startswith("mood."):
                        del entry[k]
                entry.update(mood)
                changed.append(maps[0])
        with open(look, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
    return sorted(set(changed))

# ------------------------------------------------------------- preview
def preview(desert, volcan):
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    cell, label_h, cols = 190, 22, 7
    rows_tex = 4  # 14+14 texturas en 7 columnas
    W = cols * cell
    top_h = rows_tex * (cell + label_h)
    bot_h = 430
    sheet = Image.new("RGB", (W, top_h + bot_h + 30), (24, 22, 26))
    d = ImageDraw.Draw(sheet)
    items = ([(f"D{slot} {name}", img) for slot, (name, img) in sorted(desert[0].items())]
             + [(f"V{slot} {name}", img) for slot, (name, img) in sorted(volcan[0].items())])
    for i, (name, img) in enumerate(items):
        x = (i % cols) * cell; y = (i // cols) * (cell + label_h)
        # mosaico 2x2 reducido: se ve la repeticion real
        tile = Image.fromarray(img).resize((cell // 2, cell // 2), Image.BILINEAR)
        for dy in (0, cell // 2):
            for dx in (0, cell // 2):
                sheet.paste(tile, (x + dx, y + dy))
        d.rectangle([x, y + cell, x + cell, y + cell + label_h], fill=(38, 34, 40))
        d.text((x + 4, y + cell + 5), name[:34], fill=(235, 225, 210))
    y0 = top_h + 10
    panels = [("Desierto lightmap", desert[1]), ("Desierto minimapa", desert[2]),
              ("Volcan lightmap", volcan[1]), ("Volcan minimapa", volcan[2])]
    pw = W // 4
    for i, (name, img) in enumerate(panels):
        im = Image.fromarray(img).resize((pw - 8, bot_h - 30), Image.BILINEAR)
        sheet.paste(im, (i * pw + 4, y0))
        d.text((i * pw + 8, y0 + bot_h - 24), name, fill=(235, 225, 210))
    path = os.path.join(PREVIEW_DIR, "preview-c.png")
    sheet.save(path)
    return path

def minimap_rgb(ozt_bytes):
    im = Image.open(io.BytesIO(ozt_bytes[4:])); im.load()
    return np.asarray(im.convert("RGB"))[::-1].copy()

# ------------------------------------------------------------- main
def process(world, slug, textures, repaint, lightmap_fn, prune_types, additions_fn,
            blade_specs, tone=(200.0, 0.45, 1.25), prune_zones=()):
    # respaldo previo de todo lo que se pisa (primera corrida)
    names = [f"{s}.OZJ" for s in SLOT_FILES] + [
        f"EncTerrain{world}.map", f"EncTerrain{world}.obj", "TerrainLight.OZJ",
        "mini_map.OZT", "mini_map.tga", "TileGrass01.OZT", "TileGrass02.OZT",
        "TileGrass03.OZT"]
    # respaldo solo en la primera corrida (si ya existe el .map respaldado,
    # no volver a respaldar: contaminaria con archivos nuevos nuestros)
    if not os.path.exists(os.path.join(BACKUP, f"data0/World{world}", f"EncTerrain{world}.map")):
        for i, base in enumerate(DATA_COPIES):
            for name in names:
                backup_once(os.path.join(base, f"World{world}", name), f"data{i}/World{world}")
    l1, l2, al, att = read_layers(world)
    stats = repaint(l1, l2, al, att)
    light = lightmap_fn(l1)
    # texturas pintadas a 512, instaladas reescaladas a 256
    for slot, (name, img) in textures.items():
        small = np.asarray(Image.fromarray(img).resize((256, 256), Image.LANCZOS))
        install(world, f"{SLOT_FILES[slot]}.OZJ", ozj_bytes(small))
    # hojas 3D por slot 0/1/2
    for fname, data in blade_specs.items():
        install(world, fname, data)
    # tiles repintados (la caminabilidad .att no se toca)
    plain_map = bytes([0, world]) + l1.tobytes() + l2.tobytes() + al.tobytes()
    install(world, f"EncTerrain{world}.map", map_encrypt(plain_map))
    install(world, "TerrainLight.OZJ", ozj_bytes(light))
    ozt, tga = minimap(l1, l2, al, light, textures, *tone)
    install(world, "mini_map.OZT", ozt)
    install(world, "mini_map.tga", tga)
    ver, mp, recs, obj_stats = prune_and_add(
        world, slug, l1, att, prune_types, additions_fn(l1, att), prune_zones)
    install(world, f"EncTerrain{world}.obj", write_obj(ver, mp, recs))
    dist = {int(k): int(v) for k, v in zip(*np.unique(l1, return_counts=True))}
    return {"tiles": stats, "objetos": obj_stats, "distribucion_l1": dist,
            "lightmap_media": [round(float(light[..., c].mean()), 1) for c in range(3)]}, \
           (textures, light, minimap_rgb(ozt))

def main():
    report = {}
    desert_tex = desert_textures()
    volcan_tex = volcan_textures()
    report["desierto"], desert_prev = process(
        9, "05-desierto-ceniza", desert_tex, repaint_desert, lightmap_desert,
        prune_types={61, 65, 66, 67},  # engranajes de maquina (gear*)
        prune_zones=[({32, 40, 56}, 64, 212, 17)],  # test* invisibles en campamento
        additions_fn=desert_additions,
        blade_specs={
            "TileGrass02.OZT": blade_texture(820, 40, [(168, 140, 92), (140, 116, 76), (190, 162, 110)], 0.35),
            "TileGrass03.OZT": blade_texture(821, 96, [(52, 140, 62), (84, 176, 84), (120, 200, 104), (70, 156, 70)], 1.6),
        })  # TileGrass01.OZT original (tufts secos slot0) se conserva
    report["volcan"], volcan_prev = process(
        39, "07-volcan-infernal", volcan_tex, repaint_volcan, lightmap_volcan,
        prune_types={10, 76,      # cristal azul (song_k21crystal / songk3crystal)
                     27, 44,      # maquina Kanturu (song_k22machine)
                     57, 59, 60, 61, 64,  # tuberias industriales (Mpipe)
                     5, 6, 8, 9},         # estatuas gigantes Kanturu
        # vista (140,190): muros azules tipo0 + piezas maquina 48/49/55/56/80-83
        prune_zones=[({0, 48, 49, 55, 56, 80, 81, 82, 83}, 140, 190, 24)],
        additions_fn=volcan_additions,
        blade_specs={
            "TileGrass01.OZT": blade_texture(3820, 36, [(66, 56, 52), (92, 74, 62), (120, 88, 66)], 0.3),
            "TileGrass02.OZT": blade_texture(3821, 36, [(84, 72, 66), (110, 92, 78)], 0.25),
            "TileGrass03.OZT": blade_texture(3822, 36, [(58, 50, 50), (88, 66, 56)], 0.25),
        }, tone=(115.0, 0.62, 1.55))
    report["look_moods"] = apply_look()
    path = preview(desert_prev, volcan_prev)
    print(json.dumps(report, indent=1, ensure_ascii=False))
    print("preview:", path)
    print("OK arte final C")

if __name__ == "__main__":
    main()
