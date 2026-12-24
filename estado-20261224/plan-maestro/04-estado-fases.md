# Dripus — Plan maestro 24-dic-2026
## 04 · Estado, fases y todo lo mostrado

> Corte de este estado: **24 de diciembre de 2026**, con la masa de 463 GLB
> medida al corte de las **00:07**. Este documento separa tres cosas que no
> se mezclan: lo **verificado** (se vio funcionando o se contó pieza por
> pieza), lo **en curso** (se está produciendo, todavía sin verificación
> final) y lo **pendiente** (no empezado o bloqueado). Nada de lo que está
> en curso o pendiente se presenta aquí como listo.

---

## 1. Todo lo mostrado / existente hasta hoy

Inventario completo de lo que existe, en qué estado está cada bloque y qué
evidencia lo respalda. Los números son los reales al corte; donde un número
tiene defectos conocidos, los defectos van escritos al lado, no escondidos.

### 1.1 Arte de sets (ropa por pieza)

| Bloque | Cantidad | Estado | Evidencia / defecto conocido |
|---|---|---|---|
| Imágenes «ropa sola» (solo la prenda, sin personaje entero) | 700 | Hecho, con defectos | Conteo completo. Dentro de las 700 hay **22 imágenes truncadas** que hay que regenerar o descartar antes de usarlas como base definitiva. |
| GLB de piezas de set producidos en Kaggle | 700 | Hecho, con defectos | Conteo completo de archivos. Defectos ya detectados: **21 guantes con un solo guante** (falta el par: debe ir un guante en cada brazo), **15 armaduras por revisar** y **5 botas por revisar**. Esos 41 casos no están aprobados. |
| Sets v8 «fiel» | — | Hecho | Versión v8 aplicada como línea fiel al diseño de referencia. |
| Pies v7 | — | Hecho | Corrección de pies en su versión v7, incorporada. |
| Trazo blanco corregido v9 | — | Hecho | El trazo blanco que se veía mal quedó corregido en v9. |
| Proyección 2D v10 — piloto vikingo | 1 piloto | **Aprobado** | El piloto vikingo con proyección 2D v10 fue aprobado. Es un piloto: aprueba el método, no aprueba automáticamente los 140 sets. |
| Masa de 140 sets con proyección 2D v10 | 140 | **En curso** | Producción en marcha a partir del piloto aprobado. No se declara terminada hasta verla montada y revisada set por set. |

Regla que ya quedó fijada y no se negocia en las fases siguientes: **solo
ropa por pieza** (casco, armadura, guantes, pantalón, botas; alas aparte),
nunca el personaje entero y nunca cortar donde Muse quiera.

### 1.2 Objetos, monstruos y mapa (imágenes / modelos 2D)

| Bloque | Cantidad | Estado | Evidencia / nota |
|---|---|---|---|
| Imágenes de objetos | 533 | Hecho (imagen) | Existen las 533 imágenes. Que exista la imagen no significa que el objeto ya esté en 3D ni montado en el juego. |
| Monstruos, modelos únicos en 2D | 207 | Hecho (2D) | 207 modelos únicos identificados en 2D. Su paso a GLB forma parte de la masa de 463 (ver 1.3) y todavía no está verificado. |
| Objetos de mapa | 64 | Hecho (inventario) | 64 objetos de mapa catalogados. Falta su montaje en los mapas con colisión (fase 6). |

### 1.3 Masa de 463 GLB (armas, escudos, alas, monstruos)

Composición exacta de la masa:

| Categoría | Cantidad |
|---|---|
| Armas | 140 |
| Escudos | 71 |
| Alas | 45 |
| Monstruos | 207 |
| **Total** | **463** |

Estado al corte del **24-dic 00:07**:

- **En curso** en Lightning y Colab, en paralelo.
- **Sin piloto de color verificado al corte.** Esto es importante: la masa
  avanza, pero todavía no hay un piloto de color revisado y aprobado que
  garantice que el color de los 463 saldrá bien. Producir en masa sin ese
  piloto verificado es el riesgo número uno de esta fase (ver §4).
