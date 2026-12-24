# PROMPT COMPLETO PARA CLAUDE — DRIPUS (24-dic-2026)

Copia y pega todo este documento a Claude. No resume: está todo, lo bueno,
lo malo y lo que falta. Si algo contradice el repo, manda este prompt y
después el repo.

---

Eres el arquitecto/ingeniero senior que me va a ayudar a terminar **Dripus**.
Lee primero el repo público **https://github.com/exe2027/dripus** (commit
de referencia `4fd4935289ba2a38cb879ab1236169e479b0bfd6`, más este archivo
`PROMPT-COMPLETO-CLAUDE.md` cuando esté subido). El repo guarda diseño,
catálogos, informes y arte propio en texto; NO contiene MuMain/Data de
Webzen, ni secretos, ni el arte pesado (GLB/imágenes de masa viven local y
en datasets de Kaggle). No me pidas eso ni lo inventes.

Tu trabajo: darme **soluciones ordenadas, ejecutables y verificables**, en
orden de impacto, sin rehacer lo que ya funciona, sin reinventar la rueda
(usa cómo lo resuelven WoW, League of Legends y MU, investigado y citado),
y diciendo con honestidad qué NO se puede cerrar en el plazo. Nada de
promesas vacías: cada solución con causa raíz, pasos exactos, cómo se
valida en cliente real y qué evidencia lo prueba.

**Plazo que puse: 15 horas para terminarlo** (desde el 24-dic-2026 ~05:34
Chile). Sé honesto: qué núcleo jugable y mostrable queda listo en 15 h y
qué no, con horas estimadas por frente. No me digas «todo listo» si no es
verdad.

## 1. Qué es Dripus

MMORPG medieval dark-fantasy adulto, propio, hand-painted estilo WoW/LoL/
Ragnarok, construido sobre **OpenMU (servidor) + MuMain (cliente) solo como
plantilla interna privada de desarrollo**, sin licencia comercial. Nada
chileno, nada pixel-art, nada cajas/loot-boxes, nada look Blender/PBR.
Identidad, nombres, lore, arte, música y textos propios; **sin copyright**:
nada de MU/Webzen/Dragon Ball/WoW/LoL copiado tal cual (nombres, logos,
audio, sets exactos). Versiones propias cercanas cuando una referencia
inspira. Hoy es **solo local**, no publicado; el repo público es respaldo/
lectura, no lanzamiento. Licencia Hunyuan3D (Tencent) a revisar territorios
si algún día se publica global (UE/Reino Unido/Corea fuera según registro).

Tagline: **«Las alas se ganan. El nombre se paga.»**
Gancho lore v3: un dios murió, su sangre (la **Gota de Rubí**) cayó al
valle y latió; siete pueblos llevan mil años peleando por lo que cada uno
escuchó en ese latido, y ahora late más rápido, y tu nombre ya está en la
lista de cobro. Villano trágico **Casimir Vell, el Primer Deudor**: vendió
su nombre para detener la guerra y quiere recuperarlo; visible desde
nivel 1 en la silla vacía del Consejo con la **Corona del Consejo** dorada
con rubíes (diseño 2D aprobado, «Me encanto»): quien la porta no manda,
responde. Misterio central: qué dice la última palabra de la frase, quién
vendió su nombre, por qué la Gota late más rápido cada año. Final abierto
por temporadas (sellar/completar/reescribir la frase). Video publicitario
del lore ya terminado: 6 min 24 s, narración español, subtítulos, sin
fecha ni promesa de publicación. Pilares tipo WoW/LoL exigidos: identidad
visual propia, personajes memorables, lore por capas, mundo vivo,
progresión clara, comunidad, actualizaciones constantes, arte hand-painted
estilizado, y **que se vea siempre bien, cerca y de lejos**.

## 2. Diseño cerrado (no reabrir sin mi sí)

### Clases (7, nombres en inglés, evoluciones por quest)
- Shadow Knight → Blade Warden → Blade Sovereign (Capital/Valle)
- Dark Sage → Soul Sage → Archmage (Ciudad Sumergida)
- Elf Huntress → Elf Muse → Elf Queen (Selva Oscura)
- Ice Knight → Frost Duelist (Cumbres Heladas)
- Viking → Wolf Emperor (Islas del Cielo)
- Orc Brute → Fist Tyrant (Desierto Ceniza)
- Witch → Blood Witch → Void Witch (Volcán Infernal)

