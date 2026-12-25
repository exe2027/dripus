# Dripus — Guía completa para Claude (2026-12-25)

Hola, Claude. Trabajas en el PC del usuario; Muse trabaja en su VM.
Esta guía es todo el contexto para que no se pierda nada entre los dos.
El paquete binario del merge (Data fusionada, SQL, parche de código,
mockups) se entrega aparte por un LINK.md que recibe el usuario en su
chat — nunca va en este repo público. Si en el cliente del usuario
siguen apareciendo los personajes antiguos, es porque ese merge nunca
llegó a su PC; con el paquete se corrige.

## Qué es Dripus

Juego medieval propio hand-painted sobre plantilla OpenMU/MuMain (solo
scaffold interno, identidad propia: nada de MU/Webzen, nada turquesa
dominante). 7 clases con evoluciones (Shadow Knight, Dark Sage, Elf
Huntress, Ice Knight, Viking, Orc Brute, Witch), 8 mapas 256×256,
monedas **Droins** (normal) y **Runas** (tienda), **reset nivel 600**,
PvP libre con castigo, rates generosos, sin cajas. Lore: el dios
murió, su sangre cayó en el valle y late; «Las alas se ganan. El
nombre se paga.»

**Mockup aprobado por el usuario el 2026-12-24: «Así estaría
genial».** Es el objetivo visual: Capital cálida, personaje grande y
distinguible, set hueso/bronce/rubí, alas grandes opacas de plumas
separadas, arma y escudo en mano/antebrazo, guantes y brazos juntos,
corona dorada con rubíes, HUD dorado cálido, minimapa circular, sin
globo MU y sin turquesa. Vocabulario visual que el usuario pidió
aplicar: procedural noise, normal mapping, roughness mate, subsurface
suave donde ayude a leer — sin volverlo fotorrealista/PBR. Los 116
mockups del chat van en el paquete binario (`mockups/`).

## Reglas que mandan

- **Merge general, no parches sueltos.** Un solo Data, un solo
  `ModelFiles.json` en formato objeto. Quedan todos los reemplazos
  GLB dichos; no se deshace un cambio aprobado al montar otro.
- **Todo hand-painted**: personajes, sets, alas, monturas, monstruos,
  mapas, NPC, interfaz/login, textos, cursor, minimapa, barra, orbes.
  Difuso mate, siluetas gruesas legibles en vista isométrica, sin
  espalda sin pintar, sin fotorrealismo.
- **Generado ≠ montado ≠ validado.** Nada se dice «listo» sin foto
  grande en cliente real comparada contra el mockup. La vista en vivo
  del usuario manda sobre tests y reportes. Nada antiguo como
  progreso; foto chica no sirve para juzgar.
- **Reemplazar como por como** sobre la plantilla (espada por espada),
  heredando rig/animaciones. Alas, arma, escudo, set y mascota son
  ítems separados, nunca fusionados al cuerpo.
- **El set va sobre el cuerpo**, nunca lo reemplaza: cara, pelo,
  brazos, manos y piel fuera del set se ven. Guantes+brazos continuos
  hombro→muñeca. Sets únicos por clase; VIP universales.
- **Monstruos y mascotas volumétricos 3D** como los personajes. La
  proyección 2D plana es placeholder etiquetado, no arte final.
- **GPU en paralelo, cliente en serie.** Kaggle no queda parado;
  aprovechar las 30 h de cuota. Una sola cuenta Google para
  Kaggle/Colab salvo orden contraria. Nada pago sin su sí.
- Credenciales solo por tarjeta segura; nunca claves en chat ni en
  este repo. Entregas con links en **.md** con URLs en texto plano.
- Explicar completo y en palabras simples: el usuario no es
  desarrollador de juegos; su decisión en una o dos palabras es final.

## Cómo se hizo todo (para no deshacerlo)

### Proyección 2D directa (alas, ítems, props, placeholder monstruos)

