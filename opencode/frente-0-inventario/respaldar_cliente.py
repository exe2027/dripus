#!/usr/bin/env python3
"""Respaldo verificable del cliente jugable DRIPUS (MuMain + config de usuario).

Copia el cliente local a una carpeta ignorada por git, calcula SHA-256 de cada
archivo durante la copia y vuelve a leer la copia para verificar tamano y hash.
No sube nada a git ni a internet.

Uso:
  python opencode/frente-0-inventario/respaldar_cliente.py
  python opencode/frente-0-inventario/restaurar_cliente.py --si
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = ROOT / "MuMain"
DEFAULT_DEST = ROOT / "respaldo-antes-opencode-20261219" / "MuMain"
DEFAULT_APPDATA = Path(os.environ.get("APPDATA", "")) / "MuMain"
DEFAULT_APPDATA_DEST = ROOT / "respaldo-antes-opencode-20261219" / "AppData-MuMain"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent
CHUNK = 4 * 1024 * 1024


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def iter_files(base: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        dirnames.sort()
        for name in sorted(filenames):
            files.append(Path(dirpath) / name)
    return files


def copy_and_hash(src: Path, dst: Path) -> tuple[int, str]:
    """Copia preservando metadatos y devuelve (bytes, sha256 del origen)."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    total = 0
    with src.open("rb") as fi, dst.open("wb") as fo:
        for block in iter(lambda: fi.read(CHUNK), b""):
            h.update(block)
            fo.write(block)
            total += len(block)
    shutil.copystat(src, dst)
    return total, h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    ap.add_argument("--dest", type=Path, default=DEFAULT_DEST)
    ap.add_argument("--appdata-source", type=Path, default=DEFAULT_APPDATA)
    ap.add_argument("--appdata-dest", type=Path, default=DEFAULT_APPDATA_DEST)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--force", action="store_true", help="Reemplaza un respaldo previo en --dest")
    args = ap.parse_args()

    t0 = time.time()
    if not args.source.is_dir():
        print(f"ERROR: no existe el cliente: {args.source}", file=sys.stderr)
        return 2
    if args.dest.exists():
        if not args.force:
            print(f"ERROR: ya existe {args.dest}. Usa --force solo si quieres rehacerlo.", file=sys.stderr)
            return 2
        shutil.rmtree(args.dest)
    if args.appdata_source.is_dir() and args.appdata_dest.exists() and args.force:
        shutil.rmtree(args.appdata_dest)

    entries: list[dict] = []
    errors: list[dict] = []
    total_bytes = 0

    roots: list[tuple[Path, Path, str]] = [(args.source, args.dest, "")]
    if args.appdata_source.is_dir():
        roots.append((args.appdata_source, args.appdata_dest, "_APPDATA_MuMain/"))

    for source_root, dest_root, prefix in roots:
        files = iter_files(source_root)
        for i, src in enumerate(files, 1):
            rel_src = src.relative_to(source_root).as_posix()
            rel = prefix + rel_src
            dst = dest_root / rel_src
            try:
                size, src_hash = copy_and_hash(src, dst)
                dst_size = dst.stat().st_size
                dst_hash = sha256_file(dst)
                ok = (dst_size == size and dst_hash == src_hash)
                if not ok:
                    errors.append({"path": rel, "error": "hash_distinto", "src": src_hash, "dst": dst_hash, "src_bytes": size, "dst_bytes": dst_size})
                entries.append({"path": rel, "bytes": size, "sha256": src_hash, "verificado": ok})
                total_bytes += size
            except Exception as exc:  # evidence, not silent
                errors.append({"path": rel, "error": f"{type(exc).__name__}: {exc}"})
            if i % 1000 == 0:
                print(f"  copiados/verificados {i}/{len(files)} en {source_root}", flush=True)
        # directorios vacios: preservarlos tambien
        for dirpath, dirnames, filenames in os.walk(source_root):
            if not filenames:
                rel_dir = Path(dirpath).relative_to(source_root)
                (dest_root / rel_dir).mkdir(parents=True, exist_ok=True)

    ok_count = sum(1 for e in entries if e["verificado"])
    aggregate = hashlib.sha256(
        "\n".join(f"{e['sha256']}  {e['path']}" for e in sorted(entries, key=lambda x: x["path"])).encode("utf-8")
    ).hexdigest()
    seconds = round(time.time() - t0, 1)
    result = {
        "generado": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": str(args.source),
        "dest": str(args.dest),
        "appdata_source": str(args.appdata_source) if args.appdata_source.is_dir() else None,
        "appdata_dest": str(args.appdata_dest) if args.appdata_source.is_dir() else None,
        "archivos": len(entries),
        "archivos_verificados": ok_count,
        "bytes": total_bytes,
        "errores": errors,
        "sha256_agregado": aggregate,
        "segundos": seconds,
        "verificado": (not errors and ok_count == len(entries) and len(entries) > 0),
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "respaldo-cliente-2026-12-19.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    manifest_lines = [json.dumps(e, ensure_ascii=False, sort_keys=True) for e in sorted(entries, key=lambda x: x["path"])]
    (args.out_dir / "respaldo-cliente-2026-12-19.jsonl").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    print(f"RESPALDO {'VERIFICADO' if result['verificado'] else 'CON ERRORES'}: "
          f"{ok_count}/{len(entries)} archivos, {total_bytes} bytes ({total_bytes / 1048576:.1f} MiB), "
          f"sha256 agregado {aggregate}, {seconds}s")
    for e in errors[:20]:
        print("  ERROR", e, file=sys.stderr)
    return 0 if result["verificado"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
