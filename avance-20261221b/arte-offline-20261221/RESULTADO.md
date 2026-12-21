# Arte offline Dripus 21-dic-2026: Shadow v3 -> GLB cliente + Herrero corregido

**Veredicto: overlay listo para corrida serial, NO validado en cliente** (por
instrucción, cliente MuMain no se corrió en este frente). **No pasa nivel
mockup #14** (mismos defectos de geometría plana procedural de v3); sí pasa
de "solo render offline" a formato que el cliente carga por el mismo contrato
que el overlay NPC mínimo que funcionó en la serial: `MODEL_*` en
`Data/Models/ModelFiles.json` vía `MU_DATA_OVERLAY`. Sin TripoSR/Meshy
frontal, sin masa, sin alas/arma/escudo pegados.

## Qué se construyó (`overlay/`, 5 archivos, 6.334.060 B total)

| Modelo | Archivo | Contenido |
|---|---|---|
| `MODEL_ITEM_8_29` | `Data/Item/shadow_pecho_v3.glb` (1.691.284 B) | Plantilla ArmorMale29 repintada v3 + **faldón placas 3 niveles** (centro/trasero pelvis, laterales muslo, laterales YZ) + **hombreras 3 capas** por hombro (UpperArm) con borde dorado y gema + **capa malla separada** `capa_separada` (pesos Spine1→Pelvis) + filigrana V/cinturón/gemas |
| `MODEL_ITEM_10_29` | `Data/Item/shadow_guantes_v3.glb` (1.394.620 B) | Plantilla GloveMale29 + **manos piel palma+4 dedos+pulgar** por mano (Hand), manos vacías |
| `MODEL_ITEM_11_29` | `Data/Item/shadow_botas_v3.glb` (641.328 B) | Plantilla BootMale29 + puntera redondeada/suela oscura/caña con placa/talón |
| `MODEL_SMITH` | `Data/Monster/HerreroDripus.glb` (2.579.980 B, antes 2.762.288) | Herrero con textura/material corregidos (abajo) |
| — | `Data/Models/ModelFiles.json` | 4 entradas; acciones 76-289 mapeadas idle/walk/attack (rangos piloto), herrero 0-11 como la serial |

Casco y pantalón del set 29 quedan BMD + textura OZJ v3 (no eran parte del
pedido; cuernos/gema de casco v3 no se convirtieron). La capa va como malla
separada dentro del slot pecho porque la plantilla no tiene slot de capa;
quitarla = borrar la malla `capa_separada` del GLB (script lo genera por
grupo). No es alas: equipar alas sigue siendo ítem aparte.

## Cómo carga (contrato verificado en código, no de memoria)

- `MuMain/docs/glb-models.md` + `GlbLoader.cpp`: ítem `MODEL_ITEM_<grupo>_<n>`
  reemplaza el BMD del slot; huesos BMD por nombre+padre son el contrato y el
  rig propio va como joints extra posados por clip bajo el transform del
  personaje. `actionCount` sale del mayor índice mapeado en la tabla: por eso
  se mapean acciones hasta 289 (sin eso solo existiría `action00`).
- Cada GLB Shadow: 51 huesos BMD del slot (`HDK_*Male01.bmd`, locales acción 0
  bajo `mu_root`) + 51 joints extra espejo `dripus_*` en espacio glTF
  (x,z,-y). Geometría = plantilla Male29 ensanchada v3 (x1,18/y1,30) en
  coordenadas mundo; pesos rígidos al hueso de cada pieza (capa 2 huesos).
- Clips: acciones exactas de `player.bmd` 0-75 + 237/238 (`actionNN`, huesos
  usados+ancestros, root motion horizontal quitado, queda el bob), alias
  idle/walk/attack/die. Resto de acciones mapeado como el piloto validado.
- Texturas PNG embebidas ≤2048 (repintadas derivadas de plantilla:
  **NO SUBIR a GitHub**, overlay solo local).

## Validación offline (imagen por imagen + simulación)

- `scripts/validar_overlay.py`: 0 errores — 1 skin, 102 joints ≤200, IBM por
  joint (se cazó y corrigió IBM 51/102), mallas 17/4/6/3 ≤50, atributos
  completos, pesos suman 1, clips de la tabla existen, sin URI externas.
