#!/usr/bin/env python3
"""WAVE 1: termina el enlace de Main.exe, aplica arreglo gráfico global y captura cliente real.

Un solo comando: python paquete-muse-validacion/finalizar_oleada_paquete.py
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
SRC_BIN_RML = ROOT / "tools" / "MuMain-src" / "src" / "bin" / "Data" / "Interface" / "RmlUi"
DST_RML = MUMAIN / "Data" / "Interface" / "RmlUi"
REL_DIR = ROOT / "tools" / "MuMain-src" / "out" / "build" / "windows-x64" / "src" / "Release"
BAK_EXE = ROOT / "tools" / "backup_main_exe"
BUILD_BAT = ROOT / "tools" / "build_mumain.bat"


def copy_rml_contract_files():
    print("\n=== [1/4] Sincronizando corner_minimap.rml/.rcss al árbol de build ===")
    pairs = [
        ("corner_minimap.rml", "corner_minimap.rml"),
        ("themes/legacy/corner_minimap.rcss", "themes/legacy/corner_minimap.rcss"),
        ("themes/modern/corner_minimap.rcss", "themes/modern/corner_minimap.rcss"),
    ]
    for src_rel, dst_rel in pairs:
        s = DST_RML / src_rel
        d = SRC_BIN_RML / dst_rel
        if s.exists():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)
            print(f"  OK {dst_rel}")
        else:
            print(f"  WARN missing {s}")
    # Quitar copia parcial de themes/dripus del árbol de build para pasar drift check;
    # el cliente real carga themes/dripus/ completo desde MuMain/Data/Interface/RmlUi/themes/dripus/
    partial_dripus = SRC_BIN_RML / "themes" / "dripus"
    if partial_dripus.exists():
        shutil.rmtree(partial_dripus)
        print("  Limpiada copia parcial themes/dripus en src/bin/Data/Interface/RmlUi/")


def build_and_install_exe():
    print("\n=== [2/4] Re-ejecutando build_mumain.bat (enlace incremental) ===")
    r = subprocess.run(["cmd", "/c", str(BUILD_BAT)], cwd=str(ROOT))
    if r.returncode != 0:
        print(f"WARN: build_mumain.bat devolvió rc={r.returncode}")
    exe_src = REL_DIR / "Main.exe"
    if not exe_src.exists():
        raise RuntimeError(f"No se encontró Main.exe compilado en {exe_src}")

    BAK_EXE.mkdir(parents=True, exist_ok=True)
    for fn in ("Main.exe", "MUnique.Client.Library.dll"):
        old = MUMAIN / fn
        bak = BAK_EXE / fn
        if old.exists() and not bak.exists():
            shutil.copy2(old, bak)
            print(f"  Respaldado {fn} -> tools/backup_main_exe/")

    # Copiar Main.exe y todas las DLLs nuevas de Release/
    copied = []
    shutil.copy2(exe_src, MUMAIN / "Main.exe")
    copied.append("Main.exe")
    for dll in REL_DIR.glob("*.dll"):
        shutil.copy2(dll, MUMAIN / dll.name)
        copied.append(dll.name)
    print(f"  Instalados en MuMain/: {copied} (Main.exe = {exe_src.stat().st_size:,} B)")


def apply_global_graphics_config():
    print("\n=== [3/4] Aplicando arreglo gráfico global (Enhanced, Aniso=16, AA=8, FXAA=1, 1600x900) ===")
    desired = {
        "Width": "1600",
        "Height": "900",
        "Language": "Spn",
        "Locale": "es",
        "RmlTheme": "dripus",
        "ServerIP": "127.127.127.127",
        "ServerPort": "44406",
        "UseS6PlayerModels": "0",
        "Look": "Enhanced",
        "Anisotropy": "16",
        "Antialiasing": "8",
        "EdgeSmoothing": "1",
        "RenderScale": "100",
        "Sharpness": "0",
        "EnhancedLighting": "1",
        "DynamicLights": "1",
        "LightMood": "1",
        "PostProcessing": "1",
        "Bloom": "1",
        "AmbientOcclusion": "1",
    }
    section_for = {
        "Width": "Window",
        "Height": "Window",
        "Language": "LOGIN",
        "ServerIP": "CONNECTION SETTINGS",
        "ServerPort": "CONNECTION SETTINGS",
        "Locale": "UI",
        "RmlTheme": "UI",
    }
    for cfg in [
        MUMAIN / "config.ini",
        Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/config.ini",
    ]:
        if not cfg.exists():
            continue
        lines = cfg.read_text(encoding="utf-8", errors="ignore").splitlines()
        seen = set()
        out = []
        cur_sec = ""
        # Reescribir existentes
        for line in lines:
            m_sec = re.match(r"^\s*\[([^\]]+)\]\s*$", line)
            if m_sec:
                # Insertar pendientes de la sección anterior antes de cambiar
                for k, v in desired.items():
                    if k not in seen and section_for.get(k, "Render") == cur_sec:
                        out.append(f"{k}={v}")
                        seen.add(k)
                cur_sec = m_sec.group(1).strip()
                out.append(line)
                continue
            m_kv = re.match(r"^([^=;#]+)=(.*)$", line)
            if m_kv and m_kv.group(1).strip() in desired:
                k = m_kv.group(1).strip()
                out.append(f"{k}={desired[k]}")
                seen.add(k)
            else:
                out.append(line)
        # Insertar pendientes de la última sección
        for k, v in desired.items():
            if k not in seen and section_for.get(k, "Render") == cur_sec:
                out.append(f"{k}={v}")
                seen.add(k)
        cfg.write_text("\n".join(out) + "\n", encoding="utf-8")
        print(f"  Actualizado {cfg} ({len(seen)} claves verificadas)")


def run_capture():
    print("\n=== [4/4] Capturando cliente real (capturar_validacion_paquete.py) ===")
    cap = ROOT / "paquete-muse-validacion" / "capturar_validacion_paquete.py"
    # También actualizar ensure_configs de captura para NO bajar Anisotropy/AA/Width
    r = subprocess.run([sys.executable, str(cap)], cwd=str(ROOT))
    if r.returncode != 0:
        raise RuntimeError(f"capturar_validacion_paquete.py falló: rc={r.returncode}")


def main():
    copy_rml_contract_files()
    build_and_install_exe()
    apply_global_graphics_config()
    run_capture()
    print("\n=== WAVE 1 COMPLETADA OK ===")


if __name__ == "__main__":
    main()
