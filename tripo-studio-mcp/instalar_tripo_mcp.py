#!/usr/bin/env python3
"""Instala Tripo Studio MCP + skill tripo-studio-mcp para Antigravity (sin secretos).

Ruta preferida (repo oficial):
  1) agy plugin install https://github.com/Tripo-Developer/Tripo-Studio-MCP
  2) fallback: clonar en tools/Tripo-Studio-MCP, instalar skill tripo-studio-mcp y
     registrar https://msapi.tripo3d.ai/mcp (OAuth) en ~/.gemini/antigravity/mcp_config.json.

Un solo comando: python tripo-studio-mcp/instalar_tripo_mcp.py
"""
import json
from pathlib import Path
import shutil
import subprocess

REPO_URL = "https://github.com/Tripo-Developer/Tripo-Studio-MCP"
MCP_URL = "https://msapi.tripo3d.ai/mcp"
ROOT = Path(r"c:\Users\2026\Desktop\dripus")
CLONE_DIR = ROOT / "tools" / "Tripo-Studio-MCP"
AGY_DIR = Path.home() / ".gemini" / "antigravity"
MCP_CFG = AGY_DIR / "mcp_config.json"
BAK_CFG = ROOT / "tools" / "backup_mcp_config.json"
SKILL_DST = AGY_DIR / "skills" / "tripo-studio-mcp"


def run(cmd, check=False):
    print(f">>> {' '.join(cmd)}", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=False)
    if r.stdout.strip():
        print(r.stdout.strip()[:1200], flush=True)
    if r.stderr.strip():
        print(r.stderr.strip()[:1200], flush=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"rc={r.returncode}: {cmd}")
    return r


def main():
    results = {}

    # 1) Probar agy plugin install si existe en PATH
    agy_exe = shutil.which("agy")
    results["agy_found"] = bool(agy_exe)
    if agy_exe:
        r = run([agy_exe, "plugin", "install", REPO_URL])
        results["agy_plugin_install_rc"] = r.returncode
    else:
        print("agy CLI no encontrado en PATH; usando ruta de skill + mcp_config.json.")
        results["agy_plugin_install_rc"] = None

    # 2) Clonar repo oficial en tools/Tripo-Studio-MCP (git-ignored)
    if not (CLONE_DIR / ".git").exists():
        CLONE_DIR.parent.mkdir(parents=True, exist_ok=True)
        r = run(["git", "clone", "--depth", "1", REPO_URL, str(CLONE_DIR)])
        results["clone_rc"] = r.returncode
    else:
        print(f"Repo ya existe: {CLONE_DIR}")
        results["clone_rc"] = 0

    if CLONE_DIR.exists():
        print("Contenido repo oficial:", [x.name for x in sorted(CLONE_DIR.iterdir())])

    # 3) Probar npx skills add si agy plugin install no corrió o falló
    if results["agy_plugin_install_rc"] != 0:
        npx_exe = shutil.which("npx")
        results["npx_found"] = bool(npx_exe)
        if npx_exe:
            r = run([npx_exe, "--yes", "skills", "add", "Tripo-Developer/Tripo-Studio-MCP", "--skill", "tripo-studio-mcp", "-a", "antigravity"])
            results["npx_skills_rc"] = r.returncode
        else:
            results["npx_skills_rc"] = None

        # Copiar manualmente SKILL.md si existe en el repo clonado y no quedó instalado
        if not (SKILL_DST / "SKILL.md").exists() and CLONE_DIR.exists():
            hits = list(CLONE_DIR.rglob("SKILL.md"))
            if hits:
                src_dir = hits[0].parent
                SKILL_DST.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(src_dir, SKILL_DST, dirs_exist_ok=True)
                print(f"Skill copiado manualmente: {src_dir} -> {SKILL_DST}")
                results["skill_manual_copy"] = True

    # 4) Registrar endpoint OAuth en mcp_config.json (sin tokens/secretos)
    if MCP_CFG.exists():
        if not BAK_CFG.exists():
            BAK_CFG.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(MCP_CFG, BAK_CFG)
        cfg = json.loads(MCP_CFG.read_text(encoding="utf-8"))
    else:
        cfg = {"mcpServers": {}}
    servers = cfg.setdefault("mcpServers", {})
    if "tripo-studio" not in servers:
        servers["tripo-studio"] = {"url": MCP_URL}
        MCP_CFG.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        print(f"Registrado 'tripo-studio' ({MCP_URL}) en {MCP_CFG}")
        results["mcp_config_updated"] = True
    else:
        print(f"'tripo-studio' ya estaba registrado en {MCP_CFG}: {servers['tripo-studio']}")
        results["mcp_config_updated"] = False

    print("\n=== RESUMEN JSON ===")
    print(json.dumps(results, indent=2))
    print("NOTA: El inicio de sesión OAuth de Tripo Studio debe completarlo Sebastián en el navegador (o vía Plugins Manager). No se almacenaron contraseñas ni tokens.")


if __name__ == "__main__":
    main()
