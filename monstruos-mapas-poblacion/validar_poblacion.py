#!/usr/bin/env python3
"""Valida poblacion.json de forma independiente (offline, sin BD ni cliente).
Escribe VALIDACION.md y sale con codigo != 0 si algo falla."""
import csv
import json
import math
import os
import random
import sys
from collections import deque

ROOT = os.path.dirname(os.path.abspath(__file__))
MAPAS = os.path.join(ROOT, "..", "mapas-8")
pob = json.load(open(os.path.join(ROOT, "poblacion.json"), encoding="utf-8"))
original = json.load(open(os.path.join(MAPAS, "spawns.json"), encoding="utf-8"))

fallos, avisos, lineas = [], [], []


def check(cond, msg):
    lineas.append(f"- {'OK' if cond else 'FALLO'}: {msg}")
    if not cond:
        fallos.append(msg)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def walk_y_alcanzables(num, llegada):
    raw = open(os.path.join(MAPAS, "integracion", f"terrain_map{num}_server.att"), "rb").read()
    att = raw[3:]
    walk = [[att[y * 256 + x] in (0, 1) for x in range(256)] for y in range(256)]
    seen = [[False] * 256 for _ in range(256)]
    dq = deque([tuple(llegada)])
    seen[llegada[1]][llegada[0]] = True
    while dq:
        x, y = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 256 and 0 <= ny < 256 and walk[ny][nx] and not seen[ny][nx]:
                seen[ny][nx] = True
                dq.append((nx, ny))
    return walk, seen


mapas = pob["mapas"]
check(len(mapas) == 8, f"8 mapas (hay {len(mapas)})")
check(len({m["numero_servidor"] for m in mapas.values()}) == 8, "numeros de mapa servidor unicos")
check(all(m["tamano_tiles"] == [256, 256] for m in mapas.values()), "todos 256x256")

tipos = {}
for m in mapas.values():
    for z in m["zonas_spawn"]:
        tipos.setdefault(z["monstruo_openmu"], []).append(z)
check(len(tipos) == 55, f"55 tipos usados (hay {len(tipos)})")
check(len({z['nombre_dripus'] for zs in tipos.values() for z in zs}) == 56,
      "56 nombres Dripus unicos (55 tipos + variante clon veterana)")
clones = [z for zs in tipos.values() for z in zs if z.get("definicion_clon")]
check(len(clones) == 1 and clones[0]["definicion_clon"] == "Skeleton Warrior Veterano",
      "clon escalado: solo la entrada de Mazmorra usa Skeleton Warrior Veterano")
check(all(z["lore"] and z["arquetipo"] for zs in tipos.values() for z in zs),
      "cada tipo con lore y arquetipo hibrido")
orig_tipos = {z["monstruo_openmu"] for d in original.values() for z in d["zonas_spawn"]}
check(set(tipos) == orig_tipos, "mismos 55 tipos que el estado integrado (ninguno nuevo ni perdido)")

zonas = [z for m in mapas.values() for z in m["zonas_spawn"]]
npc = [n for m in mapas.values() for n in m["npc"]]
spawns = sum(z["cantidad"] for z in zonas)
antes = sum(z["cantidad"] for d in original.values() for z in d["zonas_spawn"])
npc_antes = sum(len(d["npc"]) for d in original.values())
check(len(zonas) == 75 and sum(z["nueva"] for z in zonas) == 16,
      f"75 zonas, 16 nuevas (hay {len(zonas)}/{sum(z['nueva'] for z in zonas)})")
check(all(sum(z["nueva"] for z in m["zonas_spawn"]) == 2 for m in mapas.values()),
      "2 zonas nuevas por mapa")
check(850 <= spawns <= 900, f"spawns {spawns} en rango 850-900 (antes {antes})")
check(len(npc) == 38 and npc_antes == 27,
      f"NPC colocados {len(npc)} (antes {npc_antes}, +{len(npc) - npc_antes} nuevos)")