- `scripts/simular_skinning.py`: rest identidad exacta (bbox x ±52, alto
  190,3); poses idle/walk/attack sanas sin NaN (se cazó y corrigió el signo
  de la conversión MU→glTF, que invertía la pose). Render poses:
  `renders/shadow-v3-glb-poses.jpg` — brazos/piernas siguen la acción,
  faldón lateral sigue el muslo, capa queda atrás.
- Comparativa vs mockup #14: `renders/comparativa-mockup14-vs-glb-v3.jpg`
  (frente/perfil/espalda). Se lee la familia marfil/dorado/carmesí/turquesa,
  faldón en punta sobre la rodilla, hombreras en capas con gema, capa
  carmesí con rombo/gema, manos con dedos, botas con suela.

## Defectos exactos (visibles en las comparativas)

- **No nivel mockup**: placas planas tipo tarjeta con rombo repetido, no
  esculpidas; pecho sin la V carmesí grande del #14; perfil delgado low-poly;
  capa lados rectos y pliegues pintados; pinchos de hombrera plantilla aún
  asoman sobre las capas; sin casco/cabeza/pantalón en estos GLB (slots BMD).
- Pivotes de brazo HDK están ~4 u más adentro que la geometría Male29:
  en swing puede haber desfase/clipping leve de hombrera y manga (verificar
  en serial contra casco/pantalón BMD).
- Faldón centro (pelvis) y lateral (muslo) se separan al caminar; capa
  rígida Spine1→Pelvis puede atravesar piernas en carrera/ataque.
- Acciones >75 (skills, montura, etc.) usan clip genérico idle/walk/attack:
  el equipo no seguirá exacto esas poses.

## Herrero NPC: diagnóstico y corrección

- Causa de la figura negra moteada: textura embebida = imagen frontal
  completa sobre fondo negro (lum media 0,064, mediana 0,017) con UV de
  proyección frontal exacta (corr u-x=1, v-y=-1). De frente oscuro, de
  perfil losa negra, de espalda la cara espejada.
- Corrección (`scripts/corregir_herrero.py`, huesos/clips intactos): caras
  partidas por normal en 3 materiales — frente (gamma de sombras +
  saturación, fondo negro intacto para no exponer tris internos: rostro,
  barba, manos, delantal, pantalón y botas legibles), espalda repintada por
  zonas sobre luminancia (pelo/camisa/correas), lado bandas oscuras por
  altura. Antes/después: `renders/herrero-antes-despues.jpg`.
- Defectos que quedan: la geometría es un blob de proyección frontal —
  perfil sigue losa oscura y la espalda aún sugiere barba/rostro atenuado.
  Arreglo real = NPC esculpido/TRELLIS desde mockup propio, no textura.
  Alto 216 vs jugador ~190: verificar escala junto al puesto en serial.

## Instrucciones corrida serial (cliente único, después)

1. `MU_DATA_OVERLAY=~/workspace/openmu-test/arte-offline-20261221/overlay`
   al lanzar Main (overlay solo cubre GLB: copiar además OZJ v3
   `blackdrager_head/lower.OZJ` de `piloto-shadow-plantilla-v3/texturas-locales-NO-SUBIR/`
   a `Data/Player` con respaldo, como en la serial 21-dic, para casco/pantalón).
2. Log esperado: `Model MODEL_ITEM_8_29 is drawn from ...` (ídem 10_29,
   11_29, MODEL_SMITH). Si aparece `Model file ... is not used, <reason>;
   the BMD stays`, anotar el reason exacto: es el defecto a corregir.
3. Personaje con set 29 equipado, **sin alas/arma/escudo primero**, +0:
   captura selección y mundo frente/perfil/espalda girando, caminar y
   atacar (faldón/hombreras/capa/manos deben seguir el cuerpo sin
   despegarse; revisar desfase de brazo ~4 u y capa vs piernas).
4. Equipar alas/arma/escudo después: deben verse como ítems separados,
   la capa no debe fusionarse ni desaparecer.
5. Herrero en plaza: frente y espalda; rostro/manos/pantalón/botas
   legibles de frente, sin figura negra moteada; anotar escala vs puesto.
6. Restaurar OZJ respaldados y lanzar sin overlay para confirmar estado
   seguro, como en la serial 21-dic.

Scripts reproducibles en `scripts/`: `construir_overlay.py`,
`corregir_herrero.py`, `validar_overlay.py`, `simular_skinning.py`,
`render_glb.py`.