Silueta+UV desde el diseño 2D, textura = píxel exacto del diseño, sin
Paint. Replicado a **719/719 GLB**: alas 45, armas 140, escudos 71,
ítems 80, monstruos 287, props de mapa 64, props NPC 32. Para piezas
planas es el método aprobado por el usuario (las alas así le
quedaron «de maravilla»). Para monstruos/mascotas es solo placeholder:
de perfil se lee cartón y el usuario lo rechazó como final.

### Alas opacas (45/45)

Dos causas raíz ya resueltas, no reintroducir:
1. El slot de ala dibuja mesh0/mesh1 en capa glow aditiva y quema el
   color: va **dummy en la capa glow y el ala real en mesh2 sólido**.
2. El loader **ignora `alphaMode`** y mezcla con el alfa de la textura
   embebida, que era el alfa de silueta 2D (media ~0.29): por eso se
   veían transparentes. Corrección: **alfa de textura 255 en todo
   píxel**, material OPAQUE, metálico 0 / roughness 0.85, escala
   ×1.2, semiancho máx. 167 como el ala del mockup. QA 45/45 alfa
   mínimo 255. Al clonar el modelo a los ítems 200–244 hay que
   **preservar el efecto/glow del slot** y la precompensación de color
   para su luz cálida; quitarla fue parte del lavado anterior.

### Armas, escudos, guantes+brazos, corona

- La geometría se escribió en coordenadas locales BMD (z arriba)
  dentro del GLB, pero el loader mapea glTF (x,y,z) → MU (x,−z,y): el
  largo se volvía profundidad y la pieza salía miniatura en los pies.
  Fix: **swap de ejes (x,z,−y)** en el GLB.
- El escudo con rig extra ignora el punto de enlace y pesaba a la
  pelvis (disco en la cintura): **repesado a la articulación extra
  del antebrazo**, vertical 85×118. De frente se lee de canto; falta
  rotación fina por slot.
- Guantes: mangas/brazos articulados añadidos, hombro→muñeca, pesos
  UpperArm→Forearm→Hand en ambos lados.
- Corona dorada con rubíes **fusionada dentro del casco equipable**,
  sentada sin flotar, sin globo MU ni marca GM. Límite: debajo queda
  capucha roja, no pelo largo como el mockup.

### Cuerpos nuevos (7 clases, 35 GLB)

Los 7 GLB pintados que entregó el usuario, partidos en 5 piezas por
región (casco/armadura/pantalón/guantes/botas), pesos transferidos al
rig plantilla (82 animaciones heredadas), textura original sin
repintar. Se montan con los símbolos `MODEL_BODY_*_CLASS01..07 /
201..207 / 301..307` que el cliente ya soporta. Validados en
selección sin equipo, 7/7 distinguibles. Pendiente: foto en
movimiento/ataque (posibles costuras) y cara/brazos con set puesto.
**Etiquetas de imagen corregidas**: 1000019640 Dark, 9641 Witch,
9642 Elf, 9643 Viking, 9644 Orc, 9645 Ice, 9646 Shadow. Las viejas
estaban cruzadas; renombrar todo GLB de clase de Kaggle según esto.

### Merge general (581 modelos / 448 GLB)

Capas fusionadas: parche fusionado + cuerpos + fondo real + mascotas
+ Look mapa 74. Un único `ModelFiles.json` **formato objeto**
`{formatVersion, models}`: Monster 205, Item 238, Player 105,
Object1 17, Object75 9, Skill 7 (las 7 monturas). Sin
`MODEL_WEBZEN_MARK`, **0 archivos referenciados faltantes** (ver
`MANIFIESTO-MERGE.json`). Incluye 45 alas opacas, 7 sets de clase,
equipo mockup, barra como el mockup, HUD dorado, ítems 80,
monstruos 205 placeholder, props Capital 17, fondo sin sepia,
mascotas 7 placeholder. Instalado y validado en el cliente de Muse;
en el PC del usuario entra con el paquete binario aparte.
Ojo: con la tabla completa de 581 el cliente puede morir OOM en
máquinas con poca RAM (precarga ~1 GB de GLB sin compactar);
compactación pendiente. Si pasa, avisar antes de borrar nada.

