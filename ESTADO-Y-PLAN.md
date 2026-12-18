# DRIPUS — Estado, memoria y planificación

Documento de traspaso. Permite retomar el proyecto sin la conversación original.
Última actualización: **18 de diciembre de 2026, 19:19 (America/Santiago)** (decisiones de lore/poderes; el resto conserva su fecha por frente).
Respaldo: repositorio privado de GitHub **`exe2027/dripus`**, creado el 18-dic-2026
por orden del usuario, por si se acaban los tokens del asistente y hay que retomar
el proyecto desde otra cuenta o con otra persona.

---

## 1. Qué es Dripus y qué no es

**Dripus** es un juego MMORPG medieval de fantasía oscura (dark fantasy) propio,
construido sobre el servidor open source **OpenMU** (MIT) usado como plantilla
completa: clases, monstruos, mapas, ítems, skills, NPC y eventos de OpenMU
Season 6 como base, con visuales, nombres, audio e interfaz propios encima.

- Referencias de estilo: **MU Online original** como ancla, y secundarias
  **WoW, LoL y Ragnarok**. Cercanía visual clara con MU, pero diseños y nombres
  propios: nada de assets de Webzen como identidad.
- Temática **solo medieval fantástica**. El usuario lo ordenó expresamente el
  17-dic-2026: nada de cosas chilenas en este juego.
- **No confundir con Drippy** (POS de restaurantes, otro proyecto del usuario)
  **ni con DRIPPZY** (plataforma de apoyo a artistas, otro proyecto). Son tres
  cosas distintas que solo comparten familia de nombre.
- El usuario es **Sebastián Montes**, habla español y revisa todo desde su
  **celular** (no tiene computador disponible por ahora). Todo se construye en
  el servidor del asistente; él revisa capturas, videos y documentos, y decide.
- Estado general al 18-dic-2026: el motor ya corre en local y un personaje ya
  entró al mundo y se movió, pero **lo visible todavía es en gran parte la
  plantilla MU**. El usuario lo dijo tal cual el 18-dic 01:28: «ese sigue
  siendo el mu online, no es lo que queríamos». Convertirlo en Dripus es el
  trabajo en curso: interfaz propia, personajes propios, nombres propios,
  mapas propios. El audio ya es 100% propio.

## 2. Decisiones cerradas del usuario (no re-litigar)

Todas tomadas entre el 17 y el 18 de diciembre de 2026. Son finales salvo que
él mismo las reabra.

1. **Nombre: Dripus** (17-dic 23:30).
2. **OpenMU de plantilla en todo** (17-dic): «Hay que usar de plantilla a
   OpenMU, los personajes que hayan y en general todo». Contenido Season 6
   como base, visuales propios encima.
3. **Solo 8 mapas, todos grandes 256×256 tiles** (17-dic), el tamaño máximo
   que permite el motor: 1 mapa de quests + 7 de biomas. Lista cerrada:

   | # | Mapa | Niveles | Plantilla MU de referencia |
   |---|------|---------|----------------------------|
   | 1 | Valle de las Quests — Capital | 1–40 | Lorencia/Noria |
   | 2 | Cumbres Heladas | 40–120 | Devias |
   | 3 | Ciudad Sumergida | 80–160 | Atlans |
   | 4 | Selva Oscura | 120–200 | Aida |
   | 5 | Desierto de Ceniza | 150–250 | Tarkan |
   | 6 | Islas del Cielo (requiere alas) | 180–280 | Icarus |
   | 7 | Volcán Infernal | 200–320 | Kanturu/Balgass |
   | 8 | Mazmorra del Inframundo | 250–400 | Dungeon/Lost Tower |

   El usuario reclamó el 18-dic 01:32 cuando se reportó el renombrado de los
   37 mapas de la plantilla: renombrar mapas que van a desaparecer no aporta;
   lo que corresponde es **podar a 8**. Y confirmó el tamaño: **256×256 cada
   uno**, sin mapas chicos.
