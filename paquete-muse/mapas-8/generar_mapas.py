#!/usr/bin/env python3
"""Genera la base de los 8 mapas 256x256: heightmap, caminabilidad, minimapa, spawns.
Convención: x = este (0-255), y = sur (0-255), fila de imagen = y.
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 256
OUT = os.path.dirname(os.path.abspath(__file__))
Y, X = np.mgrid[0:S, 0:S].astype(np.float64)

def blur(a, r=2, it=2):
    im = Image.fromarray(((a - a.min()) / (np.ptp(a) + 1e-9) * 255).astype(np.uint8))
    for _ in range(it):
        im = im.filter(ImageFilter.GaussianBlur(r))
    b = np.asarray(im).astype(np.float64) / 255.0
    return a.min() + b * np.ptp(a)

def noise(seed, cells):
    rng = np.random.default_rng(seed)
    g = rng.random((cells + 1, cells + 1))
    xs = np.linspace(0, cells, S); ys = np.linspace(0, cells, S)
    x0 = np.floor(xs).astype(int); y0 = np.floor(ys).astype(int)
    fx = xs - x0; fy = ys - y0
    sx = fx * fx * (3 - 2 * fx); sy = fy * fy * (3 - 2 * fy)
    x0 = np.clip(x0, 0, cells - 1); y0 = np.clip(y0, 0, cells - 1)
    top = g[np.ix_(y0, x0)] * (1 - sx) + g[np.ix_(y0, x0 + 1)] * sx
    bot = g[np.ix_(y0 + 1, x0)] * (1 - sx) + g[np.ix_(y0 + 1, x0 + 1)] * sx
    return top * (1 - sy[:, None]) + bot * sy[:, None]

def fbm(seed, octaves=(4, 8, 16, 32, 64)):
    a = np.zeros((S, S)); amp = 1.0; tot = 0.0
    for i, c in enumerate(octaves):
        a += amp * noise(seed + i * 17, c); tot += amp; amp *= 0.55
    return a / tot

def dist(cx, cy):
    return np.hypot(X - cx, Y - cy)

def blob(cx, cy, r, seed, wobble=0.25):
    ang = np.arctan2(Y - cy, X - cx)
    w = 1 + wobble * np.sin(3 * ang + seed) + wobble * 0.6 * np.sin(7 * ang + seed * 2)
    return dist(cx, cy) / (r * w)

def seg_dist(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    t = np.clip(((X - x1) * dx + (Y - y1) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - (x1 + t * dx), Y - (y1 + t * dy))

def path_dist(pts):
    d = np.full((S, S), 1e9)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d = np.minimum(d, seg_dist(x1, y1, x2, y2))
    return d

def norm(a):
    return (a - a.min()) / (np.ptp(a) + 1e-9)

def shade(h):
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    return np.clip(1.0 - (gx * 2.2 + gy * 3.0), 0.55, 1.35)

def ramp(h, stops):
    """stops: [(pos, (r,g,b)), ...] -> RGB float array"""
    out = np.zeros((S, S, 3))
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]; p1, c1 = stops[i + 1]
        m = (h >= p0) & (h <= p1)
        t = np.where(m, (h - p0) / max(p1 - p0, 1e-9), 0)
        for ch in range(3):
            out[..., ch] = np.where(m, c0[ch] + t * (c1[ch] - c0[ch]), out[..., ch])
    out[h < stops[0][0]] = stops[0][1]
    out[h > stops[-1][0]] = stops[-1][1]
    return out

def finish(h, walk, color):
    h = np.clip(h, 0, 1)
    sh = shade(h)[..., None]
    rgb = np.clip(color * sh, 0, 255).astype(np.uint8)
    return h, walk, rgb

# ---------------------------------------------------------------- mapas
def mapa1():
    h = 0.30 + 0.35 * fbm(11)
    h += 0.35 * np.exp(-(blob(30, 30, 55, 1) ** 2)) + 0.35 * np.exp(-(blob(230, 35, 50, 2) ** 2))
    h += 0.30 * np.exp(-(blob(235, 225, 45, 3) ** 2))
    river = path_dist([(0, 205), (60, 190), (110, 205), (165, 185), (215, 200), (255, 190)])
    h -= 0.38 * np.exp(-(river / 7) ** 2)
    lake = blob(205, 225, 26, 5); h -= 0.35 * np.exp(-lake ** 2)
    city = blob(128, 118, 42, 0, 0.06)
    h = np.where(city < 1, h * 0.25 + 0.42 * 0.75, h)
    roads = np.minimum(np.minimum(path_dist([(128, 0), (128, 118)]), path_dist([(128, 255), (128, 118)])),
                       np.minimum(path_dist([(0, 118), (128, 118)]), path_dist([(255, 118), (128, 118)])))
    h = np.where(roads < 4, h * 0.5 + 0.40 * 0.5, h)
    walk = (h > 0.16) & (river > 5) & (lake > 0.85)
    wall = (city > 0.97) & (city < 1.05)
    gates = (np.abs(X - 128) < 5) | (np.abs(Y - 118) < 5)
    walk &= ~(wall & ~gates)
    walk |= roads < 4
    walk &= ~((river <= 5) & (np.abs(X - 128) > 6))  # puente en el camino sur
    color = ramp(h, [(0, (38, 84, 120)), (0.16, (74, 116, 140)), (0.22, (196, 178, 120)),
                     (0.32, (86, 128, 62)), (0.55, (58, 102, 52)), (0.78, (110, 104, 92)), (1, (150, 146, 138))])
    forest = (fbm(31, (16, 32, 64)) > 0.62) & (city > 1.15) & (h > 0.25)
    color[forest] = (38, 78, 42)
    color[roads < 3.5] = (168, 146, 104)
    color[city < 0.97] = (128, 118, 108)          # piedra de la plaza
    color[(city < 0.97) & (roads < 5)] = (150, 136, 112)
    blocks = ((X // 10 + Y // 10) % 2 == 0) & (city < 0.94) & (roads >= 5)
    color[blocks] = (116, 104, 96)
    color[wall] = (92, 88, 96)
    return finish(h, walk, color), {"roads": roads, "city": (128, 118)}

def mapa2():
    ridge = 1 - np.abs(2 * fbm(21, (4, 8, 16, 32)) - 1)
    h = 0.25 + 0.55 * ridge ** 2
    h += 0.45 * np.exp(-(blob(128, 15, 90, 4) ** 2)) + 0.4 * np.exp(-(blob(245, 110, 70, 6) ** 2))
    valley = path_dist([(128, 255), (120, 190), (140, 130), (128, 70), (150, 20)])
    h -= 0.45 * np.exp(-(valley / 26) ** 2)
    lake = blob(55, 205, 34, 7); h = np.where(lake < 1, np.minimum(h, 0.30), h)
    village = blob(128, 228, 26, 0, 0.08)
    h = np.where(village < 1, h * 0.3 + 0.34 * 0.7, h)
    crev = path_dist([(20, 90), (80, 105), (140, 95), (205, 115)])
    walk = (h < 0.82) & (crev > 3)
    walk |= valley < 14; walk |= village < 1; walk |= lake < 0.9  # lago congelado caminable
    color = ramp(h, [(0, (150, 180, 205)), (0.3, (205, 222, 238)), (0.55, (228, 238, 248)),
                     (0.8, (240, 246, 252)), (1, (255, 255, 255))])
    rock = (ridge > 0.93) & (h > 0.68); color[rock] = (105, 112, 128)
    color[lake < 0.95] = (140, 196, 226)
    color[crev <= 3] = (70, 110, 160)
    color[valley < 5] = (196, 208, 224)
    color[village < 1] = (150, 140, 128)
    pines = (fbm(41, (32, 64)) > 0.66) & (h > 0.35) & (h < 0.7) & (valley > 16)
    color[pines] = (44, 84, 70)
    return finish(h, walk, color), {}

def mapa3():
    h = 0.35 + 0.3 * fbm(51)
    trench = path_dist([(0, 40), (70, 70), (130, 55), (200, 85), (255, 70)])
    trench2 = path_dist([(30, 255), (80, 200), (70, 140), (110, 90)])
    h -= 0.5 * np.exp(-(trench / 13) ** 2); h -= 0.45 * np.exp(-(trench2 / 11) ** 2)
    city = blob(140, 150, 52, 8, 0.12)
    h = np.where(city < 1, h * 0.35 + 0.52 * 0.65, h)
    ruins = (np.abs((X - 140) % 26) < 3) | (np.abs((Y - 150) % 26) < 3)
    walk = (h > 0.14)
    walk &= ~(city < 0.95) | ~ruins | (np.abs(X - 140) < 7) | (np.abs(Y - 150) < 7)
    color = ramp(h, [(0, (8, 34, 66)), (0.18, (14, 70, 104)), (0.38, (22, 110, 128)),
                     (0.58, (52, 148, 146)), (0.8, (120, 178, 158)), (1, (170, 200, 170))])
    coral = fbm(61, (32, 64)) > 0.74
    color[coral & (h > 0.3)] = (196, 110, 120)
    color[city < 1] = (96, 128, 130)
    color[(city < 1) & ruins] = (70, 96, 104)
    color[h < 0.14] = (6, 26, 54)
    return finish(h, walk, color), {}

def mapa4():
    h = 0.35 + 0.4 * fbm(71)
    h += 0.4 * np.exp(-(blob(225, 40, 60, 9) ** 2))
    river = path_dist([(120, 0), (100, 60), (140, 115), (110, 175), (150, 255)])
    h -= 0.42 * np.exp(-(river / 8) ** 2)
    swamp = blob(215, 215, 42, 10); h -= 0.3 * np.exp(-swamp ** 2)
    village = blob(48, 128, 22, 0, 0.08); h = np.where(village < 1, h * 0.3 + 0.42 * 0.7, h)
    temple = blob(215, 55, 24, 0, 0.1); h = np.where(temple < 1, np.maximum(h, 0.62), h)
    trail = path_dist([(48, 128), (110, 120), (165, 85), (215, 55)])
    walk = (river > 5) & (swamp > 0.75) & (h < 0.9)
    walk |= trail < 4; walk |= village < 1; walk |= temple < 1
    walk &= ~((river <= 5) & (np.abs(Y - 118) > 6))
    color = ramp(h, [(0, (30, 80, 90)), (0.25, (46, 104, 56)), (0.5, (34, 92, 44)),
                     (0.75, (58, 116, 54)), (1, (120, 126, 96))])
    canopy = fbm(81, (32, 64, 128))
    color[canopy > 0.6] = (24, 70, 36); color[canopy < 0.38] = (74, 128, 62)
    color[river <= 6] = (44, 110, 128)
    color[swamp < 0.9] = (66, 92, 58)
    color[trail < 3.5] = (150, 124, 88)
    color[village < 1] = (126, 116, 92)
    color[temple < 1] = (116, 118, 100)
    return finish(h, walk, color), {}

def mapa5():
    dunes = 0.5 + 0.5 * np.sin((X * 0.55 + Y * 0.25) / 9 + 4 * fbm(91, (4, 8)))
    h = 0.30 + 0.38 * dunes + 0.18 * fbm(93)
    canyon = path_dist([(215, 0), (200, 70), (225, 140), (205, 210), (220, 255)])
    h += 0.45 * np.exp(-((canyon - 26) / 12) ** 2) - 0.3 * np.exp(-(canyon / 12) ** 2)
    oasis = blob(85, 150, 30, 11); h -= 0.35 * np.exp(-oasis ** 2)
    ruins = blob(128, 42, 34, 0, 0.12); h = np.where(ruins < 1, np.maximum(h, 0.55), h)
    camp = blob(60, 215, 24, 0, 0.08); h = np.where(camp < 1, h * 0.3 + 0.38 * 0.7, h)
    road = path_dist([(60, 215), (85, 150), (105, 95), (128, 42)])
    walk = (h < 0.88) & (oasis > 0.42)
    walk |= road < 4; walk |= camp < 1; walk |= ruins < 1
    color = ramp(h, [(0, (222, 196, 140)), (0.4, (232, 204, 148)), (0.65, (216, 178, 116)),
                     (0.85, (188, 148, 100)), (1, (160, 122, 88))])
    color[oasis < 0.45] = (52, 140, 160)
    color[(oasis >= 0.45) & (oasis < 0.85)] = (74, 140, 78)
    color[road < 3.5] = (198, 168, 120)
    color[ruins < 1] = (176, 156, 120)
    color[camp < 1] = (190, 164, 122)
    rocks = fbm(97, (32, 64)) > 0.72; color[rocks & (h > 0.5)] = (150, 120, 92)
    return finish(h, walk, color), {}

def mapa6():
    islands = [(128, 218, 46), (70, 150, 40), (185, 145, 42), (128, 92, 38), (60, 55, 34), (200, 48, 36), (128, 30, 30)]
    land = np.full((S, S), 9.0)
    for i, (cx, cy, r) in enumerate(islands):
        land = np.minimum(land, blob(cx, cy, r, 20 + i, 0.18))
    bridges = np.minimum(np.minimum(path_dist([(128, 218), (70, 150)]), path_dist([(128, 218), (185, 145)])),
                np.minimum(path_dist([(70, 150), (128, 92)]), path_dist([(185, 145), (128, 92)])))
    bridges = np.minimum(bridges, np.minimum(path_dist([(128, 92), (60, 55)]),
                         np.minimum(path_dist([(128, 92), (200, 48)]), path_dist([(128, 92), (128, 30)]))))
    h = np.where(land < 1, 0.62 + 0.25 * fbm(101) - 0.35 * np.clip(land, 0, 1) ** 2, 0.02)
    h = np.where(bridges < 3.5, 0.58, h)
    walk = (land < 0.92) | (bridges < 3.5)
    color = ramp(h, [(0, (150, 190, 232)), (0.3, (120, 150, 190)), (0.55, (96, 140, 86)),
                     (0.75, (76, 128, 74)), (1, (200, 200, 196))])
    color[land >= 1] = (168, 205, 240)
    clouds = fbm(103, (8, 16, 32)) > 0.58
    color[(land >= 1) & clouds] = (228, 240, 250)
    color[(land < 1) & (land > 0.82)] = (128, 112, 96)
    color[bridges < 3.5] = (150, 128, 102)
    shrine = blob(128, 30, 16, 0, 0.05); color[shrine < 1] = (210, 196, 170)
    return finish(h, walk, color), {}

def mapa7():
    cone = blob(72, 66, 78, 12, 0.1)
    h = 0.28 + 0.72 * np.exp(-cone ** 2) + 0.2 * fbm(111)
    crater = blob(72, 66, 20, 0, 0.05)
    h = np.where(crater < 1, 0.42, h)
    lava1 = path_dist([(72, 66), (95, 120), (80, 180), (105, 255)])
    lava2 = path_dist([(72, 66), (140, 95), (200, 90), (255, 120)])
    lava = np.minimum(lava1, lava2)
    h -= 0.3 * np.exp(-(lava / 6) ** 2)
    arena = blob(205, 200, 40, 0, 0.1); h = np.where(arena < 1, h * 0.3 + 0.45 * 0.7, h)
    fort = blob(215, 235, 24, 0, 0.08); h = np.where(fort < 1, h * 0.3 + 0.42 * 0.7, h)
    road = path_dist([(215, 235), (180, 190), (150, 150), (110, 110), (88, 82)])
    walk = (lava > 5) & (crater > 0.95) & (h < 0.92)
    walk |= road < 4; walk |= arena < 1; walk |= fort < 1
    walk &= lava > 4
    color = ramp(h, [(0, (52, 44, 46)), (0.35, (74, 58, 54)), (0.6, (96, 70, 60)),
                     (0.85, (120, 88, 72)), (1, (150, 120, 100))])
    ash = fbm(113, (16, 32, 64)) > 0.62; color[ash] = (110, 104, 104)
    color[lava <= 6] = (232, 96, 24); color[lava <= 3] = (252, 176, 40)
    color[crater < 1] = (240, 110, 26); color[crater < 0.55] = (254, 190, 52)
    color[road < 3.5] = (128, 110, 96)
    color[arena < 1] = (92, 76, 72); color[fort < 1] = (120, 108, 98)
    return finish(h, walk, color), {}

def mapa8():
    rng = np.random.default_rng(8)
    walk = np.zeros((S, S), bool)
    rooms = []
    # salas en grilla irregular + sala boss norte + entrada sur
    for gy in range(5):
        for gx in range(5):
            cx = 28 + gx * 50 + rng.integers(-7, 8); cy = 42 + gy * 44 + rng.integers(-6, 7)
            w = rng.integers(26, 40); hh = rng.integers(22, 34)
            rooms.append((cx, cy, w, hh))
    rooms.append((128, 30, 74, 40))    # cámara del boss
    rooms.append((128, 238, 44, 26))   # entrada
    for cx, cy, w, hh in rooms:
        walk[max(cy - hh // 2, 0):cy + hh // 2, max(cx - w // 2, 0):cx + w // 2] = True
    def corridor(x1, y1, x2, y2, wid=5):
        walk[min(y1, y2) - wid // 2:max(y1, y2) + wid // 2, x1 - wid // 2:x1 + wid // 2] = True
        walk[y2 - wid // 2:y2 + wid // 2, min(x1, x2) - wid // 2:max(x1, x2) + wid // 2] = True
    centers = [(c[0], c[1]) for c in rooms]
    for i in range(len(centers) - 1):
        corridor(*centers[i], *centers[i + 1])
    corridor(128, 238, *centers[20]); corridor(*centers[2], 128, 30)
    lava_pits = blob(70, 150, 13, 3) < 1
    walk &= ~lava_pits
    h = np.where(walk, 0.30 + 0.08 * fbm(121), 0.85 + 0.15 * fbm(123))
    color = np.zeros((S, S, 3))
    color[:] = (38, 36, 48)
    color[walk] = (96, 90, 104)
    tiles = ((X // 8 + Y // 8) % 2 == 0) & walk
    color[tiles] = (106, 100, 114)
    color[lava_pits] = (232, 100, 26)
    boss = blob(128, 30, 30, 0, 0.05) < 1
    color[boss & walk] = (120, 84, 92)
    return finish(h, walk, color), {"rooms": rooms}

MAPS = [
    ("01-valle-quests-capital", "Valle de las Quests — Capital", mapa1),
    ("02-cumbres-heladas", "Cumbres Heladas", mapa2),
    ("03-ciudad-sumergida", "Ciudad Sumergida", mapa3),
    ("04-selva-oscura", "Selva Oscura", mapa4),
    ("05-desierto-ceniza", "Desierto de Ceniza", mapa5),
    ("06-islas-del-cielo", "Islas del Cielo", mapa6),
    ("07-volcan-infernal", "Volcán Infernal", mapa7),
    ("08-mazmorra-inframundo", "Mazmorra del Inframundo", mapa8),
]

SPAWNS = {
 "01-valle-quests-capital": {
  "zonas": [("Pradera sur (inicio)",128,225,26,"Larva",14,3),("Bosque noroeste",48,52,30,"Spider",12,8),
   ("Colinas noreste",208,55,28,"Hound",12,12),("Ribera del río",70,178,24,"BudgeDragon",10,16),
   ("Ruinas del este",222,140,24,"SkeletonWarrior",12,22),("Cueva del oeste",34,140,22,"HellSpider",10,28),
   ("Lago sureste",185,205,20,"PoisonBull",8,34),("Boss: Gorgona del valle",235,225,14,"Gorgon",1,40)],
  "npc": [("Herrero",118,112),("Mercader",138,112),("Sacerdotisa (quests de evolución)",128,104),
          ("Guardia de la plaza",128,128),("Entrenador de mascotas",112,128),("Banquero / baúl",144,128),
          ("Maestro de gremios",120,96),("Marlon (quest 2ª clase)",160,160)],
  "portales": [("Portal a Cumbres Heladas",128,8,40),("Portal a Selva Oscura",248,118,120),
               ("Portal a Desierto de Ceniza",8,118,150),("Warp a Ciudad Sumergida",128,246,80)]},
 "02-cumbres-heladas": {
  "zonas": [("Valle de entrada",128,205,26,"Yeti",14,45),("Bosque de pinos oeste",55,150,28,"EliteYeti",12,60),
   ("Lago congelado",55,205,24,"IceMonster",12,70),("Paso central",135,130,24,"Assassin",12,80),
   ("Ladera este",205,140,26,"Hommerd",12,92),("Grieta norte",120,80,22,"IceQueen",8,105),
   ("Cima noreste",215,55,20,"EliteYeti",10,112),("Boss: Reina de Hielo",150,28,16,"IceQueen",1,120)],
  "npc": [("Herrero de la aldea",120,224),("Mercader",138,224),("Guardia del paso",128,180),("Marlon",197,48)],
  "portales": [("Portal a la Capital",128,248,1),("Portal a Ciudad Sumergida",20,235,80),("Portal a Islas del Cielo",150,10,180)]},
 "03-ciudad-sumergida": {
  "zonas": [("Arrecife sur",128,228,28,"Vepar",14,85),("Ruinas oeste",55,160,26,"LizardWarrior",12,100),
   ("Plaza sumergida",140,150,30,"LizardKing",12,115),("Canal norte",120,95,24,"Hydra",8,128),
   ("Templo este",215,150,24,"Tantallos",10,138),("Trinchera profunda",200,70,20,"Zaikan",8,148),
   ("Boss: Bahamut",140,118,16,"Bahamut",1,160)],
  "npc": [("Mercader submarino",128,210),("Sacerdotisa del templo",150,140)],
  "portales": [("Portal a la Capital",128,248,1),("Portal a Selva Oscura",248,200,120)]},
 "04-selva-oscura": {
  "zonas": [("Claro de la aldea",70,150,26,"ForestMonster",14,125),("Ribera oeste",85,90,24,"Hunter",12,140),
   ("Canopia central",140,140,28,"ForestOrc",14,155),("Pantano sureste",200,200,24,"DeathTree",10,170),
   ("Ruinas del río",115,205,22,"Werewolf",10,182),("Templo norte",195,80,22,"DeathSpirit",10,192),
   ("Boss: Erohim del templo",215,55,16,"Erohim",1,200)],
  "npc": [("Mercader de la aldea",48,120),("Herrero",56,136),("Sacerdotisa",40,136)],
  "portales": [("Portal a la Capital",14,128,1),("Portal a Desierto de Ceniza",248,60,150),("Portal a Mazmorra",215,240,250)]},
 "05-desierto-ceniza": {
  "zonas": [("Campamento sur",85,205,24,"ChainScorpion",14,155),("Oasis",105,150,24,"BeetleMonster",12,170),
   ("Dunas oeste",45,110,28,"EliteGoblin",14,185),("Dunas centrales",140,120,26,"DeathCow",12,200),
   ("Cañón este",212,140,20,"Cyclops",10,218),("Ruinas norte",105,70,22,"DeathGorgon",10,235),
   ("Boss: Balrog de las ruinas",128,42,16,"Balrog",1,250)],
  "npc": [("Mercader del campamento",60,208),("Herrero",68,222),("Guía del desierto",85,138)],
  "portales": [("Portal a la Capital",60,248,1),("Portal a Volcán Infernal",248,120,200),("Portal a Islas del Cielo",128,12,180)]},
 "06-islas-del-cielo": {
  "zonas": [("Isla de llegada",128,218,30,"Alquamos",12,185),("Isla oeste",70,150,26,"Valkyrie",12,205),
   ("Isla este",185,145,26,"SilverValkyrie",12,220),("Isla central",128,92,26,"BeamKnight",12,240),
   ("Isla noroeste",60,55,22,"DeathBeamKnight",10,258),("Isla noreste",200,48,22,"DarkPhoenix",8,270),
   ("Boss: Fénix Oscuro",128,30,16,"DarkPhoenix",1,280)],
  "npc": [("Sacerdotisa del cielo",118,210),("Mercader alado",140,224)],
  "portales": [("Portal a la Capital (requiere alas)",128,246,180),("Portal a Volcán Infernal",245,48,200)]},
 "07-volcan-infernal": {
  "zonas": [("Llanura de ceniza",150,215,26,"FireGolem",14,205),("Río de lava sur",130,180,22,"BurningLavaGiant",10,222),
   ("Ladera oeste",45,150,24,"HellHound",14,238),("Ladera este",205,110,24,"Balram",12,255),
   ("Arena de Balgass",205,200,26,"Soram",12,275),("Borde del cráter",105,55,18,"Persona",10,295),
   ("Boss: Balgass",205,185,16,"Balgass",1,320)],
  "npc": [("Herrero de la fortaleza",208,230),("Mercader",224,240),("Guardia",215,220)],
  "portales": [("Portal a la Capital",240,248,1),("Portal a Mazmorra del Inframundo",248,200,250)]},
 "08-mazmorra-inframundo": {
  "zonas": [("Entrada sur",128,225,22,"SkeletonWarrior",16,255),("Salas bajas",70,190,24,"SkeletonArcher",16,270),
   ("Cripta oeste",45,130,22,"Ghost",14,288),("Cripta este",210,130,22,"CursedWizard",14,305),
   ("Salas de élite",128,140,26,"EliteSkeleton",16,325),("Cámara de los Death Knight",80,80,22,"DeathKnight",12,348),
   ("Antesala del boss",170,70,20,"Shadow",12,368),("Boss final: Kundun",128,30,20,"Kundun",1,400)],
  "npc": [("Sacerdotisa (entrada)",118,238),("Mercader oscuro",140,238)],
  "portales": [("Portal a la Capital",128,248,1)]},
}

def snap(walk, x, y):
    if walk[y, x]:
        return x, y
    for r in range(1, 60):
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < S and 0 <= ny < S and walk[ny, nx]:
                    return nx, ny
    raise RuntimeError(f"sin tile caminable cerca de {x},{y}")

def main():
    os.makedirs(OUT, exist_ok=True)
    spawns_out = {}
    minimaps = []
    for slug, nombre, fn in MAPS:
        (h, walk, rgb), extra = fn()
        d = os.path.join(OUT, slug); os.makedirs(d, exist_ok=True)
        Image.fromarray((h * 255).astype(np.uint8)).save(f"{d}/heightmap.png")
        Image.fromarray((walk * 255).astype(np.uint8)).save(f"{d}/caminabilidad.png")
        mini = Image.fromarray(rgb).resize((512, 512), Image.NEAREST)
        dr = ImageDraw.Draw(mini)
        sp = SPAWNS[slug]
        zonas = []
        for zn, zx, zy, zr, mon, cnt, lvl in sp["zonas"]:
            sx, sy = snap(walk, zx, zy)
            zonas.append({"zona": zn, "x": int(sx), "y": int(sy), "radio_tiles": zr,
                          "monstruo_openmu": mon, "cantidad": cnt, "nivel_sugerido": lvl})
            col = (255, 70, 60) if zn.startswith("Boss") else (255, 210, 90)
            r = 7 if zn.startswith("Boss") else 4
            dr.ellipse([sx*2-r, sy*2-r, sx*2+r, sy*2+r], fill=col, outline=(20, 16, 12))
        npcs = []
        for nn, nx, ny in sp["npc"]:
            sx, sy = snap(walk, nx, ny)
            npcs.append({"npc": nn, "x": int(sx), "y": int(sy)})
            dr.rectangle([sx*2-3, sy*2-3, sx*2+3, sy*2+3], fill=(120, 230, 140), outline=(20, 16, 12))
        portales = []
        for pn, px, py, req in sp["portales"]:
            sx, sy = snap(walk, px, py)
            portales.append({"portal": pn, "x": int(sx), "y": int(sy), "nivel_requerido": req})
            dr.polygon([(sx*2, sy*2-8), (sx*2+6, sy*2), (sx*2, sy*2+8), (sx*2-6, sy*2)],
                       fill=(200, 120, 255), outline=(20, 16, 12))
        mini.save(f"{d}/minimapa.png")
        minimaps.append((nombre, mini))
        spawns_out[slug] = {"nombre": nombre, "tamano_tiles": [256, 256],
                            "zonas_spawn": zonas, "npc": npcs, "portales": portales}
        print(slug, "caminable %", round(100 * walk.mean(), 1))
    with open(f"{OUT}/spawns.json", "w", encoding="utf-8") as f:
        json.dump(spawns_out, f, ensure_ascii=False, indent=2)
    # hoja de contacto 4x2
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
        font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except Exception:
        font = font_s = ImageFont.load_default()
    sheet = Image.new("RGB", (4 * 512, 2 * (512 + 64) + 48), (24, 22, 30))
    dr = ImageDraw.Draw(sheet)
    for i, (nombre, mini) in enumerate(minimaps):
        cx, cy = (i % 4) * 512, (i // 4) * (512 + 64)
        sheet.paste(mini, (cx, cy + 64))
        dr.text((cx + 16, cy + 14), f"{i+1}. {nombre.split(chr(8212))[0].strip()}", fill=(240, 230, 210), font=font)
    dr.text((16, 2 * (512 + 64) + 12), "Amarillo: spot de leveo · Rojo: boss · Verde: NPC · Morado: portal",
            fill=(200, 195, 180), font=font_s)
    sheet.save(f"{OUT}/hoja-contacto-minimapas.png")
    print("OK", OUT)

if __name__ == "__main__":
    main()