### Fondo de selección/login sin sepia

Historia completa para no repetirla: primero se repintó la paleta
(«me cambiaste el tono, no el fondo» — rechazado); después geometría
nueva tipo catedral pero con grading sepia y personajes poco visibles
(«se ve pésimo, no te pedí el color sepia» — rechazado). Causas raíz:
la escena de selección es mundo 74 pero **lee archivos
World75/Object75** (`serverMap+1`), y el cielo de selección es negro
en código, así que el grading cálido lo volvía marrón/sepia.
Corrección en el merge: `grading.strength` 0.1, mood día claro mapa
74 en `Render/Look.json`, niebla celeste, luz neutra y balance de
blancos en tiles y texturas del fondo. Resultado: piedra neutra,
cielo negro limpio, cuerpos nuevos grandes y visibles. Límites: la
catedral se lee chica al fondo (no es el mockup), sigue un objeto
turquesa flotante.
El usuario propuso **video de fondo en loop que no se note el loop**,
también para la entrada/login «y cosas así». MuMain no trae decoder
de video; hoy la animación es llamas de antorchas/lámparas + idle de
personajes. Video real exige código nuevo (decoder o flipbook
ping-pong sin loop visible): decisión pendiente, no darlo por hecho.

### Barra inferior e HUD

La primera barra fue rechazada («del asco»). La del merge: cuerpo
compacto centrado 42% del ancho, oscuro cálido con doble borde
dorado, dos filas de slots de 48px (habilidades arriba, QWER +
pociones abajo), medallón central con escudo/rubí/corona/alas, EXP
fina dorada sobre la barra. HUD sin globos rojo/azul: retrato
circular dorado, PV/PM/EXP cortos, minimapa circular grande con
marco dorado y marcadores sin turquesa. Dato técnico: el arte OZT de
2048 supera el límite del loader (1024) y destruye el alfa; HUD va a
1024 máx.

### Mascotas/monturas

Mapeo correcto: Fenrir rojo/azul/negro-dorado/violeta → dragones de
esos colores; Caballo Oscuro → lobo con armadura; Dinorant → oso con
armadura; Uniria → unicornio. Las del merge son proyección 2D
inflada, **PLACEHOLDER 2D** rechazado como final; las volumétricas
van por Kaggle (dataset `dripus-mascotas-correctas`, ver estado).
Causa raíz de montaje: el cliente no aceptaba símbolos de montura en
`ModelFiles.json`; se agregó `kMountSymbols` en
`ModelFileSymbols.cpp` y hay que **recompilar el cliente** — la Data
sola no basta en el PC. En plaza (zona segura) la montura se oculta:
verificar fuera. Nombres UI aún dicen Fenrir/dinorante/caballo
oscuro: renombrar en SQL pendiente. Las 14 mascotas de clase no
tienen slot: pendientes.

### Monstruos

Los 205 montados en el merge son proyección inflada con esqueleto del
slot y clips procedurales (respirar, balanceo, embestida, retroceso,
caída): funcionan y se combate con ellos, pero de perfil son cartón
y el usuario ordenó volumétricos «igual que los personajes». Faltan
2 de 207 por slot inexistente en la plantilla (`molt`, `maya`) y los
80 de bioma propio no tienen slot/definición. Los volumétricos se
producen en Kaggle Hunyuan3D-2.1 por lotes de 20 (conteos exactos y
cadena en `ESTADO-KAGGLE-Y-DECISIONES.md`): 01–40 hechos, QA 14/40,
v26 corriendo 41–60, después mascotas correctas y 61–80 en adelante.
Aún no entran en el merge: hay que descargarlos, juzgarlos en foto y
montarlos por lote.

### Sets, ítems, orbes, poderes

- Sets igual-2D: 674/700 piezas proyectadas, 116/140 sets completos
  como GLB estáticos; solo los **7 sets de clase** están cableados y
  validados en cliente (grupos 7–11 nº 200–206). Cablear ítem a ítem
  los 140 sets, 140 armas y 71 escudos sigue pendiente. Defectos de
  ropa conocidos: 21 guantes sin un guante, 5 botas y 15 armaduras en
  revisión, 22 imágenes truncadas.