4. **7 clases con evoluciones**, que calzan con las 7 de OpenMU Season 6:
   caballero oscuro (Dark Knight), mago oscuro (Dark Wizard), elfa (Fairy
   Elf), caballero de hielo (Magic Gladiator), vikingo con lobo acompañante
   (Dark Lord), orco (Rage Fighter) y bruja con cuervo acompañante
   (Summoner). **Evoluciones por quest según plantilla OpenMU, SIN alas**
   (corrección 18-dic 18:13–18:15: las alas son solo un ítem equipable
   separado, nunca aparecen por evolucionar): Caballero Oscuro, Mago
   Oscuro, Elfa y Bruja tienen **2 evoluciones** (quest nivel 150 →
   segunda clase; cadena 380/400 → tercera); Caballero de hielo, Vikingo
   y Orco nacen como segunda clase y tienen **1 evolución** (380/400 →
   maestra). Tabla y hoja sin alas **ni armas/escudos** (ítems equipables separados; corrección 18-dic 18:30) en `evoluciones-quest/`. Mago/bruja: ruedo de túnica subido al tobillo con pies/botas visibles en `evoluciones-quest/modelos-corregidos/` (validado offline, integración cliente pendiente).
5. **Sistema por capas** (corrección del 17-dic 23:38, en sus palabras):
   «deberían estar sin set o alas, deberían tener un set por defecto, o sea
   no sería un set, es la ropa de verdad porque después encima del cuerpo se
   pueden poner ítems como alas escudo espadas etc». Es decir: cuerpo con
   ropa por defecto de clase, y equipo separado equipable encima (set, alas,
   arma, escudo), como en MU. La evolución es el **cambio de clase por
   quest**; el equipo (incluidas las alas-ítem) se equipa aparte y solo
   se ve si está puesto.
6. **Primero que funcione, arte después** (17-dic 23:36, opción a).
7. **Aspecto final sin cajas, sin pixelart, sin look de Blender**
   (18-dic 00:08 y 00:33): «No quiero cajas, no quiero el final como si fuese
   en blender» y «apegate al modelo de mu original, no lo mismo pero tampoco
   tan diferente». Proporciones heroicas, armaduras ornamentadas con brillo,
   alas enormes, colores saturados sobre fondo oscuro, vista isométrica,
   detalle pintado. El low-poly actual es base de prototipo, **no** aspecto
   final. Antes de aplicar arte a todo se prometió una **prueba de una clase
   en calidad final** junto al mockup para su juicio.
8. **Audio todo nuevo y propio** (aprobado 18-dic 00:26; reemplazo total
   ordenado 00:28): nada heredado de MU puede sonar en Dripus.
9. **Solo local por ahora** (17-dic 23:32): nada expuesto a internet ni
   público. Cualquier hosting o streaming requiere su sí expreso.
10. **Sin Higgsfield** (17-dic 23:54, opción b): se verificó que no había
    trial gratis de 7 días real; además el asistente ya genera imágenes.
    No volver a ofrecerlo salvo que él lo retome.
11. **Sculta solo como complemento** (18-dic 00:29: «Úsalo cuando lo
    necesitemos»): motor de modelado 3D en Rust para agentes
    (wrong-nebula/sculta, GPL-3.0, exporta .glb). Sirve para props,
    arquitectura y armas rígidas, **siempre con pasada de textura/material
    estilo MU** antes de mostrarse (crudo se ve pixelart, juicio del
    usuario). No reemplaza Blender: no hace rigging, skinning ni
    animaciones. Personajes, monstruos, NPC y alas siguen en Blender.
12. **En masa** (17-dic): packs completos, no piezas sueltas. Primera
    criatura elegida: golem de piedra, y enseguida «Hazlo en masa».
13. **Cliente MuMain aceptado como prototipo** (17-dic 23:28, opción a
    «Compila MuMain igual»), sabiendo que no tiene licencia (ver riesgos).
    Al conocer el problema legal dijo «Bueno quizás no 100% mio»: acepta la
    ruta prototipo, no exige que sea 100% suyo.
14. **Respaldo en GitHub privado** `exe2027/dripus` (18-dic 01:37): por si
    se acaban los tokens. Eligió primero «repo privado con todo el cliente»,
    pero eso implicaba subir fuentes filtradas sin licencia y la carpeta
    Data de Webzen (731 MB de material ajeno); el asistente no puede copiar
    eso. El respaldo guarda **todo lo propio** más parches/overlays y el
    paso a paso para reconstruir cliente y servidor desde sus repos
    originales. Mismo resultado práctico, sin material ajeno en su cuenta.
