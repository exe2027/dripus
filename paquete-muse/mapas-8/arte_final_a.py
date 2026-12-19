#!/usr/bin/env python3
"""DRIPUS arte final mapas frente A: Capital (World1), Islas (World11),
Mazmorra (World2). Solo datos cliente, ambas copias de Data.

- Texturas de tile 512x512 pintadas procedural multicapa (fbm periodico,
  voronoi irregular, grietas, manchas, brillo de borde, detalle fino).
  Limite cliente verificado en codigo: kBitmapMaximum 1024
  (Render/Sprites/BitmapTextureLimits.h); tiles se cargan GL_NEAREST/REPEAT.
- Repintado de capas EncTerrain.map (sin tocar .att: caminabilidad intacta):
  Capital sin banda calida en plaza, anillo de fuente, bordes suaves;
  Islas transicion pasto->roca->nube con capa2 alpha + anti-damero;
  Mazmorra detalle de losas, calor junto a lava, camara boss.
- TerrainLight.OZJ nuevos (noche capital / cielo luminoso / antorchas).
- Minimapas (capital nocturno; islas y mazmorra a tono).
- Objetos de contexto cerca de NPC/centros sin taparlos (tipos ya cargados
  por el cliente en cada mundo; Object11 sin tipo 11 = Object12.bmd ausente).
Respaldo previo en respaldo-antes-arte-final/a/ (solo primera corrida).
Idempotente DESDE RESPALDO: cada corrida restaura primero los archivos
respaldados de World1/11/2 en ambas Data y reaplica todo; asi podar un
tipo de objeto o un anillo de capa surte efecto y nada se acumula.
Correccion tras captura cliente Capital (18-dic): sin anillo de agua
slot5 en la fuente (solo piedra irregular; agua dentro del modelo),
podados tipos flotantes 95/96/97/110/127-129/133/144-146, noche mas
oscura y calida (base lightmap baja, charcos de farol mas fuertes).
NO toca Look.json ni otros World. Lluvia/remolinos de Islas son codigo
(MainScene RequireLeavesEffect + particulas nube tipos 0-5): no se tocan.
Correccion tras captura cliente real (18-dic, 2a vuelta):
- Tiles se pintan a 512 pero se escriben a 256 (512 satura memoria del
  cliente); pasada final reescala todo Tile*.OZJ de World1/11/2 a 256.
- Islas: slot6 madera SOLO en puentes reales (nube a ambos lados en
  <=7 tiles: 408 de 4516); el resto del camino = pasto claro con nucleo
  de santuario estrecho. Franja bloqueada (att=8) mas alla de 1 tile de
  lo caminable = nube, para que la nube se vea en los bordes; velos de
  nube en capa2 sobre el pasto; pasto/nube aclarados; sin anillo de
  objetos anadido (pilares blancos quemados junto a llegada/central).
- Mazmorra: losas grandes gris azulado (sin morado/marron craquelado
  fino: menos celdas, menos grieta, menos moteado), luz base neutra
  mas clara, antorchas explicitas en entrada y corredor/salas.
- Capital: podado tipo143 (alfombras/bancos planos ornamentados, los
  anadidos y los 4 del respaldo) y tipo142 en la plaza; fuera las
  carpas norte pegadas a fragua/pociones (pilar marron en encuadre).
"""
import io, json, math, os, shutil, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.environ.get("DRIPUS_MAPAS", os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","mapas-8")))
from integrar_mapas import (DATA_COPIES, MAPAS, SLOT_FILES, MAP_TILES,
                            map_decrypt, map_encrypt, ozj_bytes, read_obj,
                            write_obj, pnoise, pfbm, voronoi, mix)
import generar_mapas as gen

BACKUP = os.path.join(MAPAS, "respaldo-antes-arte-final", "a")
PREVIEW = os.path.join(MAPAS, "capturas-arte-final", "preview-a.png")
S = 256
T = 512
Y, X = np.mgrid[0:S, 0:S].astype(np.float64)

# ------------------------------------------------------------ pintura 512
def fbm(seed, octaves=(4, 8, 16, 32, 64, 128)):
    return pfbm(seed, octaves, T)

def ridge(seed, octaves=(4, 8, 16, 32)):
    return 1 - np.abs(2 * pfbm(seed, octaves, T) - 1)

def finish(img, seed, grain=0.10, vig=0.0, speckle=1.0):
    """Grano fino + manchas grandes: nada liso. speckle<1 = menos
    moteado fino (mazmorra: el moteado leia craquelado)."""
    img = img * (0.92 + grain * 2 * (fbm(seed + 77, (64, 128, 256)) - 0.5))[..., None]
    img = img * (0.90 + 0.20 * fbm(seed + 78, (2, 4, 8)))[..., None]
    sp = pnoise(seed + 79, 256, T)
    img = mix(img, img * 1.25 + 8, np.clip((sp - 0.78) * 3, 0, 0.5) * speckle)
    img = mix(img, img * 0.62, np.clip((0.22 - sp) * 3, 0, 0.5) * speckle)
    return np.clip(img, 0, 255)

def stone_cells(seed, cells, dark, light, warm=(0, 0, 0), mortar=0.42,
                moss=0.0, crack_glow=None, bevel=0.35, crack=1.0,
                grain=0.10, speckle=1.0):
    """Losas/adoquines irregulares voronoi: tono por celda, junta oscura,
    bisel claro, grietas finas, manchas. Sin grilla."""
    edge, tone = voronoi(seed, cells, T)
    n = fbm(seed + 3)
    n2 = fbm(seed + 4, (16, 32, 64, 128))
    hue = (tone - 0.5)[..., None] * np.array(warm, float)
    img = mix(np.array(dark, float), np.array(light, float),
              np.clip(0.14 + tone * 0.52 + n * 0.38, 0, 1)) + hue
    # domo por celda: centro claro, borde en sombra (volumen pintado)
    dome = np.clip(edge / (T / cells * 0.55), 0, 1)
    img *= (0.86 + 0.20 * dome)[..., None]
    bev = np.clip(1 - np.abs(edge - 3.0) / 2.4, 0, 1)
    img = mix(img, np.array(light, float) * 1.28 + 14, bev * bevel)
    joint = np.clip(1 - edge / 2.0, 0, 1)
    img = mix(img, np.array(dark, float) * mortar, joint * 0.92)
    if moss > 0:
        m = joint * np.clip((fbm(seed + 5, (8, 16, 32)) - 0.42) * 2.4, 0, 1)
        img = mix(img, (46, 92, 44), m * moss)
    cr = np.clip((ridge(seed + 6, (8, 16, 32, 64)) - 0.965) * 22, 0, 1)
    img = mix(img, np.array(dark, float) * 0.4, cr * 0.75 * crack)
    if crack_glow is not None:
        g = np.clip((ridge(seed + 9, (4, 8, 16)) - 0.982) * 34, 0, 1)
        img = mix(img, crack_glow, g * 0.95)
        img = mix(img, np.array(crack_glow, float) * 0.55,
                  np.clip((ridge(seed + 9, (4, 8, 16)) - 0.945) * 14, 0, 1) * 0.5)
    img *= (0.88 + 0.24 * n2)[..., None]
    return finish(img, seed, grain=grain, speckle=speckle)

def grass_paint(seed, dark, light, flower=None, dirt=0.35):
    n = fbm(seed)
    img = mix(dark, light, np.clip((n - 0.22) * 1.7, 0, 1))
    # matas: ruido estirado en diagonal (periodico via roll por filas)
    blades = pnoise(seed + 11, 128, T)
    blades = np.roll(blades, np.arange(T) // 3, axis=1)
    img = mix(img, np.array(light) * 1.22 + 6, np.clip((blades - 0.60) * 2.6, 0, 0.6))
    img = mix(img, np.array(dark) * 0.66, np.clip((0.40 - blades) * 2.4, 0, 0.7))
    patch = np.clip((fbm(seed + 12, (4, 8, 16)) - 0.60) * 2.6, 0, 1)
    img = mix(img, (96, 78, 52), patch * dirt * 0.55)               # tierra pelada
    patch2 = np.clip((0.40 - fbm(seed + 13, (4, 8, 16))) * 2.6, 0, 1)
    img = mix(img, (30, 74, 52), patch2 * 0.55)              # musgo humedo
    if flower is not None:
        fl = pnoise(seed + 14, 256, T)
        img = mix(img, flower, np.clip((fl - 0.90) * 9, 0, 1) * 0.9)
        fl2 = pnoise(seed + 15, 256, T)
        img = mix(img, (240, 226, 170), np.clip((fl2 - 0.92) * 10, 0, 1) * 0.8)
    # piedrecillas
    peb = np.clip((pnoise(seed + 16, 192, T) - 0.86) * 6, 0, 1)
    img = mix(img, (150, 146, 138), peb * 0.55)
    return finish(img, seed, grain=0.13)

def rock_paint(seed, dark, light, moss=0.3, strata=0.09):
    r = ridge(seed + 21, (4, 8, 16, 32))
    n = fbm(seed + 22)
    yy = np.mgrid[0:T, 0:T][0] / T
    band = 0.5 + 0.5 * np.sin((yy * 7 + n * 3.4) * 2 * np.pi)
    img = mix(dark, light, np.clip(r ** 1.5 * 0.85 + band * strata - 0.12, 0, 1))
    cr = np.clip((ridge(seed + 23, (8, 16, 32, 64)) - 0.955) * 18, 0, 1)
    img = mix(img, np.array(dark) * 0.42, cr * 0.85)
    hi = np.clip((r - 0.90) * 8, 0, 1)
    img = mix(img, np.array(light) * 1.3 + 16, hi * 0.6)
    m = np.clip((fbm(seed + 24, (8, 16, 32)) - 0.55) * 2.4, 0, 1) * (1 - r)
    img = mix(img, (52, 96, 50), m * moss)
    return finish(img, seed)

def wood_paint(seed, dark=(98, 76, 54), light=(178, 144, 100)):
    # madera deslavada clara: la anterior saturada dominaba la pantalla
    n = fbm(seed + 31, (4, 8, 16, 32))
    yy, xx = np.mgrid[0:T, 0:T].astype(float)
    warp = (n - 0.5) * 26
    plank_h = T / 18.0
    row = np.floor((yy + warp) / plank_h)
    frac = ((yy + warp) % plank_h) / plank_h
    tone = (np.sin(row * 12.9898) * 43758.5453) % 1.0
    grain = 0.5 + 0.5 * np.sin((yy * 1.9 + warp * 3.1 + fbm(seed + 32, (32, 64)) * 30))
    img = mix(dark, light, np.clip(0.18 + tone * 0.42 + grain * 0.34, 0, 1))
    joint = np.clip(1 - np.minimum(frac, 1 - frac) * plank_h / 3.0, 0, 1)
    img = mix(img, np.array(dark) * 0.42, joint * 0.92)
    bev = np.clip(1 - np.abs(frac * plank_h - 5) / 3.0, 0, 1)
    img = mix(img, np.array(light) * 1.22, bev * 0.4)
    # extremos de tablon desfasados + clavos
    seam_x = (row * 173) % T
    seam = np.clip(1 - np.abs(((xx - seam_x + T / 2) % T) - T / 2) / 2.5, 0, 1)
    img = mix(img, np.array(dark) * 0.45, seam * 0.85)
    knot = np.clip((pnoise(seed + 33, 24, T) - 0.86) * 7, 0, 1)
    img = mix(img, (58, 38, 22), knot * 0.8)
    nail = np.clip((pnoise(seed + 34, 96, T) - 0.94) * 14, 0, 1)
    img = mix(img, (40, 40, 46), nail * 0.9)
    worn = np.clip((fbm(seed + 35, (8, 16, 32)) - 0.58) * 2.4, 0, 1)
    img = mix(img, (176, 150, 112), worn * 0.35)
    return finish(img, seed)

def water_paint(seed, deep=(8, 44, 86), glow=(64, 190, 240)):
    n = fbm(seed + 41, (4, 8, 16, 32))
    edge, tone = voronoi(seed + 42, 9, T)
    caustic = np.clip(1 - edge / 5.0, 0, 1) ** 1.6
    img = mix(deep, (26, 96, 150), np.clip(n * 1.25 - 0.1, 0, 1))
    img = mix(img, glow, caustic * (0.22 + 0.34 * tone))
    spark = np.clip((pnoise(seed + 43, 192, T) - 0.90) * 9, 0, 1)
    img = mix(img, (210, 245, 255), spark * 0.85)
    foam = np.clip((fbm(seed + 44, (16, 32, 64)) - 0.68) * 3.2, 0, 1)
    img = mix(img, (170, 225, 245), foam * 0.4)
    return finish(img, seed, grain=0.05)

def cloud_paint(seed, shadow=(182, 200, 234), mid=(228, 241, 252), top=(255, 253, 248)):
    # volumen: fbm deformado, sombras violetas en valles, rim calido arriba
    warp = fbm(seed + 51, (4, 8, 16))
    base = fbm(seed + 52, (3, 6, 12, 24, 48))
    shifted = np.roll(base, 40, axis=0)
    hgt = np.clip(base * 0.75 + warp * 0.45 - 0.08, 0, 1)
    img = mix(shadow, mid, np.clip(hgt * 1.7 - 0.12, 0, 1))
    img = mix(img, top, np.clip((hgt - 0.62) * 2.6, 0, 1))
    shade = np.clip((shifted - base - 0.06) * 3.4, 0, 1)   # ladera en sombra
    img = mix(img, (150, 168, 214), shade * 0.26)
    rim = np.clip((base - shifted - 0.10) * 3.6, 0, 1) * np.clip((hgt - 0.45) * 2, 0, 1)
    img = mix(img, (255, 232, 196), rim * 0.65)
    puff = np.clip((fbm(seed + 53, (12, 24, 48, 96)) - 0.58) * 2.6, 0, 1)
    img = mix(img, top, puff * 0.35)
    deep = np.clip((0.34 - hgt) * 2.6, 0, 1)
    img = mix(img, (152, 172, 218), deep * 0.26)
    return finish(img, seed, grain=0.045, speckle=0.5)

def lava_paint(seed):
    edge, tone = voronoi(seed + 61, 8, T)
    n = fbm(seed + 62, (8, 16, 32, 64))
    crust = mix((38, 28, 30), (96, 52, 40), np.clip(tone * 0.7 + n * 0.5 - 0.1, 0, 1))
    img = crust
    glow_band = np.clip(1 - edge / 13.0, 0, 1)
    img = mix(img, (214, 74, 14), glow_band ** 1.4 * 0.95)
    core = np.clip(1 - edge / 4.5, 0, 1)
    img = mix(img, (255, 176, 52), core)
    white = np.clip(1 - edge / 1.8, 0, 1)
    img = mix(img, (255, 238, 170), white * 0.95)
    bub = np.clip((pnoise(seed + 63, 128, T) - 0.88) * 8, 0, 1)
    img = mix(img, (255, 150, 40), bub * 0.8)
    return finish(img, seed, grain=0.06)

def ground_paint(seed, dark, light, pebbles=0.6):
    n = fbm(seed + 71)
    img = mix(dark, light, np.clip((n - 0.24) * 1.6, 0, 1))
    edge, tone = voronoi(seed + 72, 22, T)
    img = mix(img, np.array(light) * 1.12, np.clip(1 - edge / 3, 0, 1) * 0.25)
    peb = np.clip((pnoise(seed + 73, 160, T) - 0.84) * 6, 0, 1)
    img = mix(img, (168, 158, 142), peb * pebbles)
    dark_sp = np.clip((fbm(seed + 74, (8, 16, 32)) - 0.62) * 2.6, 0, 1)
    img = mix(img, np.array(dark) * 0.7, dark_sp * 0.6)
    return finish(img, seed, grain=0.14)

# kind (de MAP_TILES) -> pintor arte final. map_id desambigua kinds
# compartidos (grass_dark: noche en Capital, claro en Islas; wall_dark:
# muro en Capital, techo de muro/losa grande en Mazmorra).
def paint_kind(kind, seed, map_id=None):
    if kind == "cobble_dark":   # plaza NOCHE: adoquin azul-gris legible
        return stone_cells(seed, 14, (36, 41, 57), (88, 94, 116),
                           warm=(18, 9, -8), moss=0.3, crack=0.5, speckle=0.6)
    if kind == "cobble_warm":   # mismo adoquin, desgaste calido leve (sin banda)
        return stone_cells(seed, 14, (44, 44, 56), (98, 94, 104),
                           warm=(24, 12, -14), moss=0.25, crack=0.5, speckle=0.6)
    if kind == "grass":         # pasto capital de noche (Islas va aparte)
        return grass_paint(seed, (19, 44, 26), (46, 80, 40), flower=(220, 196, 120))
    if kind == "island_grass":  # pasto claro de dia (antes oscuro saturado)
        return grass_paint(seed, (46, 102, 54), (110, 172, 86),
                          flower=(240, 160, 198), dirt=0.18)
    if kind == "grass_dark" and map_id == 10:   # parche algo mas profundo, claro
        return grass_paint(seed, (54, 112, 60), (98, 158, 80),
                          flower=(240, 226, 170), dirt=0.18)
    if kind in ("grass_dark", "jungle", "jungle_dark", "pine_floor", "oasis_grass"):
        return grass_paint(seed, (24, 58, 34), (66, 112, 56), dirt=0.45)
    if kind == "dirt":
        return ground_paint(seed, (88, 72, 54), (146, 122, 92))
    if kind == "road":
        return ground_paint(seed, (104, 88, 64), (172, 148, 110))
    if kind == "sand":
        return ground_paint(seed, (150, 122, 84), (214, 184, 132), pebbles=0.35)
    if kind == "water":
        return water_paint(seed, deep=(6, 32, 64), glow=(46, 146, 200))
    if kind == "deepwater":
        return water_paint(seed, deep=(6, 30, 66), glow=(44, 140, 200))
    if kind == "wood":
        return wood_paint(seed)
    if kind == "cloud":
        return cloud_paint(seed)
    if kind == "sky":
        return cloud_paint(seed, shadow=(140, 172, 222), mid=(200, 226, 250))
    if kind == "shrine_stone":  # santuario claro, losas grandes
        return stone_cells(seed, 8, (152, 138, 114), (234, 218, 186),
                           warm=(22, 10, -18), moss=0.3, bevel=0.5,
                           crack=0.4, speckle=0.5)
    if kind == "stone_light":   # anillo fuente: clara pero nocturna
        return stone_cells(seed, 10, (84, 86, 96), (146, 148, 156),
                           warm=(16, 9, -8), moss=0.25, crack=0.5, speckle=0.6)
    if kind == "edge_rock":
        return rock_paint(seed, (112, 98, 82), (196, 176, 146), moss=0.45)
    if kind == "dungeon_floor":   # losas GRANDES gris azulado, sin craquelado
        return stone_cells(seed, 6, (64, 71, 88), (132, 140, 160),
                           warm=(-8, -2, 14), moss=0.12, bevel=0.45,
                           crack=0.22, grain=0.05, speckle=0.3)
    if kind == "dungeon_floor2":
        return stone_cells(seed, 6, (56, 63, 80), (118, 126, 148),
                           warm=(-6, 0, 16), moss=0.16, bevel=0.45,
                           crack=0.22, grain=0.05, speckle=0.3)
    if kind == "boss_floor":
        return stone_cells(seed, 6, (74, 60, 74), (142, 106, 112),
                           warm=(26, 4, -4), moss=0.1,
                           crack_glow=(255, 140, 44), bevel=0.5,
                           crack=0.3, grain=0.05, speckle=0.35)
    if kind == "wall_dark" and map_id == 1:  # techo de muro = losa grande oscura
        return stone_cells(seed, 6, (46, 52, 68), (100, 108, 128),
                           warm=(-8, -2, 14), moss=0.14, mortar=0.4,
                           crack=0.25, grain=0.05, speckle=0.3)
    if kind == "wall_dark":
        return stone_cells(seed, 10, (38, 39, 52), (86, 87, 104),
                           warm=(6, 3, 10), moss=0.4, mortar=0.38,
                           crack=0.5, speckle=0.6)
    if kind == "lava":
        return lava_paint(seed)
    if kind == "lava_bright":
        return lava_paint(seed + 5)
    if kind in ("rock", "rock_dark", "rock_desert", "rock_volc"):
        return rock_paint(seed, (58, 58, 68), (142, 140, 148), moss=0.4)
    return ground_paint(seed, (90, 84, 76), (160, 150, 136))


# ------------------------------------------------------------ utilidades
def backup(path, tag):
    if not os.path.exists(path):
        return
    dst = os.path.join(BACKUP, tag, os.path.basename(path))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        shutil.copy2(path, dst)

def read_layers(world):
    p = map_decrypt(open(os.path.join(DATA_COPIES[0], f"World{world}",
                                      f"EncTerrain{world}.map"), "rb").read())
    l = [np.frombuffer(p[2 + i * 65536:2 + (i + 1) * 65536],
                       dtype=np.uint8).reshape(S, S).copy() for i in range(3)]
    return p[:2], l

def read_att(world):
    from integrar_mapas import bux
    raw = map_decrypt(open(os.path.join(DATA_COPIES[0], f"World{world}",
                                        f"EncTerrain{world}.att"), "rb").read())
    return np.frombuffer(bux(raw)[4:4 + 65536], dtype=np.uint8).reshape(S, S)

def read_hb(world):
    raw = open(os.path.join(DATA_COPIES[0], f"World{world}",
                            "TerrainHeight.OZB"), "rb").read()
    return np.frombuffer(raw[1084:1084 + 65536], dtype=np.uint8).reshape(S, S)

def dist_to(mask):
    """Distancia aprox (BFS chamfer 2 pasadas) a la mascara."""
    d = np.where(mask, 0.0, 999.0)
    for _ in range(2):
        d[1:, :] = np.minimum(d[1:, :], d[:-1, :] + 1)
        d[:-1, :] = np.minimum(d[:-1, :], d[1:, :] + 1)
        d[:, 1:] = np.minimum(d[:, 1:], d[:, :-1] + 1)
        d[:, :-1] = np.minimum(d[:, :-1], d[:, 1:] + 1)
        d[1:, 1:] = np.minimum(d[1:, 1:], d[:-1, :-1] + 1.41)
        d[:-1, :-1] = np.minimum(d[:-1, :-1], d[1:, 1:] + 1.41)
        d[1:, :-1] = np.minimum(d[1:, :-1], d[:-1, 1:] + 1.41)
        d[:-1, 1:] = np.minimum(d[:-1, 1:], d[1:, :-1] + 1.41)
    return d

def majority_smooth(l1, pair, passes=8):
    """Quita damero de 1 tile entre dos slots (solo esos dos)."""
    a, b = pair
    for _ in range(passes):
        cnt_b = np.zeros((S, S), int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    cnt_b += (np.roll(np.roll(l1, dy, 0), dx, 1) == b)
        flip = (l1 == a) & (cnt_b >= 6)
        flip |= (l1 == b) & (cnt_b <= 2) & (np.roll(np.roll(l1, 1, 0), 0, 1) == a)
        l1[flip] = np.where(l1[flip] == a, b, a)
    return l1

def pool(cx, cy, r):
    return np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * (r / 2.2) ** 2))

def blur(a, r=2.0):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(float)

# ------------------------------------------------------------ capas
def layers_capital(l1, l2, al, att=None):
    d = np.hypot(X - 128, Y - 118)
    noise = pfbm(4242, (8, 16, 32))
    # 1) fuera banda calida: plaza = adoquin oscuro, desgaste calido en capa2
    plaza = (d < 36) & np.isin(l1, (3, 4, 5, 10))
    l1[plaza] = 3
    l2[plaza] = 4
    al[plaza] = np.clip((noise[plaza] - 0.42) * 300, 0, 120).astype(np.uint8)
    # 2) fuente SIN anillo de agua (se leia damero azul cuadrado): solo
    #    piedra oscura/clara con borde irregular por ruido; el agua queda
    #    dentro del modelo de la fuente. Nada de slot5 cerca (d<10).
    dp = d + (noise - 0.5) * 2.6
    basin = dp < 4.6
    l1[basin] = 3; l2[basin] = 10
    al[basin] = np.clip((noise[basin] - 0.45) * 260, 0, 95).astype(np.uint8)
    ring = (dp >= 4.6) & (dp < 7.6)
    l1[ring] = 10; l2[ring] = 3
    al[ring] = np.clip((noise[ring] - 0.38) * 300, 0, 145).astype(np.uint8)
    fade = (dp >= 7.6) & (dp < 9.4)
    l1[fade] = 3; l2[fade] = 10
    al[fade] = np.clip((9.4 - dp[fade]) / 1.8 * 120 + (noise[fade] - 0.5) * 70,
                       0, 150).astype(np.uint8)
    # 3) borde plaza->pasto suave (capa2 pasto con alpha por ruido/distancia)
    edge = (d >= 36) & (d < 43) & np.isin(l1, (3, 4))
    l2[edge] = 0
    al[edge] = np.clip((d[edge] - 36) / 7 * 170 + (noise[edge] - 0.5) * 90,
                       0, 200).astype(np.uint8)
    # 4) caminos fuera de plaza: desgaste de tierra en capa2, sin banda dura
    road = (l1 == 4) & (d >= 43)
    l2[road] = 2
    al[road] = np.clip((noise[road] - 0.45) * 320, 0, 130).astype(np.uint8)
    # 5) pasto: anti-damero + manchas capa2
    l1 = majority_smooth(l1, (0, 1))
    m = (l1 == 0) & (noise > 0.56)
    l2[m] = 1; al[m] = np.clip((noise[m] - 0.56) * 420, 0, 150).astype(np.uint8)
    m = (l1 == 1) & (noise < 0.42)
    l2[m] = 0; al[m] = np.clip((0.42 - noise[m]) * 420, 0, 140).astype(np.uint8)
    return l1, l2, al

def _shift(m, dy, dx):
    out = np.zeros_like(m)
    out[max(0, dy):S + min(0, dy), max(0, dx):S + min(0, dx)] = \
        m[max(0, -dy):S + min(0, -dy), max(0, -dx):S + min(0, -dx)]
    return out

def _any_dir(m, dx, dy, r=7):
    o = np.zeros_like(m)
    for k in range(1, r + 1):
        o |= _shift(m, dy * k, dx * k)
    return o

def layers_islas(l1, l2, al, att=None):
    """Madera solo en puentes reales; resto pasto claro + santuario
    estrecho; nube en bordes. Capa2/alpha se rehacen desde cero (la
    heredada dejaba rombos de roca sueltos sobre el pasto)."""
    orig = l1.copy()
    noise = pfbm(5151, (8, 16, 32))
    wisp = pfbm(5152, (3, 6, 12))
    cloud0 = np.isin(orig, (4, 5))
    walk = np.isin(att, (0, 1)) if att is not None else ~cloud0
    d_walk = dist_to(walk)
    d_cloud0 = dist_to(cloud0)
    d_nonwood = dist_to(orig != 6)
    # puente real: madera con nube a AMBOS lados (eje o diagonal, <=7)
    bridge = (orig == 6) & (
        (_any_dir(cloud0, 1, 0) & _any_dir(cloud0, -1, 0)) |
        (_any_dir(cloud0, 0, 1) & _any_dir(cloud0, 0, -1)) |
        (_any_dir(cloud0, 1, 1) & _any_dir(cloud0, -1, -1)) |
        (_any_dir(cloud0, 1, -1) & _any_dir(cloud0, -1, 1)))
    l1 = orig.copy()
    # franja bloqueada lejos de lo caminable = nube (borde visible)
    fringe = (~walk) & np.isin(orig, (0, 1, 2, 3, 6)) & (d_walk > 1.6) & (~bridge)
    l1[fringe] = 4
    # camino de madera que no es puente: pasto, nucleo = santuario
    road = (orig == 6) & (~bridge) & (~fringe)
    l1[road] = 0
    l1[road & (d_nonwood >= 2.2)] = 2
    l1[orig == 1] = 0                       # pasto oscuro -> pasto claro
    m = (orig == 3) & walk & (d_cloud0 > 2.6)
    l1[m] = 0                               # roca interior -> pasto
    l1[orig == 5] = 4                       # cielo -> nube
    for pair in ((0, 2), (0, 4), (2, 4), (0, 3)):   # anti-zigzag/damero
        l1 = majority_smooth(l1, pair)
    l1[bridge] = 6
    # ---- capa2 fresca: transiciones suaves, nada de bordes duros
    l2 = l1.copy()
    al = np.zeros((S, S), np.uint8)
    def blend(mask, slot, alpha):
        a = np.clip(alpha, 0, 255)
        take = mask & (a > al)
        l2[take] = slot
        al[take] = a[take].astype(np.uint8)
    d_shrine = dist_to(l1 == 2)
    d_grass = dist_to(l1 == 0)
    d_cloud = dist_to(l1 == 4)
    d_land = dist_to(np.isin(l1, (0, 2, 3, 6)))
    # pasto <-> santuario: mezcla en el borde (diagonal sin escalera)
    blend((l1 == 0) & (d_shrine <= 1.5), 2, (2.0 - d_shrine) / 2.0 * 150)
    blend((l1 == 2) & (d_grass <= 1.5), 0, (2.0 - d_grass) / 2.0 * 120)
    # desgaste de pasto en el santuario y parches profundos en el pasto
    blend((l1 == 2) & (noise > 0.60), 0, (noise - 0.60) * 320)
    blend((l1 == 0) & (noise > 0.56), 1, (noise - 0.56) * 300)
    # borde isla: pasto/roca se funden en nube; sombra de roca sobre nube
    blend(np.isin(l1, (0, 3)) & (d_cloud <= 2.6), 4,
          (3.0 - d_cloud) / 3.0 * 175 + (noise - 0.5) * 40)
    blend((l1 == 4) & (d_land <= 2.6), 3,
          (3.0 - d_land) / 3.0 * 130 + (noise - 0.5) * 40)
    # nube lame los bordes del puente: tablon efectivo mas estrecho
    blend((l1 == 6) & (d_cloud <= 1.5), 4, (2.0 - d_cloud) / 2.0 * 150)
    # velos de nube baja sobre el pasto (nube visible tambien adentro;
    # el ruido solo no caia en el encuadre de llegada: refuerzo suave
    # alrededor de cada centro de isla, solo sobre pasto)
    blend((l1 == 0) & (wisp > 0.60), 4, np.minimum((wisp - 0.60) * 460, 170))
    for cx, cy in ISLAS_CENTERS:
        blend(l1 == 0, 4, np.minimum(pool(cx, cy, 30) * (wisp - 0.30) * 380, 155))
    return l1, l2, al

def layers_mazmorra(l1, l2, al, att=None):
    """Capa2 fresca con alpha bajo: el cruce de losas heredado leia
    parche craquelado morado/marron."""
    noise = pfbm(6161, (8, 16, 32))
    l1 = majority_smooth(l1, (0, 1))
    d_boss = np.hypot(X - 128, Y - 30)
    m = np.isin(l1, (0, 1)) & (d_boss < 27)
    l1[m] = 2                               # camara del boss
    l2 = l1.copy()
    al = np.zeros((S, S), np.uint8)
    def blend(mask, slot, alpha):
        a = np.clip(alpha, 0, 255)
        take = mask & (a > al)
        l2[take] = slot
        al[take] = a[take].astype(np.uint8)
    blend((l1 == 0) & (noise > 0.55), 1, np.minimum((noise - 0.55) * 260, 90))
    blend((l1 == 1) & (noise < 0.44), 0, np.minimum((0.44 - noise) * 260, 85))
    # el suelo viene en bloques alternos 0/1 (damero en la entrada):
    # fundir el borde entre ambos slots
    d1 = dist_to(l1 == 1); d0 = dist_to(l1 == 0)
    blend((l1 == 0) & (d1 <= 1.5), 1, (2.0 - d1) / 2.0 * 130)
    blend((l1 == 1) & (d0 <= 1.5), 0, (2.0 - d0) / 2.0 * 130)
    blend((l1 == 2) & (noise > 0.57), 0, np.minimum((noise - 0.57) * 240, 80))
    d_lava = dist_to(l1 == 4)
    blend(np.isin(l1, (0, 1, 2)) & (d_lava <= 3.2), 2,
          (3.6 - d_lava) / 3.6 * 170)
    d_wall = dist_to(l1 == 3)
    blend(np.isin(l1, (0, 1)) & (d_wall <= 1.6) & (d_lava > 3.2), 3,
          (2.0 - d_wall) / 2.0 * 95 + (noise - 0.5) * 30)
    return l1, l2, al

# ------------------------------------------------------------ objetos
# Capital: tipos Object1 (enum cliente): 50/51 FireLight, 52 Bonfire,
# 56/57 animal mercader, 59 cofre, 90 farol, 95 cortina, 96/97 sign,
# 98-101 carro, 103/104 paja, 105 fuente, 110 hanging/estandarte (PODADO),
# 115-119 casas, 120 carpa, 127-129 house-etc (PODADO), 130-132 luz,
# 140-146 muebles/mesas/bancos, 150 vela, 151-153 barriles.
CAPITAL_ADD = [
    # puestos techados sur (mockup: carpas con mesas y barriles)
    (120, 116, 133, 35, 0.92), (120, 140, 133, -35, 0.92),
    # carpas norte (111/145,106) PODADAS: lona/pilar marron gigante en
    # el encuadre de fragua/pociones; en su sitio barriles y paja bajos
    (151, 111, 106, 20, 1.0), (103, 112.5, 107, 0, 0.8),
    (152, 145, 106, -20, 1.0), (104, 143.5, 107, 0, 0.8),
    # mesas de puesto junto a NPC (sin taparlos: >=3 tiles)
    (140, 114, 109, 25, 1.0), (141, 142, 109, -25, 1.0),
    (151, 117, 130, 15, 1.0), (152, 139, 130, -15, 1.0),
    (140, 125, 100, 0, 0.95), (141, 131, 100, 0, 0.95),
    (153, 114, 122, 90, 1.0), (151, 142, 122, -90, 1.0),
    # tipo142/143 = losas planas ornamentadas (alfombra/banco sin patas
    # en captura): PODADOS tambien del respaldo (ver PRUNE en main).
    # En su sitio, jardineras bajas legibles mirando a la fuente
    (24, 124, 114, 45, 0.9), (24, 132, 114, -45, 0.9),
    (25, 124, 122, 135, 0.9), (25, 132, 122, -135, 0.9),
    # barriles y cajas en racimo
    (151, 115, 114.5, 0, 1.0), (152, 116, 115.2, 40, 1.0), (153, 114.4, 115.4, 0, 1.0),
    (151, 141, 114.5, 0, 1.0), (152, 140, 115.2, -40, 1.0), (153, 141.6, 115.4, 0, 1.0),
    (151, 118, 135, 0, 1.0), (152, 138, 135, 0, 1.0),
    # PODADOS tras captura: 95 cortina, 96/97 signs, 110 estandarte,
    # 127-129 piezas de casa y 133 posebox flotaban / leian horca.
    # Reemplazo en los mismos sitios: barriles, bancos, cofres, paja.
    (151, 113, 117, 20, 1.0), (152, 143, 119, -20, 1.0),
    (153, 119, 136, 10, 1.0), (151, 137, 136, -10, 1.0),
    (59, 122, 102, 0, 0.8), (59, 134, 102, 0, 0.8),
    (152, 110, 124, 30, 1.0), (153, 146, 124, -30, 1.0),
    (24, 125.5, 103, 0, 0.9), (24, 130.5, 103, 0, 0.9),
    (151, 121, 111, 90, 1.0), (151, 135, 111, -90, 1.0),
    (152, 121, 125, 90, 1.0), (152, 135, 125, -90, 1.0),
    (150, 124, 108, 0, 1.0), (150, 132, 108, 0, 1.0),
    (151, 118, 100, 0, 1.0), (151, 138, 100, 0, 1.0),
    (25, 124, 129, 0, 0.9), (25, 132, 129, 0, 0.9),
    (103, 118, 106, 0, 0.7), (104, 138, 106, 0, 0.7),
    # faroles extra en encuadre
    (90, 112, 106, 0, 1.0), (90, 144, 106, 0, 1.0),
    (90, 112, 130, 0, 1.0), (90, 144, 130, 0, 1.0),
    (90, 121, 106, 0, 1.0), (90, 135, 106, 0, 1.0),
    (90, 121, 130, 0, 1.0), (90, 135, 130, 0, 1.0),
    # fragua: fuego, paja, cofre, carro, velas
    (50, 113, 106.5, 0, 1.1), (51, 116, 107, 0, 0.9),
    (103, 110, 134, 0, 1.0), (104, 146, 134, 0, 1.0),
    (59, 146, 131, -45, 1.0), (98, 147, 121, -70, 1.0), (99, 109, 121, 70, 1.0),
    (150, 114, 109.6, 0, 1.0), (150, 142, 109.6, 0, 1.0),
    (150, 117, 130.6, 0, 1.0), (150, 139, 130.6, 0, 1.0),
    (130, 116, 104, 0, 1.0), (131, 140, 104, 0, 1.0),
    # jardineras/pasto alto y piedras junto a casas (mockup: setos)
    (24, 114, 102, 0, 1.25), (24, 142, 102, 0, 1.25),
    (24, 114, 134, 0, 1.25), (24, 142, 134, 0, 1.25),
    (25, 121, 102, 0, 1.1), (25, 135, 102, 0, 1.1),
    (30, 110, 110, 0, 0.9), (31, 146, 110, 0, 0.9),
    (151, 110, 104, 45, 1.0), (152, 146, 104, -45, 1.0),
    (153, 110, 132, 90, 1.0), (151, 146, 132, -90, 1.0),
]
CAPITAL_LANTERNS = [(116,106),(140,106),(116,130),(140,130),(128,96),(128,140),
                    (106,118),(150,118),(128,70),(128,44),(128,166),(128,196),
                    (84,118),(58,118),(172,118),(202,118),(120,110),(136,110),
                    (120,126),(136,126),(112,106),(144,106),(112,130),(144,130),
                    (121,106),(135,106),(121,130),(135,130)]
CAPITAL_HOUSES = [(112,101),(119,99),(137,99),(144,101),(149,110),(149,127),
                  (144,135),(137,137),(119,137),(112,135),(107,127),(107,110)]

# Islas: tipos Object11 existentes (0-5 emisores nube, no tocar; 11 ausente).
# 6-15 = Object07..16 (arcos/pilares/cristales de Icarus). Anillos por isla.
ISLAS_CENTERS = [(128, 218), (128, 92), (70, 150), (185, 145),
                 (60, 55), (200, 48), (128, 30)]
ISLAS_AVOID = [(118, 210), (140, 224), (128, 246), (237, 54), (128, 218)]

def islas_add(att):
    # PODADO el anillo anadido (tipos 7-15): en captura real eran
    # pilares blancos quemados pegados a llegada (tipo15 a 2 tiles del
    # jugador) y central (tipo7). El respaldo no tenia objetos ahi;
    # los objetos originales del mapa se conservan tal cual.
    return []

# Mazmorra: tipos Object2 con fuego (41/42 = Object42/43 fire0a) y decoracion
# frecuente (36, 46, 20, 21). Muestreo determinista junto a muros.
MAZMORRA_AVOID = [(118, 238), (140, 238), (128, 248), (128, 238), (128, 225),
                  (60, 180), (44, 129), (210, 130), (128, 140), (80, 80),
                  (170, 70), (128, 30)]

# Antorchas explicitas visibles en los encuadres de captura: entrada
# (128,232, sala sin muros cercanos: el muestreo junto a muro no ponia
# ninguna) y corredor/salas (128,140). Posiciones verificadas sobre
# suelo caminable hb~105-109. Escala 1.15 para que se lean.
MAZMORRA_TORCHES = [
    (41, 122, 232, 90, 1.15), (42, 134, 232, -90, 1.15),
    (42, 120, 226, 45, 1.15), (41, 136, 226, -45, 1.15),
    (41, 120, 238, 135, 1.15), (42, 136, 238, -135, 1.15),
    (41, 124, 220, 0, 1.1), (42, 132, 220, 0, 1.1),
    (41, 126, 144, 90, 1.15), (42, 130, 150, -90, 1.15),
    (42, 122, 132, 45, 1.1), (41, 134, 132, -45, 1.1),
    (41, 128, 152, 0, 1.1),
]

def mazmorra_add(att, l1):
    rng = np.random.default_rng(20261218)
    hb = read_hb(2)
    wall_adj = np.zeros((S, S), bool)
    wall_adj[1:, :] |= l1[:-1, :] == 3; wall_adj[:-1, :] |= l1[1:, :] == 3
    wall_adj[:, 1:] |= l1[:, :-1] == 3; wall_adj[:, :-1] |= l1[:, 1:] == 3
    # hb de suelo (~103-125): sin esto caian antorchas sobre techos de
    # muro (hb~196, z flotante) que no se leen como antorcha de sala
    cand = [(x, y) for y in range(4, 252) for x in range(4, 252)
            if att[y, x] in (0, 1) and wall_adj[y, x] and l1[y, x] != 4
            and 100 <= hb[y, x] <= 125
            and all(math.hypot(x - ax, y - ay) > 7 for ax, ay in MAZMORRA_AVOID)]
    order = rng.permutation(len(cand))
    picked = [(t, float(x), float(y), float(a), float(s))
              for t, x, y, a, s in MAZMORRA_TORCHES]
    torches = [(x, y) for _t, x, y, _a, _s in MAZMORRA_TORCHES]
    for idx in order:
        x, y = cand[idx]
        if any(math.hypot(x - px, y - py) < 9 for _t, px, py, *_ in picked):
            continue
        t = (41, 42, 41, 42, 46, 36)[len(picked) % 6]
        picked.append((t, float(x), float(y), float((x * 37 + y * 17) % 360), 1.05))
        if t in (41, 42):
            torches.append((x, y))
        if len(picked) >= 85:
            break
    return picked, torches

def apply_objects(world, adds, prune=None):
    """prune(rec) -> True poda tambien objetos del respaldo."""
    hb = read_hb(world)
    total = {}
    for i, base in enumerate(DATA_COPIES):
        p = os.path.join(base, f"World{world}", f"EncTerrain{world}.obj")
        backup(p, f"data{i}/World{world}")
        ver, mp, recs = read_obj(p)
        before = len(recs)
        if prune is not None:
            recs = [r for r in recs if not prune(r)]
        pruned = before - len(recs)
        have = {(r[0], round(r[1] / 100, 1), round(r[2] / 100, 1)) for r in recs}
        added = 0
        for t, x, y, ang, sc in adds:
            if (t, round(x, 1), round(y, 1)) in have:
                continue
            z = float(hb[int(round(y)), int(round(x))]) * 1.5
            recs.append((t, x * 100.0, y * 100.0, z, 0.0, 0.0, float(ang), float(sc)))
            have.add((t, round(x, 1), round(y, 1)))
            added += 1
        with open(p, "wb") as f:
            f.write(write_obj(ver, mp, recs))
        total[i] = (len(recs), added, pruned)
    return total

def prune_capital(r):
    # 143 = losa plana ornamentada en todo World1 (4 del respaldo en la
    # plaza); 142 igual dentro de la plaza (1 del respaldo en 140,115)
    if r[0] == 143:
        return True
    if r[0] == 142 and math.hypot(r[1] / 100 - 128, r[2] / 100 - 118) < 40:
        return True
    return False

# ------------------------------------------------------------ luz/minimapa
def light_capital():
    (h, walk, rgb), _ = gen.mapa1()
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    slope = np.clip(1.0 - (gx * 1.2 + gy * 1.6), 0.72, 1.18)
    var = 0.92 + 0.16 * pfbm(777, (4, 8, 16))
    light = np.zeros((S, S, 3))
    light[..., 0] = 25 * slope * var
    light[..., 1] = 33 * slope * var
    light[..., 2] = 60 * slope * var
    light[..., 2] += np.clip(1 - Y / 256, 0, 1) * 7           # luna norte
    # pools sin saturar a blanco: el solape en el centro ya suma; la
    # fuerza del charco viene del contraste contra la base oscura
    for x, y in CAPITAL_LANTERNS:
        w = pool(x, y, 13)
        light[..., 0] += w * 150; light[..., 1] += w * 88; light[..., 2] += w * 26
    w = pool(114, 108, 15)                                     # fragua
    light[..., 0] += w * 190; light[..., 1] += w * 86; light[..., 2] += w * 16
    for cx, cy in [(140, 110), (116, 132), (140, 132), (112, 106), (144, 106)]:
        w = pool(cx, cy, 12)                                   # puestos
        light[..., 0] += w * 105; light[..., 1] += w * 62; light[..., 2] += w * 24
    for x, y in CAPITAL_HOUSES:                                # ventanas
        w = pool(x, y, 10)
        light[..., 0] += w * 60; light[..., 1] += w * 36; light[..., 2] += w * 12
    w = pool(128, 118, 8)                                      # fuente: brillo acotado
    light[..., 0] += w * 12; light[..., 1] += w * 40; light[..., 2] += w * 76
    w = pool(128, 118, 4)
    light[..., 0] += w * 14; light[..., 1] += w * 38; light[..., 2] += w * 68
    w = pool(128, 118, 48)                                     # plaza legible, sin lavar
    light[..., 0] += w * 7; light[..., 1] += w * 7; light[..., 2] += w * 9
    # contraste nocturno: gamma hunde medios/sombras, charcos quedan calidos
    light = 255.0 * (np.clip(light, 0, 255) / 255.0) ** 1.28
    return np.clip(light, 0, 255).astype(np.uint8)

def light_islas(l1):
    (h, walk, rgb), _ = gen.mapa6()
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    slope = np.clip(1.0 - (gx * 1.1 + gy * 1.5), 0.78, 1.16)
    cloud = np.isin(l1, (4, 5)).astype(float)
    land = np.isin(l1, (0, 1, 2, 3, 6)).astype(float)
    puff = pfbm(888, (4, 8, 16, 32))
    light = np.zeros((S, S, 3))
    # nube luminosa clara con volumen suave (antes valles violetas)
    base = 196 + puff * 58
    light[..., 0] = base * 0.97; light[..., 1] = base * 1.0; light[..., 2] = base * 1.06
    # islas: sol calido claro (el pasto se leia oscuro saturado)
    warm = np.array([252, 247, 224], float) * np.clip(slope, 0.88, 1.05)[..., None]
    light = light * (1 - land[..., None]) + warm * land[..., None]
    # sombra proyectada suave de la isla sobre la nube vecina
    shadow = blur(land * 255, 3.0) / 255.0 * cloud
    light[..., 0] -= shadow * 34; light[..., 1] -= shadow * 30; light[..., 2] -= shadow * 14
    for cx, cy in ISLAS_CENTERS:                               # santuarios
        w = pool(cx, cy, 20)
        light[..., 0] += w * 26; light[..., 1] += w * 20; light[..., 2] += w * 6
    return np.clip(light, 0, 255).astype(np.uint8)

def light_mazmorra(l1, torches):
    var = 0.92 + 0.16 * pfbm(999, (4, 8, 16))
    light = np.zeros((S, S, 3))
    # base neutra gris azulada mas clara (antes 52/50/72 = morado)
    light[..., 0] = 82 * var; light[..., 1] = 90 * var; light[..., 2] = 110 * var
    wall = (l1 == 3).astype(float)
    light *= (1 - wall[..., None] * 0.34)                      # muros algo mas oscuros
    for x, y in torches:                                       # antorchas
        w = pool(x, y, 15)
        light[..., 0] += w * 205; light[..., 1] += w * 112; light[..., 2] += w * 34
    lava = blur((l1 == 4).astype(float) * 255, 2.5) / 255.0   # resplandor lava
    light[..., 0] += lava * 190; light[..., 1] += lava * 62; light[..., 2] += lava * 10
    w = pool(128, 30, 30)                                      # boss carmesi
    light[..., 0] += w * 72; light[..., 1] += w * 18; light[..., 2] += w * 26
    w = pool(128, 234, 30)                                     # entrada legible
    light[..., 0] += w * 88; light[..., 1] += w * 68; light[..., 2] += w * 40
    w = pool(128, 142, 24)                                     # corredor/salas
    light[..., 0] += w * 70; light[..., 1] += w * 54; light[..., 2] += w * 32
    return np.clip(light, 0, 255).astype(np.uint8)

def minimap_bytes(rgb1024):
    arr = np.asarray(rgb1024).astype(np.uint8)
    bgra = np.dstack([arr[..., 2], arr[..., 1], arr[..., 0],
                      np.full((1024, 1024), 255, np.uint8)])
    hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", 1024, 1024, 32, 8)
    tga = hdr + bgra[::-1].tobytes()
    return b"\x00\x00\x02\x00" + tga, tga

def minimap_capital():
    (h, walk, rgb), _ = gen.mapa1()
    a = rgb.astype(float)
    night = a * np.array([0.25, 0.31, 0.50]) + np.array([6, 9, 24])
    d = np.hypot(X - 128, Y - 118)
    warm = np.clip(1 - d / 42, 0, 1) ** 2
    night[..., 0] += warm * 140; night[..., 1] += warm * 86; night[..., 2] += warm * 24
    water = (a[..., 2] > a[..., 0] + 25) & (a[..., 2] > 90)
    night[water] = night[water] * 0.4 + np.array([20, 90, 150]) * 0.9
    for x, y in CAPITAL_LANTERNS:
        night[max(0, y - 1):y + 2, max(0, x - 1):x + 2] += [120, 76, 20]
    img = Image.fromarray(np.clip(night, 0, 255).astype(np.uint8))
    return img.resize((1024, 1024), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.6))

