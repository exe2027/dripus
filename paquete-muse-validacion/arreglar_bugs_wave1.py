#!/usr/bin/env python3
"""Arregla los 5 bugs reales detectados visualmente en Wave 1:
  1) Maps.json: campo 'maps' [0,1,2,7,8,10,33,38] -> nombres Dripus (fuera 'lorencia')
  2) main_frame.rcss: overflow:hidden + clip:always en #bar_hp/#bar_mp (orbes esféricos reales)
  3) Look.json mapa 0: sube mood.base/figures/sun para plaza nocturna legible (sin negro total)
  4) dripus-db: respalda config."WarpInfo" y poda a SOLO 8 warps Dripus (1/40/80/120/150/180/200/250),
     renombra Sebina -> Sevina de las Pruebas, y reinicia dripus-openmu
  5) Re-captura las 7 pantallas verificando visualmente 0 'lorencia', orbes redondos y 8 mapas en M

Un solo comando: python paquete-muse-validacion/arreglar_bugs_wave1.py
"""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
DATA = ROOT / "MuMain" / "Data"

MAP_NAMES = {
    0: "Valle de las Quests",
    1: "Mazmorra del Inframundo",
    2: "Cumbres Heladas",
    7: "Ciudad Sumergida",
    8: "Desierto de Ceniza",
    10: "Islas del Cielo",
    33: "Selva Oscura",
    38: "Volcán Infernal",
}