15. **Lore y poderes** (18-dic 19:18–19:19): tono **oscuro épico**; **10 poderes
    por clase** (70 principales + árbol maestro) desbloqueados por evolución;
    **ultimate solo tras la evolución final**; **reset conserva evolución y
    lore**, poderes se re-aprenden por nivel/quest. Cada personaje y cada
    evolución/quest tiene su lore. Docs: `ARQUITECTURA-LORE-Y-PODERES.md`,
    `PLAN-PODERES.md`. **No producir poderes aún** hasta orden expresa.

Mockups oficiales del usuario (17-dic, en `assets/referencias/` del respaldo):
grilla de 7 clases × 3 evoluciones con alas crecientes, y plaza medieval
isométrica nocturna con UI de orbe rojo de vida y azul de maná, minimapa
circular, chat y barra de skills. Son la meta visual.

## 3. Estado verificado por frente (18-dic-2026)

Honestidad de conteo: «listo» solo con evidencia en vivo (captura, video,
conteo medido). Lo demás se nombra como pendiente.

### Fase 0 — servidor y cliente: COMPLETA y verificada en vivo
- Servidor OpenMU andando en local **sin Docker** (los contenedores no pueden
  correr en la VM del asistente; Docker Desktop es para Windows/Mac y no
  existe en ese Linux). Vía usada: imagen oficial `munique/openmu` extraída
  y corrida directa con .NET 10 + PostgreSQL 16 local solo en localhost.
- Panel de administración respondiendo HTTP 200 solo en localhost; puertos
  de juego escuchando (connect 44405 cliente original / 44406 cliente open
  source, game servers 45901–45906, chat 45980). Clave de arranque:
  `RESOLVE_IP=loopback`, sin eso el cliente se desconecta tras elegir
  servidor. Para jugar en la misma máquina la IP es `127.127.127.127`,
  nunca `127.0.0.1`.
- Cliente MuMain compilado con editor (preset `linux-x64-mueditor`), login
  hecho con cuenta de prueba de la plantilla, personaje dentro del mundo
  moviéndose de una posición a otra. Capturas y videos en el respaldo
  (`capturas/`) y en la carpeta de trabajo `fase0-capturas/`.
- Incidente registrado: la VM se reinició a mitad de compilación; se
  reanudó incremental hasta terminar.
- Lo visible en esas capturas **todavía es el aspecto heredado MU**. Eso es
  lo que se está reemplazando ahora.

### Audio: reemplazo total verificado por archivos
- Inventario completo de lo que el cliente pide: **918 archivos**
  (875 efectos WAV + 43 músicas). En la Data del clon había 0 archivos de
  audio, solo referencias.
- Generados nuevos por síntesis local, sin samples ni assets de Webzen:
  875 efectos por categoría (monstruos, magia por elemento, ambientes,
  pasos, UI, armas, fanfarrias de nivel/evolución, etc.) y 43 músicas
  loopables, incluidos temas para los 8 mapas Dripus.
- Verificación: **918/918 rutas** en overlay y destino, 0 faltantes,
  50,3 min de audio, sin clipping ni silencios. Pack inicial aprobado por
  el usuario («Si está bien el sonido»). Overlay maestro e instalador
  repetible en `audio/` del respaldo.
- Pendiente: **escucharlo dentro del cliente corriendo**; hasta ahora la
  verificación es por rutas y archivos, no en vivo.
- Límite honesto: síntesis local; cuerdas/coro se notan sintetizados, no es
  orquesta real. Los nombres de archivo conservan la ruta del cliente
  aunque el contenido es 100% nuevo.

### Renombrado total en español: aplicado por datos
- Cambiado y verificado (~2.499 campos únicos): los 37 mapas de la
  plantilla con nombre propio (paso previo a la poda), servidor visible
  Valhalla → **Dripus**, **423 monstruos/NPC, 922 ítems y 399 skills** con
  nombre visible en español (Kundun → Señor del Inframundo, Zen → Oro).
  En los datos visibles ya no queda Lorencia, Noria, Devias ni Blood
  Castle. Script reproducible e idempotente en `cliente-overlay/`.