Tamaños base aprobados: orco 2,10 m, vikingo 2,02, guerrero 1,90, mago
hielo 1,84, mago oscuro 1,82, elfa 1,72, bruja 1,68. Con set puesto, todos
con silueta comparable y distinguible. Cada clase nace en su región;
Capital e Inframundo son de todos. **7 imágenes base oficiales mías** son
la referencia de ropa base humilde, rostro, pelo, barba y colores (Dark
Sage violeta, Witch rojo, Elf verde, Viking, Orc, Ice celeste, Shadow
cuero). Hoy en cliente **todavía no se ven así** sin set: cuerpo plantilla
oscuro, sin rostro/pelo/barba/orejas propios. Eso hay que arreglarlo.

### Mapas (8, 256×256)
Rubyheart Vale (Capital/Valle de las Quests), Frostspire Peaks (Cumbres
Heladas), Sunken City of Mirath (Ciudad Sumergida), Gloomgrove Wilds
(Selva Oscura), Ashen Desert (Desierto Ceniza), Skyward Isles (Islas del
Cielo), Embermaw Volcano (Volcán Infernal), The Hollow Below (Mazmorra
Inframundo, mapa final compartido). Regla visual pedida: suelo de manchas
grandes, caminos de piedra cálida, casas con techo de color por región,
árboles de copa pintada, agua con brillo/espuma, niebla por bioma, luz
cálida/faroles, props con historia, minimapa ilustrado igual al mapa real,
bordes de montañas pintadas, contraste personaje/suelo, monstruos oscuros,
jefes con aura, NPC con signo de quest dorado, loot con luz por rareza.

### Reglas de juego
- **Reset a nivel 600, no 400** (mi orden). En BD ya está 600; falta
  reiniciar servidor y probarlo en vivo (400 ya no resetea, 600 sí) y
  resolver tramo 401–600 en cliente/eventos (maestro se calcula +400,
  varios eventos techo 400). Curva nivel 600 ≈ 43.954.118.080 exp.
- PvP libre con castigo, rates generosos, **eventos todos**, resets con
  eco del nombre que el Cobrador colecciona.
- Monedas: **Droins** (normal) y **Runas** (shop). Mensajes de servidor
  aún dicen «Zen» e inglés: hay que renombrar/traducir.
- Alas, arma, escudo, set y mascota/montura: **ítems equipables separados,
  nunca pegados al cuerpo**. La evolución cambia rostro/pelo/ropa base,
  no alas ni arma.
- **Todo hand-painted en todo el cliente, sin excepción**: personajes,
  sets, alas, monturas, monstruos, NPC, mapas, objetos, interfaz/login,
  textos, cursores, minimapa, barra, orbes. Diffuse-only, mate, sin PBR
  fotorrealista, sin espalda sin pintar, sin vertex-color borroso final.
  Estilo LoL/WoW clásico/Torchlight: siluetas gruesas legibles en vista
  cenital/isométrica. **Paleta cálida dorada** (HUD denso tipo WoW clásico:
  marcos oscuros con dorados cálidos, minimapa circular grande arriba
  derecha, misiones a la derecha, chat abajo izquierda, barras abajo);
  **el turquesa quedó fuera como acento dominante** porque «no le da un
  toque muy bueno» y «aún se parece al MU». No teñir sets con paleta global.
- **El set manda visualmente** (fiel a su imagen 2D/3D: piezas, colores,
  manchas, delineado, silueta), **pero el personaje se ve debajo** donde
  el set abre: cara, brazos, manos, pelo y piel visibles; si el set está
  rajado o tiene manga corta, se ve el personaje debajo. El set va encima,
  no reemplaza el cuerpo.
- Inventario: **cada pieza como en su 2D**, alineada con la casilla,
  **gira en 3D al pasar el mouse y muestra detalle** en español (nombre,
  clase, nivel, defensa/ataque, durabilidad, rareza, mejora +0..+13).
- Cámara de juego **850 permanente** (elección delegada a Muse bajo mi
  requisito: todo distinguible en pantalla). Config HD: 1920×1080,
  Enhanced, anisotrópico 16, AA 4; en Classic el cliente apaga filtrado.
- Video con movimiento real; imágenes fijas con zoom/paneo no cuentan
  como gameplay. Los mapas se construyen, no se sustituyen por imágenes.

