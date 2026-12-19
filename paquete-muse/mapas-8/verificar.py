#!/usr/bin/env python3
import json, os, re, sys
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
resx = open(os.path.expanduser(
    "~/workspace/openmu-test/OpenMU/src/Persistence/Initialization/Properties/MonsterNames.resx"),
    encoding="utf-8").read()
monstruos = set(re.findall(r'<data name="([^"]+)"', resx))
spawns = json.load(open(f"{BASE}/spawns.json", encoding="utf-8"))
errores = []
for slug, data in spawns.items():
    for tipo in ("heightmap", "caminabilidad"):
        im = Image.open(f"{BASE}/{slug}/{tipo}.png")
        if im.size != (256, 256):
            errores.append(f"{slug}/{tipo}: {im.size} != 256x256")
    mini = Image.open(f"{BASE}/{slug}/minimapa.png")
    if mini.size != (512, 512):
        errores.append(f"{slug}/minimapa: {mini.size} != 512x512")
    walk = np.asarray(Image.open(f"{BASE}/{slug}/caminabilidad.png")) > 127
    pts = [(z["zona"], z["x"], z["y"]) for z in data["zonas_spawn"]] + \
          [(n["npc"], n["x"], n["y"]) for n in data["npc"]] + \
          [(p["portal"], p["x"], p["y"]) for p in data["portales"]]
    for nombre, x, y in pts:
        if not (0 <= x <= 255 and 0 <= y <= 255):
            errores.append(f"{slug} {nombre}: fuera de rango ({x},{y})")
        elif not walk[y, x]:
            errores.append(f"{slug} {nombre}: tile bloqueado ({x},{y})")
    for z in data["zonas_spawn"]:
        if z["monstruo_openmu"] not in monstruos:
            errores.append(f"{slug}: monstruo no existe en OpenMU: {z['monstruo_openmu']}")
    print(f"{slug}: caminable {100*walk.mean():.1f}% · {len(data['zonas_spawn'])} zonas · "
          f"{len(data['npc'])} NPC · {len(data['portales'])} portales")
if errores:
    print("ERRORES:"); [print(" -", e) for e in errores]; sys.exit(1)
print("VERIFICACIÓN OK: 8 mapas 256x256, spawns en tiles caminables, monstruos OpenMU válidos")