- **Exige recompilar** (preparado, no forzado): overlay de localización con
  372 reemplazos («¡Bienvenido a DRIPUS!», las 7 clases y evoluciones en
  español) y título de ventana «MU Online» → «DRIPUS». Hasta recompilar,
  el binario sigue diciendo el saludo y las clases en inglés.
- Queda MU y por qué: logos y nombres de mapa **en imagen** (texturas,
  territorio de Fase 1), textos binarios `.bmd` cifrados (exigen
  herramienta BMD), y nombres del servidor en base de datos (el servidor
  corre el binario de la imagen oficial; renombrar ahí exige recompilar
  desde el clon o actualizar la BD). Lo que ve el jugador lo pone
  mayormente el cliente, ya renombrado.
- Sin captura con nombres nuevos todavía: el cliente los carga al arrancar
  y los otros frentes lo estaban usando.

### Poda a 8 mapas: preparada, paso servidor pendiente exacto
- Diseño y datos de los 8 mapas listos (ver abajo). La poda de warps y
  teletransportes visibles está preparada del lado cliente/datos.
- **Paso servidor pendiente, exacto**: la lista de warps que el servidor
  manda al cliente se filtra por el campo `IsWarpable` de la tabla de
  configuración de warps en la base de datos viva. Hay que poner
  `IsWarpable = false` en todos los warps que **no** sean los 8 de Dripus
  (índices que se quedan: 2, 4, 8, 11, 21, 23, 25, 30) y reiniciar el
  servidor para recargar la configuración. No se ejecutó porque Fase 1 y
  Fase 2 estaban usando el servidor; se aplica cuando se pause.
  Detalle en `mapas-8/PODA-A-8.md` del respaldo.
- Criterio de cierre: conteo antes/después 37 → 8 mapas visibles y
  alcanzables, warps solo entre los 8, servidor sigue respondiendo.

### Personajes, monstruos, NPC (Blender → .glb)
- **Pack v1**: 43 piezas verificadas (21 personajes = 7 clases × 3
  evoluciones cerradas, 16 monstruos, 4 NPC, lobo y cuervo), cada una con
  esqueleto y animaciones `idle/walk/attack/die`, alas con huesos propios y
  aleteo. Parseo fuera de Blender 43/43 OK.
- **Pack v2 por capas** (el vigente según la corrección del usuario):
  7 cuerpos con ropa por defecto sin set ni alas, + 149 piezas de equipo
  (casco, pecho con capa, hombreras, guantes, botas, arma por clase y
  tier; alas evo1 y épicas; escudo para caballero oscuro, caballero de
  hielo y vikingo). Cada pieza en coordenadas del cuerpo y anclada a su
  socket: equipar = montar sobre el rig compartido, sin offset. Prueba
  visual de capas revisada (solo ropa / +set evo1 / +alas épicas).
  Verificación: 162 .glb parsean OK.
- Honestidad: **low-poly procedural estilizado**, silueta y colores del
  mockup, caras mínimas. No es arte final y **todavía no está integrado**
  al cliente (eso es Fase 2 en curso). El mago oscuro como monstruo quedó
  fuera del pack porque ya existe como clase jugable; se puede agregar si
  el usuario lo pide.

### Ítems
- Catálogo de **182 ítems**: arma + alas + set de 5 piezas por clase en 3
  tiers, 9 escudos, 26 especiales (consumibles, 6 joyas de mejora con
  nombres propios —Bendición, Alma, Vida, Caos, Creación, Guardián—,
  anillos/amuletos, mascotas, ítems de quest, moneda de oro, drops de los
  8 bosses). 182 iconos PNG estilo dark fantasy y 16 armas emblemáticas
  .glb. Mapeado a grupos y alas reales de OpenMU. Verificación sin
  errores. Base low-poly del prototipo; nada integrado aún al cliente ni
  dado de alta en el servidor.

### Mapas base (datos)
- Los 8 mapas diseñados en 256×256: heightmap, caminabilidad y minimapa
  por mapa, `spawns.json` (59 zonas de spawn, 27 NPC, 20 portales, todo en
  tiles caminables), generador y verificador reproducibles. Boss por mapa:
  Gorgon, IceQueen, Bahamut, Erohim, Balrog, DarkPhoenix, Balgass y
  Kundun (con nombres Dripus tras el renombrado).
