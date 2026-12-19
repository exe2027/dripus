# DRIPUS — Integración de los 8 mapas (18-dic-2026)

Terrenos propios 256×256 de `mapas-8/` integrados en cliente MuMain y servidor
OpenMU locales (loopback, nada expuesto). Validado en cliente real con capturas
revisadas imagen por imagen: `capturas/hoja-capturas-mapas.png` (18 capturas).

## Verificado en cliente real (visto, no solo datos)

- Login `testgm` → mundo; los 8 mapas cargan con nombre Dripus propio
  (título en pantalla + barra superior), sin MU/Webzen visible en el recorrido.
- Safezones correctas en Capital, Cumbres, Selva, Desierto, Cielo, Volcán y
  Mazmorra (estado `safe_zone` del cliente); Ciudad Sumergida sin safezone (diseño).
- NPC de diseño presentes: en plaza Capital, `nearby` = Hanzo el Herrero,
  Amy la Chica de las Pócimas, Guardia, Adiestrador; NPC también en aldeas/campamentos.
- Monstruos de los spots spawneando y atacando (pradera Capital, Sumergida,
  templo Selva, oasis, Cielo central, Volcán, Mazmorra).
- **Portal físico funciona**: caminar al portal norte de la Capital (128,8)
  cruza a Cumbres Heladas. Requirió corregir dos cosas: los EnterGate del
  servidor iban numerados 901–920, fuera del rango del `gate.bmd` del cliente
  (512 índices); quedaron 400–419 en BD y escritos en `Data/gate.bmd` de ambas
  copias de Data (`integracion/generar_gate_bmd.py`).
- **Warp por nombre funciona** (ventana M): «Desierto de Ceniza» → mapa 8,
  llegada segura. Ventana M muestra solo los 8 warps con niveles de diseño
  1/40/80/120/150/180/200/250 (`capturas/ventana-m-warps.png`).
- Minimapa Capital correcto en orientación: ciudad al centro, caminos en cruz,
  río al sureste (`capturas/01-capital-minimapa.png`).
- Conectividad BFS sobre el `.att` servidor final: **106/106 objetivos**
  (spawns+NPC+portales) alcanzables desde la llegada de cada mapa
  (`integracion/verificar_conectividad.py`, `integracion/conectividad.json`).

## Integrado en datos (cliente disco + servidor/BD)

Cliente (ambas copias de Data: `MuMain/src/bin/Data` y
`MuMain/out/build/linux-x64-mueditor/src/Release/Data`), carpetas
World1/3/8/34/9/11/39/2:

- Terreno propio por mapa: `EncTerrain<N>.map/.att/.obj`, `TerrainHeight.OZB`,
  `TerrainLight.OZJ`, texturas de tile propias procedurales (adoquín oscuro de
  plaza, nieve/hielo, fondo marino/coral, selva, arena, nubes, ceniza/lava,
  losas de mazmorra), minimapas `mini_map.OZT/.tga`.
- Plaza Capital según mockup: pozo/fuente central, 4 estatuas, 12 casas de
  piedra en anillo, fragua (fogata+mesas+barriles junto al herrero), carpa de
  pociones, faroles, bancos, velas, muros en puertas, puente de piedra al sur.
- Otros mapas: objetos de plantilla filtrados por la nueva caminabilidad
  (fuera de safezones/NPC/portales, altura reajustada).
- `Maps.json` con los 8 nombres; `Warps.json` con niveles de diseño;
  `gate.bmd` con los 20 portales (índices 400–419).
- Corrección: Volcán Infernal es mapa servidor **38** (World39), no 37;
  la poda anterior nombraba 37 y el warp caía en carpeta sin nombre.

Servidor/BD `openmu` (schema `config`, respaldos `*_backup_mapas8`):

- `TerrainData` propio (65539 bytes) y nombre Dripus en los 8 mapas.
- Spawns de `spawns.json` (zonas+bosses), NPC de diseño, portales EnterGate
  400–419 con nivel requerido, llegadas seguras ExitGate nuevas, WarpInfo
  reapuntados, hogares de elfa/bruja → Capital.