### Poderes y orbes
- Plantilla: 387 poderes definidos; **224 activos = 32 por clase, misma
  cantidad por raza, sin cruces incoherentes** (elfo solo Elf, hielo Ice,
  sangre/vacío Witch, sombra/espada Shadow, alma/arcano Dark Sage,
  lobo/tierra Viking, puño/brasa Orc; genéricos como variante temática con
  nombre propio). 157 pasivos de árbol maestro, 6 utilidad, **85 armas
  con poder propio** (14 poderes distintos; al equipar aparece en barra,
  al desequipar desaparece, sin consumir orbe).
- **Cada poder es un orbe-ítem, color por clase**: rubí Shadow, violeta
  Dark Sage, esmeralda Elf, celeste hielo Ice, ámbar dorado Viking,
  naranja brasa Orc, magenta sangre Witch. Diseño 2D de los 7 orbes
  aprobado («Perfecto»). Usar/equipar el orbe aprende el poder; detalle
  hover con nombre, clase, nivel, daño, maná, cooldown. Niveles 1–600.
- Catálogo nombres/detalles: **956 entradas validadas, 0 duplicados, 0
  nombres MU/Zen** (140 sets×5 piezas=700, 140 armas, 71 escudos, 45
  alas), nombres propios en inglés, descripción español, rareza
  Common→Mythic, nivel, stats, durabilidad, mejora +0..+13 (aura +9
  dorada, +13 coral/dorada). 70 poderes principales con animación real
  asignada. **Casteo verificado en cliente: parcial** (Shadow Crimson
  Slash/Blood Storm/Ruby Judgment, Sage Void Bolt y 5 iniciales); no
  afirmar que los 224 castean hasta probarlos uno por uno. SQL de
  renombre por raza listo, **no ejecutado** por cliente/servidor ocupados.
- VFX: no desde cero salvo ultimates. Reutilizar efectos que funcionan
  recoloreando por color de orbe/clase, tamaño, velocidad y textura
  hand-painted; flipbooks libres con licencia verificada (CGHEVEN 118,
  uso comercial y recolor permitidos pero **sin redistribuir crudos, no
  van a GitHub**; Kenney Particle Pack CC0; OpenGameArt solo CC0 verificado
  uno por uno; PVFX Foundry descartado por pixel-art). 224 poderes = 23
  familias visuales × 7 colores. Piloto VFX propio Shadow rubí creado por
  código (GIF, flipbook 8×8, textura OZJ); **casteo en cliente bloqueado
  por memoria, sin verificar que se vea en juego**. Editor recomendado:
  Effekseer (no está en la VM) + Blender.
- Movimientos/ataques: 7 clases traen 82 clips cada una **idénticos entre
  sí, plantilla heredada, ninguno propio todavía**; monstruos 12
  animaciones por modelo plantilla. Falta: estela de arma color de clase,
  idle con respiración, ritmo por clase (Orc pesado, Elf ligera), captura
  daño/muerte por clase, clips propios solo en ultimates.

## 3. Arte producido (conteos reales, con defectos)

- **Sets**: 140 sets (Shadow 38 incl. 15 BK, Elf 21, Dark 18, Ice 17,
  Viking 16, Witch 16, Orc 14), **700 imágenes de ropa sola** (casco/
  armadura/guantes/pantalón/botas, 140 de cada uno, PNG 1024 fondo
  `#808080`, luz plana, prenda sola sin cuerpo/cara/manos/piel) y **700
  GLB pintados** vía Kaggle/Hunyuan3D-2 (cascos 140/140 OK; guantes 119 OK
  + **21 defectuosos con un solo guante** —debe ir un guante en cada
  brazo—; armaduras 125 OK + 15 revisar; pantalones 140/140; botas 135 OK
  + 5 revisar). **22 imágenes truncadas en el borde** a regenerar con
  margen. Sets VIP universales aparte (adamantium, lava, oro, nieve, Aura
  Cian). Alas/capas: 45.
