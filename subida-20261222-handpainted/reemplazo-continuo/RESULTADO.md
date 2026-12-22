# Reemplazo continuo cliente mientras Kaggle genera (2026-12-22)

## Interfaz completa estilo barra — INSTALADA en cliente
- 12 hojas RCSS (inventario, personaje, marco acoplado, tienda NPC/compra,
  grilla, chat log/entrada, tooltip, ayuda ítem, minimapa esquina/Tab) +
  art/panel-piedra.OZT copiadas al tema dripus del cliente
  (MuMain/src/bin/.../themes/dripus = cliente-run, mismo inodo).
  Barra aprobada intacta (main_frame.rcss no copiado). Respaldo previo en
  reemplazo-continuo/respaldo-tema-antes/. Sintaxis OK 6 rml/23 rcss.
- Detalle: ui-nueva/RESULTADO-interfaz-completa.md
- Capturas cliente previas de la barra: ui-nueva/capturas-barra-delgada/
  (HUD, inventario, personaje, minimapa). Captura de paneles nuevos
  pendiente: lock cliente ocupado por frentes hermanos (brillo/video/sets).

## Objetos disponibles — inventario + montaje listo
- Listos hoy: 13 sets con skin, 3 lote30 con skin, 20 objetos mapa v2,
  14 alas fase3. Sin skin (no montables tal cual): viking 5 piezas,
  piloto corregido 10, lote30 30. Sin GLB: alas 45, monturas/mascotas 21,
  objetos mapa 64 (Kaggle en curso).
- Script montaje.py --listar verificado 8/8, --serie bajo flock.
  Detalle: reemplazo-continuo/RESULTADO-objetos.md
- Bloqueo: set_actual.glb MODEL_ITEM_8_29 no se vio en cliente lote30;
  depurar enganche antes de montar más sets fusionados.

## Brillo / cámara / personajes (frentes hermanos en curso)
- Brillo turquesa +13 y baja +9/+13: corridas activas, capturas aún vacías
  en brillo-turquesa13/capturas/ al corte. Viking +13 cliente ya capturado:
  viking01-cliente-plus13/capturas/mas13-plaza-b.png (quema a blanco).
- Cámara 3D orbital existe F9/F11, Mu Editor F12; captura girando pendiente
  (camara-3d/capturas/ vacía, lock ocupado).
- 7 personajes base vs set: hoja render personajes-7-base-vs-set/;
  captura cliente de los 7 pendiente.

## Lock cliente
- /tmp/dripus-client.lock ocupado >10 min por corridas hermanas; no se pisó.
  Orden al liberarse: capturar paneles interfaz → depurar 8_29 → montar
  objetos-mapa+alas (montaje.py --serie) → brillo/cámara/personajes.