def minimap_islas(l1):
    # desde las capas nuevas: pasto claro, santuario beige, puente
    # madera, nube blanca azulada (antes el minimapa no coincidia)
    puff = pfbm(888, (4, 8, 16, 32))
    a = np.zeros((S, S, 3), float)
    a[:] = (226, 240, 252)
    a[l1 == 0] = (104, 168, 88)
    a[l1 == 1] = (88, 150, 78)
    a[l1 == 2] = (226, 208, 176)
    a[l1 == 3] = (172, 152, 124)
    a[l1 == 6] = (156, 116, 76)
    cloud = np.isin(l1, (4, 5))
    a[cloud] = (np.stack([214 + puff * 38, 232 + puff * 22,
                          250 + puff * 5], -1))[cloud]
    a *= (0.94 + 0.12 * puff)[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img.resize((1024, 1024), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.6))

def minimap_mazmorra(l1):
    a = np.zeros((S, S, 3), float)
    a[:] = (52, 58, 76)                       # muro gris azulado
    a[np.isin(l1, (0, 1))] = (118, 128, 150)  # suelo
    a[l1 == 2] = (150, 96, 104)               # boss
    a[l1 == 4] = (246, 128, 30)               # lava
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img.resize((1024, 1024), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.6))

# ------------------------------------------------------------ main
WORLDS = [(1, 0, layers_capital), (11, 10, layers_islas), (2, 1, layers_mazmorra)]