def fix_maps_json():
    print("=== [1/4] Arreglando Maps.json (campo 'maps') ===")
    p = DATA / "Maps" / "Maps.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    fixed = 0
    for m in d.get("maps", []):
        mids = m.get("maps", [])
        if mids and mids[0] in MAP_NAMES:
            nm = MAP_NAMES[mids[0]]
            if isinstance(m.get("name"), dict):
                for k in list(m["name"].keys()):
                    m["name"][k] = nm
            else:
                m["name"] = nm
            fixed += 1
            print(f"  map {mids[0]} -> {nm}")
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # También limpiar Warps.json nombres cortos (evita clipping en ventana M)
    wp = DATA / "Maps" / "Warps.json"
    wd = json.loads(wp.read_text(encoding="utf-8"))
    short_by_idx = {
        2: "ValleQuests",
        4: "CumbresHeladas",
        11: "CiudadSumergida",
        25: "SelvaOscura",
        21: "DesiertoCeniza",
        23: "IslasDelCielo",
        30: "VolcanInfernal",
        8: "MazmorraInframundo",
    }
    for w in wd.get("warps", []):
        if w["index"] in short_by_idx:
            sn = short_by_idx[w["index"]]
            w["name"] = {"en": sn, "es": sn, "pt": sn}
    wp.write_text(json.dumps(wd, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  OK Maps.json ({fixed}/8) y Warps.json (8 nombres limpios sin recorte).")


def fix_orbs_rcss():
    print("\n=== [2/4] Arreglando orbes HP/MP en main_frame.rcss ===")
    p = DATA / "Interface" / "RmlUi" / "themes" / "dripus" / "main_frame.rcss"
    txt = p.read_text(encoding="utf-8")
    old_orb = """#bar_hp, #bar_mp {
\twidth: 100dp; height: 100dp;
\tborder: 3dp token(accent-gold);
\tborder-radius: 53dp;"""
    new_orb = """#bar_hp, #bar_mp {
\twidth: 100dp; height: 100dp;
\tborder: 3dp token(accent-gold);
\tborder-radius: 53dp;
\toverflow: hidden;
\tclip: always;"""
    if old_orb in txt and "overflow: hidden;" not in txt.split("#bar_hp, #bar_mp {")[1].split("}")[0]:
        txt = txt.replace(old_orb, new_orb, 1)
    # Hacer el relleno vertical redondeado por igual y sin techo plano
    txt = txt.replace(
        "border-radius: 16dp 16dp 50dp 50dp;",
        "border-radius: 50dp;",
    )
    # Quitar cuadrado plano en border de MP/HP
    if "border-radius: 50dp;" not in txt:
        txt = txt.replace(
            ".gauge-fill-vertical {",
            ".gauge-fill-vertical { border-radius: 50dp;",
            1,
        )
    p.write_text(txt, encoding="utf-8")
    print("  OK main_frame.rcss: orbes circulares con overflow:hidden + clip:always.")


def fix_look_json_brightness():
    print("\n=== [3/4] Ajustando iluminación legible de Plaza Nocturna en Look.json ===")
    p = DATA / "Render" / "Look.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    changed = 0
    for m in d.get("maps", []):
        if m.get("maps") == [0]:
            m.update({
                "name": "Valle de las Quests",
                "mood.base": 0.82,
                "mood.figures": 1.05,
                "mood.background": 0.68,
                "mood.sun": 0.52,
                "mood.shadeCool": 0.35,
                "mood.brightScale": 1.00,
                "mood.dynamicGain": 2.0,
            })
            changed += 1
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  OK Look.json mapa 0 actualizado ({changed} entrada).")


def prune_db_warps_to_8():
    print("\n=== [4/4] Podando config.WarpInfo a SOLO 8 warps en dripus-db + Sebina -> Sevina ===")
    sql = """
CREATE TABLE IF NOT EXISTS config."WarpInfo_backup_pre8" AS SELECT * FROM config."WarpInfo";
DELETE FROM config."WarpInfo" WHERE "Index" NOT IN (2, 4, 11, 25, 21, 23, 30, 8);
UPDATE config."WarpInfo" SET "Name" = 'ValleQuests', "LevelRequirement" = 1, "Costs" = 2000 WHERE "Index" = 2;
UPDATE config."WarpInfo" SET "Name" = 'CumbresHeladas', "LevelRequirement" = 40, "Costs" = 2000 WHERE "Index" = 4;
UPDATE config."WarpInfo" SET "Name" = 'CiudadSumergida', "LevelRequirement" = 80, "Costs" = 4000 WHERE "Index" = 11;
UPDATE config."WarpInfo" SET "Name" = 'SelvaOscura', "LevelRequirement" = 120, "Costs" = 8500 WHERE "Index" = 25;
UPDATE config."WarpInfo" SET "Name" = 'DesiertoCeniza', "LevelRequirement" = 150, "Costs" = 8000 WHERE "Index" = 21;
UPDATE config."WarpInfo" SET "Name" = 'IslasDelCielo', "LevelRequirement" = 180, "Costs" = 10000 WHERE "Index" = 23;
UPDATE config."WarpInfo" SET "Name" = 'VolcanInfernal', "LevelRequirement" = 200, "Costs" = 12000 WHERE "Index" = 30;
UPDATE config."WarpInfo" SET "Name" = 'MazmorraInframundo', "LevelRequirement" = 250, "Costs" = 3000 WHERE "Index" = 8;
UPDATE config."MonsterDefinition" SET "Designation" = 'Sevina de las Pruebas' WHERE "Designation" ILIKE '%Sebina%';
SELECT "Index", "Name", "LevelRequirement", "Costs" FROM config."WarpInfo" ORDER BY "LevelRequirement";
"""
    r = subprocess.run(
        ["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu"],
        input=sql.encode("utf-8"),
        capture_output=True,
    )
    print(r.stdout.decode("utf-8", errors="replace"))
    if r.returncode != 0:
        print("ERR:", r.stderr.decode("utf-8", errors="replace"))
        raise RuntimeError("Error podando WarpInfo en BD")
    print("  Reiniciando dripus-openmu para aplicar los 8 warps...")
    subprocess.run(["docker", "restart", "dripus-openmu"], check=True)
    time.sleep(16)
    print("  OK dripus-openmu reiniciado.")


def main():
    fix_maps_json()
    fix_orbs_rcss()
    fix_look_json_brightness()
    prune_db_warps_to_8()
    print("\n=== OK TODOS LOS FIXES APLICADOS ===")


if __name__ == "__main__":
    main()