- **Proyección 2D v10/v11**: superficie frontal de cada pieza recibe el
  píxel exacto de su imagen 2D (error de color frontal ~35→0,2–0,3;
  silueta IoU casco 0,87, armadura 0,86, pantalón 0,83, botas 0,70,
  guantes 0,31 por pose). v10 aplicada a 674/700 piezas; piloto Viking
  aprobado («aplica a los 140»). v11 construida (espalda/perfil derivados
  del propio 2D espejado, costura suave, sombra de contacto, delineado
  suave, silueta más gruesa), **validación en cliente en cola**. Honesto:
  espalda es pintura derivada, no reverso real; perfil es barrido lateral.
  Receta CPU ~30 s/pieza, sin GPU. **No rehacer todo de nuevo**: la receta
  se aplica sobre lo hecho; solo se regenera lo defectuoso.
- **Objetos**: 533 imágenes (armas 140, escudos 71, alas/capas 45 vista
  trasera, monturas 7 + mascotas 14, monstruos 64 + jefes 16, props NPC/
  ciudad 32, mapa extra 64, ítems 80) + 64 objetos de mapa por bioma
  (8 biomas × casa01/02, árbol01/02, fuente, estatua, prop01/02). Total
  inicial catalogado **1.297 imágenes**. Masa nace de celdas 400–512 px
  escaladas a 1024 (pilotos 1024 nativos): sirve para 3D, no textura
  final nativa.
- **Monstruos**: plantilla 423 entradas/547 números (303 monstruos, 111
  NPC, 8 trampas); monstruos = **212 modelos únicos** (variantes comparten
  modelo, difieren color/escala). **207/207 modelos únicos diseñados en
  2D hand-painted** objeto solo + 80 propios por bioma = 287 criaturas.
  Fuera de imagen única: 21 cuerpo de personaje, 3 sin modelo, bola y
  puerta. Algunos se leen tiernos; kentauros es jinete, no centauro.
- **NPC**: **73 únicos, ninguno igual**, inventados por oficio y mapa, cada
  uno con set de trabajo en vez de cuerpo genérico, nombre propio y frase
  (Capital 12, Cumbres 9, Sumergida 9, Selva 9, Desierto 9, Islas 8,
  Volcán 8, Inframundo 9). **66 listos para GPU, 7 en HOLD a regenerar**
  (animal fusionado, Lirien cola de sirena + turquesa, Pluma Real con
  alas, caras negras no visibles).
- **Masa 3D 463** = alas 45 + armas 140 + escudos 71 + monstruos 207,
  Hunyuan forma+Paint, GPU gratuita en paralelo. Paquetes extra listos:
  monturas/mascotas 21, props NPC 32, mapa bioma 64, mapa extra 64,
  ítems 80 (=261) + NPC 73. Después: montaje en cliente por slot.
- **7 GLB pintados míos** (guerrero, mago oscuro, elfa, mago hielo, orco,
  bruja, sample=vikingo): una malla, sin huesos, manos vacías. No
  repintarlos; reemplazar heredando animaciones. Origen/licencia aún sin
  confirmar antes de publicar.

### Pipeline 3D que sí funciona (no romperlo)
Imagen decide ~80%: objeto centrado, **RGBA con alfa** (fondo gris sin alfa
= losa gris como parte del objeto = blob gris, ese fue el error del lote
Lightning: 60 GLB, 56/60 grises, ~140 grises descartados, no montar),
silueta 86%, misma imagen preparada para forma y Paint, Paint completo
`tencent/Hunyuan3D-2` difusa 2048, 6 vistas, steps forma 8/octree 380,
caras por tipo 4.000–6.000, limpieza de flotantes conservando componentes
de prenda (guantes/botas el par completo), **Metallic 0 / Roughness 0,85 /
doble cara**, **ningún material GLB sin textura embebida** (el cargador
del cliente pinta blanco el material sin imagen: ese era el trazo blanco),
**sin post de saturación/posterizado** (acumulado ×1,22+×1,38+×1,15≈×1,93
volvió pelaje marrón naranja, gemas cian neón, oro amarillo: colores que
no calzan), QA dura: color **relativo a la fuente** (textura no más gris
que su imagen ni sobresaturada; umbral absoluto rechazaba grises legítimos
por diseño: 29 grises, 31 bajos, 147 saturados de 207), no blob esférico,
≤4 componentes grandes; fallo reintenta otra semilla y no cuenta listo.
`transformers==4.49.0`, `diffusers==0.32.2` fijados (5.20.2 rompe DINOv2).
Checklist imagen: A-Pose brazos 35–45°, fondo plano `#808080`/`#FFFFFF`,
luz plana albedo, 1024+, frente+espalda si se puede, difusa 1024/2048,
limpiar islas conservando volumen, preservar UV o rebake, verificar
pairing modelo↔textura sin caché, sin molde rombo pecho/espalda.

