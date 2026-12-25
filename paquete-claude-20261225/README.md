# Dripus — Paquete de contexto para Claude (2026-12-25)

Este paquete es la memoria compartida entre Muse (en su VM) y Claude
(en el PC del usuario) para seguir construyendo Dripus sin perder nada.
El usuario lo ordenó así: «Hacele el paquete por GitHub pero que no se
te olvide nada».

## Índice

1. **`GUIA-CLAUDE.md`** — la guía completa: qué es Dripus, el mockup
   aprobado, las reglas que mandan, cómo se hizo todo (para no
   deshacerlo), los errores ya cometidos y cómo no repetirlos, el
   estado exacto de Kaggle, qué falta en orden de impacto, la
   instalación del merge en el PC paso a paso y el checklist de
   verificación con foto. **Empieza por aquí.**
2. **`PLAN-20261225.md`** — la planificación vigente por fases
   (merge general, fondo sin sepia, cuerpos/sets, mascotas, monstruos
   Kaggle, efectos, mapas/ítems/NPC), con gates de validación,
   decisiones del usuario y riesgos.
3. **`ESTADO-KAGGLE-Y-DECISIONES.md`** — conteos exactos de producción
   GPU (Kaggle v23–v26, cuota, cadena de lotes), mapeos corregidos de
   clases y mascotas, y las decisiones del usuario que no se
   re-litigan.
4. **`MANIFIESTO-MERGE.json`** — manifiesto del merge general
   (581 modelos, 448 GLB, conteos por carpeta, 0 faltantes). Solo
   conteos, sin binarios.

## Qué NO está aquí, y por qué

Este repo es **público**. Por eso aquí nunca van: la Data del cliente,
MuMain, assets de la plantilla, secretos, claves, correos, dump de la
base de datos ni links privados de descarga.

El **paquete binario del merge general** (la Data fusionada lista para
copiar encima, SQL, parche de código de monturas y los 116 mockups)
se entrega **aparte**, por un LINK.md con URLs en texto plano que el
usuario recibe en su chat. Cuando ese paquete esté en el PC, su
`GUIA-CLAUDE.md` interna y esta guía dicen lo mismo; esta carpeta es
la versión que vive en GitHub para que ningún contexto se pierda.

> Estado al 2026-12-25 ~08:45 Chile: el paquete binario del merge
> (`merge-pc-20261225`) está empaquetado en partes en la VM de Muse y
> su LINK.md de descarga está en preparación. Hueco marcado: cuando el
> usuario reciba ese LINK.md, este README no necesita cambiar — los
> links nunca van en GitHub.

## Regla de trabajo entre Muse y Claude

- Lo que se decida o se descubra en el PC se anota en este repo
  (estado, errores, conteos), no solo en el chat.
- Generado ≠ montado ≠ validado. Nada se dice «listo» sin foto grande
  en cliente real y comparación contra el mockup aprobado.
- Nada antiguo se muestra como progreso.