- Pasos tallados (Dijkstra) donde río/lava/grieta/trinchera cerraban el diseño:
  46–205 tiles por mapa, repintados como camino.

Scripts: `integrar_mapas.py`, `integrar_servidor.py`
(SQL en `integracion/integrar-servidor.sql`), `integracion/capturar_mapas.py`,
`integracion/generar_gate_bmd.py`, `integracion/verificar_conectividad.py`.
Respaldo cliente previo: `respaldo-antes-integracion/` (incluye `gate.bmd`).

## Defectos nombrados (vistos en capturas)

1. **Islas del Cielo: el terreno no se dibuja.** El cliente excluye el mapa 10
   (WD_10HEAVEN/Icarus) del render de terreno por diseño original (volar sobre
   el cielo); se ve fondo azul oscuro, lluvia y remolinos, con NPC/monstruos
   flotando. Los datos del terreno están integrados pero invisibles.
   Opciones: **a)** cambio de 1 línea en cliente (quitar la exclusión) +
   recompilar — recomendado, islas visibles y se mantiene requisito de alas;
   **b)** mover Cielo a otro id de mapa — se pierde vuelo/alas;
   **c)** dejar cielo puro y poblar con objetos-isla — rediseño de objetos.
2. **Plaza Capital vs mockup**: se lee adoquín oscuro + estatuas + pozo + NPC,
   pero es de día (el mockup es nocturno; mood es de otro frente), el pozo es
   rústico de madera y no fuente de piedra, la banda de camino cálido cruza la
   plaza en diagonal y las casas del anillo quedan fuera del encuadre típico de
   cámara (solo se ven techos en los bordes).
3. **Objetos de plantilla fuera de contexto**: arco/gusano gigante en aldea de
   Selva, estructura de cristal azul en arena del Volcán, lápidas y pasto alto
   marrón en pradera Capital. Hay que podar tipos por bioma.
4. **Texturas planas/repetidas**: losas de Sumergida/Mazmorra/templo con grilla
   marcada; arena del Desierto lavada/brillante; aldea de Cumbres y de Selva
   dominadas por adoquín (el blob de aldea es grande, poca nieve/selva en cuadro);
   valle de Cumbres vacío en la vista elegida (spot está en otra zona).
5. Lava del Volcán no se ve en las vistas capturadas (fortaleza/arena); falta
   verificar río de lava y cráter en cliente.
6. Botón verde «Open Editor» visible: es la build editor, no va en la final.
7. Aviso de sistema en inglés («Battle Zone… Gens») y mensajes de plantilla
   («El maniproductor de Joyas se ubican en Elveland…») siguen saliendo: son de
   servidor/plantilla, fuera de este frente.

## No verificado / solo datos

- Bosses en cliente (están en BD; no se fue a cada arena).
- Portales: verificado 1 de 20 caminando (Capital→Cumbres); los otros 19 están
  en BD + gate.bmd con el mismo mecanismo, sin cruzarlos uno a uno.
- Balance niveles/drops: solo niveles de warp/portal y cantidades de diseño.
- Eventos de plantilla del servidor no podados; mapas fuera de los 8 siguen
  existiendo en disco/BD (no se borraron), solo no están en warps/minimapa.
- Modelos de NPC/monstruos/casas siguen siendo de plantilla (frente modelos).

## Estado al entregar

- Servidor OpenMU corriendo local (panel solo `127.0.0.1:8080`, juego 44406,
  Postgres `127.0.0.1:5432`), con los datos nuevos cargados.
- Cliente de captura (`Main-mapas`, copia del binario) cerrado al terminar;
  no se tocó el build de otro frente (que falló en SDL/alsa, ajeno a mapas).
- Para revertir: restaurar `respaldo-antes-integracion/` sobre ambas Data y
  las tablas `*_backup_mapas8` en BD.
