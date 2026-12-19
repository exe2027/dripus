# Fase 3 — Cuerpos propios con ropa + equipo por capas (2026-12-18)

## Resultado

Las 7 clases base tienen cuerpo propio con ropa por defecto en el cliente
real, y el equipo por tier (set, alas, arma, escudo) se dibuja encima sin
que el cuerpo desaparezca. Validado con capturas revisadas una por una
contra el mockup `referencias/personajes-evolucion-alas.jpg`.

Comparación lado a lado (mockup arriba, cliente real abajo, etiquetas sin
cortar): `fase3-capturas/comparacion-mockup-vs-cliente-fase3.jpg` (1080×3381).

## Qué se verificó en vivo (cliente único, Xvfb, servidor local)

- Selección base sin equipo: Caballero Oscuro, Mago Oscuro, Elfa y Vikingo
  con ropa propia, sin set y sin alas
  (`fase3-capturas/47-seleccion-test1.png`).
- Selección base Caballero de Hielo, Bruja, Orco y Vikingo
  (`48-seleccion-base-mg-sum-rf.png`). La plantilla no trae esas tres clases
  base: se cambiaron en la BD local los personajes test2Dk/Dw/Elf a esas
  clases y se les quitó el equipo; quedan así en la BD local desechable.
- Selección épica a pie (sin montura): los 5 de test400 con set + alas +
  arma sobre el cuerpo (`47-seleccion-test400.png`).
- En el mundo, cuerpo base visible: DK (`41-fix-dk-mundo.png`), DW, Elfa,
  Vikingo (`43-*-mundo.png`), Hielo, Bruja y Orco (`49-*-mundo.png`).
- En el mundo, épicos con set/alas/arma: DK, DW, Elfa, Vikingo, Hielo
  (`43/45-*-mundo.png`), Bruja y Orco (`45-gm2-1-mundo.png`,
  `45-rf400-mundo.png`). Se ven brazos/piel del cuerpo bajo el set
  (p. ej. brazos verdes del Orco), o sea el cuerpo no desaparece.
- Logo DRIPUS dorado sin caja blanca en selección. Sin textos cortados en
  las capturas entregadas; la comparación se rehízo con etiquetas cortas
  tras detectar dos cortadas.
- Overlay Fase 3: 253 entradas en `ModelFiles.json` (143 ítems, 90 partes
  de cuerpo, 20 monstruos/NPC de Fase 2B), 242 .glb, cargadas sin rechazos
  de modelos en el log del cliente.

## La causa de la invisibilidad (corregida)

Los cuerpos y sets glTF se veían invisibles (solo sombra, alas y armas).
Causa: `PoseGlbPartJoints` horneaba posición y escala del personaje en los
joints extra, y `BMD::Transform`/`SkinVertex` vuelve a aplicar
`BodyScale` + `BodyOrigin` encima, como hace con los huesos BMD. El cuerpo
quedaba desplazado por la posición mundial del personaje una segunda vez,
fuera de cámara. La sombra sí se veía porque su proyección resta el origen.

Arreglo (sin tocar datos shipped):

- `ZzzObject.cpp`: la pose de joints extra es local (solo rotación del
  personaje); la escala/posición la aplica Transform, igual que en BMD.
- `ZzzCharacter.cpp`: en la rama glb de `RenderLinkObject` (alas/arma/
  escudo en coordenadas de cuerpo), `BodyOrigin`/`BodyScale` son los del
  personaje, no los del link bone.

Esto también explica la regresión aparente de Fase 2B: con el binario
actual el overlay Fase 2B también mostraba el DK invisible; la pose ya
venía doble desde Fase 2B y lo que se veía entonces era el set de cuero.

## Código Fase 3 (MuMain, sin commitear)

6 archivos, +375/−30: `ModelFileSymbols.cpp` (símbolos
`MODEL_ITEM_<grupo>_<numero>`), `ItemModelLoader.cpp` (ApplyModelFile +
texturas embebidas en ítems), `ZzzObject.cpp` (PoseGlbPartJoints/
HasGlbPartRig + arreglo de pose local), `ZzzCharacter.cpp` (cuerpo bajo el
set en RenderCharacter; equipo glb posado por acción), test de símbolos y
`docs/glb-models.md`. Build Release exit 0
(`fase3-capas/build-fix.log`, binario 2026-12-18 09:24 UTC).

## Estado de la BD local tras las capturas

- test1Dk/Dw/Elf/Dl sin equipo (se borraron 13 ítems de plantilla).
- Ayudantes/monturas de test400Dw/Elf/Dl/Mg y testgm2Sum/Rf movidos del
  slot de equipo 8 al inventario (71; Mg a 64) para capturar a pie.
- test2Dk/Dw/Elf convertidos a Caballero de Hielo/Bruja/Orco base sin
  equipo. Todo en BD local desechable; si se reinicializa, vuelve plantilla.
- Servidor OpenMU reiniciado dos veces para que la lista de personajes
  reflejara la BD (cachea en memoria); panel local HTTP 200 y puertos
  44405/44406/45901/45980 verificados. Nada expuesto a internet.

## Excepciones honestas

- Arte low-poly base, lejos del mockup: silueta y colores por clase, sin
  detalle pintado. Primero que funcione; la pasada de arte va después,
  empezando por una clase en calidad final comparada con el mockup.
- Hombreras fusionadas al pecho (la plantilla no tiene ese slot); casco del
  Caballero de Hielo fusionado al pecho; guantes del Orco fusionados al
  pecho; pantalones del set vacíos (faldón + ropa del cuerpo).
- Defectos de interfaz heredados que siguen visibles en capturas:
  «Open Editor» verde, botones Create/Menu/Connect/Delete y «(Commoner)»
  en inglés, «Dual Master» sin renombrar, pantalla de carga con mapa MU
  heredado, barra superior del mundo con textos solapados. No son de esta
  fase; quedan para interfaz/renombrado.
- El vikingo base muestra un brillo blanco sobre la cabeza en selección.
- Tier base/evo1 del equipo está mapeado en el overlay pero la captura en
  vivo de esta fase es base sin equipo + épico completo.