- Ítems 80: cableados grupo 14 nº 170–249 con SQL idempotente, pero
  **no verificados visibles en inventario**. No darlos por buenos.
- Orbes de poderes: 70 (10 por clase), grupo 15 nº 37–106, aprender
  con clic derecho. El cableado GLB por `file:` rompía el arranque
  del cliente; quedó placeholder. **Por recablear con símbolo
  válido** y verificar arranque + aprender + lanzar antes de
  afirmarlos. Aura +9 dorada / +13 coral limpia sin turquesa ya
  validada; inventario con rotación al hover y detalle en español.
- Reset 600 está en configuración de BD; falta la ventana
  servidor-detenido con respaldo y prueba en vivo (nivel 400 no
  resetea, 600 sí) y textos Zen→Droins en servidor.

### Efectos / Effekseer

El usuario mandó un reel de una skill de Effekseer para agentes y
dijo «Usalos». **La skill externa NO se instaló ni se ejecutó**: la
descarga falló una verificación de seguridad de ejecución; no se
copió a skills ni se corrió su instalador. Antes de instalarla hay
que revisar código/licencia o tener autorización expresa del usuario
para ese repo exacto. Además MuMain no tiene runtime Effekseer: un
`.efk` no suena directo; toca exportar flipbook/texturas o integrar
runtime. Piloto propio ya hecho: flipbook «Ruby Judgment» (64 frames)
lanzado en cliente real, pero en spot saturado y con el personaje
tapado: prueba carga/lanzamiento, no efecto final. Falta piloto
limpio en escena despejada y flipbooks por clase.

### Servidor en el PC del usuario

OpenMU en Docker + Postgres. Lecciones pagadas: el dump **no lleva
roles** de Postgres (los roles se crean con la clave local del `.env`
del usuario, nunca claves en chat); `IpResolver=Loopback`
desconectaba al elegir servidor; un `ModelFiles.json` en formato
lista rompía el cliente («the file must contain a JSON object») — el
merge ya va en formato objeto. El usuario ya entró al juego en su PC;
lo que veía antiguo era la Data vieja, no un error suyo.

## Errores ya cometidos (no repetirlos)

1. Entregar paquetes por separado (cliente sin servidor, Data sin
   montar) y decir «listo» sin verificar en sus condiciones. El
   paquete llega completo, llegar-y-montar, o no se entrega.
2. Mostrar material antiguo como progreso (alas viejas, fondo viejo,
   jinete antiguo con mascotas nuevas). Solo se muestra lo nuevo
   montado y validado, en foto grande.
3. Confundir tono con fondo, set con cuerpo, proyección plana con 3D
   volumétrico, y rotular mal animales/clases. Verificar el original
   antes de nombrar; los mapeos corregidos están arriba.
4. Lanzar masa GPU sin piloto ni registro, duplicar lotes entre
   Kaggle/Colab, y dejar Kaggle parado. Lotes disjuntos de 20,
   piloto primero, conteo exacto por lote, cadena sin esperar orden.
5. Filtrar un dataset por nombre sin verificar que contiene las
   piezas (v25 «mascotas» = 4 monstruos lobo). Assert de lista exacta
   por nombre antes de gastar GPU.
6. Responder telegráfico. El usuario pidió explicaciones completas;
   su mensaje corto no autoriza respuestas cortas ni ambiguas.
7. Estimar tiempos sin mostrar la cuenta. Tasa medida, conteo y
   división, siempre.

## Qué falta, en orden de impacto

1. **Instalar el merge en el PC del usuario** (paquete binario aparte)
   y verificar con el checklist de abajo, foto grande por punto.
2. **Mascotas y monstruos volumétricos Kaggle**: terminar la cadena
   (v26 41–60 → v27 mascotas 7 → 61–80 … 201–207), descargar por
   lote, montar en cliente y juzgar en foto/video con movimiento.
   Son ~9 lotes ≈ 23 h de GPU al ritmo medido; la cuota se renueva
   hoy 21:00 Chile.