bosses = [z for z in zonas if z["boss"]]
check(len(bosses) == 8 and all(z["cantidad"] == 1 for z in bosses),
      "8 bosses, 1 por mapa, cantidad 1")
for slug, m in mapas.items():
    b = [z for z in m["zonas_spawn"] if z["boss"]]
    check(len(b) == 1 and b[0]["nivel_sugerido"] == m["nivel_max"],
          f"{m['nombre']}: boss {b[0]['nombre_dripus']} al techo nv {m['nivel_max']}")
    check(all(m["nivel_min"] <= z["nivel_sugerido"] <= m["nivel_max"] for z in m["zonas_spawn"]),
          f"{m['nombre']}: niveles de zona dentro de {m['nivel_min']}-{m['nivel_max']}")
    check(min(z["nivel_sugerido"] for z in m["zonas_spawn"]) <= m["nivel_min"] + 5,
          f"{m['nombre']}: zona de entrada cerca del nivel de warp {m['nivel_min']}")
    roles = " ".join(n["npc"].lower() for n in m["npc"])
    check(all(r in roles for r in ("herrero", "mercader", "sacerdotisa", "guardia")),
          f"{m['nombre']}: aldea completa (herrero/mercader/sacerdotisa/guardia)")

cubierto = set()
for m in mapas.values():
    cubierto.update(range(m["nivel_min"], m["nivel_max"] + 1))
check(cubierto == set(range(1, 401)), "progresion: union de rangos cubre 1-400 sin huecos")
check(max(m["nivel_max"] for m in mapas.values()) == 400,
      "techo 400 = nivel de reset (400 -> 1, sin limite, ya probado en vivo)")
for tipo, zs in tipos.items():
    niveles = [z["nivel_sugerido"] for z in zs]
    if max(niveles) - min(niveles) > 100:
        con_clon = any(z.get("definicion_clon") for z in zs)
        check(con_clon, f"tipo {tipo} entre nv {min(niveles)} y {max(niveles)} "
                        f"con clon escalado (no comparte stats)")