- **Kaggle, cuenta sebamontes: bloqueada** por cuenta nueva. Esa vía no
  produce hasta que se desbloquee.
- **Kaggle, cuenta cachodev: cuota agotada**, vuelve el **viernes 25-dic a
  las 21:00, hora de Chile**. Antes de esa hora no se cuenta con esa cuota.

Por tanto: la masa de 463 **no está terminada ni verificada**. Está en
producción con dos vías activas (Lightning/Colab), una bloqueada
(sebamontes) y una en espera de cuota (cachodev, 25-dic 21:00 Chile).

### 1.4 Cliente: interfaz, inventario y presentación

| Bloque | Estado | Evidencia / defecto conocido |
|---|---|---|
| Identidad HUD dorada, sin turquesa | **Aplicada** | La HUD ya se ve dorada y sin turquesa en el cliente. Que esté aplicada no cierra la decisión de paleta final (ver §5.5). |
| Cámara 850 | **Aplicada** | Cámara fijada en 850 como distancia por defecto. |
| Monedas Droins (normal) y Runas (shop) | **Aplicadas en cliente** | Los nombres Droins/Runas ya están en el cliente. Ojo: los textos del servidor todavía dicen otra cosa (ver abajo). |
| Inventario: pieza alineada en su casilla | **Hecho** | Cada pieza cae alineada dentro de su casilla. |
| Inventario: giro al pasar el mouse (hover) + vista de detalle | **En curso** | Se está trabajando el giro en hover y la vista de detalle. No verificado todavía. |
| Corona GM | Aplicada, **con defecto** | La corona existe pero **flota**: no está asentada donde debe. Pendiente de corrección de posición. |
| Aura +13 | Aplicada, **con defecto** | El aura +13 deja una **mancha roja opaca** que hay que limpiar. No está aprobada así. |
| Marcador de punto en el mapa | **No verificado** | No hay fotografía/captura que lo muestre funcionando. Sin esa evidencia, se cuenta como no verificado, aunque el código exista. |
| Textos del servidor | **Pendiente** | El servidor todavía muestra textos en inglés y la moneda antigua «Zen». Pendiente pasarlos a los textos propios y a Droins/Runas. |
| Login estilo LoL | **Mockup hecho, no implementado** | Existe el diseño (mockup) del login animado estilo LoL. No está metido en el cliente. |

### 1.5 Nombres, estadísticas y poderes

| Bloque | Estado | Evidencia / nota |
|---|---|---|
| Nombres / stats / poderes de los 70 | **En curso, con catálogo** | El trabajo de los 70 (nombres, estadísticas y poderes) avanza apoyado en su catálogo. No cerrado. |
| Casteo de poderes verificado | **5 de 224 activos** | Solo **5 poderes** tienen el casteo verificado en el cliente, de **224 activos**. Los otros 219 no están verificados; no se puede decir que «los poderes funcionan» en general. |

### 1.6 Audio

| Bloque | Estado | Evidencia |
|---|---|---|
| Audio propio | **918 / 918** | El conteo está completo: 918 de 918 piezas de audio propias. Es el bloque más cerrado del proyecto. Que el audio exista no significa que cada sonido ya esté asignado y probado en su momento del juego (eso entra en la fase 9). |

---

## 2. Tabla resumen: hecho verificado / en curso / pendiente

### Hecho y verificado

| Qué | Evidencia |
|---|---|
| 700 imágenes «ropa sola» | Conteo completo (con 22 truncadas señaladas, ver defectos). |
| 700 GLB de piezas de set (Kaggle) | Conteo completo de archivos (con 41 casos defectuosos señalados). |
| Sets v8 fiel + pies v7 + trazo blanco v9 | Versiones aplicadas. |
| Proyección 2D v10, piloto vikingo | Piloto aprobado. |
| 533 imágenes de objetos | Conteo completo. |
| 207 monstruos únicos en 2D | Conteo completo. |
| 64 objetos de mapa catalogados | Inventario completo. |
| HUD dorada sin turquesa | Aplicada y visible en cliente. |
| Cámara 850 | Aplicada como defecto. |
| Droins / Runas en el cliente | Nombres aplicados en cliente. |
| Inventario: pieza alineada en casilla | Alineación comprobada. |
| Audio propio 918/918 | Conteo completo. |
| Casteo verificado | 5 poderes, comprobados uno a uno. |
| Reset al nivel 600 (decisión usuario 24-dic) | Configuración BD aplicada: MaximumLevel 600 y RequiredLevel de reset 600, con respaldos `*_backup_20261224_reset600`; script `reset-600-20261224/aplicar_reset600.sql`. |

