# Paquete Muse para Neon — aplicar TODO antes de seguir

1. `python paquete-muse/reconstruir.py` (binarios .b64 -> originales).
2. Variables Windows: `DRIPUS_DATA` = carpeta Data de tu cliente; `DRIPUS_MAPAS` = ruta a `paquete-muse/mapas-8`.
3. Mapas: `mapas-8/generar_mapas.py`, `integrar_mapas.py`, `arte_final_a/b/c.py`, `plaza_nocturna.py`, `integracion/generar_gate_bmd.py`, `podar_a_8.py` (poda warps a 8). Servidor: SQL `mapas-8/integracion/integrar-servidor.sql` + `integrar_servidor.py` (spawns/NPC/portales, TerrainData .att reconstruidos). Verificar `integracion/verificar_conectividad.py`.
4. Localización: `localizacion/renombrar_datos.py` (nombres Valle de las Quests etc., Zen->Oro, sin lorencia visible) y overlay `localizacion/localizacion-overlay/*.resx` recompilando cliente con MU_LOCALIZATION_OVERLAY_DIR apuntando ahí (elimina lorencia/MU Online/Webzen en HUD/chat/título; título ventana ver RENOMBRADO.md).
5. Interfaz/identidad: `cliente-overlay/tema-interfaz-dripus/` + `aplicar_identidad_v2.py`. Audio propio: `audio/` (scripts+manifiesto+musica+sfx). Ítems: `items/`. Poderes piloto: `poderes-shadow-knight/`. Monstruos: `monstruos/`. Docs/servidor/cliente-codigo incluidos.
6. Validar en cliente: ventana M solo 8 mapas, nombres Dripus, sin lorencia/MU Online/zen visibles. Capturas de cerca. No replicar clases hasta sí del usuario.