def restore_backup():
    """Vuelve al estado previo al arte final (ambas Data, World1/11/2).
    Sin esto, podar objetos/anillos no surtia efecto sobre lo ya aplicado."""
    n = 0
    for i, base in enumerate(DATA_COPIES):
        for world, _mid, _fn in WORLDS:
            src = os.path.join(BACKUP, f"data{i}", f"World{world}")
            if not os.path.isdir(src):
                continue
            dst = os.path.join(base, f"World{world}")
            os.makedirs(dst, exist_ok=True)
            for name in os.listdir(src):
                shutil.copy2(os.path.join(src, name), os.path.join(dst, name))
                n += 1
    print(f"restaurados desde respaldo: {n} archivos")
    return n

def downscale_tiles_256():
    """Pasada final: todo Tile*.OZJ de World1/11/2 en ambas Data a
    256x256 (512 satura la memoria del cliente). Idempotente."""
    done = []
    for base in DATA_COPIES:
        for world, _mid, _fn in WORLDS:
            folder = os.path.join(base, f"World{world}")
            for name in sorted(os.listdir(folder)):
                if not (name.startswith("Tile") and name.endswith(".OZJ")):
                    continue
                p = os.path.join(folder, name)
                raw = open(p, "rb").read()
                try:
                    im = Image.open(io.BytesIO(raw[24:]))
                    im.load()
                except Exception:
                    continue
                if im.size == (256, 256):
                    continue
                small = im.convert("RGB").resize((256, 256), Image.LANCZOS)
                with open(p, "wb") as f:
                    f.write(ozj_bytes(np.asarray(small)))
                done.append(f"{folder}/{name} {im.size}->256")
    print(f"Tile OZJ reescalados a 256: {len(done)}")
    for d in done:
        print(" ", d)
    return done