- Honestidad: diseño + datos base, **todavía no carga en el cliente**; el
  formato final se adapta en la integración con el editor in-game de
  MuMain (Fase 5).

### Video concepto: entregado y aprobado
- 32 s, 1280×720: ingreso → selección de las 7 clases → plaza con HUD →
  mapa completo, con aspecto final sin cajas y el audio aprobado.
  El usuario lo aprobó el 18-dic 00:30 con «Perfecto»: la idea quedó
  entendida.
- Límites honestos: es **video concepto, no gameplay**. Composición local
  por capas sobre imágenes detalladas; el protagonista no hace ciclo
  completo de caminata en la plaza. La generación de video por IA está
  bloqueada por región para la cuenta del asistente desde oct-2026; no
  reintentarla. El video se produce localmente con movimiento real.

### Dirección de arte: escrita
- `docs/DIRECCION-DE-ARTE.md` en el respaldo. Ancla MU original,
  referencias WoW/LoL/Ragnarok, prohibido como aspecto final: pixelart,
  low-poly plano, caja, fondo blanco de catálogo, look viewport Blender.
  Ninguna superficie lisa; iluminación nocturna cálida con relleno frío.
  Sculta solo geometría base con pasada de arte obligatoria.
- Prueba Sculta hecha: espada, escudo y fuente generados y con pasada de
  arte estilo MU; geometría facetada visible y textura procedural, no
  pintada. Alcanza como base para props/armas, no como acabado mockup.

### En curso al 18-dic-2026 01:39
- **Fase 1 — interfaz**: tema RmlUi «dripus» con HUD de orbes rojo/azul con
  marco dorado, barra de skills/pociones, minimapa circular, chat,
  ventanas de piedra con dorados, logo y login propios. La UI de MuMain ya
  es RmlUi con temas; un tema nuevo hereda y funciona mayormente sin
  recompilar. Orbes y minimapa circular pueden exigir C++.
- **Fase 2 — modelos en el cliente**: meter el golem de piedra .glb como
  monstruo vía overlay glTF de MuMain (soporte documentado para
  monstruos, con contrato estricto de huesos/clips) y probar un personaje
  jugable (caballero oscuro base con ropa). **Para personajes jugables el
  soporte glTF no está confirmado**: plan A extender glTF, plan B exportar
  BMD; se decide con la prueba.
- **Poda a 8**: paso servidor pendiente (arriba).
- **Respaldo GitHub**: paquete armado y verificado, **1.789 archivos,
  273 MB**, solo creación propia, sin secretos (se redactó una clave local
  que venía en un informe), ningún archivo sobre el límite de GitHub.
  Repo privado `exe2027/dripus` creado vacío y verificado. La subida va en
  partes comprimidas menores a 25 MB por la web de GitHub (la vía normal
  del conector solo acepta texto hasta 16 MiB y SSH está bloqueado por el
  proxy de la VM), más documentos y scripts sueltos para leer sin
  descargar. Conviene refrescar el overlay de cliente y las capturas
  cuando cierren Fase 1 y 2, antes de dar la subida por final.

### Documentos de trabajo ya existentes (en `docs/` del respaldo)
- `ARQUITECTURA-Y-PLAN-CLIENTE.md`: arquitectura y planificación completa
  de modificación del cliente, fases 0 a 7 con criterio de listo.
- `AUDITORIA-Y-LLUVIA-DE-IDEAS.md`: auditoría contra código real y 42
  ideas priorizadas (10 imprescindibles, 20 recomendables, 12 de lujo).
- `DIRECCION-DE-ARTE.md`, `FASE0-RESULTADO.md` (redactado),
  `GUIA-DOCKER-DESKTOP-PC.md` (para cuando el usuario tenga PC).

## 4. Planificación por fases 0 a 7

Cada fase cierra solo con evidencia verificable (captura/video en vivo o
conteo medido), nunca con «debería funcionar».

### Fase 0 — Servidor + cliente sin cambios ✅ COMPLETA
- Objetivo: probar que el motor corre de punta a punta en local.
- Listo verificado: servidor andando, cliente compilado, login hecho,
  personaje dentro del mundo moviéndose, capturas y video entregados.

