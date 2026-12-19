#!/usr/bin/env python3
"""Frente 0 - Inventario reproducible de lo que el cliente jugable carga hoy.

Lee en solo-lectura `MuMain/Data` y el archivo base pristino local
`MuMain/mumain-data.tar.gz`, y clasifica cada archivo activo como:

  - reemplazado : identidad Dripus integrada Y capturada Y con juicio del dueno
                  (solo cuenta si ademas aparece en el registro de aprobados).
  - provisional : aplicado en el cliente (distinto a la plantilla o agregado)
                  pero sin juicio del dueno o con metodo temporal.
  - pendiente_mu: archivo identico a la plantilla original (o falta).

No guarda ni copia contenido de Data: solo metadatos (ruta, bytes, estado,
sha256 del archivo actual) y totales/porcentajes por categoria.

Uso:
  python opencode/frente-0-inventario/inventariar.py
  python opencode/frente-0-inventario/inventariar.py --reemplazados archivo.txt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tarfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "MuMain" / "Data"
ARCHIVE = ROOT / "MuMain" / "mumain-data.tar.gz"
OUT_DIR = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "respaldo-antes-opencode-20261219" / "inventario-cache"
BASELINE_CACHE = CACHE_DIR / "plantilla-sha256.json"

ACTIVE_WORLDS = {1, 2, 3, 8, 9, 11, 34, 39}
ACTIVE_OBJECTS = {1, 2, 3, 8, 9, 11, 34, 39}

CATEGORIES = [
    ("personajes", "Personajes (7 clases x formas/evoluciones)"),
    ("sets_items", "Sets e items"),
    ("monstruos", "Monstruos"),
    ("npc", "NPC"),
    ("interfaz", "Interfaz"),
    ("mapas_objetos", "Mapas y objetos"),
    ("efectos_poderes", "Efectos y poderes"),
    ("textos", "Textos y localizacion"),
    ("sonidos", "Sonidos y musica"),
    ("otros", "Otros / metadatos tecnicos"),
]
CAT_IDS = {c[0] for c in CATEGORIES}

# Aprobados por el dueno con captura en la rama: lista local de rutas relativas
# (una por linea). Vacio mientras no exista juicio del dueno.
APPROVED_FILE = OUT_DIR / "reemplazados-aprobados.txt"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def baseline_hashes(refresh: bool = False) -> dict[str, dict]:
    """sha256 de cada archivo de Data en el archivo pristino (cache local ignorado)."""
    if BASELINE_CACHE.is_file() and not refresh:
        return json.loads(BASELINE_CACHE.read_text(encoding="utf-8"))
    if not ARCHIVE.is_file():
        raise SystemExit(f"Falta archivo base pristino local: {ARCHIVE}")
    out: dict[str, dict] = {}
    with tarfile.open(ARCHIVE, "r|gz") as tf:
        for m in tf:
            if not m.isfile():
                continue
            name = m.name.replace("\\", "/")
            if not name.startswith("Data/"):
                continue
            rel = name[len("Data/"):]
            if not rel:
                continue
            f = tf.extractfile(m)
            h = hashlib.sha256()
            if f is not None:
                for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
                    h.update(block)
            out[rel.lower()] = {"path": rel, "bytes": m.size, "sha256": h.hexdigest()}
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    BASELINE_CACHE.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def classify(rel: str) -> tuple[str, bool]:
    """Devuelve (categoria, activo). Los mundos/objetos fuera de los 8 mapas y
    la carpeta de respaldo interna no los carga el cliente: se excluyen."""
    parts = rel.split("/")
    top = parts[0].lower()
    if top == "_respaldo-dripus-sk":
        return "excluido", False
    if top.startswith("world"):
        try:
            num = int(top[len("world"):])
        except ValueError:
            return "excluido", False
        return ("mapas_objetos", True) if num in ACTIVE_WORLDS else ("inactivo", False)
    if top.startswith("object"):
        try:
            num = int(top[len("object"):])
        except ValueError:
            return "excluido", False
        return ("mapas_objetos", True) if num in ACTIVE_OBJECTS else ("inactivo", False)
    if len(parts) == 1:
        name = top
        if name == "gate.bmd":
            return "mapas_objetos", True
        return "otros", True
    if top == "player":
        return "personajes", True
    if top in ("item", "items", "mix"):
        return "sets_items", True
    if top in ("monster", "monsters"):
        return "monstruos", True
    if top == "npc":
        return "npc", True
    if top in ("interface", "logo", "ingameshopscript", "ingameshopbanner"):
        return "interfaz", True
    if top in ("maps", "grading"):
        return "mapas_objetos", True
    if top in ("effect", "effects", "skill", "skills", "buffs", "render", "camera"):
        return "efectos_poderes", True
    if top == "local":
        return "textos", True
    if top in ("sound", "music", "audio"):
        return "sonidos", True
    if top in ("models",):
        return "otros", True
    return "otros", True


def active_files() -> list[str]:
    files: list[str] = []
    for dp, dn, fn in os.walk(DATA):
        dn.sort()
        for name in sorted(fn):
            p = Path(dp) / name
            rel = p.relative_to(DATA).as_posix()
            cat, active = classify(rel)
            if active:
                files.append(rel)
    return files


def logical_summary() -> dict:
    def load(rel: str):
        p = DATA / rel
        if not p.is_file():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8-sig", errors="replace"))
        except Exception:
            return None

    res: dict = {}
    items_total = 0
    groups = 0
    for p in sorted((DATA / "Items").glob("Group*.json")):
        d = load(f"Items/{p.name}")
        if isinstance(d, dict) and isinstance(d.get("items"), list):
            items_total += len(d["items"])
            groups += 1
    res["items_definiciones"] = items_total
    res["items_grupos"] = groups
    sk = load("Skills/Skills.json")
    if isinstance(sk, dict) and isinstance(sk.get("skills"), list):
        res["skills"] = len(sk["skills"])
    ms = load("Skills/MasterSkills.json")
    if isinstance(ms, dict) and isinstance(ms.get("masterSkills"), list):
        res["master_skills"] = len(ms["masterSkills"])
    mt = load("Skills/MasterSkillTree.json")
    if isinstance(mt, dict) and isinstance(mt.get("nodes"), list):
        res["master_skill_tree_nodos"] = len(mt["nodes"])
    skn = load("Skills/dripus-shadow-knight.json")
    if isinstance(skn, dict):
        for k in ("manifest", "poderes", "powers", "skills"):
            v = skn.get(k)
            if isinstance(v, list):
                res["poderes_shadow_knight"] = len(v)
                break
    mm = load("Monsters/Models.json")
    if isinstance(mm, dict) and isinstance(mm.get("models"), list):
        res["monster_models"] = len(mm["models"])
    maps = load("Maps/Maps.json")
    if isinstance(maps, dict) and isinstance(maps.get("maps"), list):
        res["maps_json_entradas"] = len(maps["maps"])
    warps = load("Maps/Warps.json")
    if isinstance(warps, dict) and isinstance(warps.get("warps"), list):
        res["warps_json"] = len(warps["warps"])
    res["mundos_activos"] = sorted(ACTIVE_WORLDS)
    res["mapas_activos"] = len(ACTIVE_WORLDS)
    return res


def pct(n: int, total: int) -> float:
    return round((100.0 * n / total), 2) if total else 0.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-baseline", action="store_true")
    ap.add_argument("--reemplazados", type=Path, default=APPROVED_FILE)
    args = ap.parse_args()

    base = baseline_hashes(args.refresh_baseline)
    approved: set[str] = set()
    if args.reemplazados.is_file():
        for line in args.reemplazados.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                approved.add(line.lower().replace("\\", "/"))

    files = active_files()
    current_lower: set[str] = set()
    rows: list[dict] = []
    by_cat: dict[str, Counter] = defaultdict(Counter)
    bytes_by_cat: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # total, provisional, pendiente

    for rel in files:
        p = DATA / rel
        low = rel.lower()
        current_lower.add(low)
        cur_hash = sha256_file(p)
        size = p.stat().st_size
        b = base.get(low)
        if low in approved:
            state = "reemplazado"
            origen = "aprobado"
        elif b is None:
            state = "provisional"
            origen = "agregado"
        elif b["sha256"] == cur_hash:
            state = "pendiente_mu"
            origen = "plantilla"
        else:
            state = "provisional"
            origen = "cambiado"
        cat, _ = classify(rel)
        rows.append({
            "categoria": cat, "ruta": rel, "estado": state, "origen": origen,
            "bytes": size, "sha256": cur_hash,
        })
        by_cat[cat][state] += 1
        by_cat[cat]["total"] += 1
        idx = {"reemplazado": 1, "provisional": 1, "pendiente_mu": 2}[state]
        if state == "provisional":
            bytes_by_cat[cat][1] += size
        elif state == "pendiente_mu":
            bytes_by_cat[cat][2] += size
        bytes_by_cat[cat][0] += size

    totals = Counter()
    cat_summary: dict[str, dict] = {}
    for cid, label in CATEGORIES:
        c = by_cat.get(cid, Counter())
        total = c.get("total", 0)
        reem = c.get("reemplazado", 0)
        prov = c.get("provisional", 0)
        pend = c.get("pendiente_mu", 0)
        totals.update({"total": total, "reemplazado": reem, "provisional": prov, "pendiente_mu": pend})
        cat_summary[cid] = {
            "nombre": label,
            "total": total,
            "reemplazado": reem,
            "provisional": prov,
            "pendiente_mu": pend,
            "pct_reemplazado": pct(reem, total),
            "pct_provisional": pct(prov, total),
            "pct_pendiente_mu": pct(pend, total),
            "bytes": bytes_by_cat[cid][0],
            "bytes_provisional": bytes_by_cat[cid][1],
            "bytes_pendiente_mu": bytes_by_cat[cid][2],
        }
    grand = {
        "total": totals["total"],
        "reemplazado": totals["reemplazado"],
        "provisional": totals["provisional"],
        "pendiente_mu": totals["pendiente_mu"],
        "pct_reemplazado": pct(totals["reemplazado"], totals["total"]),
        "pct_provisional": pct(totals["provisional"], totals["total"]),
        "pct_pendiente_mu": pct(totals["pendiente_mu"], totals["total"]),
    }

    missing_original = [
        v["path"] for k, v in base.items()
        if k not in current_lower and not k.startswith(("world", "object"))
    ]
    all_excluded_dirs = sorted({
        p.name for p in DATA.iterdir()
        if p.is_dir() and (p.name.lower().startswith(("world", "object")))
        and classify(p.name + "/x")[1] is False
    })
    total_data_dirs_files = sum(len(fn) for _, _, fn in os.walk(DATA))

    report = {
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "cliente": str(DATA),
        "base_plantilla": str(ARCHIVE),
        "definiciones": {
            "reemplazado": "identidad Dripus integrada en cliente jugable + captura en repo + juicio del dueno",
            "provisional": "aplicado en cliente sin juicio del dueno o con metodo temporal (incluye rampa)",
            "pendiente_mu": "identico a la plantilla original; sigue cargando MU",
        },
        "archivos_en_data": total_data_dirs_files,
        "archivos_activos": len(rows),
        "archivos_excluidos_inactivos": total_data_dirs_files - len(rows),
        "categorias": cat_summary,
        "total": grand,
        "resumen_logico": logical_summary(),
        "faltantes_de_plantilla": sorted(missing_original),
        "carpetas_inactivas_excluidas": all_excluded_dirs,
        "aprobados_registrados": len(approved),
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "inventario-activos-2026-12-19.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (OUT_DIR / "inventario-activos-2026-12-19.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in sorted(rows, key=lambda x: (x["categoria"], x["ruta"].lower())):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    lines = [
        "# DRIPUS - Frente 0: inventario total del cliente jugable",
        "",
        f"Generado: {report['generado']} (UTC). Solo metadatos locales; ningun archivo de Data se copia al repo.",
        "",
        "## Definiciones aplicadas",
        "",
        "- **reemplazado**: identidad Dripus integrada en el cliente jugable, capturada en el repo y con juicio del dueno.",
        "- **provisional**: aplicado en el cliente pero sin juicio del dueno o con metodo temporal (incluye la rampa de luminancia).",
        "- **pendiente MU**: identico a la plantilla original; sigue cargando el material de MU.",
        "",
        "El `%` se calcula por item dentro de cada categoria; el total se muestra aparte y no mezcla categorias.",
        "",
        "## Porcentaje por categoria",
        "",
        "| Categoria | Total | Reemplazado | % reemplazado | Provisional | % provisional | Pendiente MU | % pendiente |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for cid, label in CATEGORIES:
        c = cat_summary[cid]
        lines.append(
            f"| {label} (`{cid}`) | {c['total']} | {c['reemplazado']} | {c['pct_reemplazado']:.2f}% | "
            f"{c['provisional']} | {c['pct_provisional']:.2f}% | {c['pendiente_mu']} | {c['pct_pendiente_mu']:.2f}% |")
    lines.append(
        f"| **TOTAL** | **{grand['total']}** | **{grand['reemplazado']}** | **{grand['pct_reemplazado']:.2f}%** | "
        f"**{grand['provisional']}** | **{grand['pct_provisional']:.2f}%** | **{grand['pendiente_mu']}** | **{grand['pct_pendiente_mu']:.2f}%** |")
    lines += [
        "",
        "## Base del calculo",
        "",
        f"- Archivos totales en `MuMain/Data`: {report['archivos_en_data']}.",
        f"- Archivos activos inventariados: {report['archivos_activos']}.",
        f"- Excluidos por no cargarse: {report['archivos_excluidos_inactivos']} (mundos/objetos fuera de los 8 mapas activos {sorted(ACTIVE_WORLDS)} y carpeta interna `_respaldo-dripus-sk`).",
        f"- Archivos de plantilla ausentes en el cliente: {len(report['faltantes_de_plantilla'])}.",
        "- Estado `provisional` = distinto al archivo pristino del archivo local `mumain-data.tar.gz` o agregado propio (tema, audio, efectos, mapas).",
        "- No hay ningun item en `reemplazado` mientras no exista captura en rama + juicio del dueno (registro `reemplazados-aprobados.txt`).",
        "",
        "## Resumen logico (catalogos cargados)",
        "",
    ]
    for k, v in report["resumen_logico"].items():
        lines.append(f"- `{k}`: {v}")
    lines += [
        "",
        "## Evidencia",
        "",
        "- `inventario-activos-2026-12-19.json`: totales, porcentajes y faltantes.",
        "- `inventario-activos-2026-12-19.jsonl`: una fila por archivo activo (categoria, ruta relativa, estado, origen, bytes, sha256 actual).",
        "- `inventariar.py`: script reproducible (solo lectura sobre Data y archivo pristino local).",
        "- `respaldar_cliente.py` / `restaurar_cliente.py` y manifiesto del respaldo verificable.",
        "",
        "## Pendiente del frente",
        "",
        "- Capturas de cliente real de la linea base y registro de juicio del dueno para pasar items de `provisional` a `reemplazado`.",
        "- Repintado sobre patron UV real (Frente 1+) reemplaza el metodo rampa hoy marcado provisional.",
    ]
    (OUT_DIR / "INVENTARIO-FRENTE-0.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Inventario: {grand['total']} activos / {report['archivos_en_data']} en Data; "
          f"reemplazado {grand['reemplazado']} ({grand['pct_reemplazado']:.2f}%), "
          f"provisional {grand['provisional']} ({grand['pct_provisional']:.2f}%), "
          f"pendiente MU {grand['pendiente_mu']} ({grand['pct_pendiente_mu']:.2f}%)")
    for cid, _ in CATEGORIES:
        c = cat_summary[cid]
        print(f"  {cid:16s} total {c['total']:5d} | R {c['reemplazado']:5d} {c['pct_reemplazado']:6.2f}% | "
              f"P {c['provisional']:5d} {c['pct_provisional']:6.2f}% | MU {c['pendiente_mu']:5d} {c['pct_pendiente_mu']:6.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