### En curso (produciéndose, sin verificación final)

| Qué | Dónde / cómo | Qué falta para darlo por hecho |
|---|---|---|
| Masa de 463 GLB (140 armas, 71 escudos, 45 alas, 207 monstruos) | Lightning + Colab en paralelo | Piloto de color verificado, conteo final 463/463 y revisión visual por categoría. |
| Masa de 140 sets con proyección 2D v10 | A partir del piloto vikingo aprobado | Ver los 140 montados y revisados, no solo generados. |
| Nombres / stats / poderes de los 70 | Con su catálogo | Cierre del catálogo y aplicación en el juego. |
| Inventario: giro en hover + detalle | Cliente | Verlo funcionando en captura/video del cliente real. |

### Pendiente (no hecho, bloqueado o con defecto abierto)

| Qué | Situación exacta |
|---|---|
| 21 guantes de un solo guante | Defecto: falta el segundo guante. Regenerar. |
| 15 armaduras y 5 botas por revisar | Revisión pendiente; no aprobadas. |
| 22 imágenes truncadas (de las 700) | Regenerar o descartar. |
| Kaggle sebamontes | Bloqueada por cuenta nueva. |
| Kaggle cachodev | Cuota agotada; vuelve vie 25-dic 21:00 Chile. |
| Piloto de color de la masa 463 | Sin verificar al corte 24-dic 00:07. |
| Corona GM | Flota; corregir posición. |
| Aura +13 | Mancha roja opaca; limpiar. |
| Marcador de punto en el mapa | Sin fotografía; no verificado. |
| Textos del servidor (inglés / Zen) | Pasar a textos propios y Droins/Runas. |
| Login estilo LoL | Solo mockup; falta implementar en el cliente. |
| Casteo de 219 poderes | De 224 activos, solo 5 verificados. |
| Reset 600 en vivo | Falta reiniciar servidor para cargar la configuración y probar en cliente que nivel 400 ya no resetea y 600 sí; cliente asume maestro desde 400 (`kMasterExperienceUnlockLevel`, total +400) y eventos con techo 400: revisar tramo 401–600. |
| Montaje de los 140 sets en su slot con número propio | Fase 4; depende de la masa y de los nombres. |
| Monstruos/NPC montados, mapas con objetos y colisión, historia/quests/eventos, economía/crafteo/guilds/comercio | Fases 5–8; no empezadas como bloque cerrado. |

---

## 3. Fases ordenadas, con dependencias

El orden no es decorativo: cada fase entra cuando la anterior le entrega lo
que necesita. Saltarse una dependencia es como se produjo en masa sin
piloto de color verificado; este plan lo evita poniendo la verificación
como puerta de salida de cada fase.

### Fase 1 — Identidad

- **Qué se hace:** cerrar la identidad visual y de nombres del juego:
  HUD dorada sin turquesa (ya aplicada), paleta, Droins/Runas, cámara 850.
- **Depende de:** nada; es la base. Ya está avanzada.
- **Puerta de salida:** identidad aplicada en el cliente y visible en
  captura real (HUD y cámara ya cumplen; la paleta final queda sujeta a la
  decisión del usuario, §5.5).
- **Bloquea a:** todo lo visual que venga después (sets, login, video),
  porque si la paleta cambia tarde, hay que repintar.

### Fase 2 — Nombres, estadísticas y poderes (los 70)

- **Qué se hace:** terminar el catálogo de los 70: nombre propio, stats y
  poderes de cada uno.
