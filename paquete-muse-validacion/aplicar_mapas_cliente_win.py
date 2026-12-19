#!/usr/bin/env python3
"""Aplica los 8 mapas Dripus (cliente) en Windows de forma segura.

No escribe nada dentro de paquete-muse/mapas-8/; todos los respaldos y previews
se redirigen a tools/ (git-ignored).
"""
import json
import os
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
DATA = ROOT / "MuMain" / "Data"
MAPAS = ROOT / "paquete-muse" / "mapas-8"
OUT_ROOT = ROOT / "tools" / "mapas8_out"
BAK_ROOT = ROOT / "tools" / "backup_antes_paquete_muse" / "Worlds"

WORLDS = [1, 2, 3, 8, 9, 11, 34, 39]

# 1) Respaldo previo (solo primera corrida)
BAK_ROOT.mkdir(parents=True, exist_ok=True)
for w in WORLDS:
    src = DATA / f"World{w}"
    dst = BAK_ROOT / f"World{w}"
    if src.exists() and not dst.exists():
        print(f"Respaldando World{w}...")
        shutil.copytree(src, dst)
gate_path = DATA / "gate.bmd"
gate_bak = BAK_ROOT / "gate.bmd"
if gate_path.exists() and not gate_bak.exists():
    shutil.copy2(gate_path, gate_bak)
look_path = DATA / "Render" / "Look.json"
look_bak = BAK_ROOT / "Look.json"
if look_path.exists() and not look_bak.exists():
    shutil.copy2(look_path, look_bak)

# Recordar hash/tamano de skin_hq_class02.OZJ para confirmar que no se toca
sk_path = DATA / "Player" / "skin_hq_class02.OZJ"
sk_size_before = sk_path.stat().st_size if sk_path.exists() else -1
sk_mtime_before = sk_path.stat().st_mtime if sk_path.exists() else -1

# 2) Importar y redirigir rutas de los modulos de mapas-8
os.environ["DRIPUS_ROOT"] = str(ROOT)
os.environ["DRIPUS_MAPAS"] = str(MAPAS)
sys.path.insert(0, str(MAPAS))

import integrar_mapas  # noqa: E402

integrar_mapas.ROOT = str(ROOT)
integrar_mapas.MAPAS = str(MAPAS)
# DATA_COPIES tiene 2 entradas porque integrar_mapas.py linea 535 indexa DATA_COPIES[1]
integrar_mapas.DATA_COPIES = [str(DATA), str(DATA)]
integrar_mapas.BACKUP = str(BAK_ROOT / "mapas8_integracion")
integrar_mapas.OUT = str(OUT_ROOT / "integracion")
os.makedirs(integrar_mapas.BACKUP, exist_ok=True)
os.makedirs(integrar_mapas.OUT, exist_ok=True)

print("\n=== [1/5] integrar_mapas.main() ===")
integrar_mapas.main()

import plaza_nocturna  # noqa: E402

plaza_nocturna.BACKUP = str(OUT_ROOT / "bak_plaza_nocturna")
os.makedirs(plaza_nocturna.BACKUP, exist_ok=True)
plaza_nocturna.DATA_COPIES = [str(DATA)]
plaza_nocturna.MAPAS = str(OUT_ROOT)
# Evitar que plaza_nocturna intente tocar el config.ini de Linux
orig_expanduser = os.path.expanduser
os.path.expanduser = (
    lambda p: str(OUT_ROOT / "noop_config.ini")
    if "linux-x64-mueditor" in str(p)
    else orig_expanduser(p)
)

print("\n=== [2/5] plaza_nocturna.main() ===")
plaza_nocturna.main()
os.path.expanduser = orig_expanduser

import arte_final_a  # noqa: E402

arte_final_a.DATA_COPIES = [str(DATA)]
arte_final_a.MAPAS = str(MAPAS)
arte_final_a.BACKUP = str(OUT_ROOT / "bak_arte_a")
arte_final_a.PREVIEW = str(OUT_ROOT / "previews" / "preview-a.png")
os.makedirs(os.path.dirname(arte_final_a.PREVIEW), exist_ok=True)

print("\n=== [3/5] arte_final_a.main() ===")
arte_final_a.main()

import arte_final_b  # noqa: E402

arte_final_b.DATA_COPIES = [str(DATA)]
arte_final_b.MAPAS = str(MAPAS)
arte_final_b.BACKUP = str(OUT_ROOT / "bak_arte_b")
arte_final_b.PREVIEW_DIR = str(OUT_ROOT / "previews")
os.makedirs(arte_final_b.PREVIEW_DIR, exist_ok=True)

print("\n=== [4/5] arte_final_b.main() ===")
arte_final_b.main()

import arte_final_c  # noqa: E402

