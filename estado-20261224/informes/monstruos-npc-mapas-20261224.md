# Monstruos + NPC + Mapas — apuro sin repetir errores (2026-12-24)

Reglas aplicadas: validar antes de mostrar, colores fieles sin saturación acumulada, sin turquesa dominante, cabeza/cara visible, nada gris contado listo, QA dura, cliente real manda. Nada se afirma listo sin captura cliente.

## Monstruos
- 207 clasificados: **29 grises por diseño, 31 bajos, 147 saturados**. Lista exacta 60 desaturados/bajos con métricas.
- Criterio QA corregido a **relativo a fuente** (textura no más gris que su imagen, aviso si se sobresatura): el umbral absoluto rechazaba grises legítimos y era el error del piloto 001.
- Piloto QA relativo: 013 yeti, 027 shadow, 001 bull-fighter, 003 budge-dragon control. Shards T4 listos.
- Detalle: `monstruos/RESULTADO.md`, hojas en `monstruos/`.
- Pendiente Kaggle (padre/navegador): masa 463 en curso; revisar lotes monstruos con criterio relativo, relanzar grises fieles que el QA absoluto haya rechazado.

## NPC 73
- QA 73/73 técnica OK; **66 listos para GPU, 7 HOLD regenerar antes de GPU** (019 lobo, 029 Lirien cola sirena+turquesa, 036 jaguar, 051 Pluma Real alas, 054 grifo, 067 cara negra, 071 perro-sombra). 2 corregidas localmente (001, 055).
- Paquete v1 NO usar (saturación + QA absoluto). Nuevo `npc/dripus-npc-73-kaggle-v2.zip` verificado, QA relativo probado, sin saturación, shards tras 463 A33+B33 sin HOLD, PILOTO 4.
- Mapeo slot/oficio/mapa 73 filas; ojo 38 slots únicos, cada NPC necesita entrada propia al montar.
- Pendiente Kaggle: subir v2, piloto 4, tras 463 shards A/B. HOLD solo tras regenerar 2D.

## Mapas
- Capital piloto **aplicado en disco** (186 archivos, hashes OK) pero **sin captura cliente después**: lock ocupado, intentos murieron esperando flock/socket. No validado, no listo.
- Antes: suelo hex sucio, aura/minimapa turquesa. Después offline: flagstone cálido, techo terracota, agua sin turquesa, minimapa oliva/dorado.
- Otros 7 mapas: suelo viejo + turquesa, sin piloto. No replicar en masa hasta aprobar captura Capital.
- Hoja: `mapas/hoja-mapas-capital-y-8.jpg`; script captura listo `mapas/capturar-capital-despues.sh` (no ejecutado, lock ocupado).

## Siguiente paso exacto
1. Kaggle: lotes 463 con QA relativo monstruos; luego NPC v2 piloto+shards.
2. Cliente libre: captura Capital después mismo encuadre, juicio punto por punto, corregir/recapturar; recién ahí replicar 7 mapas.
3. Regenerar 7 NPC HOLD sin animal/cara visible/sin turquesa.