# geometria, densidad, alcanzabilidad y rendimiento estimado por mapa
rng = random.Random(20261218)
resumen = []
for slug, m in mapas.items():
    walk, seen = walk_y_alcanzables(m["numero_servidor"], m["llegada_segura"])
    for z in m["zonas_spawn"]:
        cerca = any(seen[yy][xx] for yy in range(max(0, z["y"] - 4), min(256, z["y"] + 5))
                    for xx in range(max(0, z["x"] - 4), min(256, z["x"] + 5)))
        if not cerca:
            fallos.append(f"{m['nombre']}: zona {z['zona']} inalcanzable desde la llegada (.att servidor)")
        if z["nueva"] and not seen[z["y"]][z["x"]]:
            fallos.append(f"{m['nombre']}: zona nueva {z['zona']} no alcanzable exacta")
    for n in m["npc"]:
        if not seen[n["y"]][n["x"]]:
            fallos.append(f"{m['nombre']}: NPC {n['nombre_dripus']} en tile no alcanzable")
    dens_max = max(z["densidad_por_100_tiles"] for z in m["zonas_spawn"] if not z["boss"])
    frac_min = min(z["frac_caminable_rect"] for z in m["zonas_spawn"])
    no_boss = [z for z in m["zonas_spawn"] if not z["boss"]]
    dz_min = min(dist((a["x"], a["y"]), (b["x"], b["y"]))
                 for i, a in enumerate(no_boss) for b in no_boss[i + 1:])
    dn_min = min(dist((z["x"], z["y"]), (n["x"], n["y"]))
                 for z in m["zonas_spawn"] for n in m["npc"])
    dl_min = min(dist((z["x"], z["y"]), tuple(m["llegada_segura"])) for z in m["zonas_spawn"])
    check(dl_min >= 16, f"{m['nombre']}: centro de zona mas cercano a la llegada "
                        f"a {dl_min:.1f} tiles (>=16, sin aggro al llegar)")
    # borde del rectangulo a la llegada y tiles safezone dentro de rects
    raw_att = open(os.path.join(MAPAS, "integracion",
                   f"terrain_map{m['numero_servidor']}_server.att"), "rb").read()[3:]
    def rect_dist(z, px, py):
        x1, y1, x2, y2 = z["rect_spawn"]
        return math.hypot(max(x1 - px, 0, px - x2), max(y1 - py, 0, py - y2))
    rd_min = min(rect_dist(z, *m["llegada_segura"]) for z in m["zonas_spawn"])
    check(rd_min >= 6, f"{m['nombre']}: borde de rect mas cercano a la llegada "
                       f"a {rd_min:.1f} tiles (>=6)")
    safe_en_rect = sum(1 for z in m["zonas_spawn"]
                       for yy in range(z["rect_spawn"][1], z["rect_spawn"][3] + 1)
                       for xx in range(z["rect_spawn"][0], z["rect_spawn"][2] + 1)
                       if raw_att[yy * 256 + xx] == 1)
    check(safe_en_rect == 0, f"{m['nombre']}: 0 tiles safezone dentro de rects de spawn "
                             f"(hay {safe_en_rect})")
    portal_en_rect = [p["portal"] for z in m["zonas_spawn"] for p in m["portales"]
                      if z["rect_spawn"][0] - 2 <= p["x"] <= z["rect_spawn"][2] + 2
                      and z["rect_spawn"][1] - 2 <= p["y"] <= z["rect_spawn"][3] + 2]
    check(not portal_en_rect, f"{m['nombre']}: ningun portal dentro de rects de spawn"
                              + (f" ({portal_en_rect})" if portal_en_rect else ""))
    safe_total = raw_att.count(1)
    check(safe_total > 0, f"{m['nombre']}: tiene safezone ({safe_total} tiles)")
    # simulacion determinista de monstruos visibles (radio 18 tiles)
    puntos = []
    for z in m["zonas_spawn"]:
        x1, y1, x2, y2 = z["rect_spawn"]
        for _ in range(z["cantidad"]):
            for _intento in range(20):
                x, y = rng.randint(x1, x2), rng.randint(y1, y2)
                if walk[y][x]:
                    break
            puntos.append((x, y))
    visible_max = 0
    for y in range(0, 256, 4):
        for x in range(0, 256, 4):
            if seen[y][x]:
                visible_max = max(visible_max,
                                  sum(1 for px, py in puntos if (px - x) ** 2 + (py - y) ** 2 <= 18 ** 2))
    total_mapa = sum(z["cantidad"] for z in m["zonas_spawn"])
    resumen.append((m["nombre"], total_mapa, len(m["npc"]), dens_max, frac_min,
                    dz_min, visible_max, round(total_mapa / m["tiles_caminables"] * 1000, 2)))
    check(dens_max <= 2.5, f"{m['nombre']}: densidad maxima {dens_max}/100 tiles <= 2.5 (sin amontonar)")
    frac_nuevas = min(z["frac_caminable_rect"] for z in m["zonas_spawn"] if z["nueva"])
    check(frac_nuevas >= 0.65,
          f"{m['nombre']}: zonas nuevas con rectangulo >= 0.65 caminable (min {frac_nuevas})")
    bajas = [z["zona"] for z in m["zonas_spawn"] if z["frac_caminable_rect"] < 0.65]
    check(not bajas, f"{m['nombre']}: todas las zonas con rectangulo >=0.65 caminable "
                     f"(min {frac_min})" + (f" bajas: {bajas}" if bajas else ""))
    check(dz_min >= 34, f"{m['nombre']}: centros de zona no-boss separados >= 34 tiles (min {dz_min:.1f})")
    check(visible_max <= 50, f"{m['nombre']}: max estimado visible r=18: {visible_max} <= 50")