arte_final_c.DATA_COPIES = [str(DATA)]
arte_final_c.MAPAS = str(MAPAS)
arte_final_c.BACKUP = str(OUT_ROOT / "bak_arte_c")
arte_final_c.PREVIEW_DIR = str(OUT_ROOT / "previews")
os.makedirs(arte_final_c.PREVIEW_DIR, exist_ok=True)

print("\n=== [5/5] arte_final_c.main() ===")
arte_final_c.main()

# 3) Escribir los 20 portales Dripus (indices 400-419) en MuMain/Data/gate.bmd
print("\n=== Escribiendo gate.bmd (indices 400-419) ===")
MAPS_IDS = {
    "01-valle-quests-capital": 0,
    "02-cumbres-heladas": 2,
    "03-ciudad-sumergida": 7,
    "04-selva-oscura": 33,
    "05-desierto-ceniza": 8,
    "06-islas-del-cielo": 10,
    "07-volcan-infernal": 38,
    "08-mazmorra-inframundo": 1,
}
DEST = {
    "01-valle-quests-capital": [
        "02-cumbres-heladas",
        "04-selva-oscura",
        "05-desierto-ceniza",
        "03-ciudad-sumergida",
    ],
    "02-cumbres-heladas": [
        "01-valle-quests-capital",
        "03-ciudad-sumergida",
        "06-islas-del-cielo",
    ],
    "03-ciudad-sumergida": ["01-valle-quests-capital", "04-selva-oscura"],
    "04-selva-oscura": [
        "01-valle-quests-capital",
        "05-desierto-ceniza",
        "08-mazmorra-inframundo",
    ],
    "05-desierto-ceniza": [
        "01-valle-quests-capital",
        "07-volcan-infernal",
        "06-islas-del-cielo",
    ],
    "06-islas-del-cielo": ["01-valle-quests-capital", "07-volcan-infernal"],
    "07-volcan-infernal": ["01-valle-quests-capital", "08-mazmorra-inframundo"],
    "08-mazmorra-inframundo": ["01-valle-quests-capital"],
}
sp = json.loads((MAPAS / "spawns.json").read_text(encoding="utf-8"))
entries = []
no = 399
for slug, dests in DEST.items():
    for portal, dest in zip(sp[slug]["portales"], dests):
        no += 1
        entries.append((no, MAPS_IDS[slug], portal["x"], portal["y"], portal["nivel_requerido"], dest))
first = {}
for no, mp, x, y, lvl, dest in entries:
    first.setdefault(mp, no)
code = bytes([0xFC, 0xCF, 0xAB])


def bux(b: bytes) -> bytes:
    return bytes(v ^ code[i % 3] for i, v in enumerate(b))


gdata = bytearray(gate_path.read_bytes())
for no, mp, x, y, lvl, dest in entries:
    rec = struct.pack(
        "<6BHBxHH",
        1,
        mp,
        max(x - 1, 0),
        max(y - 1, 0),
        min(x + 1, 255),
        min(y + 1, 255),
        first[MAPS_IDS[dest]],
        0,
        lvl,
        400,
    )
    assert len(rec) == 14
    gdata[no * 14 : (no + 1) * 14] = bux(rec)
gate_path.write_bytes(gdata)
print(f"gate.bmd actualizado con {len(entries)} portales (400-419).")

# 4) Verificar caminabilidad en World1 para test0Dk (134, 127) y (128, 130)
att_raw = integrar_mapas.bux(
    integrar_mapas.map_decrypt((DATA / "World1" / "EncTerrain1.att").read_bytes())
)
print(f"World1 EncTerrain1.att len={len(att_raw)} hdr={list(att_raw[:4])}")
# Formato: 4 bytes header (ver, map, w, h) + 65536 bytes o 131072 bytes
if len(att_raw) == 65540:
    grid = att_raw[4:]
    stride = 1
elif len(att_raw) == 131076:
    grid = att_raw[4:]
    stride = 2
else:
    grid = att_raw[3:]
    stride = 1
for cx, cy in [(134, 127), (128, 130), (128, 118)]:
    val = grid[(cy * 256 + cx) * stride]
    print(f"  World1 ({cx},{cy}) att={val} (1=safezone, 0=walk, >=4=blocked)")

# 5) Confirmar SK HQ V3 intacto
sk_size_after = sk_path.stat().st_size if sk_path.exists() else -1
sk_mtime_after = sk_path.stat().st_mtime if sk_path.exists() else -1
assert sk_size_before == sk_size_after and sk_mtime_before == sk_mtime_after, (
    f"ALERTA: skin_hq_class02.OZJ cambio! {sk_size_before}->{sk_size_after}"
)
print(f"OK: skin_hq_class02.OZJ intacto ({sk_size_after} B).")
print("OK COMPLETO.")
