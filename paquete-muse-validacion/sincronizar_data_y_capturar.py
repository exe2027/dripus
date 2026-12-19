#!/usr/bin/env python3
"""Sincroniza archivos de datos nuevos exigidos por el Main.exe recién compilado
(sin pisar nuestros cambios Dripus: World*, Sound/Music, Warps.json, Sounds.json, themes/dripus)
y re-ejecuta la captura real de Wave 1.

Un solo comando: python paquete-muse-validacion/sincronizar_data_y_capturar.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
SRC_DATA = ROOT / "tools" / "MuMain-src" / "src" / "bin" / "Data"
DST_DATA = ROOT / "MuMain" / "Data"

DRIPUS_MAP_NAMES = {
    0: "Valle de las Quests — Capital",
    1: "Mazmorra del Inframundo",
    2: "Cumbres Heladas",
    7: "Ciudad Sumergida",
    8: "Desierto de Ceniza",
    10: "Islas del Cielo",
    33: "Selva Oscura",
    38: "Volcán Infernal",
}


def sync_missing_data():
    print("=== [1/3] Copiando archivos JSON/RML/RCSS faltantes desde tools/MuMain-src/src/bin/Data ===")
    copied = []
    # Copiar solo archivos faltantes en carpetas de metadatos/UI (nunca pisar audio/mundos/skins propios)
    skip_top = {"world", "object", "sound", "music", "player"}
    for src in SRC_DATA.rglob("*"):
        if not src.is_file():
            continue
        rel = src.relative_to(SRC_DATA)
        top = rel.parts[0].lower()
        if any(top.startswith(s) for s in skip_top):
            continue
        dst = DST_DATA / rel
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(str(rel).replace("\\", "/"))
    print(f"  Copiados {len(copied)} archivos faltantes.")
    for c in copied[:25]:
        print("   +", c)
    if len(copied) > 25:
        print(f"   ... y {len(copied) - 25} más")

    # Asegurar nombres Dripus en Maps.json
    maps_p = DST_DATA / "Maps" / "Maps.json"
    if maps_p.exists():
        d = json.loads(maps_p.read_text(encoding="utf-8"))
        lst = d.get("maps", [])
        changed = 0
        for m in lst:
            mid = m.get("number", m.get("id", m.get("mapNumber", -1)))
            if mid in DRIPUS_MAP_NAMES:
                nm = DRIPUS_MAP_NAMES[mid]
                if isinstance(m.get("name"), dict):
                    m["name"] = {"en": nm, "es": nm, "pt": nm}
                else:
                    m["name"] = nm
                changed += 1
        maps_p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"  Maps.json actualizado con {changed}/8 nombres Dripus (total entradas={len(lst)}).")
    else:
        print("  ERROR: Maps.json sigue faltando tras sync!")


def main():
    sync_missing_data()
    print("\n=== [2/3] Verificando MuError.log previo (si hubo errores de carga JSON) ===")
    errlog = Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/MuError.log"
    if errlog.exists():
        tail = errlog.read_text(encoding="utf-8", errors="ignore").splitlines()[-20:]
        for l in tail:
            if any(k in l.lower() for k in ("fatal", "error", "cannot", "missing", "failed")):
                print("  LOG:", l)

    print("\n=== [3/3] Ejecutando captura real Wave 1 ===")
    cap = ROOT / "paquete-muse-validacion" / "capturar_validacion_paquete.py"
    r = subprocess.run([sys.executable, str(cap)], cwd=str(ROOT))
    if r.returncode != 0:
        raise RuntimeError(f"capturar_validacion_paquete.py rc={r.returncode}")
    print("\n=== OK WAVE 1 CAPTURADA ===")


if __name__ == "__main__":
    main()