coords_npc = [(slug, n["x"], n["y"]) for slug, m in mapas.items() for n in m["npc"]]
check(len(coords_npc) == len(set(coords_npc)), "sin NPC duplicados en el mismo tile")
sep_npc = min(dist((a["x"], a["y"]), (b["x"], b["y"]))
              for m in mapas.values() for i, a in enumerate(m["npc"]) for b in m["npc"][i + 1:])
check(sep_npc >= 6, f"NPC separados >= 6 tiles dentro de cada mapa (min {sep_npc:.1f})")

# catalogo y SQL
filas = list(csv.DictReader(open(os.path.join(ROOT, "catalogo-55-tipos.csv"), encoding="utf-8")))
check(len(filas) == 55, f"catalogo-55-tipos.csv con 55 filas (hay {len(filas)})")
sql = open(os.path.join(ROOT, "aplicar-poblacion.sql"), encoding="utf-8").read()
check(sql.count('INSERT INTO config."MonsterSpawnArea"') == len(zonas) + len(npc),
      f"SQL: {len(zonas) + len(npc)} inserts (zonas+NPC)")
check("Skeleton Warrior Veterano" in sql and "MonsterAttribute" in sql,
      "SQL: crea clon veterano con atributos escalados")
check(sql.index("MonsterSpawnArea_backup_poblacion_20261218") < sql.index("DELETE FROM"),
      "SQL: respaldo creado antes de cualquier DELETE")
check(sql.startswith("--") and "BEGIN;" in sql and "COMMIT;" in sql, "SQL en una transaccion")
rev = open(os.path.join(ROOT, "revertir-poblacion.sql"), encoding="utf-8").read()
check("MonsterSpawnArea_backup_poblacion_20261218" in rev and "antes_revertir" in rev,
      "reversion restaura desde el respaldo y respalda el estado previo")
sh = open(os.path.join(ROOT, "aplicar.sh"), encoding="utf-8").read()
check("CONFIRMAR_APLICAR" in sh and "pg_dump" in sh, "aplicar.sh exige confirmacion y respalda con pg_dump")

out = ["# Validacion poblacion v3 (offline, avisos corregidos)\n",
       f"Resultado: **{'TODO OK' if not fallos else str(len(fallos)) + ' FALLOS'}** · "
       f"8 mapas · 55 tipos · {len(zonas)} zonas · {spawns} spawns (antes {antes}) · "
       f"{len(npc)} NPC (antes {npc_antes}) · 8 bosses\n",
       "## Rendimiento estimado (simulacion determinista, no medicion en cliente)\n",
       "| Mapa | Spawns | NPC | Dens. max no-boss/100 | Rect. min caminable | Sep. min zonas | "
       "Max visible r=18 | Spawns/1000 tiles caminables |",
       "|---|---|---|---|---|---|---|---|"]
for r in resumen:
    out.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]:.1f} | {r[6]} | {r[7]} |")
out.append(f"\nServidor: {spawns} monstruos + {len(npc)} NPC en total entre los 8 mapas "
           f"(+{round((spawns / antes - 1) * 100)}% vs hoy). Cliente: el maximo visible estimado "
           "queda muy por debajo de 50 entidades por pantalla en todos los mapas; el costo real "
           "(FPS/RAM con la zona mas densa en pantalla) se mide en la pasada serial.")
out.append("\n## Avisos\n")
out += [f"- {a}" for a in avisos] or ["- ninguno"]
out.append("\n## Chequeos\n")
out += lineas
open(os.path.join(ROOT, "VALIDACION.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"{'TODO OK' if not fallos else 'FALLOS: ' + '; '.join(fallos)}")
print(f"avisos={len(avisos)} spawns={spawns} zonas={len(zonas)} npc={len(npc)} tipos={len(tipos)}")
for r in resumen:
    print(r)
sys.exit(1 if fallos else 0)
