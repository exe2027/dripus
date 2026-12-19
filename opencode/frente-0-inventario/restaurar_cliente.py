#!/usr/bin/env python3
"""Restaura el respaldo verificado del cliente jugable y comprueba sus hashes.

Por defecto solo muestra que haria. Requiere --si para copiar de vuelta.
El respaldo vive en respaldo-antes-opencode-20261219/ (ignorado por git).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKUP_ROOT = ROOT / "respaldo-antes-opencode-20261219"
MANIFEST = Path(__file__).resolve().parent / "respaldo-cliente-2026-12-19.jsonl"
CHUNK = 4 * 1024 * 1024


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--si", action="store_true", help="Ejecuta la restauracion (sobrescribe el cliente actual)")
    ap.add_argument("--manifest", type=Path, default=MANIFEST)
    ap.add_argument("--backup-root", type=Path, default=BACKUP_ROOT)
    ap.add_argument("--client", type=Path, default=ROOT / "MuMain")
    ap.add_argument("--appdata", type=Path, default=Path(os.environ.get("APPDATA", "")) / "MuMain")
    args = ap.parse_args()

    if not args.manifest.is_file():
        print(f"ERROR: falta manifiesto {args.manifest}", file=sys.stderr)
        return 2
    entries = [json.loads(line) for line in args.manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
    mu_backup = args.backup_root / "MuMain"
    app_backup = args.backup_root / "AppData-MuMain"

    # 1) Verificar primero la integridad del respaldo antes de tocar el cliente.
    bad_backup = []
    for e in entries:
        rel = e["path"]
        if rel.startswith("_APPDATA_MuMain/"):
            p = app_backup / rel[len("_APPDATA_MuMain/"):]
        else:
            p = mu_backup / rel
        if not p.is_file() or p.stat().st_size != e["bytes"] or sha256_file(p) != e["sha256"]:
            bad_backup.append(rel)
    if bad_backup:
        print(f"ERROR: respaldo danado en {len(bad_backup)} archivos; no se restaura nada. Ejemplos: {bad_backup[:5]}", file=sys.stderr)
        return 1
    print(f"Respaldo integro: {len(entries)}/{len(entries)} archivos verificados por SHA-256.")

    if not args.si:
        print("Modo simulacion. Para restaurar de verdad: python opencode/frente-0-inventario/restaurar_cliente.py --si")
        return 0

    # 2) Restaurar solo despues de validar el respaldo.
    restored = 0
    for e in entries:
        rel = e["path"]
        if rel.startswith("_APPDATA_MuMain/"):
            src = app_backup / rel[len("_APPDATA_MuMain/"):]
            dst = args.appdata / rel[len("_APPDATA_MuMain/"):]
        else:
            src = mu_backup / rel
            dst = args.client / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if dst.stat().st_size != e["bytes"] or sha256_file(dst) != e["sha256"]:
            print(f"ERROR: la restauracion no coincide en {rel}", file=sys.stderr)
            return 1
        restored += 1
    print(f"RESTAURADO Y VERIFICADO: {restored}/{len(entries)} archivos.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
