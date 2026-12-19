#!/usr/bin/env python3
"""Poda de mapas DRIPUS a solo 8 (orden del usuario 2026-12-18).

Cliente/datos: deja en Maps.json solo las 8 entradas Dripus y en
Warps.json solo 8 warps (uno por mapa). Aplica a las dos copias de
Data (src/bin y la viva de Release). Idempotente, con respaldo previo
en respaldo-antes-poda/ (solo la primera vez).

Los 8 (diseño DISENO-MAPAS.md) y su plantilla:
 1 Valle de las Quests — Capital  id 0  (Lorencia; Noria id 3 queda
   fuera de la lista: el diseño funde Lorencia+Noria en este mapa)
 2 Cumbres Heladas                id 2  (Devias)
 3 Ciudad Sumergida               id 7  (Atlans)
 4 Selva Oscura                   id 33 (Aida)
 5 Desierto de Ceniza             id 8  (Tarkan)
 6 Islas del Cielo                id 10 (Icarus)
 7 Volcán Infernal                id 37 (Kanturu Relics)
 8 Mazmorra del Inframundo        id 1  (Dungeon)

Quitar una entrada de Maps.json no impide cargar ese mapa si el
servidor manda ahí (nombre vacío, carpeta = id+1 por defecto según
MapManager.h): solo desaparece de la lista visible. Los warps
quitados desaparecen de la ventana M del cliente; el servidor puede
mandar su propia lista (ver PODA-A-8.md, paso servidor pendiente).
"""
import json
import shutil
from pathlib import Path

BASE = Path.home() / "workspace/openmu-test"
COPIAS = [
    BASE / "MuMain/src/bin/Data/Maps",
    BASE / "MuMain/out/build/linux-x64-mueditor/src/Release/Data/Maps",
]
RESPALDO = BASE / "mapas-8/respaldo-antes-poda"

# id de mapa plantilla -> nombre Dripus (orden del diseño 1..8)
MAPAS_8 = [
    (0, "Valle de las Quests — Capital"),
    (2, "Cumbres Heladas"),
    (7, "Ciudad Sumergida"),
    (33, "Selva Oscura"),
    (8, "Desierto de Ceniza"),
    (10, "Islas del Cielo"),
    (37, "Volcán Infernal"),
    (1, "Mazmorra del Inframundo"),
]
# command de warp que se queda -> nombre visible Dripus
WARPS_8 = [
    ("Lorencia", "Valle de las Quests — Capital"),
    ("Devias", "Cumbres Heladas"),
    ("Atlans", "Ciudad Sumergida"),
    ("Aida1", "Selva Oscura"),
    ("Tarkan", "Desierto de Ceniza"),
    ("Icarus", "Islas del Cielo"),
    ("Kanturu_Remain", "Volcán Infernal"),
    ("Dungeon", "Mazmorra del Inframundo"),
]


def podar(carpeta: Path) -> tuple[int, int, int, int]:
    maps_p = carpeta / "Maps.json"
    warps_p = carpeta / "Warps.json"
    maps = json.loads(maps_p.read_text(encoding="utf-8"))
    warps = json.loads(warps_p.read_text(encoding="utf-8"))
    antes_m, antes_w = len(maps["maps"]), len(warps["warps"])

    por_id = {}
    for entrada in maps["maps"]:
        for mid in entrada["maps"]:
            por_id.setdefault(mid, entrada)
    nuevas = []
    for mid, nombre in MAPAS_8:
        entrada = dict(por_id[mid])
        entrada["maps"] = [mid]
        entrada.pop("filesFolder", None)
        entrada["name"] = {lang: nombre for lang in entrada["name"]}
        nuevas.append(entrada)
    maps["maps"] = nuevas

    por_cmd = {w["command"]: w for w in warps["warps"]}
    nuevos = []
    for cmd, nombre in WARPS_8:
        w = dict(por_cmd[cmd])
        w["name"] = {lang: nombre for lang in w["name"]}
        nuevos.append(w)
    warps["warps"] = nuevos

    maps_p.write_text(json.dumps(maps, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    warps_p.write_text(json.dumps(warps, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return antes_m, len(nuevas), antes_w, len(nuevos)


def main() -> None:
    for i, carpeta in enumerate(COPIAS):
        if not carpeta.is_dir():
            print(f"salto (no existe): {carpeta}")
            continue
        destino = RESPALDO / f"copia{i}"
        if not destino.exists():
            destino.mkdir(parents=True)
            for nombre in ("Maps.json", "Warps.json"):
                shutil.copy2(carpeta / nombre, destino / nombre)
        am, dm, aw, dw = podar(carpeta)
        print(f"{carpeta}: mapas {am}->{dm}, warps {aw}->{dw}")


if __name__ == "__main__":
    main()