### Fase 1 — Interfaz y HUD propio 🔄 EN CURSO
- Objetivo: que la pantalla deje de verse MU: tema RmlUi Dripus, orbes
  rojo/azul, minimapa circular, chat, logo, login y selección propios,
  textos en español (incluye la recompilación con el overlay de
  localización y el título de ventana DRIPUS).
- Listo cuando: captura en cliente corriendo con HUD de orbes y logo
  Dripus, sin logos ni nombres MU en imagen; lo que exija C++ queda
  listado con archivo exacto si no entra por tema.
- Siguiente paso inmediato: terminar el tema, recompilar una sola vez
  juntando interfaz + localización + título, capturar para el celular.

### Fase 2 — Primeros modelos propios en el cliente 🔄 EN CURSO
- Objetivo: golem de piedra .glb como monstruo visible en el mundo y un
  personaje jugable propio (caballero oscuro base con ropa, sin set ni
  alas).
- Listo cuando: captura/video en cliente con el golem animado
  (idle/walk/attack) y el personaje propio moviéndose; o, si personajes
  no están soportados por glTF, límite exacto documentado con evidencia y
  plan B (exportar BMD o extender glTF) con pasos concretos.
- Siguiente paso inmediato: cerrar la prueba del golem y dictaminar la vía
  de personajes.

### Fase 3 — Las 7 clases × evoluciones por capas
- Objetivo: las 7 clases jugables con cuerpo+ropa y equipo/alas por tier
  equipables encima, evoluciones ligadas a las quests de clase de la
  plantilla (niveles 150/220/380/400 en MU; re-escritas como quests
  épicas propias).
- Listo cuando: las 7 clases se crean, entran al mundo y se les equipa
  set, arma, escudo y alas de cada tier con captura por clase; la
  evolución se gana en quest, no viene pegada al modelo.
- Siguiente paso: depende del dictamen de Fase 2 sobre la vía de modelos.

### Fase 4 — Monstruos y NPC propios
- Objetivo: reemplazar los modelos heredados por el pack propio (16
  monstruos, 4 NPC, mascotas lobo/cuervo), con spawns por mapa.
- Listo cuando: cada mapa muestra sus monstruos propios animados y los NPC
  de la Capital (herrero, mercader, guardia, sacerdote, sacerdotisa de
  quests) funcionan; conteo de modelos heredados visibles = 0 en los 8
  mapas.

### Fase 5 — Los 8 mapas en el cliente
- Objetivo: los 8 mapas 256×256 cargando en el cliente con su terreno,
  objetos, spawns, NPC y portales; poda a 8 cerrada también en servidor.
- Listo cuando: se puede viajar entre los 8 mapas y ningún otro mapa es
  alcanzable ni visible en warps; minimapas propios; la Capital se parece
  al mockup de plaza (fuente, fragua, puesto de pociones, faroles).
- Siguiente paso inmediato: ejecutar el paso servidor de la poda cuando
  el servidor se pause, y adaptar el primer mapa (Capital) con el editor
  in-game.

### Fase 6 — Ítems, efectos y audio en vivo
- Objetivo: catálogo de 182 ítems dado de alta en servidor y cliente con
  iconos y modelos, efectos de skills propios, y el audio nuevo escuchado
  dentro del cliente corriendo.
- Listo cuando: ítems equipables visibles en personaje e inventario,
  skills con efecto y sonido propios, y prueba de escucha en vivo de
  música por mapa y efectos clave.

### Fase 7 — Pulido y prueba jugable
- Objetivo: pasada de arte en serio sobre el sistema que ya funciona,
  empezando por **una clase en calidad final** comparada contra el mockup
  para juicio del usuario antes de aplicar a todo; balance para población
  chica; tutorial e historia por mapa si él los aprueba.
- Listo cuando: el usuario juzga la clase de prueba contra su mockup y
  aprueba el nivel; sesión jugable completa ingreso → quest → evolución
  grabada en video con movimiento real.

## 5. Decisiones pendientes del usuario

Pedirlas de a poco, en opciones a/b/c con impacto y costo, sin apilarlas
todas. Ninguna bloquea las fases en curso salvo que se indique.

1. **Eventos**: podar a 3 con foco (recomendado en la auditoría) vs todos
   los de la plantilla (Blood/Chaos Castle, Devil Square, Illusion
   Temple, Doppelganger, Imperial Guardian, Kanturu, Crywolf, Castle
   Siege, invasiones) vs ninguno por ahora.
