# DRIPUS — Conexión Local Blender 5.3.1 ↔ Antigravity vía MCP

Fecha: 2026-12-19.

## Qué se instaló y cómo quedó
- **Motivo de elección (`ahujasid/mcp-for-blender`):** Antigravity ya trae el plugin/servidor MCP `blender` cargado en vivo en esta sesión sobre el protocolo TCP local `127.0.0.1:9876` (protocolo v22). Sebastián envió además el repo exacto `https://github.com/ahujasid/mcp-for-blender.git`, compatible con Blender 5.3.1 sin requerir reinicio del cliente.
- **Clon local (NO subido al repo):** `tools/mcp-for-blender/` (`git clone --depth 1 https://github.com/ahujasid/mcp-for-blender.git`).
- **Add-on instalado en Blender 5.3.1:** `C:\Users\2026\AppData\Roaming\Blender Foundation\Blender\5.3\scripts\addons\blender_mcp_addon.py` (versión `2.9`, protocolo `22`).
- **Seguridad (solo local):** el script [conectar_blender_mcp.py](conectar_blender_mcp.py) reemplaza cualquier bind `0.0.0.0` por `127.0.0.1` y abre el servidor únicamente en loopback `127.0.0.1:9876`. **Nada expuesto a internet.**
- **Telemetría desactivada:** `telemetry_consent: false` verificado vía `get_addon_status`.
- **Auto-arranque:** `startup_blender_mcp.py` habilita el add-on, activa `use_online_access = True`, guarda preferencias y arranca el servidor MCP automáticamente en `127.0.0.1:9876`.
- **Nota sobre Blender Lab MCP oficial:** no fue necesario instalar un segundo servidor porque el plugin `blender` de Antigravity ya está integrado sobre el protocolo de `ahujasid/mcp-for-blender` v22 y respondió correctamente en Blender 5.3.1.

## Verificación real ejecutada vía MCP
1. `get_addon_status` → `up_to_date: true`, `protocol_version: 22`, `addon_version: [2, 9]`, `blender_version: "5.3.1"`, `telemetry_consent: false`.
2. `get_scene_info` → leyó la escena abierta (`Cube`, `Light`, `Camera`, motor `BLENDER_EEVEE`).
3. `execute_blender_code` → creó y renderizó el emblema 3D **Gota Rubí DRIPUS** (`DripusGotaRubi`, `DripusAnilloOro`, `DripusPedestalObsidiana`, iluminación de 3 puntos y cámara) en [out/prueba_blender_mcp_gota_rubi.png](out/prueba_blender_mcp_gota_rubi.png).
4. `look` → capturó el viewport desde la cámara directamente por MCP.

## Uso para los frentes siguientes
Con Blender 5.3.1 corriendo localmente en `127.0.0.1:9876`, Antigravity puede manipular, hornear texturas/normales, inspeccionar UVs con `look` y exportar modelos separados (clases, sets, monstruos, NPC, objetos y edificios de los 8 mapas) heredando siempre rig/IDs de la plantilla.

## Reproducir
```bash
python blender-mcp/conectar_blender_mcp.py
```
