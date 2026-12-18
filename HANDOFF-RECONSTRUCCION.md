# DRIPUS — Handoff para retomar en otra máquina

Actualizado: 2026-12-18 (frente offline respaldo GitHub, plan aprobado
20:15 America/Santiago). Este paquete (`dripus-repo/`) contiene **solo
creación propia**: planes, mockups, catálogos, audio propio, assets
propios, scripts y docs de estado/reconstrucción. **No se subió a GitHub
en esta pasada**; queda listo para que el padre ejecute/verifique la
subida por tandas (ver `MANIFIESTO.md`).

## Qué NO va en el paquete (y por qué)

- **MuMain completo y su carpeta de datos de Webzen**: fuentes filtradas
  sin licencia + material ajeno. No se redistribuye. El cliente se
  reconstruye desde su repo original (ver abajo) y encima va nuestra
  capa: parche de código propio + overlays.
- **OpenMU**: servidor MIT de terceros; se clona del oficial.
- **Secretos/claves**: ninguna. La clave local de BD y las claves de
  cuentas plantilla fueron redactadas de docs/scripts
  (`<clave-local-propia-no-subir>`, `<clave-cuenta-plantilla-openmu>`).
  Cada máquina crea las suyas; nunca subirlas.
- **BD local, logs, herramientas** (Blender/.NET/CMake se reinstalan),
  binarios compilados, capturas pesadas de fases, intermedios de
  generación (`media-generation-*`, frames), duplicados de overlay y
  binarios de terreno heredados (`.ozj/.ozt/.map/.att/.bmd` de mapas:
  se regeneran con los scripts de `mapas-8/` sobre un cliente fresco).
- Excepción documentada: `audio/overlay-dripus/Data/` (918 archivos:
  875 .wav + 40 .mp3 + 3 .ogg, todo audio propio por síntesis) y
  `cliente-overlay/fase2-gltf/overlay/Data/` (1 .glb propio + 1 .json)
  usan el nombre de carpeta `Data` solo como **espejo de rutas de
  destino** del overlay; no contienen ningún archivo de Webzen.
  `cliente-overlay/tema-interfaz-dripus/art/*.ozt` es arte propio
  convertido de los `.png` hermanos.

## Orden de lectura al retomar

1. `ESTADO-Y-PLAN.md` — estado completo, decisiones cerradas, reglas.
2. `docs/COORDINACION-PLAN-APROBADO.md` — cola serial de cliente y
   frentes offline vigentes al 18-dic 20:15.
3. Planes por frente en `docs/`: `PLAN-PERSONAJES-DEFINITIVOS.md`,
   `PLAN-PODERES.md`, `PLAN-ITEMS-DRIPUS.md`, `PLAN-SETS-UNICOS.md`,
   `ARQUITECTURA-LORE-Y-PODERES.md`, `IDENTIDAD-DRIPUS.md`,
   `DIRECCION-DE-ARTE.md`, `REGLAS-JUEGO.md`.
4. `mockups/` — referencia visual aprobada (sets 15 por raza
   multicolor/únicos, kits universales, poderes, ítems, identidad).
   Ninguna pieza se da por final sin compararla contra estos mockups
   y validarla imagen por imagen en cliente real.
5. `catalogos/` — pilotos propios: Shadow Knight por capas + cuerpos
   (`.glb`/`.blend`), ítems Shadow Knight (catálogo + glb + iconos),
   poderes Shadow Knight (datos/SQL/iconos/sonidos), evoluciones por
   quest, corrección de personajes, monstruos (plan 55 tipos + golem).

## Reconstrucción (resumen; detalle en README y servidor/)

1. **Servidor OpenMU (MIT)**: clonar https://github.com/MUnique/OpenMU
   (commit usado: ver `servidor/RECONSTRUIR-SERVIDOR.md`). Docker
   Desktop o directo con .NET 10 + PostgreSQL local. Clave:
   `RESOLVE_IP=loopback`. Aplicar `servidor/aplicar_reglas.sql` y
   `servidor/alas_evolucion.sql` (idempotentes, con respaldo previo).
   **La quest de evolución entrega el ítem de alas al inventario; NO
   equipa alas ni hace aparecer al personaje con alas. Las alas solo
   se ven con el ítem equipado.**
2. **Cliente**: bajar MuMain de su repo original (prototipo privado
   local, sin licencia: no es base legal comercial; vía limpia futura
   = cliente nuevo hablando el protocolo OpenMU con glTF propios).
   Aplicar `cliente-codigo/parche-dripus-cliente.patch` sobre el
   commit base indicado en
   `cliente-codigo/INVENTARIO-CAMBIOS-CLIENTE.md`, compilar con CMake
   + .NET 10 (preset `linux-x64-mueditor`, `BUILD_TESTING=OFF`).
   Misma máquina: IP `127.127.127.127`, puerto 44406.
3. **Capa Dripus encima**, en orden: audio
   (`audio/scripts/instalar_reemplazo.sh`), renombrado/localización
   (`cliente-overlay/renombrado/`), tema de interfaz
   (`cliente-overlay/tema-interfaz-dripus/`), poda a 8 mapas
   (`mapas-8/podar_a_8.py` + SQL de `mapas-8/PODA-A-8.md`), modelos
   glTF (`assets/`, `catalogos/`, overlay de
   `cliente-overlay/fase2-gltf/` vía `MU_DATA_OVERLAY`).
4. **Verificar**: panel servidor HTTP 200, puertos 44405/44406 y
   45901–45906, login, personaje dentro del mundo moviéndose, ventana
   de mapas con solo los 8. Sin evidencia en cliente real no se afirma
   «final».

## Reglas que mandan (no re-litigar)

- Solo local, nada público sin sí expreso del dueño. Repo privado.
- Personajes sin alas/arma/escudo/set/mascota pegados al modelo:
  cuerpo con ropa de verdad; ítems solo equipados, capa por capa.
- Sets únicos por raza, multicolor, ninguno pobre; kits universales
  para cualquier personaje. Mejora +0 a +13, excelente y opciones;
  desde +9 la armadura misma brilla animada estilo MU.
- 7 clases con evoluciones por quest; solo 8 mapas 256×256.
- Identidad propia: sin assets MU/Dragon Ball; MU es ancla de estilo,
  no fuente de material.
- Validar imagen por imagen / fotograma antes de mostrar; un cliente
  a la vez (RAM justa); arte local gratis.

## Estado al entregar este paquete

- Motor corriendo en local en la máquina original (servidor OpenMU +
  Postgres), personaje dentro del mundo; lo visible aún es en parte
  plantilla y convertirlo en Dripus es el trabajo en curso.
- Cola serial de cliente y frentes offline: ver
  `docs/COORDINACION-PLAN-APROBADO.md`. Al coordinar, el frente de
  video cliente y la captura del piloto Shadow Knight estaban en
  curso en la máquina original: en otra máquina se retoman desde
  cero con los pilotos de `catalogos/`, no se asumen hechos.
- Verificación de este paquete: `scripts/verificar_respaldo.py`
  (conteos, >25 MB, secretos por patrones, rutas/extensiones
  heredadas). Resultado medido en `MANIFIESTO.md`.
