#!/usr/bin/env python3
"""DRIPUS — integra los 8 mapas 256x256 disenados en mapas-8/ al cliente MuMain.

Genera, por mapa (carpeta Data/World<id+1> en las dos copias de Data):
  EncTerrain<N>.map   capa de tiles (cifrado MapFileEncrypt, ver MapFileCipher.h)
  EncTerrain<N>.att   caminabilidad cliente (BuxConvert + MapFileEncrypt)
  TerrainHeight.OZB   alturas (BMP con prefijo OZB de 4 bytes)
  EncTerrain<N>.obj   objetos del mundo (cifrado)
  Tile*.OZJ           texturas de tile PROPIAS (procedurales, 24B header + JPEG)
  TerrainLight.OZJ    lightmap propio
  mini_map.OZT/.tga   minimapa desde el diseno
Y en mapas-8/integracion/ los .att de servidor (TerrainData OpenMU, 65539 B)
para cargar en BD. Respaldo de todo lo pisado en mapas-8/respaldo-antes-integracion/.

Convencion diseno: x=este 0-255, y=sur 0-255, fila de imagen = y.
Indice de tile en archivos: y*256+x (MapAttributeSave / ZzzLodTerrain).
"""
import io, json, math, os, shutil, struct, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.environ.get("DRIPUS_ROOT",".")
MAPAS = os.path.join(ROOT, "mapas-8")
DATA_COPIES = [
    os.path.join(ROOT, "MuMain/src/bin/Data"),
    os.path.join(ROOT, "MuMain/out/build/linux-x64-mueditor/src/Release/Data"),
]
BACKUP = os.path.join(MAPAS, "respaldo-antes-integracion")
OUT = os.path.join(MAPAS, "integracion")
S = 256
sys.path.insert(0, MAPAS)
import generar_mapas as gen  # noqa: E402  (mapa1..mapa8, blob, dist...)

Y, X = np.mgrid[0:S, 0:S].astype(np.float64)

# slug, id servidor, funcion diseno, safezone (cx,cy,r) o None
MAP_DEFS = [
    ("01-valle-quests-capital", 0, gen.mapa1, (128, 118, 40)),
    ("02-cumbres-heladas", 2, gen.mapa2, (128, 228, 25)),
    ("03-ciudad-sumergida", 7, gen.mapa3, None),
    ("04-selva-oscura", 33, gen.mapa4, (48, 128, 21)),
    ("05-desierto-ceniza", 8, gen.mapa5, (60, 215, 23)),
    ("06-islas-del-cielo", 10, gen.mapa6, (128, 218, 20)),
    ("07-volcan-infernal", 38, gen.mapa7, (215, 235, 23)),
    ("08-mazmorra-inframundo", 1, gen.mapa8, (128, 238, 20)),
]
# centinelas anti-tamper del cliente (ZzzLodTerrain OpenTerrainAttribute)
SENTINELS = {0: (135, 123, 5), 1: (227, 120, 4), 2: (208, 55, 5)}

# ------------------------------------------------------------------ cripto
KEY = [0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
       0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2]

def map_encrypt(plain: bytes) -> bytes:
    out = bytearray(len(plain)); k = 0x5E
    for i, b in enumerate(plain):
        out[i] = ((b + k) & 0xFF) ^ KEY[i % 16]
        k = (out[i] + 0x3D) & 0xFF
    return bytes(out)

def map_decrypt(enc: bytes) -> bytes:
    out = bytearray(len(enc)); k = 0x5E
    for i, b in enumerate(enc):
        out[i] = ((b ^ KEY[i % 16]) - k) & 0xFF
        k = (b + 0x3D) & 0xFF
    return bytes(out)

def bux(data: bytes) -> bytes:
    code = (0xFC, 0xCF, 0xAB)
    return bytes(b ^ code[i % 3] for i, b in enumerate(data))

# ------------------------------------------------------- ruido periodico
def pnoise(seed, cells, size=256):
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells))
    xs = np.linspace(0, cells, size, endpoint=False)
    x0 = np.floor(xs).astype(int); fx = xs - x0
    sx = fx * fx * (3 - 2 * fx)
    x1 = (x0 + 1) % cells; x0 %= cells
    top = g[np.ix_(x0, x0)] * (1 - sx) + g[np.ix_(x0, x1)] * sx
    bot = g[np.ix_(x1, x0)] * (1 - sx) + g[np.ix_(x1, x1)] * sx
    return top * (1 - sx[:, None]) + bot * sx[:, None]

