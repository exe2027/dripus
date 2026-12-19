#!/usr/bin/env python3
"""Conecta Blender 5.3.1 local con Antigravity vía ahujasid/mcp-for-blender (solo 127.0.0.1:9876).

Uso (un solo comando):
  python blender-mcp/conectar_blender_mcp.py
"""
from pathlib import Path
import re
import shutil
import socket
import subprocess
import time

REPO_URL = "https://github.com/ahujasid/mcp-for-blender.git"
ROOT = Path(r"c:\Users\2026\Desktop\dripus")
REPO_DIR = ROOT / "tools" / "mcp-for-blender"
PORT = 9876
HOST = "127.0.0.1"
BLENDER_SEARCH = [
    Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"),
    Path(r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe"),
    Path(r"C:\Program Files\Blender Foundation"),
]
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def find_blender() -> Path:
    for p in BLENDER_SEARCH:
        if p.is_file():
            return p
        if p.is_dir():
            hits = sorted(p.rglob("blender.exe"), reverse=True)
            if hits:
                return hits[0]
    w = shutil.which("blender")
    if w:
        return Path(w)
    raise RuntimeError("No se encontró blender.exe en el PC")


def port_open(host=HOST, port=PORT, timeout=0.5) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def main():
    blender_exe = find_blender()
    ver_out = subprocess.run([str(blender_exe), "--version"], capture_output=True, text=True).stdout
    ver_line = ver_out.splitlines()[0] if ver_out else "desconocida"
    m = re.search(r"(\d+\.\d+)", ver_line)
    xy = m.group(1) if m else "5.3"
    print(f"Blender: {blender_exe} ({ver_line})", flush=True)

    # 1) Clonar/actualizar ahujasid/mcp-for-blender en tools/mcp-for-blender (git-ignored)
    if not (REPO_DIR / ".git").exists():
        REPO_DIR.parent.mkdir(parents=True, exist_ok=True)
        print(f"Clonando {REPO_URL} -> {REPO_DIR} ...", flush=True)
        subprocess.run(["git", "clone", "--depth", "1", REPO_URL, str(REPO_DIR)], check=True)
    else:
        print(f"Repo ya existe: {REPO_DIR}", flush=True)

    # Listar candidatos addon.py
    candidates = []
    for rel in ("addon.py", "blender_addon.py", "src/blender_mcp/addon.py"):
        p = REPO_DIR / rel
        if p.is_file():
            candidates.append(p)
    if not candidates:
        candidates = [p for p in REPO_DIR.rglob("*.py") if "bl_info" in p.read_text(encoding="utf-8", errors="ignore")]
    if not candidates:
        print("Archivos top-level en repo:", [x.name for x in REPO_DIR.iterdir()], flush=True)
        raise RuntimeError("No se encontró addon.py con bl_info en tools/mcp-for-blender")

    src_addon = candidates[0]
    addons_dir = Path.home() / "AppData" / "Roaming" / "Blender Foundation" / "Blender" / xy / "scripts" / "addons"
    addons_dir.mkdir(parents=True, exist_ok=True)
    dst_addon = addons_dir / "blender_mcp_addon.py"

    code = src_addon.read_text(encoding="utf-8", errors="ignore")
    # Seguridad: solo local loopback 127.0.0.1
    code = code.replace('"0.0.0.0"', '"127.0.0.1"').replace("'0.0.0.0'", "'127.0.0.1'")
    dst_addon.write_text(code, encoding="utf-8")

    # Extraer versión bl_info si existe
    mv = re.search(r'"version"\s*:\s*\(([^)]+)\)', code)
    addon_ver = mv.group(1) if mv else "?"
    print(f"Addon instalado: {src_addon.relative_to(REPO_DIR)} -> {dst_addon} (version {addon_ver})", flush=True)

    # 2) Startup script: habilita addon, activa online access y arranca servidor 127.0.0.1:9876
    startup_py = Path(__file__).resolve().parent / "startup_blender_mcp.py"
    startup_py.write_text(
        f"""import bpy
try:
    bpy.ops.preferences.addon_enable(module="blender_mcp_addon")
except Exception as e:
    print("WARN enable addon:", e, flush=True)
try:
    bpy.context.preferences.system.use_online_access = True
except Exception:
    pass
try:
    bpy.ops.wm.save_userpref()
except Exception:
    pass

def _start_mcp():
    try:
        scene = bpy.context.scene
        if hasattr(scene, "blendermcp_port"):
            scene.blendermcp_port = {PORT}
        if hasattr(bpy.ops, "blendermcp") and hasattr(bpy.ops.blendermcp, "start_server"):
            bpy.ops.blendermcp.start_server()
            print("DRIPUS_MCP_STARTED 127.0.0.1:{PORT}", flush=True)
        else:
            print("OPS_MCP:", [x for x in dir(bpy.ops) if "mcp" in x.lower() or "blender" in x.lower()], flush=True)
    except Exception as e:
        print("ERR start_server:", e, flush=True)
    return None

bpy.app.timers.register(_start_mcp, first_interval=1.5)
""",
        encoding="utf-8",
    )

    if port_open():
        print(f"OK: {HOST}:{PORT} ya está escuchando.", flush=True)
        return

    log_path = ROOT / "tools" / "blender_mcp.log"
    log_f = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(
        [str(blender_exe), "--python", str(startup_py)],
        stdout=log_f,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        creationflags=0x00000008 | 0x00000200,
    )
    print(f"Blender lanzado PID={proc.pid}, esperando {HOST}:{PORT} ...", flush=True)
    for i in range(45):
        time.sleep(1.0)
        if port_open():
            print(f"OK: Blender MCP activo en {HOST}:{PORT} (solo local, t={i+1}s).", flush=True)
            return
        if proc.poll() is not None:
            print(f"WARN: Blender cerró rc={proc.returncode}", flush=True)
            break
    tail = log_path.read_text(encoding="utf-8", errors="replace")[-2000:]
    print("=== blender_mcp.log ===\n" + tail, flush=True)
    raise RuntimeError(f"El puerto {HOST}:{PORT} no abrió tras 45s")


if __name__ == "__main__":
    main()