2. **Rates**: generosos / medios / oficiales de MU. Incluye la propuesta
   de mejora de ítems sin destrucción.
3. **Alas**: solo por evolución (recomendado; calza con el mockup y el
   sistema por capas) vs crafteables como en MU vs ambas. Ojo: en la
   plantilla las alas son ítem crafteable; falta cerrar la regla de
   obtención, no el formato (ya son ítem equipable por tier).
4. **Reglas PvP**: dónde se puede pelear, karma PK, duelos.
5. **Resets**: sí o no (en la plantilla no existen; sería sistema nuevo).
6. **Alcance**: prototipo privado para siempre vs publicar algún día.
   Esto define si entra la ruta legal limpia (cliente nuevo, p. ej. Godot,
   hablando el protocolo OpenMU con glTF propios). Con MuMain + Data de
   Webzen **no se puede publicar ni comercializar** (ver riesgos).
7. **Hosting 24/7**: solo cuando haya algo jugable y él levante la orden
   de solo-local. Antes no proponerlo como hecho.
8. Menores: mago oscuro como monstruo enemigo sí/no; tutorial e historia
   por mapa; economía temprana y mundo vivo (ideas de la auditoría).

## 6. Cómo reconstruir, qué quedó fuera y riesgos

### Reconstrucción desde el repo
Resumen; el paso a paso completo está en el `README.md` del respaldo:

1. Clonar **OpenMU** de su repo oficial (MIT) y levantar el servidor
   (Docker all-in-one en un PC con Docker Desktop, guía en
   `docs/GUIA-DOCKER-DESKTOP-PC.md`; o directo con .NET + PostgreSQL como
   se hizo en la VM). Clave: `RESOLVE_IP=loopback` para juego local.
2. Bajar el **cliente MuMain** de su repo original y compilarlo
   (preset con editor). Advertencia de licencia abajo.
3. Aplicar encima, en orden, lo del respaldo: overlay de audio completo,
   scripts de renombrado y poda, overlay de localización al recompilar,
   tema de interfaz, overlay glTF de modelos, packs de assets e ítems,
   datos de los 8 mapas.
4. Conectar el cliente al servidor local (puerto 44406, IP
   `127.127.127.127`) con una cuenta de prueba de la plantilla.

### Qué quedó fuera del respaldo y por qué
- **Cliente MuMain completo** (fuentes sin licencia + carpeta Data de
  Webzen + binarios compilados, ~3,7 GB): material ajeno, no se copia a
  la cuenta del usuario. Se vuelve a bajar de su repo original.
- **OpenMU completo**: es MIT y público; se clona de su repo oficial.
- Herramientas (Blender, .NET, ~2,2 GB), imagen de servidor extraída,
  base de datos local, logs y la mayoría de capturas/videos de fases
  (queda una selección). Todo eso se regenera o se reinstala.
- Los JSON ya renombrados dentro de la Data del cliente: datos de
  plantilla con nombres cambiados; los scripts incluidos los regeneran
  sobre un cliente fresco.
- Ningún secreto: sin claves, sin tokens, sin credenciales del usuario.
  Las cuentas de prueba son las de la plantilla de OpenMU.

### Riesgos honestos
- **Licencia (el mayor)**: MuMain es un fork de las fuentes filtradas del
  cliente Season 5.2 de MU, modernizado, **sin licencia**; la carpeta
  Data es contenido de Webzen. Sirve como prototipo privado y referencia,
  **no como base legal de un juego publicable o comercial**. La vía limpia
  futura es un cliente nuevo (p. ej. Godot) hablando el protocolo OpenMU
  (MIT) con modelos glTF propios. OpenMU servidor sí es MIT y usable.
- **Arte final vs base**: todo el arte 3D actual es low-poly procedural de
  prototipo. Llegar al nivel del mockup (concept art detallado) exige
  proporciones heroicas, armaduras con piezas y ornamentos, caras, pelo,
  texturas pintadas, materiales metálicos, alas con plumas/membrana e
  iluminación nocturna cálida. No prometer fidelidad AAA. La prueba de una
  clase en calidad final es el punto de juicio antes de escalar.