def pfbm(seed, octaves=(4, 8, 16, 32, 64), size=256):
    a = np.zeros((size, size)); amp = 1.0; tot = 0.0
    for i, c in enumerate(octaves):
        a += amp * pnoise(seed + i * 17, c, size); tot += amp; amp *= 0.55
    return a / tot

def voronoi(seed, cells=7, size=256):
    """Distancia al borde de celda (adoquines), periodico."""
    rng = np.random.default_rng(seed)
    pts = rng.random((cells * cells, 2)) * size
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    d1 = np.full((size, size), 1e9); d2 = np.full((size, size), 1e9)
    cell_id = np.zeros((size, size), int)
    for i, (px, py) in enumerate(pts):
        dx = np.abs(xx - px); dx = np.minimum(dx, size - dx)
        dy = np.abs(yy - py); dy = np.minimum(dy, size - dy)
        d = dx * dx + dy * dy
        closer = d < d1
        d2 = np.where(closer, d1, np.minimum(d2, d))
        cell_id = np.where(closer, i, cell_id)
        d1 = np.minimum(d1, d)
    edge = np.sqrt(d2) - np.sqrt(d1)
    tone = (np.sin(cell_id * 12.9898) * 43758.5453) % 1.0
    return edge, tone

def mix(c1, c2, t):
    t = np.clip(t, 0, 1)[..., None]
    return np.array(c1, float) * (1 - t) + np.array(c2, float) * t

# ------------------------------------------------------------ texturas
# kind -> (color oscuro, color claro, patron)
TEXTURES = {
    "grass":        ((52, 92, 40), (96, 140, 62), "grass"),
    "grass_dark":   ((34, 66, 34), (62, 104, 48), "grass"),
    "jungle":       ((30, 74, 38), (66, 122, 54), "grass"),
    "jungle_dark":  ((20, 52, 30), (44, 92, 44), "grass"),
    "pine_floor":   ((36, 64, 52), (70, 104, 78), "grass"),
    "oasis_grass":  ((52, 116, 62), (104, 168, 92), "grass"),
    "island_grass": ((58, 118, 66), (116, 176, 96), "grass"),
    "dirt":         ((118, 96, 66), (168, 142, 104), "ground"),
    "road":         ((128, 108, 78), (180, 156, 116), "ground"),
    "sand":         ((164, 130, 84), (210, 178, 126), "sand"),
    "sand_dark":    ((138, 104, 66), (182, 146, 100), "sand"),
    "ruins_sand":   ((156, 130, 96), (206, 180, 138), "slabs"),
    "camp":         ((164, 140, 102), (210, 184, 140), "ground"),
    "snow":         ((206, 222, 238), (248, 252, 255), "snow"),
    "snow_shadow":  ((172, 194, 220), (222, 236, 248), "snow"),
    "ice":          ((128, 184, 220), (196, 232, 250), "ice"),
    "water":        ((16, 58, 84), (36, 104, 134), "water"),
    "deepwater":    ((6, 30, 58), (18, 66, 102), "water"),
    "seabed":       ((22, 96, 110), (58, 148, 146), "ground"),
    "seabed_dark":  ((14, 66, 88), (36, 112, 124), "ground"),
    "city_teal":    ((54, 86, 92), (94, 128, 126), "slabs"),
    "ruins_teal":   ((52, 80, 88), (92, 122, 126), "slabs"),
    "coral":        ((150, 104, 104), (214, 150, 146), "ground"),
    "cobble_dark":  ((52, 54, 66), (104, 106, 120), "cobble"),
    "cobble_warm":  ((74, 66, 60), (128, 116, 100), "cobble"),
    "stone_light":  ((104, 100, 96), (158, 152, 142), "slabs"),
    "village_stone": ((110, 100, 88), (162, 150, 130), "cobble"),
    "temple_stone": ((92, 96, 80), (142, 146, 122), "slabs"),
    "shrine_stone": ((168, 152, 124), (222, 206, 176), "slabs"),
    "dungeon_floor": ((62, 58, 74), (104, 98, 118), "slabs"),
    "dungeon_floor2": ((52, 50, 66), (92, 88, 108), "slabs"),
    "boss_floor":   ((84, 56, 66), (134, 92, 104), "slabs"),
    "wall_dark":    ((30, 30, 42), (58, 56, 74), "rock"),
    "rock":         ((84, 80, 78), (138, 132, 124), "rock"),
    "rock_dark":    ((52, 52, 58), (96, 96, 104), "rock"),
    "rock_desert":  ((128, 100, 74), (186, 152, 112), "rock"),
    "rock_volc":    ((56, 46, 46), (104, 84, 76), "rock"),
    "ash":          ((86, 78, 76), (140, 130, 124), "ground"),
    "ash_dark":     ((52, 46, 48), (94, 84, 82), "ground"),
    "arena_stone":  ((74, 62, 62), (122, 104, 98), "slabs"),
    "fort_stone":   ((96, 86, 78), (148, 136, 120), "cobble"),
    "lava":         ((120, 36, 8), (248, 140, 32), "lava"),
    "lava_bright":  ((200, 80, 16), (254, 196, 64), "lava"),
    "wood":         ((96, 70, 44), (150, 112, 72), "planks"),
    "cloud":        ((168, 202, 238), (240, 248, 255), "cloud"),
    "sky":          ((130, 176, 228), (196, 226, 250), "cloud"),
    "swamp":        ((52, 78, 52), (92, 122, 76), "ground"),
    "edge_rock":    ((100, 88, 74), (152, 136, 114), "rock"),
}