3. **Cableado ítem a ítem**: 140 sets, 140 armas, 71 escudos, 45 alas
   (200–244 ya en SQL, falta revalidar en cliente), nombres/detalle
   propios en inventario; ítems 80 visibles; orbes recableados.
4. **Fondo selección/login**: acercarlo al mockup (catedral/plaza con
   presencia, cuerpos protagonistas) y decidir la ruta de animación
   sin loop visible (flipbook ping-pong vs decoder).
5. **Efectos por clase** limpios + decisión Effekseer (revisar repo
   con seguridad o seguir con flipbooks propios).
6. **Mapas**: 7 biomas sin piloto completo, props rotados/repintados,
   marcador de mapa visible, objeto turquesa flotante fuera, banner
   de zona que cruza al personaje.
7. **Compactación GLB** del merge (~1,1 GB) con texturas sólidas
   embebidas en todo material sin textura (si no, el cliente pinta
   blanco), probada en cliente antes de masificar.
8. Ventana SQL/textos/reset con servidor detenido y respaldo;
   recorrido grabado final solo con material nuevo validado.

## Instalación del merge en el PC (paso a paso, en orden)

El paquete binario trae `cliente/Data/`, `servidor/*.sql`,
`codigo/ModelFileSymbols-monturas.patch`, `mockups/` y su propia
`GUIA-CLAUDE.md`. No aplicar parches sueltos anteriores encima ni
debajo: este merge los reemplaza a todos.

1. Cerrar el cliente. Respaldar la carpeta `Data` actual completa
   (renombrarla, no borrarla).
2. Copiar `cliente/Data/` del paquete **encima** de la `Data/` del
   cliente, fusionando carpetas y reemplazando archivos. No borrar el
   resto de la Data: es overlay completo del merge, no la Data base
   entera. Confirmar que es la Data que usa el ejecutable que se abre.
3. Servidor: aplicar `servidor/01-alas-sets.sql` y luego
   `02-items80.sql` contra la BD (idempotentes, se pueden correr más
   de una vez) y reiniciar el servidor.
4. Monturas: aplicar `codigo/ModelFileSymbols-monturas.patch` en
   `MuMain/src/source/Data/GameData/ModelData/ModelFileSymbols.cpp`
   (tabla `kMountSymbols` + búsqueda en `FindModelFileSymbol`) y
   **recompilar el cliente**. Sin esto el ejecutable ignora los
   símbolos de montura y sigue mostrando las viejas aunque la Data
   esté bien.
5. Abrir el cliente y verificar con el checklist, foto grande de
   cada punto, y reportar qué se ve de verdad.

## Checklist de verificación (foto grande de cada uno)

- [ ] Selección de personajes: cuerpos **nuevos** grandes y
      distinguibles por clase (Shadow, Dark, Elf, Viking, Ice, Orc,
      Witch), fondo plaza/catedral **sin tono sepia**. Si se ven los
      antiguos, la copia del paso 2 no quedó sobre la Data del
      ejecutable (revisar ruta del .exe).
- [ ] Capital: HUD dorado, barra inferior compacta como el mockup,
      minimapa circular, sin globo MU.
- [ ] Alas: equipar un ala (grupo 12 nº 200–244), grande, **opaca**,
      plumas separadas, caminando de frente y de espaldas.
- [ ] Mascotas: **fuera de zona segura** (en plaza se ocultan):
      Cuerno de Fenrir → dragón; Dinorant → oso; Caballo Oscuro →
      lobo; Uniria → unicornio. Si salen las viejas, falta el paso 4.
      Son placeholder 2D hasta que entren las volumétricas Kaggle.
- [ ] Set de clase equipado con cara/brazos visibles bajo el set,
      guantes y brazos continuos.
- [ ] Monstruos en el spot al sur de la plaza (124,170): se ven los
      nuevos y se puede combatir (placeholder proyectado, perfil
      cartón; volumétricos en producción Kaggle).
- [ ] Inventario: piezas por slot con detalle en español al hover.