- **Depende de:** fase 1 (los nombres responden a la identidad).
- **Estado:** en curso, con catálogo.
- **Puerta de salida:** catálogo cerrado y aplicado; cada uno de los 70 con
  su nombre, stats y poderes definidos sin huecos.
- **Bloquea a:** fase 4 (montaje de sets: cada set se monta con su número
  propio, y ese número sale de este catálogo) y fase 7 (quests y eventos
  usan estos nombres y poderes).
- **Nota de verificación:** definir los poderes no es verificarlos. El
  casteo hoy está verificado en 5 de 224; la verificación completa de
  casteo es trabajo propio dentro de esta fase y de la validación final.

### Fase 3 — Masa de 463 GLB

- **Qué se hace:** producir los 463 GLB: 140 armas, 71 escudos, 45 alas y
  207 monstruos, en Lightning/Colab (y Kaggle cachodev cuando vuelva la
  cuota el 25-dic 21:00 Chile; sebamontes sigue bloqueada).
- **Depende de:** fase 1 (paleta/identidad) y de un **piloto de color
  verificado** antes de dar la masa por buena.
- **Estado:** en curso, sin piloto de color verificado al corte 24-dic 00:07.
- **Puerta de salida:** (a) piloto de color aprobado; (b) conteo 463/463
  por categoría (140/71/45/207); (c) revisión visual de una muestra de cada
  categoría en el cliente, a distancia de juego real. Sin (a), la masa
  puede seguir produciéndose, pero no se declara válida.
- **Bloquea a:** fase 4 (armas/escudos/alas se montan junto a los sets) y
  fase 5 (los 207 monstruos GLB son la materia prima de monstruos/NPC).

### Fase 4 — Montaje en slot de los 140 sets, cada uno con su número propio

- **Qué se hace:** montar los 140 sets pieza por pieza en su slot
  correspondiente, cada set con su número propio según el catálogo, con
  alas como ítem separado (nunca pegadas al cuerpo). Incluye cerrar los
  defectos conocidos de las piezas: 21 guantes de un solo guante, 15
  armaduras y 5 botas por revisar, y las 22 imágenes truncadas si alguna
  alimenta un set.
- **Depende de:** fase 2 (número propio de cada set), fase 3 (armas,
  escudos y alas que acompañan al set) y de la masa de 140 sets v10
  terminada.
- **Puerta de salida:** los 140 sets vistos montados en el cliente, de cerca
  y a distancia de juego, sin piezas flotantes ni cortes mal hechos; los 41
  casos defectuosos corregidos o reemplazados.
- **Bloquea a:** fase 8 (economía: no se puede poner precio ni crafteo a un
  set que no está montado y numerado).

### Fase 5 — Monstruos y NPC

- **Qué se hace:** montar los 207 monstruos (de la masa GLB) en su slot y
  poblar los NPC, reemplazando en su sitio, sin dejar modelos antiguos.
- **Depende de:** fase 3 (los 207 GLB de monstruo) y fase 2 (nombres/stats
  que los acompañan).
- **Puerta de salida:** monstruos y NPC visibles en el cliente en su mapa,
  distinguibles a distancia de juego, con su nombre propio.
- **Bloquea a:** fase 6 (los mapas se pueblan con estos monstruos) y fase 7
  (quests que piden cazar o hablar con alguien concreto).

### Fase 6 — Mapas: objetos y colisión

- **Qué se hace:** colocar los 64 objetos de mapa en los mapas y darles
  colisión (que el personaje no atraviese casas, árboles ni objetos), con
  el marcador de punto del mapa funcionando y fotografiado.
- **Depende de:** fase 5 (población de los mapas) y del inventario de 64
  objetos de mapa ya catalogado.
- **Puerta de salida:** recorrido real por los mapas en el cliente:
  objetos en su sitio, colisión comprobada chocando contra ellos, y
  captura del marcador de mapa funcionando (hoy no existe esa foto).
- **Bloquea a:** fase 7 (la historia y las quests ocurren en estos mapas).

### Fase 7 — Historia, quests y eventos