## 4. Estado en cliente (validado jugando vs papel)

Validado: login/mundo/movimiento, 8 mapas, spawns/NPC/jefes/rates/PvP/
eventos/resets base, audio propio 918/918, HUD cálida dorada sin turquesa
dominante, minimapa ilustrado 8/8, Droins/Runas en inventario/tienda
preview, cámara 850, sets 7 clases puestos +0/+9/+13, inventario pieza por
casilla girando en hover con detalle español (giro suave sin verificar en
cliente por falta de librería entonces), pies sin efecto elástico (hueco
botas 10,4; distancia en ciclo 11,2–39,6), trazo blanco corregido,
identidad no-MU aplicada (LUT cálida 8 mapas), corona dorada instalada
sobre casco (base bajada, sin turquesa), gorros/cascos en la cabeza,
reset 600 en configuración.

**No validado / no afirmar listo**: captura cliente de cabeza/pelo grande
y corona (lock/memoria), Capital «súper bien» (aplicada en disco, 186
archivos, sin captura del después; otros 7 mapas con suelo viejo y
turquesa, no replicar hasta aprobar Capital), foto +9/+13 sin turquesa
(glow dorado verificado en código/binario, foto pendiente), v11 en
cliente, masa 463 montada, NPC 3D, orbe aprendiendo poder en vivo, video
absorber orbe Shadow y matar monstruos, 7 videos de presentación, login
animado estilo LoL en cliente (mockup listo), tienda Runas contra servidor
real, casteo VFX propio en cliente.

## 5. TODOS los problemas (visibilidad primero, como los pedí)

### Visibilidad / que se vea bien (mi exigencia: todo distinguible en
pantalla, cerca y de lejos, en los 8 mapas y con cualquier set)
1. **Cabeza invisible/chica**: al poner set reemplazaba el cuerpo; con
   casco quedaba sin cabeza. La cabeza existía como columna de piel plana
   sin rostro ni pelo, igual en las 7 clases: se leía «gorro sin cabeza»,
   y la Witch sin cabeza. Mi idea aprobada: **gorro/casco con cabeza y
   pelo integrados**. Primera corrección: cabeza chica. Segunda: cabeza
   grande proporción WoW (ancho ×1,38–1,50, alto ×1,28–1,34), render
   validado, **cliente pendiente**, y en render se ven raros: no sé si
   así deben verse ni si puestos en cliente se ven bien. Hay que
   verificarlo en cliente, no en render.
2. **Cara, brazos, manos, pelo, piel no se ven bajo el set**; set rajado o
   manga corta debe mostrar personaje debajo. Sin set: cuerpo plantilla
   oscuro, sin rostro/pelo/barba/orejas de mis imágenes base. Shadow en
   cliente blanco/rojo/azul contra cuero marrón; Elf naranja contra
   verde; Witch violeta contra rojo (sets que no calzan con su imagen).
3. **Colores que no calzan** con el 2D (saturación acumulada, emissive
   turquesa, contorno grueso, engrosado). Sets que «no parecen un set»,
   Shadow que «no parece un personaje», Viking que «no parece vikingo».
4. **Turquesa** en aura de pies, glow +9, mapas, corona vieja, objetos de
   plaza. Fuera como acento dominante; glow +9 debe ser dorado.
5. **Aura +13 mancha roja opaca** a pies/izquierda, no halo limpio, tapa
   el set; +9/+13 deben brillar sin quemar a blanco ni tapar. Pedí
   «quemado» + aura +9 y otro aura +13, y foto de cómo se ve +13.
6. **Marcador al apretar un punto en el mapa no se ve** (dura ~1,2 s,
   nunca fotografiado visible). Cursor mano-gauntlet hecho, selección no.
7. **Inventario desalineado** con la casilla; pieza no como el 2D;
   guantes/botas en V/diagonal y más chicos por pose heredada; nombre de
   pieza genérico («Caballero Dragón», ítem nº29 compartido por grupo:
   un solo set lleva nombre a la vez hasta ítem propio por set/pieza).
8. **Personaje miniatura / pixel-art** a distancia de juego (~90 px);
   mostrar cerca y grande, no miniatura que haya que adivinar. Detalle
   fino no cabe a distancia: silueta, color de clase, contorno oscuro
   fino, sombra de contacto, pelo/capa con movimiento, estela de arma.