def make_texture(kind, seed):
    dark, light, pattern = TEXTURES[kind]
    n = pfbm(seed)
    n2 = pfbm(seed + 500, (16, 32, 64, 128))
    img = mix(dark, light, (n - 0.25) * 1.6)
    if pattern == "grass":
        speck = pnoise(seed + 9, 128)
        img = mix(img, np.array(light) * 1.18, np.clip((speck - 0.62) * 2.4, 0, 0.7))
        img = mix(img, np.array(dark) * 0.72, np.clip((0.38 - speck) * 2.2, 0, 0.6))
    elif pattern == "cobble":
        edge, tone = voronoi(seed, 15)
        img = mix(np.array(dark) * 0.9, np.array(light), tone * 0.75 + n2 * 0.35)
        mortar = np.clip(1 - edge / 3.0, 0, 1)
        img = mix(img, np.array(dark) * 0.45, mortar * 0.9)
        img *= (0.92 + 0.16 * n2)[..., None]
    elif pattern == "slabs":
        yy, xx = np.mgrid[0:256, 0:256]
        joint = ((xx % 32) < 2) | ((yy % 32) < 2) | (((xx + 16) % 32) < 1)
        tone = ((xx // 32) * 7 + (yy // 32) * 13) % 5 / 5.0
        img = mix(np.array(dark), np.array(light), 0.25 + tone * 0.5 + n2 * 0.35)
        img = mix(img, np.array(dark) * 0.5, joint * 0.85)
        img *= (0.9 + 0.2 * n)[..., None]
    elif pattern == "planks":
        yy, xx = np.mgrid[0:256, 0:256]
        joint = (yy % 28) < 2
        grain = 0.5 + 0.5 * np.sin((yy * 1.7 + n * 26))
        img = mix(np.array(dark), np.array(light), 0.3 + grain * 0.45)
        img = mix(img, np.array(dark) * 0.5, joint * 0.9)
    elif pattern == "rock":
        ridge = 1 - np.abs(2 * pfbm(seed + 31, (4, 8, 16, 32)) - 1)
        img = mix(np.array(dark), np.array(light), ridge ** 1.6)
        img *= (0.85 + 0.3 * n2)[..., None]
    elif pattern == "water":
        wave = 0.5 + 0.5 * np.sin((np.mgrid[0:256, 0:256][1] * 0.24
                                   + np.mgrid[0:256, 0:256][0] * 0.1 + n * 14))
        img = mix(np.array(dark), np.array(light), 0.25 + wave * 0.55)
    elif pattern == "ice":
        ridge = 1 - np.abs(2 * pfbm(seed + 41, (8, 16, 32)) - 1)
        crack = np.clip((ridge - 0.93) * 12, 0, 1)
        img = mix(img, (240, 250, 255), crack * 0.8)
    elif pattern == "lava":
        ridge = 1 - np.abs(2 * pfbm(seed + 51, (4, 8, 16, 32)) - 1)
        crust = np.clip((0.86 - ridge) * 4, 0, 1)
        img = mix(np.array(light), (34, 26, 26), crust)
        img = mix(img, (255, 220, 120), np.clip((ridge - 0.96) * 18, 0, 0.9))
    elif pattern == "cloud":
        img = mix(np.array(dark), np.array(light), np.clip((n - 0.3) * 2.0, 0, 1))
    elif pattern == "sand":
        dune = 0.5 + 0.5 * np.sin(np.mgrid[0:256, 0:256][1] * 0.16 + n * 9)
        img = mix(img, np.array(light) * 1.05, dune * 0.35)
        img *= (0.94 + 0.12 * n2)[..., None]
    elif pattern == "snow":
        img *= (0.95 + 0.1 * n2)[..., None]
        speck = pnoise(seed + 9, 128)
        img = mix(img, (255, 255, 255), np.clip((speck - 0.7) * 2.5, 0, 0.6))
    else:  # ground
        img *= (0.88 + 0.24 * n2)[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)

def ozj_bytes(rgb):
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, "JPEG", quality=90)
    return b"\x00" * 24 + buf.getvalue()

SLOT_FILES = ["TileGrass01", "TileGrass02", "TileGround01", "TileGround02",
              "TileGround03", "TileWater01", "TileWood01", "TileRock01",
              "TileRock02", "TileRock03", "TileRock04", "TileRock05",
              "TileRock06", "TileRock07"]

# slots por mapa: kind por slot 0..13 (None = no pisar) y paleta de clasificacion
# paleta: (rgb de diseno aprox, slot)
MAP_TILES = {
    0: (["grass", "grass_dark", "dirt", "cobble_dark", "cobble_warm", "water",
         "wood", "rock", "rock_dark", "sand", "stone_light", "rock", "rock_dark", "wall_dark"],
        [((38, 84, 120), 5), ((74, 116, 140), 5), ((196, 178, 120), 9),
         ((86, 128, 62), 0), ((58, 102, 52), 0), ((38, 78, 42), 1),
         ((110, 104, 92), 7), ((150, 146, 138), 10), ((168, 146, 104), 2),
         ((128, 118, 108), 3), ((150, 136, 112), 4), ((116, 104, 96), 3),
         ((92, 88, 96), 8)]),
    2: (["snow", "snow_shadow", "ice", "village_stone", "rock", "water",
         "wood", "rock_dark", "pine_floor", "snow", "rock", "rock_dark", "wall_dark", "rock_dark"],
        [((150, 180, 205), 1), ((205, 222, 238), 0), ((228, 238, 248), 0),
         ((240, 246, 252), 0), ((105, 112, 128), 4), ((140, 196, 226), 2),
         ((70, 110, 160), 5), ((196, 208, 224), 1), ((150, 140, 128), 3),
         ((44, 84, 70), 8)]),
    7: (["seabed", "seabed_dark", "city_teal", "ruins_teal", "coral", "deepwater",
         "wood", "rock", "rock_dark", "sand", "city_teal", "rock", "wall_dark", "rock_dark"],
        [((8, 34, 66), 5), ((14, 70, 104), 1), ((22, 110, 128), 0),
         ((52, 148, 146), 0), ((120, 178, 158), 0), ((196, 110, 120), 4),
         ((96, 128, 130), 2), ((70, 96, 104), 3), ((6, 26, 54), 5)]),
    33: (["jungle", "jungle_dark", "grass", "dirt", "village_stone", "water",
          "wood", "temple_stone", "swamp", "rock", "stone_light", "rock", "rock_dark", "wall_dark"],
         [((30, 80, 90), 5), ((46, 104, 56), 0), ((34, 92, 44), 0),
          ((58, 116, 54), 2), ((24, 70, 36), 1), ((74, 128, 62), 2),
          ((44, 110, 128), 5), ((66, 92, 58), 8), ((150, 124, 88), 3),
          ((126, 116, 92), 4), ((116, 118, 100), 7), ((120, 126, 96), 7)]),
    8: (["sand", "sand_dark", "ruins_sand", "camp", "rock_desert", "water",
         "wood", "oasis_grass", "road", "sand", "stone_light", "rock_desert", "rock_dark", "wall_dark"],
        [((222, 196, 140), 0), ((232, 204, 148), 0), ((216, 178, 116), 1),
         ((188, 148, 100), 1), ((160, 122, 88), 4), ((52, 140, 160), 5),
         ((74, 140, 78), 7), ((198, 168, 120), 8), ((176, 156, 120), 2),
         ((190, 164, 122), 3), ((150, 120, 92), 4)]),
    10: (["island_grass", "grass_dark", "shrine_stone", "edge_rock", "cloud", "sky",
          "wood", "rock", "rock_dark", "sand", "stone_light", "rock", "wall_dark", "rock_dark"],
         [((150, 190, 232), 5), ((120, 150, 190), 4), ((96, 140, 86), 0),
          ((76, 128, 74), 1), ((200, 200, 196), 2), ((168, 205, 240), 4),
          ((228, 240, 250), 4), ((128, 112, 96), 3), ((150, 128, 102), 6),
          ((210, 196, 170), 2)]),
    38: (["ash_dark", "ash", "arena_stone", "fort_stone", "rock_volc", "lava",
          "wood", "lava_bright", "road", "rock", "stone_light", "rock_volc", "wall_dark", "rock_dark"],
         [((52, 44, 46), 0), ((74, 58, 54), 0), ((96, 70, 60), 1),
          ((120, 88, 72), 4), ((110, 104, 104), 1), ((232, 96, 24), 5),
          ((252, 176, 40), 7), ((240, 110, 26), 5), ((254, 190, 52), 7),
          ((128, 110, 96), 8), ((92, 76, 72), 2), ((120, 108, 98), 3)]),
    1: (["dungeon_floor", "dungeon_floor2", "boss_floor", "wall_dark", "lava",
         "deepwater", "wood", "rock", "rock_dark", "sand", "stone_light", "rock", "wall_dark", "rock_dark"],
        [((38, 36, 48), 3), ((96, 90, 104), 0), ((106, 100, 114), 1),
         ((232, 100, 26), 4), ((120, 84, 92), 2)]),
}
# capa 2 de detalle: slot base -> slot detalle
DETAIL = {0: 1, 1: 0}

def classify(rgb, palette):
    """rgb HxWx3 float -> slot por color de diseno mas cercano (cromaticidad+valor)."""
    flat = rgb.reshape(-1, 3).astype(np.float64)
    best = np.full(len(flat), 1e18); out = np.zeros(len(flat), np.uint8)
    for color, slot in palette:
        c = np.array(color, float)
        # distancia con invariancia parcial de brillo (sombreado del diseno)
        d = ((flat - c) ** 2).sum(1)
        d2 = ((flat / (flat.mean(1, keepdims=True) + 1) - c / (c.mean() + 1)) ** 2).sum(1) * 9000
        dist = d + d2
        m = dist < best
        best[m] = dist[m]; out[m] = slot
    return out.reshape(S, S)

def carve_paths(att, layer1, layer2, alpha, h, start, targets, road_slot):
    """Talla pasos caminables (puentes/senderos) desde la llegada a cada
    portal/NPC/spot: Dijkstra con costo alto en bloqueado, estampa 3 de ancho
    y repinta el tile como camino. Devuelve tiles tallados."""
    import heapq
    carved = 0
    for tx, ty in targets:
        # BFS/Dijkstra desde start hasta target
        dist = {start: 0.0}; prev = {}
        pq = [(0.0, start)]
        while pq:
            d, (x, y) = heapq.heappop(pq)
            if (x, y) == (tx, ty):
                break
            if d > dist.get((x, y), 1e18):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (1 <= nx < 255 and 1 <= ny < 255):
                    continue
                cost = 1.0 if att[ny, nx] in (0, 1) else 45.0
                cost += abs(float(h[ny, nx]) - float(h[y, x])) * 22.0
                nd = d + cost
                if nd < dist.get((nx, ny), 1e18):
                    dist[(nx, ny)] = nd; prev[(nx, ny)] = (x, y)
                    heapq.heappush(pq, (nd, (nx, ny)))
        if (tx, ty) not in prev and (tx, ty) != start:
            continue
        path = [(tx, ty)]
        while path[-1] != start:
            path.append(prev[path[-1]])
        for x, y in path:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if att[ny, nx] not in (0, 1):
                        att[ny, nx] = 0; carved += 1
                        layer1[ny, nx] = road_slot; layer2[ny, nx] = road_slot
                        alpha[ny, nx] = 0
    return carved

# ---------------------------------------------------------------- objetos
def read_obj(path):
    plain = map_decrypt(open(path, "rb").read())
    ver, mp, cnt = struct.unpack_from("<BBH", plain, 0)
    recs = [struct.unpack_from("<h3f3ff", plain, 4 + i * 30) for i in range(cnt)]
    return ver, mp, recs

def write_obj(ver, mp, recs):
    plain = struct.pack("<BBH", ver, mp, len(recs))
    for r in recs:
        plain += struct.pack("<h3f3ff", *r)
    return map_encrypt(plain)

def height_byte(h):
    return np.clip(55 + h * 150, 0, 255)

def capital_objects(hb, walk):
    """Plaza segun mockup: casas de piedra, faroles, fragua, puestos, fuente."""
    recs = []
    def z(x, y):
        return float(hb[int(round(y)), int(round(x))] * 1.5)
    def add(t, x, y, ang=0.0, scale=1.0, dz=0.0):
        recs.append((t, x * 100.0, y * 100.0, z(x, y) + dz, 0.0, 0.0, float(ang), float(scale)))
    # fuente/pozo central de la plaza + estatuas
    add(106, 128, 118, 0, 1.3)          # Well01
    add(40, 122, 112, 135); add(41, 134, 112, -135)
    add(42, 122, 124, 45); add(43, 134, 124, -45)   # estatuas
    # casas alrededor de la plaza (anillo, mirando al centro)
    houses = [(112, 101, 135), (119, 99, 160), (137, 99, -160), (144, 101, -135),
              (149, 110, -90), (149, 127, -90), (144, 135, -45), (137, 137, -20),
              (119, 137, 20), (112, 135, 45), (107, 127, 90), (107, 110, 90)]
    for i, (x, y, a) in enumerate(houses):
        add(115 + (i % 5), x, y, a, 1.0)
    # fragua del herrero (118,112): fogata + yunque-furniture + barriles beer
    add(52, 114, 108, 0, 1.1)            # Bonfire
    add(140, 121, 109, 30); add(151, 115, 115, 0); add(152, 116, 116, 40)
    # puesto de pociones del mercader (138,112): carpa + mesas + barriles
    add(120, 142, 108, -30, 1.0)         # Tent
    add(141, 136, 109, -20); add(142, 140, 115, 15); add(151, 144, 113, 0)
    # gremios / sacerdotisa: carpa y estandartes-sign
    add(120, 116, 92, 10, 0.95); add(96, 124, 100, 0); add(97, 132, 100, 0)
    # baul/banquero: cofre del tesoro + carro
    add(59, 146, 126, -45); add(98, 150, 134, -60)
    # mascotas: animal mercader + cerca
    add(56, 108, 132, 60); add(81, 106, 128, 90); add(82, 110, 136, 0)
    # faroles de la plaza y caminos (mockup: faroles calidos)
    for x, y in [(116, 106), (140, 106), (116, 130), (140, 130), (128, 96), (128, 140),
                 (106, 118), (150, 118), (128, 70), (128, 44), (128, 166), (128, 196),
                 (84, 118), (58, 118), (172, 118), (202, 118)]:
        add(90, x, y, 0, 1.0)            # StreetLight
    # bancos/furniture y velas
    for x, y, a in [(122, 114, 0), (134, 122, 90), (122, 122, 90), (134, 114, 0)]:
        add(143, x, y, a)
    add(150, 126, 116, 0); add(150, 130, 120, 0)
    # muros de piedra en las 4 puertas de la muralla
    for x, y, a in [(121, 78, 0), (135, 78, 0), (121, 158, 0), (135, 158, 0),
                    (88, 111, 90), (88, 125, 90), (168, 111, 90), (168, 125, 90)]:
        add(69, x, y, a)
    # puente sobre el rio en el camino sur
    add(85, 128, 197, 90, 1.2)           # BridgeStone
    return recs

def filtered_objects(old_recs, old_hb, hb, walk, safe, avoid, max_keep=2600, seed=7):
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(old_recs))
    kept = []
    for idx in order:
        t, px, py, pz, ax, ay, az, sc = old_recs[idx]
        if not all(math.isfinite(v) for v in (px, py, pz, ax, ay, az, sc)):
            continue
        tx, ty = px / 100.0, py / 100.0
        ix, iy = int(round(tx)), int(round(ty))
        if not (2 <= ix < 254 and 2 <= iy < 254):
            continue
        if not walk[iy, ix]:
            continue
        if safe is not None and math.hypot(tx - safe[0], ty - safe[1]) < safe[2] * 0.55:
            continue
        if any(math.hypot(tx - ax_, ty - ay_) < r for ax_, ay_, r in avoid):
            continue
        new_z = pz - float(old_hb[iy, ix]) * 1.5 + float(hb[iy, ix]) * 1.5
        kept.append((t, px, py, new_z, ax, ay, az, sc))
        if len(kept) >= max_keep:
            break
    return kept