- **Qué se hace:** historia propia, cadena de quests y eventos, usando los
  nombres/poderes de la fase 2, los monstruos/NPC de la fase 5 y los mapas
  de la fase 6.
- **Depende de:** fases 2, 5 y 6.
- **Puerta de salida:** al menos la cadena principal jugable de principio a
  fin en el cliente, sin textos del servidor en inglés ni «Zen» en el camino
  (eso lo limpia la fase 9, pero la quest no se aprueba con textos ajenos).
- **Bloquea a:** fase 8 (las recompensas de quest alimentan la economía).

### Fase 8 — Economía, crafteo, guilds y comercio

- **Qué se hace:** economía en Droins/Runas, crafteo, guilds y comercio
  entre jugadores, con precios y recetas sobre los sets/objetos ya montados
  y numerados.
- **Depende de:** fase 4 (sets montados con número propio), fase 7
  (recompensas) y de que los textos del servidor ya digan Droins/Runas
  (fase 9 puede adelantarse en este punto concreto).
- **Puerta de salida:** comprar, craftear y comerciar probado en el cliente
  con Droins/Runas de principio a fin, sin que aparezca «Zen» en ninguna
  pantalla del flujo.
- **Bloquea a:** la validación final (no se valida un juego cuya economía no
  cierra).

### Fase 9 — Audio y textos

- **Qué se hace:** asignar y probar el audio propio (918/918 ya existe) en
  su momento del juego, y pasar todos los textos del servidor del inglés y
  «Zen» a los textos propios con Droins/Runas.
- **Depende de:** fases 5–8 en lo que toca a dónde suena cada cosa y qué
  texto muestra cada sistema; el inventario de audio ya está completo, así
  que esta fase es de asignación y prueba, no de producción.
- **Puerta de salida:** recorrido con sonido en el cliente y barrido de
  textos: cero mensajes del servidor en inglés y cero «Zen» visibles.
- **Bloquea a:** validación final.

### Fase 10 — Login y video

- **Qué se hace:** implementar en el cliente el login animado estilo LoL
  (hoy solo existe el mockup) y el video de presentación.
- **Depende de:** fase 1 (identidad cerrada: el login es la primera pantalla
  y debe llevar la paleta final) y de que exista juego que enseñar
  (fases 4–6 como mínimo para el video).
- **Puerta de salida:** login funcionando en el cliente real (no en el
  mockup) y video grabado del juego real, sin material de otros juegos.
- **Bloquea a:** solo a la presentación pública; no bloquea el juego en sí.

### Fase 11 — Validación final y GitHub

- **Qué se hace:** validación completa en las condiciones reales del
  usuario (su cliente, su pantalla, distancia de juego real): sets,
  monstruos, mapas con colisión, quests, economía, audio, textos, login;
  verificación de casteo más allá de los 5 de 224 actuales; corrección de
  defectos abiertos (corona GM que flota, mancha roja del aura +13,
  marcador de mapa fotografiado). Y subida completa a GitHub de todo lo
  propio, con las instrucciones para reconstruir lo que no puede subirse.
- **Depende de:** todas las fases anteriores.
- **Puerta de salida:** lista de verificación punto por punto en verde,
  con evidencia (capturas/video del cliente real) y el repo al día. Solo
  después de esta puerta se puede decir «listo».
- **Bloquea a:** la decisión de publicar (§5.2), que no se toma antes.

### Mapa de dependencias en una línea

Identidad (1) → Nombres/poderes (2) → Masa 463 (3) → Montaje 140 sets (4)
→ Monstruos/NPC (5) → Mapas y colisión (6) → Historia/quests/eventos (7)
→ Economía/crafteo/guilds/comercio (8) → Audio/textos (9) → Login/video
(10) → Validación final + GitHub (11).

Las fases 2 y 3 pueden avanzar en paralelo (de hecho ya lo hacen), y la 9
puede adelantarse en el barrido de textos «Zen»/inglés porque la fase 8 lo
necesita. El resto respeta el orden: montar antes de nombrar, o poblar
antes de producir, genera retrabajo.