9. **Mapas**: suelo hexágono/cuadrado overlay que reaparece en capturas,
   casas caja techo plano plantilla sin colisión nueva, Selva vacía,
   Volcán/Mazmorra oscuros, patrón hexagonal, objeto verde grande y
   objeto turquesa en primer plano en plaza, NPC herrero blob, banner
   cruzando personaje/repetido, chat cortado a la derecha, alas/espada/
   esqueletos plantilla, textos en inglés. «Aún se parece al MU».
10. **Monstruos y NPC sin validar en cliente** a distancia de juego
    (silueta clara, color propio, contorno, sombra, aura en jefes).
    Movimientos y ataques plantilla; esqueletos chicos en video.
11. **Corona flotaba** alto sobre la cabeza (offset GM original) y era
    turquesa; nueva dorada instalada pero malla con más puntas que mi
    corona 2D de 3, sin foto cliente de altura/orientación.
12. **Cascos en hombros**: normalizados a caja y151–195 con cabeza
    y159–188, borde en cuello/hombros tapando cara, mismo error en 7
    clases; corregidos por clase (Witch gorro y176–210 ala ancha, etc.),
    falta instalar GLB sobre inventario-gira y captura de 5 clases.
13. Pies pegados/elásticos al caminar (corregido v7, verificar siempre),
    botas sin hueco, perfil pies se cruzan cerca al pasar, piernas/botas
    moteadas/ruidosas de cerca, textura cerca moteada.
14. Orbes de vida/maná sin degradado (rechazado), minimapa «hecho en
    Paint» (rehecho ilustrado, pendiente mi juicio), barra inferior que
    quedó pésima al recortar/estirar (poner diseño tal cual, todo ancho),
    paneles interfaz sin captura cliente, selección héroes montados glow,
    gema/llama buff, «Runas de merito» sin tilde, categorías tienda inglés.

### Mi plan exacto de 4 pasos para cabeza/cuerpo (ejecutarlo, adaptado a
MuMain real; si Three.js no aplica, decir el equivalente exacto)
1. **Blender, mallas base y cortes modulares**: recorte limpio de cuello
   (eliminar bloque trapezoidal base de cabeza en 7 clases, cerrar en
   cilindro angosto a mitad de cuello que entre en cualquier peto);
   **geosets estilo WoW**: `Head_Base` (rostro, orejas, mandíbula, cuello)
   + `Hair_Cap` (coronilla/pelo superior, se oculta con capucha/corona/
   sombrero: shadow-knight-04, viking-01, elf-huntress-05, witch-01);
   casco `hideFullHead: true` oculta ambos. Proporciones 70/30: torso/
   hombros orc-brute-01 y viking-01 +25% ancho, afinar cintura/
   extremidades elf-huntress-05 y witch-01; guantes/botas entran ~3 cm
   dentro de mangas/pantalones.
2. **Material oscuro y normales ruidosas**: shader hand-painted real,
   roughness 0,7, metalness 0,0 (o matcap/specular pintado en albedo),
   difusas en sRGB para eliminar doble oscurecimiento y puntos blancos en
   bordes; mismo material con AO horneado en brazos/piernas desnudos para
   que no se vean recortes planos frente a la armadura.
3. **Weights sincronizados**: un esqueleto maestro por arquetipo, Data
   Transfer Nearest Face Interpolated desde cuerpo base a cada pieza antes
   de exportar GLB; muñecas/rodillas/hombros deforman al unísono sin
   grietas.
4. **Tabla de visibilidad en cliente** (`equipmentSlots`): reglas
   declarativas por ítem, `HelmMode = 'NONE' | 'HIDE_HAIR' | 'HIDE_ALL'`,
   `hideForearms` (guante hasta codo), `hideShins` (bota hasta rodilla),
   `hideTorso` (peto cerrado); el ensamblador recorre equipados y aplica
   visible=false a sub-mallas base en un paso.
   Investigado que calza: WoW geosets muestran/ocultan partes y casco
   oculta pelo según tabla; MU carga partes base por clase y equipo como
   hijos sincronizados, cabeza oculta solo con casco completo; LoL regla
   70/30 interés tren superior y cabeza agrandada lectura cenital. **No
   reinventar la rueda**: investigar cómo funciona WoW/LoL/MU y arreglar.

