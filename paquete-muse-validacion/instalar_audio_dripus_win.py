#!/usr/bin/env python3
"""Genera e instala el reemplazo total de audio DRIPUS en Windows (sin ensuciar paquete-muse/)."""
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
DATA = MUMAIN / "Data"
AUDIO_DIR = ROOT / "paquete-muse" / "audio"
OVERLAY = ROOT / "tools" / "audio_overlay_dripus"
BAK = ROOT / "tools" / "backup_antes_paquete_muse" / "Audio"

# 1) Respaldo previo (solo primera corrida)
BAK.mkdir(parents=True, exist_ok=True)
for sub in ("Sound", "Music"):
    src = DATA / sub
    dst = BAK / sub
    if src.exists() and not dst.exists():
        print(f"Respaldando Data/{sub}...")
        shutil.copytree(src, dst)

# 2) Ejecutar generar_reemplazo apuntando salida a tools/audio_overlay_dripus
sys.path.insert(0, str(AUDIO_DIR / "scripts"))
import generar_reemplazo as gr  # noqa: E402

gr.ROOT = str(ROOT)
gr.AUDIO = str(AUDIO_DIR)
gr.OVERLAY = str(OVERLAY)
gr.BIN = str(MUMAIN)
gr.SRC = str(ROOT / "tools" / "MuMain-src" / "src" / "source")

# Redirigir manifiesto a tools/ para no modificar paquete-muse/audio/manifiesto-reemplazo.json
orig_open = open


def guarded_open(file, mode="r", *args, **kwargs):
    if "w" in mode and "manifiesto-reemplazo.json" in str(file):
        file = str(OVERLAY / "manifiesto-reemplazo.json")
        os.makedirs(os.path.dirname(file), exist_ok=True)
    return orig_open(file, mode, *args, **kwargs)


gr.open = guarded_open
os.makedirs(OVERLAY, exist_ok=True)
print("Generando audio DRIPUS en", OVERLAY)
gr.main()

# 3) Instalar overlay en MuMain/Data/Sound y MuMain/Data/Music (en Windows case-insensitive)
copied_wav = 0
for src in (OVERLAY / "Data" / "Sound").rglob("*.wav"):
    rel = src.relative_to(OVERLAY / "Data" / "Sound")
    dst = DATA / "Sound" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    copied_wav += 1

copied_mus = 0
mus_dst_dir = DATA / "Music" if (DATA / "Music").exists() else DATA / "music"
for src in (OVERLAY / "Data" / "music").rglob("*"):
    if src.is_file():
        rel = src.relative_to(OVERLAY / "Data" / "music")
        dst = mus_dst_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied_mus += 1

print(f"OK Audio DRIPUS instalado: {copied_wav} wav + {copied_mus} music -> {DATA}")