- **Personajes glTF sin confirmar**: MuMain soporta .glb para monstruos
  según su documentación; para personajes jugables no está confirmado.
  Fase 2 lo dictamina; el plan B es exportar BMD o extender el cargador.
- **Sigue pareciendo MU hasta reemplazar lo visible**: nombres y audio ya
  son propios; interfaz, modelos, mapas e ítems están en reemplazo. No
  decir «ya es Dripus» hasta que las capturas lo muestren.
- **Sculta es GPL-3.0**: considerar si algún día se publica algo que lo
  incorpore. Hoy solo genera geometría base de props.
- **Entorno**: Docker no corre en la VM del asistente (límite del sandbox,
  verificado; no reintentar sin cambio de entorno). La generación de
  video por IA está bloqueada por región para esa cuenta; el video se
  produce localmente.

## 7. Forma de trabajar con el usuario

- Habla **español**; llamarlo **«hijo»** (juega con que el asistente se
  llama GOD). Registro directo, sin rodeos ni frases de relleno.
- **Decisiones con opciones a/b/c automáticamente**, con impacto y costo,
  sin esperar a que las pida. Sus decisiones son de una o dos palabras y
  son finales; no re-litigarlas.
- **Validar antes de decir «listo»**: pruebas en verde + verificación en
  condiciones reales (captura/video en vivo, conteos medidos) + su
  revisión cuando corresponde. Reportar ceros, bloqueadores y excepciones
  sin redondear. Si algo sigue siendo plantilla, decirlo antes de que él
  lo note.
- Él revisa desde el **celular**: entregas visuales revisables en teléfono
  (capturas PNG, videos MP4 cortos), nada que exija PC para avanzar.
- Para video exige **movimiento real**: rechaza imágenes fijas con
  zoom/paneo y recortes desplazándose como si fueran video.
- Cuando aprende algo técnico quiere la **verdad profunda y detallada, por
  capas**, no solo instrucciones. Ante su insistencia de que algo es
  posible, intentar el camino alternativo acotado antes que un «no»
  definitivo.
- **No mezclar chats ni temas**: este proyecto es su propio hilo; Drippy,
  DRIPPZY y el resto de su vida van en los suyos.
- Credenciales solo por tarjeta segura, nunca por chat ni capturas. Nada
  se expone a internet sin su sí expreso (orden vigente: solo local).
- Si trae un reel o repo nuevo preguntando «¿nos sirve?», investigarlo de
  verdad (qué es, licencia, límites) y dar veredicto con prueba si se
  puede, como se hizo con Sculta.

---

## Addendum 2026-12-18 20:16 — paquete de respaldo actualizado

Plan aprobado 20:15: frente offline respaldo GitHub. Paquete en
`dripus-repo/` actualizado solo con creación propia (planes, mockups,
catálogos, audio propio, assets propios, scripts, docs de
estado/reconstrucción), sin MuMain/Data de Webzen, sin secretos, sin
BD local, sin logs ni herramientas. Handoff para otra máquina en
`HANDOFF-RECONSTRUCCION.md`; inventario y verificación automática en
`MANIFIESTO.md` + `scripts/verificar_respaldo.py`. **No subido a
GitHub en esta pasada**: la subida por tandas la ejecuta/verifica el
padre. Cola serial de cliente y frentes offline vigentes:
`docs/COORDINACION-PLAN-APROBADO.md`.

## Addendum 2026-12-18 23:47 — monstruos híbridos 16+4 cerrados

20/20 referencias, TripoSR local, GLB con rig idle/walk/attack/die,
hoja validada imagen por imagen y overlay v13 sobre v12 con los 20
slots Monster. Cliente real serial cargó sin rechazos de modelo
(4 capturas Capital); primer plano NPC/dragones pendiente por
contención/OOM de otros frentes, no por modelos. Detalle y defectos
en `catalogos/monstruos-hibridos/RESULTADO-MONSTRUOS-HIBRIDOS.md`.
Ampliación a 55 tipos usados + NPC 27/23 roles + poblar más los 8
mapas: plan en `catalogos/monstruos-hibridos/PLAN-55-TIPOS-Y-POBLACION.md`,
pendiente hoja mockup 55+23 para juicio del dueño antes de masa.
Reglas: alas solo ítem equipable (quest no pone alas visibles);
lobo vikingo mascota exclusiva separada, no en skin ni por defecto.