### Técnicos / producción
15. **Kaggle masa 463 falló sin monitoreo**: corrida Versión #1 terminó
   «failure» en 56 m 47 s, **0 lotes/GLB**, 12 intentos con mismo error
   (falta directorio `/kaggle/working/Hunyuan3D-2/piloto/`), cuota
   restante 25 h 35 m de 30 h al 24-dic 07:16 Chile. Lanzar sin monitorear
   me hizo perder tiempo. Relanzar corregido (crear carpetas, piloto 4 QA
   relativo) **verificando primer lote**, monitorear por lotes y reportar
   conteo real sin esperar a que yo pregunte.
16. **Lightning**: lote gris descartado (~140), runner corregido produciendo
   (22 QA OK contados al 24-dic 03:25, créditos 2,21 quemando ~0,54/h,
   ritmo ~35 min/lote 20, seguir gratis hasta agotar, Studio dormido al
   acabar, nada pagado). Ojo: ese runner usa post saturación; Kaggle va
   sin post. Al cruzar, quedarse con GLB QA OK colores fieles por nombre,
   sin duplicar. Paint murió OOM RAM Studio 14,4 GB en un intento.
17. **Colab**: shard monstruos detenido por mi orden («Usa kaggle que es
   mejor»); autorizado reactivar Colab u otra GPU gratis si Kaggle cae.
   RAM Colab 12,67 GB: cargar forma+Paint juntos mata sesión, Paint en
   subproceso OOM. **Una sola cuenta Google para lo nuevo:
   sebastianmontes20222@gmail.com / Kaggle sebamontes** (verificada
   teléfono, desbloqueada GPU T4 x2, cuota 30 h). No cambiar de cuenta sin
   mi orden, no crear cuentas nuevas (riesgo baneo duplicadas): cachodev
   cuota 0 reinicia vie 25-dic 21:00 Chile; vikingosfood sin verificación
   aplicable (número ya usado) y sesión cerrada; bitsoner01 suspendida/
   baneada. Credenciales solo por tarjeta segura/campos del sitio, nunca
   en chat/archivos; login Gmail lo pongo yo en el navegador.
18. **VM 8 GB / OOM**: demasiados frentes en paralelo peleando memoria y
   mismo cliente/BD/lock: capturas mueren (corona 13 intentos, VFX 5,
   tooltip, +13 foto venció espera 45 min en cola), servidor no arranca
   bajo carga, reinicios de VM. Serializar cliente, GPU en paralelo,
   lotes chicos descargados y verificados, registro único, shards
   disjuntos. Disco: limpieza segura ya liberó 9,65 GB (48→59,81 GB
   libres aprox.); workspace 116 GB, Dripus 42 GB; no borrar contenido
   único ni en uso/cola sin mi a/b/c.
19. **Montaje por slot incompleto**: 140 sets sin número de ítem propio
   por set/pieza (hoy nº29 por grupo, overlay un set a la vez); armas/
   escudos/alas/monstruos/NPC por montar al bajar de GPU; objetos de mapa
   sin colisión ni montaje; casas plantilla; Mu Editor F12 sin captura
   (X11 negra Vulkan/SwiftShader); cámara orbital por socket no gira para
   capturas automáticas.
20. **Servidor/textos**: SQL renombre poderes sin ejecutar, reset 600 sin
   reiniciar/probar, mensajes Zen/inglés, tienda preview sin compra
   verificada, stats catálogo sin contrastar con daño/defensa monstruos
   por mapa, comunidad solo diseño (pilar más débil, juego solo local),
   clima/rutinas NPC/quests jugables faltan, login animado sin implementar,
   videos presentación 7 y video orbe Shadow sin hacer, GitHub con estado
   validado pero falta subir masa montada/NPC 3D/videos/capturas cuando
   se validen. Trabajo no subido no está entregado del todo.

## 6. Reglas de trabajo (no negociables)

- **Verificar y validar antes de decir listo**: pruebas en verde +
  verificación en cliente real en mis condiciones (cámara 850, HD, cerca
  y lejos, frente/perfil/espalda/caminando) + evidencia grande. Mi vista/
  foto manda sobre informes, staging, render o tests verdes. «No me mandes
  cosas antes de validarlas». Render bonito no es cliente.
- **Piloto primero, aprobación, luego masa.** Una pieza/set primero.
  Mockup/2D primero cuando lo pido (corona 2D aprobada antes de 3D).