def main():
    restore_backup()
    os.makedirs(os.path.dirname(PREVIEW), exist_ok=True)
    preview_tiles = []
    report = {}
    # objetos primero (las antorchas alimentan la luz de mazmorra)
    att11, att2 = read_att(11), read_att(2)
    _, (l1_2, _, _) = read_layers(2)
    l1_2p, _, _ = layers_mazmorra(l1_2.copy(), np.zeros((S, S), np.uint8),
                                  np.zeros((S, S), np.uint8))
    maz_add, torches = mazmorra_add(att2, l1_2p)
    atts = {1: read_att(1), 11: att11, 2: att2}
    obj_report = {
        1: apply_objects(1, CAPITAL_ADD, prune=prune_capital),
        11: apply_objects(11, islas_add(att11)),
        2: apply_objects(2, maz_add),
    }
    lights = {1: light_capital()}
    for world, map_id, layer_fn in WORLDS:
        slots, _palette = MAP_TILES[map_id]
        # texturas pintadas a 512, escritas a 256 (memoria cliente)
        tex = {}
        for i, kind in enumerate(slots):
            if not kind:
                continue
            img = paint_kind(kind, 31000 + map_id * 131 + i * 17, map_id)
            img = np.clip(img, 0, 255).astype(np.uint8)
            small = Image.fromarray(img).resize((256, 256), Image.LANCZOS)
            tex[SLOT_FILES[i]] = (kind, np.asarray(small))
            preview_tiles.append((f"W{world} {SLOT_FILES[i]} {kind}", tex[SLOT_FILES[i]][1]))
        # capas
        hdr, (l1, l2, al) = read_layers(world)
        l1, l2, al = layer_fn(l1, l2, al, atts[world])
        plain_map = hdr + l1.tobytes() + l2.tobytes() + al.tobytes()
        if world == 11:
            lights[11] = light_islas(l1)
        if world == 2:
            lights[2] = light_mazmorra(l1, torches)
        mini = {1: minimap_capital, 11: lambda: minimap_islas(l1),
                2: lambda: minimap_mazmorra(l1)}[world]()
        ozt, tga = minimap_bytes(np.asarray(mini))
        for i, base in enumerate(DATA_COPIES):
            folder = os.path.join(base, f"World{world}")
            files = {f"EncTerrain{world}.map": map_encrypt(plain_map),
                     "TerrainLight.OZJ": ozj_bytes(lights[world]),
                     "mini_map.OZT": ozt, "mini_map.tga": tga}
            for name, (kind, img) in tex.items():
                files[name + ".OZJ"] = ozj_bytes(img)
            for name, data in files.items():
                backup(os.path.join(folder, name), f"data{i}/World{world}")
                with open(os.path.join(folder, name), "wb") as f:
                    f.write(data)
        report[world] = {
            "texturas": {k: v[0] for k, v in tex.items()},
            "objetos": obj_report[world],
            "l1": {int(k): int((l1 == k).sum()) for k in sorted(set(l1.ravel().tolist()))},
            "alpha>0": int((al > 0).sum()),
        }
        preview_tiles.append((f"W{world} TerrainLight",
                              np.asarray(Image.fromarray(lights[world]).resize((512, 512), Image.NEAREST))))
        preview_tiles.append((f"W{world} minimapa",
                              np.asarray(mini.resize((512, 512)))))
        print(f"World{world}", json.dumps(report[world], default=str))
    # hoja preview etiquetada
    cols, cell, lab = 6, 256, 22
    rows = math.ceil(len(preview_tiles) / cols)
    sheet = Image.new("RGB", (cols * cell, rows * (cell + lab)), (18, 18, 24))
    dr = ImageDraw.Draw(sheet)
    for idx, (label, img) in enumerate(preview_tiles):
        cx, cy = (idx % cols) * cell, (idx // cols) * (cell + lab)
        sheet.paste(Image.fromarray(img).resize((cell, cell), Image.LANCZOS), (cx, cy + lab))
        dr.text((cx + 4, cy + 5), label, fill=(240, 230, 200))
    sheet.save(PREVIEW)
    print("preview ->", PREVIEW, sheet.size)
    print("antorchas mazmorra:", len(torches))
    downscale_tiles_256()

if __name__ == "__main__":
    main()
