# DRIPUS — Instalación Tripo Studio MCP & Skill (`gemini/tripo-studio-mcp`)

Fecha: 2026-12-19.

## Qué quedó instalado y dónde
- **Repositorio oficial clonado (solo local, git-ignored):** `tools/Tripo-Studio-MCP/` (`https://github.com/Tripo-Developer/Tripo-Studio-MCP`).
- **Skill `tripo-studio-mcp` (proyecto):** instalado vía `npx --yes skills add Tripo-Developer/Tripo-Studio-MCP --skill tripo-studio-mcp -a antigravity` (`exit 0`) en `.agents/skills/tripo-studio-mcp`.
- **Skill `tripo-studio-mcp` (global):** copiado a `C:\Users\2026\.gemini\antigravity\skills\tripo-studio-mcp`.
- **Servidor MCP OAuth registrado:** `C:\Users\2026\.gemini\antigravity\mcp_config.json` (respaldo previo en `tools/backup_mcp_config.json`, preservando `flow` y `meshy`):
  ```json
  "tripo-studio": {
    "url": "https://msapi.tripo3d.ai/mcp"
  }
  ```
- **Nota sobre `agy` CLI:** `agy` no estaba en `PATH` en este equipo; se usó la ruta oficial `npx skills add` + `mcp_config.json` documentada en `INSTALL.md` del repo oficial.
- **Secretos:** **ninguna contraseña, API key ni token** se almacenó en el repo ni en el chat. La autenticación usa OAuth con Dynamic Client Registration (DCR).

## Estado de verificación OAuth / solo lectura
- **Pendiente de acción humana (Sebastián):** reiniciar/recargar Antigravity para que cargue la nueva entrada `tripo-studio` de `mcp_config.json` y completar el **inicio de sesión OAuth en el navegador** (no pedir contraseñas ni tokens en chat).
- Por esa razón, **aún no se ejecutaron** las llamadas de solo lectura (listar hasta 2 assets y 2 tareas recientes) dentro de esta sesión. Apenas se recargue y autorice en el navegador, se verificará con solo lectura antes de cualquier uso.

## Regla estricta de créditos (plan gratis)
- Plan gratis: **200 créditos/mes**, modelos **públicos no comerciales**.
- **Prohibido gastar créditos** en generación/refinado/texturizado/rigging sin orden explícita de Sebastián o Muse.
- Todo asset que se genere en el futuro va por capas separadas, retexturizado a paleta Dripus propia y validado en cliente real.

## Reproducir
```bash
python tripo-studio-mcp/instalar_tripo_mcp.py
```