---

## 4. Riesgos

1. **Masa sin piloto de color verificado.** Los 463 GLB se están produciendo
   sin que al corte del 24-dic 00:07 exista un piloto de color aprobado. Si
   el color sale mal, el defecto se multiplica por 463 y hay que reprocesar
   la masa entera. Mitigación: verificar el piloto de color ya, antes de
   que la masa avance más; si el piloto falla, se corrige el proceso, no
   los 463 archivos uno a uno.
2. **Cuota y bloqueos de GPU gratuita.** Kaggle sebamontes está bloqueada
   por cuenta nueva y cachodev no recupera cuota hasta el vie 25-dic 21:00
   Chile. La masa depende hoy de Lightning/Colab: si una sesión se cae, el
   ritmo cae con ella. Mitigación: mantener las vías en paralelo y descargar
   y contar los GLB por lotes, no al final.
3. **Defectos ya conocidos en las piezas de set.** 21 guantes de un solo
   guante, 15 armaduras y 5 botas por revisar y 22 imágenes truncadas. Si
   esos casos entran al montaje de los 140 sets sin corregirse, el defecto
   se ve en el personaje puesto. Mitigación: la fase 4 no se cierra con
   esos 41 casos abiertos.
4. **Verificación de poderes muy corta.** 5 casteos verificados de 224
   activos es un 2 %: el resto puede fallar en animación, daño o tiempos
   sin que nadie lo haya visto. Mitigación: verificar por bloques durante
   la fase 2 y cerrar el conteo en la validación final, sin afirmar que
   «los poderes funcionan» hasta entonces.
5. **Defectos visuales abiertos que se normalizan.** Corona GM flotante,
   mancha roja opaca del aura +13 y marcador de mapa sin fotografiar. Son
   pequeños, pero si se dejan, llegan a la validación final como «siempre
   estuvo así». Mitigación: están listados como pendientes con nombre
   propio y entran en la puerta de salida de la fase 11.
6. **Textos del servidor en inglés / «Zen».** Mientras existan, cualquier
   captura del juego muestra identidad ajena y moneda antigua, y la
   economía (fase 8) no puede cerrarse. Mitigación: barrido completo en la
   fase 9, adelantable.
7. **Licencia de los 7 GLB de personaje.** Si el origen/licencia de esos 7
   GLB no permite publicar, todo lo construido encima (140 sets montados
   sobre ellos) queda limitado a uso local. Es una decisión del usuario
   (§5.1) y condiciona la de publicar (§5.2): conviene resolverla antes de
   la fase 11, no después.
8. **Espalda en la proyección 2D.** El piloto vikingo v10 está aprobado,
   pero la masa de 140 sets hereda lo que la proyección haga con la espalda
   de cada set. Si la espalda se ve mal en sets con capas/alas, el defecto
   se repite 140 veces. Mitigación: decisión del usuario (§5.3) y revisión
   de espaldas en la puerta de salida de la fase 4.
9. **Paleta sin cerrar.** La HUD dorada sin turquesa ya está aplicada; si la
   paleta final cambia después de producir sets, login y video, hay
   repintado masivo. Mitigación: cerrar la paleta en la fase 1 (§5.5).

---

## 5. Decisiones que solo puede tomar el usuario (a / b / c)

Cada decisión con su impacto y su costo. Hasta que el usuario elija, el
plan avanza por las vías que no dependen de esa elección, pero no se cierra
la fase que la necesita.

### 5.1 Licencia de los 7 GLB de personaje

- **a) Confirmar origen y licencia que permite publicar.** Impacto: se
  puede publicar con esos personajes. Costo: el tiempo de comprobarlo y
  guardar la prueba.
- **b) Reemplazar los 7 GLB por personajes propios.** Impacto: cero duda
  legal, pero hay que producir 7 personajes nuevos y remontar los 140 sets
  sobre ellos. Costo: alto en tiempo de GPU y de montaje (fase 4 se repite).