# ------------------------------------------------------------------ main
def backup_file(src, world):
    if not os.path.exists(src):
        return
    dst = os.path.join(BACKUP, f"World{world}", os.path.basename(src))
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

def install(world, name, data: bytes):
    for base in DATA_COPIES:
        folder = os.path.join(base, f"World{world}")
        os.makedirs(folder, exist_ok=True)
        backup_file(os.path.join(folder, name), world)
        with open(os.path.join(folder, name), "wb") as f:
            f.write(data)

def main():
    os.makedirs(OUT, exist_ok=True)
    spawns = json.load(open(os.path.join(MAPAS, "spawns.json"), encoding="utf-8"))
    report = {}
    for slug, map_id, fn, safe in MAP_DEFS:
        world = map_id + 1
        (h, walk, rgb), _extra = fn()
        hb = height_byte(h)
        if map_id == 10:  # Icarus: heroe vuela alto, terreno cerca de su cota
            hb = np.clip(165 + h * 70, 0, 255)
        slots, palette = MAP_TILES[map_id]
        layer1 = classify(rgb.astype(np.float64), palette)
        # detalle capa 2 con manchas de ruido sobre suelo base
        noise = pfbm(900 + map_id, (8, 16, 32))
        layer2 = layer1.copy(); alpha = np.zeros((S, S), np.uint8)
        for base_slot, det_slot in DETAIL.items():
            if slots[base_slot] is None:
                continue
            m = (layer1 == base_slot) & (noise > 0.56)
            layer2[m] = det_slot
            alpha[m] = np.clip((noise[m] - 0.56) * 420, 0, 150).astype(np.uint8)
        # caminabilidad: 0 normal, 1 safezone, 4 bloqueado, 8 sin suelo (vacio/lava)
        att = np.where(walk, 0, 4).astype(np.uint8)
        if map_id == 10:  # vacio entre islas
            att[~walk] = 8
        if safe is not None:
            att[(gen.dist(safe[0], safe[1]) < safe[2]) & walk] = 1
        # NPC/portales/spawns siempre caminables (ya validados en diseno)
        sp = spawns[slug]
        for p in sp["npc"] + sp["portales"]:
            att[p["y"], p["x"]] = 1 if safe and math.hypot(p["x"] - safe[0], p["y"] - safe[1]) < safe[2] else att[p["y"], p["x"]]
            if att[p["y"], p["x"]] not in (0, 1):
                att[p["y"], p["x"]] = 0
        # pasos/puentes: todo portal/NPC/spot alcanzable desde la llegada
        ARRIVAL = {0: (128, 130), 2: (128, 228), 7: (128, 238), 33: (48, 128),
                   8: (60, 215), 10: (128, 218), 38: (215, 235), 1: (128, 238)}
        ROAD_SLOT = {0: 2, 2: 1, 7: 2, 33: 3, 8: 8, 10: 6, 38: 8, 1: 0}
        targets = [(p["x"], p["y"]) for p in sp["portales"] + sp["npc"] + sp["zonas_spawn"]]
        carved = carve_paths(att, layer1, layer2, alpha, h,
                             ARRIVAL[map_id], targets, ROAD_SLOT[map_id])
        walk = att != 4
        walk &= att != 8
        att_client = att.copy()
        if map_id in SENTINELS:
            sx, sy, sv = SENTINELS[map_id]
            att_client[sy, sx] = sv
            att[sy, sx] = 4  # servidor: valor exacto, 5 bloquearia igual pero limpio
        # ---- archivos cliente
        plain_map = bytes([0, world]) + layer1.tobytes() + layer2.tobytes() + alpha.tobytes()
        install(world, f"EncTerrain{world}.map", map_encrypt(plain_map))
        plain_att = bytes([0, world, 255, 255]) + att_client.tobytes()
        install(world, f"EncTerrain{world}.att", map_encrypt(bux(plain_att)))
        # altura: prefijo OZB + header BMP 1080 (del archivo original) + filas y=0..255
        orig = open(os.path.join(DATA_COPIES[1], f"World{world}", "TerrainHeight.OZB"), "rb").read() \
            if os.path.exists(os.path.join(DATA_COPIES[1], f"World{world}", "TerrainHeight.OZB")) else None
        # ojo: install ya piso? no, altura aun no; orig es el de plantilla (o respaldo)
        bak = os.path.join(BACKUP, f"World{world}", "TerrainHeight.OZB")
        if os.path.exists(bak):
            orig = open(bak, "rb").read()
        header = orig[:4 + 1080] if orig and len(orig) >= 1084 else b"BM\x38\x04" + b"\x00" * 1080
        old_hb = np.frombuffer(orig[1084:1084 + 65536], dtype=np.uint8).reshape(S, S) \
            if orig and len(orig) >= 1084 + 65536 else np.full((S, S), 110, np.uint8)
        install(world, "TerrainHeight.OZB",
                header + np.clip(np.round(hb), 0, 255).astype(np.uint8).tobytes())
        # texturas propias de tile
        for i, kind in enumerate(slots):
            if kind:
                install(world, f"{SLOT_FILES[i]}.OZJ", ozj_bytes(make_texture(kind, 1000 + map_id * 37 + i * 101)))
        # lightmap: sombreado por pendiente, calido en safezone
        gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
        lum = np.clip(0.66 - (gx * 1.4 + gy * 1.9), 0.34, 0.92)
        light = np.stack([lum * 255, lum * 248, lum * 238], -1)
        if safe is not None:
            warm = np.clip(1 - gen.dist(safe[0], safe[1]) / (safe[2] * 1.3), 0, 1)
            light[..., 0] += warm * 26; light[..., 2] -= warm * 14
        install(world, "TerrainLight.OZJ", ozj_bytes(np.clip(light, 0, 255).astype(np.uint8)))
        # minimapa 1024 desde el rgb de diseno (sin marcadores)
        mini = Image.fromarray(rgb).resize((1024, 1024), Image.BILINEAR)
        mini = mini.filter(ImageFilter.GaussianBlur(0.6))
        arr = np.asarray(mini).astype(np.uint8)
        bgra = np.dstack([arr[..., 2], arr[..., 1], arr[..., 0],
                          np.full((1024, 1024), 255, np.uint8)])
        tga_hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", 1024, 1024, 32, 8)
        # TGA bottom-origin: primera fila = y=255
        tga = tga_hdr + bgra[::-1].tobytes()
        install(world, "mini_map.OZT", b"\x00\x00\x02\x00" + tga)
        install(world, "mini_map.tga", tga)
        # objetos
        avoid = [(p["x"], p["y"], 4) for p in sp["npc"] + sp["portales"]]
        avoid += [(z["x"], z["y"], 5) for z in sp["zonas_spawn"]]
        obj_path = os.path.join(BACKUP, f"World{world}", f"EncTerrain{world}.obj")
        if not os.path.exists(obj_path):
            obj_path = os.path.join(DATA_COPIES[1], f"World{world}", f"EncTerrain{world}.obj")
        ver, mp, old_recs = read_obj(obj_path)
        if map_id == 0:
            recs = capital_objects(hb, walk)
            recs += filtered_objects(old_recs, old_hb, hb, walk, safe, avoid,
                                     max_keep=1700, seed=11)
            # fuera objetos de plantilla dentro de la ciudad (plaza propia)
            recs = [r for r in recs if r in capital_objects(hb, walk)
                    or math.hypot(r[1] / 100 - 128, r[2] / 100 - 118) > 44]
        else:
            recs = filtered_objects(old_recs, old_hb, hb, walk, safe, avoid,
                                    max_keep=2400, seed=map_id)
        install(world, f"EncTerrain{world}.obj", write_obj(ver, mp, recs))
        # ---- servidor: TerrainData plano [0,255,255]+attr
        server_att = bytes([0, 255, 255]) + att.tobytes()
        with open(os.path.join(OUT, f"terrain_map{map_id}_server.att"), "wb") as f:
            f.write(server_att)
        report[slug] = {
            "map_id": map_id, "world": world,
            "caminable_pct": round(100 * float(walk.mean()), 1),
            "safezone_tiles": int((att == 1).sum()),
            "bloqueado_tiles": int((att >= 4).sum()),
            "objetos": len(recs), "objetos_plantilla": len(old_recs),
            "tiles_paso_tallados": carved,
            "slots_usados": sorted(set(layer1.ravel().tolist())),
        }
        print(slug, report[slug])
    json.dump(report, open(os.path.join(OUT, "integracion-resumen.json"), "w"), indent=2)
    print("OK ->", OUT)

if __name__ == "__main__":
    main()