- **Ideas propias**: mirar lo hecho, compararlo con WoW/LoL/MU y traer la
  solución antes de que yo vea el defecto. Investigar en internet cómo
  funciona, no reinventar la rueda.
- **GPU gratuita en paralelo, ninguna ociosa** si se puede: Kaggle,
  Lightning, Colab, HF ZeroGPU/Hunyuan, Meshy/Tripo gratis. **Nada pagado,
  tarjeta ni trial con tarjeta sin mi sí.** Sin Higgsfield. Monitorear
  corridas por lotes, descargar, QA pieza por pieza, contar exacto.
- **Reemplazar por mismo slot** sobre plantilla (espada por espada, nunca
  escudo por espada), heredar cuerpo/rig/animación/fit y repintar
  identidad; no empezar de cero si se puede. Todo arreglo de código para
  todas las cuentas/clases, jamás una sola.
- Decisiones importantes con opciones **a/b/c, impacto y costo**; mis
  respuestas de una o dos palabras son finales. Decisiones técnicas de
  implementación las elige el constructor bajo mis requisitos; traerme
  resultado validado, bloqueo real o solo la decisión que sea mía.
  Explicar claro y completo, nunca telegráfico; no soy desarrollador de
  juegos: traducir jerga a qué se ve, qué falta y qué consecuencia tiene.
- Solo local, nada público/internet salvo mi sí nuevo (repo público de
  respaldo autorizado por mí el 24-dic no levanta «solo local» del juego).
  Assets de terceros solo licencia verificada; nada pirata; no subir
  MuMain/Data Webzen a GitHub ni crudos CGHEVEN.
- BD siempre restaurada hash igual, posición 124,114, salvo cambio
  ordenado. No confundir Dripus con Drippy POS ni DRIPPZY.

## 7. Lo que te pido, Claude (orden exacto de respuesta)

1. **Veredicto honesto 15 h**: qué queda listo (núcleo jugable/mostrable
   validado en cliente), qué no, y horas por frente. Sin humo.
2. **Plan ordenado por impacto** para cerrar, en paralelo donde se pueda
   y serializando cliente/BD: (a) cabeza/cuerpo geosets plan 4 pasos en
   las 7 clases verificado en cliente; (b) Kaggle relanzado monitoreado +
   Lightning hasta agotar créditos, masa 463 por lotes QA relativo,
   montaje por slot; (c) NPC 66 + regenerar 7, monstruos y mapas Capital
   captura y luego 8 mapas; (d) +9/+13 sin turquesa foto, corona foto,
   v11 cliente, inventario alineado; (e) orbes en vivo, video orbe
   Shadow, 7 videos presentación; (f) SQL poderes, reinicio reset 600,
   textos español/Zen→Droins; (g) GitHub estado final con commit.
3. **Solución concreta por cada problema numerado arriba** (1–20): causa
   raíz, pasos exactos en Blender/MuMain/OpenMU/Kaggle según aplique,
   código o parámetros cuando corresponda, cómo se valida en cliente y
   qué captura/conteo lo prueba. Si una solución mía (plan 4 pasos) tiene
   un equivalente mejor en MuMain, dilo y justifica con WoW/LoL/MU.
4. **Riesgos y trampas**: OOM VM, cuota GPU, cuentas duplicadas/baneo,
   licencia Hunyuan/Webzen, material sin textura = blanco, alfa RGBA,
   saturación acumulada, QA absoluto vs relativo, ítem nº29 compartido.
5. **Checklist de aceptación final** que yo pueda mirar en el teléfono:
   por clase, por mapa, por sistema, sí/no con evidencia. Nada «listo»
   sin esa evidencia.

No me preguntes lo que ya está decidido arriba. Si falta un dato que solo
yo tengo, dilo en una línea y sigue con el resto. Trabaja como si el
plazo de 15 horas corriera ahora.

---

*Documentos en el repo para profundizar: `RESUMEN-PARA-CLAUDE.md`,
`PLAN-MAESTRO-DRIPUS-20261224.md`, `plan-maestro-20261224/` (arquitectura,
lore, poderes 70, conteo, estado/fases, pilares), `lore-v3-20261224/`,
catálogo 956 nombres/poderes, poderes por raza, NPC 73, informes de
cierre/cabeza/mapas/v11/identidad/VFX/reset 600.*