- **c) Mantener los 7 GLB solo en local, sin publicar.** Impacto: el juego
  avanza igual en local; la publicación queda bloqueada hasta resolver a)
  o b). Costo: ninguno ahora; la decisión vuelve antes de publicar.

### 5.2 Publicar o no publicar

- **a) Publicar** (cuando la fase 11 esté en verde). Impacto: el juego sale
  al público; exige licencia resuelta (5.1), identidad cerrada y validación
  completa. Costo: soporte, servidores y exposición legal si algo quedó sin
  resolver.
- **b) No publicar: juego solo local.** Impacto: cero riesgo legal y cero
  costo de servidores; nadie más lo juega. Costo: el trabajo no se muestra
  ni genera comunidad.
- **c) Publicar una versión cerrada de prueba** (poca gente, acceso
  controlado). Impacto: se prueba con jugadores reales sin abrir del todo.
  Costo: montar el acceso cerrado y atender a esos jugadores; la licencia
  sigue necesitando estar resuelta.

### 5.3 Espalda en la proyección 2D (v10)

- **a) Aceptar la proyección 2D v10 tal cual para los 140 sets**, como en el
  piloto vikingo aprobado. Impacto: la masa de 140 sigue sin fricción.
  Costo: si alguna espalda se ve mal, se acepta o se corrige caso a caso.
- **b) Pintar la espalda por separado** en cada set. Impacto: espalda
  cuidada set a set. Costo: mucho más tiempo por set; la masa de 140 se
  alarga.
- **c) Híbrido: proyección v10 en general y espalda pintada solo en los sets
  donde se nota** (capas, alas, diseños de espalda protagonistas). Impacto:
  equilibrio calidad/tiempo. Costo: hay que revisar las 140 espaldas para
  decidir cuáles entran en el grupo pintado.

### 5.4 Icono de inventario

Hoy la pieza ya cae alineada en su casilla; el giro en hover y la vista de
detalle están en curso. La decisión es qué se ve en la casilla:

- **a) Modelo 3D de la pieza en la casilla, girando al pasar el mouse, con
  detalle al hacer clic.** Impacto: se ve la pieza real, coherente con el
  set puesto. Costo: más carga de render en el inventario; es lo que ya
  está en curso.
- **b) Icono 2D fijo en la casilla y modelo 3D solo en la vista de detalle.**
  Impacto: inventario ligero y legible de un vistazo. Costo: hay que
  producir el icono 2D de cada pieza.
- **c) Solo icono 2D, sin modelo 3D en el inventario.** Impacto: lo más
  simple y rápido. Costo: no se ve la pieza real hasta ponérsela; se pierde
  el trabajo de giro/detalle ya en curso.

### 5.5 Paleta final

La HUD dorada sin turquesa ya está aplicada; falta cerrarla como definitiva
o ajustarla antes de que login, video y repintados la hereden:

- **a) Cerrar la paleta actual (dorada, sin turquesa) como final.** Impacto:
  todas las fases visuales producen ya sobre la paleta definitiva. Costo:
  ninguno; lo aplicado queda.
- **b) Ajustar la paleta ahora** (tonos concretos a cambiar). Impacto: el
  ajuste se hace una vez, antes de la masa visual que falta. Costo: repintar
  lo ya aplicado que cambie de tono.
- **c) Dejar la paleta abierta y decidir al final.** Impacto: se sigue
  produciendo sin cerrar. Costo: si al final cambia, el repintado afecta a
  sets, HUD, login y video a la vez; es la opción más cara si se ejerce.

---

## 6. Lo que NO se afirma en este documento

Para que quede por escrito: a la fecha de corte **no** está terminada la
masa de 463 GLB, **no** hay piloto de color verificado de esa masa, **no**
están montados los 140 sets en su slot, **no** está verificado el marcador
de mapa, **no** está implementado el login estilo LoL (solo el mockup),
**no** están limpios los textos del servidor (inglés/«Zen»), la corona GM
**flota**, el aura +13 **tiene la mancha roja**, y del casteo de poderes
solo están verificados **5 de 224**. Todo eso tiene su fase y su puerta de
salida arriba; hasta pasarla, no se dice «listo».
