# DRIPUS — Arquitectura de lore y poderes

> Estado: **decisiones aprobadas por el usuario el 18-dic-2026 19:18–19:19**:
> lore **oscuro épico**, **10 poderes por clase**, **ultimate solo tras la
> evolución final** y **reset que conserva evolución/lore y re-aprende poderes**.
> No producir poderes todavía: falta la orden de producción/piloto.
>
> Regla madre: plantilla OpenMU **por dentro**, identidad Dripus **por fuera**.
> Ningún nombre de MU visible en juego, iconos, quests, NPC, mapas, eventos
> ni ítems. Los números internos de skill se citan solo como llave técnica.

## 1. Qué es el lore en Dripus

El lore es la historia y la lógica interna del mundo: por qué existe cada
raza/clase, de dónde viene su poder, qué teme, qué protege, por qué evoluciona
y por qué una quest lo transforma. No es texto decorativo pegado al final:
debe verse en el rostro y la ropa de cada etapa, en los poderes que desbloquea,
en los NPC que lo guían, en los mapas donde entrena, en los enemigos que caza,
en los ítems que usa y en los eventos donde su clase tiene un rol.

Cada poder debe responder tres preguntas:

1. **¿De dónde sale?** Sangre, pacto, entrenamiento, naturaleza, hielo, manada,
   furia o vacío.
2. **¿Qué cuesta?** Maná, aguante, vida, concentración, favor de la manada,
   deuda con el cuervo, etc.
3. **¿Qué cambia al evolucionar?** No solo más daño: nueva forma, nuevo gesto,
   nuevo color/efecto y una responsabilidad distinta en el mundo.

## 2. Lore del mundo: la Gota de Rubí

Dripus nació de una herida en el cielo. En la primera noche, una gota de rubí
cayó sobre el valle y no se rompió: latió. Su pulso levantó la Capital, llenó
los ríos de luz roja al atardecer y despertó a las siete estirpes. Cada raza
interpretó la Gota de una forma: unos la juraron proteger, otros quisieron
beberla, otros escucharon algo moverse dentro.

Siglos después, la Gota empezó a sangrar hacia los bordes del mundo. Su luz se
filtró a la nieve, al mar hundido, a la selva, al desierto de ceniza, a las
islas del cielo, al volcán y a la mazmorra profunda. Por eso los 8 mapas no
son zonas sueltas: son las ocho heridas de una misma caída. Los monstruos son
criaturas tocadas por esa luz; los bosses son guardianes corrompidos o
pretendientes que quieren quedarse con un fragmento.

La Capital sigue siendo el corazón neutral: allí las siete estirpes comercian,
se curan y reciben quests, pero ninguna manda sobre otra. Fuera de la Capital,
cada mapa favorece a una estirpe y castiga a otra. Evolucionar no es «subir de
clase»: es demostrar que el personaje puede cargar una parte mayor de la Gota
sin romperse.

### Los 8 mapas en el lore

| Mapa | Herida de la Gota | Estirpe ligada | Conflicto |
|---|---|---|---|
| Valle de las Quests — Capital | Corazón y juramento | Todas | Mantener la tregua entre estirpes |
| Cumbres Heladas | Luz congelada | Ice Knight | El hielo guarda un fragmento y no quiere soltarlo |
| Ciudad Sumergida | Luz ahogada | Dark Sage / Witch | Saberes prohibidos bajo el agua |
| Selva Oscura | Luz que germina | Elf Huntress | La selva cura y devora a la vez |
| Desierto de Ceniza | Luz quemada | Viking / Orc Brute | Clanes pelean por rutas y agua |
| Islas del Cielo | Luz que vuela | Todas, con alas ítem | Solo quien porta alas puede reclamar el cielo |
| Volcán Infernal | Luz furiosa | Shadow Knight / Orc Brute | La forja y la guerra se alimentan del mismo fuego |
| Mazmorra del Inframundo | Luz enterrada | Witch / Shadow Knight | Lo que la Gota no quiso mostrar quedó abajo |

## 3. Arquitectura general de poderes

### 3.1 Cantidad aprobada: 10 poderes por clase

Más que los 3 emblemáticos del mockup. Cada personaje tendrá una identidad
completa sin inventar un motor nuevo:

- **Clases con 2 evoluciones:** 10 poderes activos principales
  - 4 de base
  - 3 al evolucionar la primera vez
  - 2 de etapa final
  - 1 ultimate de etapa final
- **Clases con 1 evolución:** 10 poderes activos principales
  - 6 de base, porque nacen como segunda clase
  - 3 al evolucionar
  - 1 ultimate de etapa final
- Además: buffs, pasivas y mejoras del árbol maestro de plantilla,
  renombradas y recoloreadas por familia. No se borra contenido; se ordena.
- Total visible principal: **70 poderes** (7 clases × 10), más árbol maestro.

### 3.2 Desbloqueo por nivel y quest

| Momento | Qué se desbloquea | Sentido en lore |
|---|---|---|
| Nivel 1–10 | Poder inicial + movimiento/defensa básica | El personaje aún es aprendiz |
| Nivel 15–40 | Daño principal, área temprana, utilidad | Aprende el oficio de su estirpe |
| Nivel 60–120 | Buff, control o invocación según clase | La estirpe lo reconoce |
| Quest 150, si aplica | Primera evolución + 3 poderes | Cambia rostro/ropa y gana un rol nuevo |
| Quest 220 | No evoluciona; punto extra y prueba de madurez | Juramento, no transformación |
| Cadena 380/400 | Evolución final o única + poderes finales | Carga un fragmento mayor de la Gota |
| Post-evolución / maestro | Ultimate y árbol maestro | Ya no solo pelea: representa a su estirpe |

Las clases que nacen segunda clase no reciben una evolución inventada: parten
con más poderes base y su gran cambio es la cadena 380/400.

### 3.3 Tipos que cada clase debe cubrir

No todas hacen todo igual. Cada clase cubre su fantasía:

| Tipo | Quién lo domina | Quién lo tiene débil o distinto |
|---|---|---|
| Daño directo | Shadow Knight, Ice Knight, Orc Brute | Elf/Witch lo hacen a distancia o con maldición |
| Área | Dark Sage, Witch, Orc Brute | Elf con lluvia de flechas, Viking con manada |
| Buff | Elf, Viking | Shadow/Ice con buff personal |
| Curación | Elf | Witch drena, Dark Sage se protege |
| Invocación/compañero | Viking lobo, Witch cuervo, Elf espíritus | Orc/Shadow no invocan: imponen presencia |
| Control | Ice Knight, Witch, Dark Sage | Orc aturde por fuerza bruta |
| Ultimate | Todas, uno por clase | Debe ser espectacular y con cooldown/coste alto |

### 3.4 Llave técnica verificada

La plantilla ya trae números y comportamientos de skill en OpenMU. El mapeo de
abajo reutiliza números internos verificados en `SkillNumber.cs` y el plan de
poderes previo. Antes de producir cada poder se confirma en código que la
clase califica y que el comportamiento calza; si no calza, se cambia el número
base o el diseño, no se fuerza.

- **Lógica:** OpenMU C# + PostgreSQL.
- **Efecto:** motor C++ del cliente + datos JSON + texturas sprite propias;
  formas especiales con malla glTF propia.
- **Animación:** Blender sobre el rig, exportada a glTF y mapeada a acciones
  del cliente.
- **Icono:** arte propio en atlas, legible en barra.
- **Sonido:** síntesis local propia asignada por poder.
- **Texto:** nombre y descripción propios en inglés.

## 4. Las siete estirpes: lore, evolución y poderes

### 4.1 Shadow Knight → Blade Warden → Blade Sovereign

**Origen.** Descendientes de la guardia que rodeó la Gota la primera noche.
Juraron no dejar que nadie la tocara, ni siquiera ellos. Su armadura negra no
es luto: es una promesa de no brillar más que la Gota. El rojo aparece cuando
la promesa sangra.

**Cultura y enemigos.** Disciplina, duelos de honor y silencio. Desprecian a
quien vende fragmentos de la Gota. Sus enemigos son saqueadores, cultos del
volcán y caballeros caídos que rompieron el juramento.

**Evolución.**
- **Shadow Knight:** rostro joven, ropa oscura de guardia, porte contenido.
  Aprende a cortar sin odio.
- **Blade Warden, quest 150:** prueba en la Capital y en el Volcán. El rostro
  se endurece, aparece marca carmesí, la ropa base gana placas y capa corta.
  Ya no guarda una puerta: guarda una frontera.
- **Blade Sovereign, cadena 380/400:** desciende a la Mazmorra y vuelve sin
  pedir permiso. Corona/visera, armadura base ornamentada, gema roja intensa.
  No es rey de personas: es soberano de su juramento.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Crimson Slash | Daño directo | 23 | El corte del juramento |
| Base | Falling Oath | Daño / caída | 19 | Castigo desde arriba |
| Base | Cyclone Guard | Área corta | 22 | Nadie cruza su círculo |
| Base | Swell of the Drop | Buff vida | 48 | La Gota le presta pulso |
| Blade Warden | Blood Storm | Área | 41 | Giro de frontera |
| Blade Warden | Death Mark | Estocada / marca | 43 | Marca al que rompió el juramento |
| Blade Warden | Rageful Blow | Área pesada | 42 | Ira contenida que estalla |
| Blade Sovereign | Sovereign Fall | Área / ultimate menor | 232 | Una hoja cae como sentencia |
| Blade Sovereign | Crescent Eclipse | Área luna | 44 | Eclipse rojo sobre el campo |
| Ultimate | Ruby Judgment | Ultimate | 344* | La Gota juzga a través de su espada |

\* Número maestro/especial a confirmar en producción; si no califica, se usa
la base de área pesada equivalente sin inventar motor.

### 4.2 Dark Sage → Soul Sage → Archmage

**Origen.** Eruditos que escucharon la Gota como una voz. No la adoran: la
estudian. Creen que cada fragmento es una palabra y que el mundo es una frase
incompleta. Su peligro es querer terminar la frase.

**Cultura y enemigos.** Bibliotecas hundidas, pactos de silencio y duelos de
voluntad. Enemigos: cultos que queman libros, espíritus de la Ciudad Sumergida
y magos que vendieron su alma por una respuesta rápida.

**Evolución.**
- **Dark Sage:** capucha como ítem, torso y pantalón, sin túnica larga. Rostro
  atento, manos marcadas por tinta violeta.
- **Soul Sage, quest 150:** baja a la Ciudad Sumergida y escucha su propio
  nombre al revés. Pelo más largo, marcas en el rostro, ropa base con bordados
  de alma y faldón corto trasero.
- **Archmage, cadena 380/400:** une las ocho heridas en un solo diagrama.
  Rostro sereno y terrible, corona arcana, ropa base majestuosa sin tapar
  piernas ni botas. Ya no busca la respuesta: decide qué preguntas están
  prohibidas.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Void Bolt | Proyectil | 17 | Una palabra lanzada |
| Base | Ember Word | Fuego directo | 4 | Primera sílaba de fuego |
| Base | Frost Script | Hielo / control | 7 | Escritura que congela |
| Base | Soul Barrier | Buff defensa | 16 | Su alma como escudo |
| Soul Sage | Soul Nova | Área cargada | 40 | El alma se expande |
| Soul Sage | Chain of Names | Cadena | 215 | Nombra enemigos y el rayo obedece |
| Soul Sage | Hellfire Lecture | Área fuego | 10 | Una lección que quema |
| Archmage | Starfall Ruin | Área punto | 2 / 13 | Hace caer una frase del cielo |
| Archmage | Ice Storm Thesis | Área hielo | 39 | Tesis final del invierno |
| Ultimate | Eighth Wound | Ultimate | 40* | Abre por un instante la herida completa |

### 4.3 Elf Huntress → Elf Muse → Elf Queen

**Origen.** Hijas de la Selva Oscura, donde la luz de la Gota germinó en
árboles que recuerdan nombres. No cazan por deporte: podan lo que la selva no
puede curar.

**Cultura y enemigos.** Canciones de caza, juramentos de raíz y memoria larga.
Enemigos: leñadores de fragmentos, bestias corrompidas y la propia selva
cuando una elfa olvida pedir permiso.

**Evolución.**
- **Elf Huntress:** orejas largas, ropa de cuero verde, pantalón y botas.
  Rostro joven, mirada de rastreadora.
- **Elf Muse, quest 150:** la selva le devuelve una canción con su voz. Pelo
  más largo, marcas de hoja en el rostro, ropa base plateada/verde con capas
  cortas. Su flecha ya no solo hiere: inspira.
- **Elf Queen, cadena 380/400:** planta una semilla de la Gota en la Capital
  sin que nadie la vea. Corona viva, rostro majestuoso, ropa base regia con
  piernas visibles. No reina sobre elfos: reina sobre el equilibrio.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Piercing Arrow | Línea | 52 | Flecha que pide permiso y pasa |
| Base | Triple Bloom Shot | Área flechas | 24 | Tres flores, tres blancos |
| Base | Healing Bloom | Curación | 26 | La selva cierra la herida |
| Base | Guardian Blessing | Buff defensa | 27 | Raíz que sostiene |
| Elf Muse | Muse's Damage | Buff daño | 28 | Canción que afila |
| Elf Muse | Summon Grove Spirit | Invocación | 30–36* | Espíritu menor de la selva |
| Elf Muse | Ice Arrow Song | Control hielo | 51 | Nota fría que detiene |
| Elf Queen | Arrow Rain | Área | 235 | La copa del árbol llueve flechas |
| Elf Queen | Party Healing Grove | Curación grupo | 426* | Un claro seguro en plena guerra |
| Ultimate | Queen's Canopy | Ultimate | 77* | El cielo se vuelve bosque por un instante |

\* Invocaciones/maestras a confirmar por clase en producción.

### 4.4 Ice Knight → Frost Duelist

**Origen.** Nacidos en las Cumbres, donde un fragmento de la Gota quedó
congelado antes de tocar tierra. Su corazón late lento para no derretirlo.
Por eso nacen como segunda clase: ya vienen templados por el invierno.

**Cultura y enemigos.** Duelos al amanecer, juramentos en hielo y respeto por
quien no retrocede. Enemigos: saqueadores del deshielo, bestias de tormenta y
la tentación de dejar que todo se congele para siempre.

**Evolución.**
- **Ice Knight:** armadura base plateada/celeste, sin escudo fusionado. Rostro
  frío, pelo claro, porte de duelista.
- **Frost Duelist, cadena 380/400:** rompe el hielo de su propio pecho y no
  muere. Rostro más afilado, marcas de escarcha, armadura base cristalina.
  Su escudo, si lo usa, es ítem equipado; nunca parte del cuerpo.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Frost Strike | Daño hielo | 56 | Corte de escarcha |
| Base | Spiral Frost | Área corta | 57 | Torbellino de nieve |
| Base | Fire Slash Denied | Daño mixto | 55 | Fuego robado y apagado |
| Base | Frozen Prison | Control | 51 | Jaula de hielo |
| Base | Cyclone of Peaks | Área | 22 | Viento de cumbre |
| Base | Ice Vein Guard | Buff personal | 16* | Sangre fría, defensa alta |
| Frost Duelist | Glacier Break | Área hielo | 237 | El glaciar se parte |
| Frost Duelist | Earth Prison | Control suelo | 495* | Prisión de roca y hielo |
| Frost Duelist | Gigantic Storm | Área tormenta | 237 | Tormenta de duelista |
| Ultimate | Absolute Zero Oath | Ultimate | 39* | Todo se detiene menos su juramento |

### 4.5 Viking → Wolf Emperor

**Origen.** Clanes del Desierto de Ceniza y de las rutas frías que aprendieron
a seguir lobos cuando los mapas dejaron de servir. Su lobo no es mascota: es
testigo, hermano y juez.

**Cultura y enemigos.** Banquetes, deudas de sangre pagadas con trabajo y
respeto por la manada. Enemigos: clanes que cazan lobos, esclavistas de rutas
y la soledad, que para ellos es la peor muerte.

**Evolución.**
- **Viking:** barba roja, pieles, pantalón y botas, lobo acompañante separado.
  Rostro curtido, risa fuerte.
- **Wolf Emperor, cadena 380/400:** la manada lo elige en una noche sin luna.
  Barba más larga con trenzas, cicatriz de colmillo, ropa base de pieles y
  metal de clan. No manda lobos: los lobos lo reconocen.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Wolf Charge | Embestida | 60 | El lobo abre camino |
| Base | Earthshake Stomp | Área suelo | 62 | La tierra escucha botas |
| Base | War Howl | Buff crítico | 64 | Aullido de clan |
| Base | Force Wave | Onda | 66 | Golpe que empuja como viento |
| Base | Fire Burst Axe | Área fuego | 61 | Hacha de fragua y ceniza |
| Base | Stun Roar | Control | 67 | Rugido que aturde |
| Wolf Emperor | Pack Hunt | Área manada | 76 | Lobos espectrales cazan |
| Wolf Emperor | Fire Scream | Área | 78 | Grito de guerra ardiente |
| Wolf Emperor | Emperor's Iron | Buff defensa | 521* | Piel de clan, hueso de imperio |
| Ultimate | Night of the Pack | Ultimate | 76* | Toda la manada ataca a la vez |

### 4.6 Orc Brute → Fist Tyrant

**Origen.** Forjados en el Volcán y en minas donde la luz de la Gota endureció
la piel y la voluntad. Otros los llaman brutos porque no entienden que su
primera ley es no golpear a quien no puede defenderse… salvo en guerra.

**Cultura y enemigos.** Pruebas de fuerza, huesos de ancestros y respeto por
quien se levanta. Enemigos: capataces de mina, bestias de lava y orcos que
confunden crueldad con fuerza.

**Evolución.**
- **Orc Brute:** piel verde, colmillos, mohawk, ropa de cuero/hueso, pantalón
  y botas. Rostro feroz pero no vacío.
- **Fist Tyrant, cadena 380/400:** rompe la cadena de la mina con las manos y
  libera a otros antes de liberarse. Colmillos más grandes, marcas tribales,
  armadura base de hueso y pinchos. Tirano de la cadena, no de su pueblo.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Bone Crush | Daño puño | 260 | Hueso contra hueso |
| Base | Beast Uppercut | Daño / levanta | 261 | Golpe de bestia noble |
| Base | Chain Drive | Cadena / arrastre | 262 | La cadena ahora obedece |
| Base | Dark Side Rush | Embestida | 263 | Sombra verde en carga |
| Base | Ignore Defense | Penetra defensa | 266 | No pregunta por la armadura |
| Base | Increase Health | Buff vida | 267 | Cuerpo de mina y volcán |
| Fist Tyrant | Rage Roar | Área rugido | 264 | La mina entera ruge |
| Fist Tyrant | Dragon Slasher | Área corte | 265 | Corte aprendido de bestias |
| Fist Tyrant | Charge of Chains | Embestida | 269 | Carga rompiendo filas |
| Ultimate | Tyrant Slam | Ultimate suelo | 62* | El suelo recuerda quién manda |

### 4.7 Witch → Blood Witch → Void Witch

**Origen.** Mujeres que escucharon lo que la Gota escondió bajo tierra. Su
cuervo no trae mensajes: trae nombres de muertos que aún deben algo. Ellas
cobran, perdonan o maldicen según el precio.

**Cultura y enemigos.** Pactos claros, deudas anotadas y nada gratis. Enemigos:
inquisidores de la Capital, cultos del vacío y brujas que vendieron su nombre.

**Evolución.**
- **Witch:** torso y pantalón/leggings, botas visibles, sin túnica larga.
  Rostro pálido, pelo negro, cuervo separado como compañero.
- **Blood Witch, quest 150:** firma con su sangre y la tinta no se seca.
  Pelo con mechones rojos, marcas en el rostro, ropa base carmesí/morada con
  piernas visibles. Su maldición ya tiene precio.
- **Void Witch, cadena 380/400:** mira dentro de la Gota y algo le devuelve la
  mirada. Corona oscura, rostro majestuoso y frío, ropa base violeta/negra
  ornamentada sin tapar botas. No sirve al vacío: negocia con él.

**Poderes.**

| Etapa | Poder | Tipo | N° interno | Lore |
|---|---|---|---:|---|
| Base | Raven Curse | Drenaje | 214 | El cuervo cobra una deuda |
| Base | Blood Hex | Debuff | 221 | Marca de sangre |
| Base | Sleep of Ashes | Control sueño | 219 | Ceniza en los ojos |
| Base | Innovation Hex | Debuff defensa | 222 | Rompe la certeza enemiga |
| Blood Witch | Chain Lightning Pact | Cadena | 215 | Rayo firmado en sangre |
| Blood Witch | Berserker Debt | Buff riesgo | 218 | Poder a crédito |
| Blood Witch | Explosion Hex | Área | 223 | La deuda estalla |
| Void Witch | Void Rift | Área vacío | 224 | Abre una grieta negociada |
| Void Witch | Pollution of Names | Área / debuff | 225 | Nombres podridos en el aire |
| Ultimate | Raven Court | Ultimate | 224* | El cuervo trae a todos los muertos |

## 5. Cómo el lore se refleja en el juego

### Quests

- **Quest 150:** no es solo matar X monstruos. Cada clase viaja a su mapa,
  enfrenta su tentación y vuelve con rostro/ropa cambiados.
- **Quest 220:** juramento común en la Capital. No evoluciona; da punto extra
  y desbloquea diálogo de madurez con NPC de estirpe.
- **Cadena 380/400:** prueba final por clase, con boss o ritual ligado a su
  herida del mundo. Al completar, transformación visible y poderes finales.
- **Quests diarias/de mapa:** defender caravanas, podar selva, romper hielo,
  pagar deudas del cuervo, liberar minas, escoltar manadas, sellar grietas.

### NPC

Cada estirpe tiene en la Capital un mentor, un rival y un cronista:

- Mentor: entrega quests de evolución y explica poderes en lore.
- Rival: desafía en duelo/evento y muestra la tentación de la clase.
- Cronista: cuenta historia del mundo y registra resets como «nuevas vidas».

### Mapas

Cada mapa debe tener: un lugar sagrado de una estirpe, un lugar prohibido,
un boss con fragmento y una quest que solo esa clase entiende completa. Las
demás clases pueden ayudar, pero el diálogo cambia según estirpe.

### Eventos

Todos los eventos de plantilla se quedan, renombrados con lore Dripus:

- Castillo Carmesí: defender un fragmento que sangra.
- Plaza del Juicio: la Gota juzga a las estirpes.
- Castillo del Caos: fragmentos inestables pelean entre sí.
- La Caída de la Gota: recreación ritual de la primera noche.
- Torre de la Fragua e invasiones: guerra por rutas, minas y cielo.

### Ítems

- Sets por clase cuentan una etapa: base simple, evo reforzada, final
  ornamentada. Alas, arma y escudo siguen siendo ítems separados.
- Joyas y materiales llevan nombres del lore: fragmento, ceniza, escarcha,
  raíz, colmillo, pluma de cuervo, tinta de alma.
- Ítems de quest de evolución son únicos por clase y no se venden: son prueba
  del juramento, no mercancía.

## 6. Balance PvE/PvP

- **Rates generosos:** subir rápido no debe borrar el lore; las quests de
  evolución siguen siendo hitos aunque el nivel llegue antes.
- **PvE:** cada clase debe poder levelear sola, pero con ritmo distinto:
  área fuerte paga maná/aguante, curación paga daño, invocación paga control.
- **PvP libre con castigo:** ultimates y áreas grandes no deben convertir el
  castigo por matar inocentes en accidente constante. Se prueba salpicadura,
  rango y daño a inocentes en piloto.
- **Buffs de party:** Elf y Viking brillan en grupo; no deben ser obligatorios
  para jugar solo.
- **Control:** hielo, sueño y aturdimiento con resistencia creciente en PvP.
- **Resets (decisión aprobada):** al resetear, el personaje **conserva evolución
  y lore**; el reset es «nueva vida», no amnesia. Los poderes se **re-aprenden
  por nivel/quest** en la nueva vida; el ultimate vuelve a exigir evolución
  final ya conservada + nivel/quest de reaprendizaje que se defina en balance.

## 7. Producción y validación

Orden recomendado:

1. Lore oscuro épico, 10 poderes/clase, ultimate final y reset aprobados (18-dic-2026).
2. Mockup ampliado por clase si el usuario quiere ver los 10 poderes, o piloto
   directo Shadow Knight con sus 10 poderes.
3. Piloto Shadow Knight completo: lore en quest, 10 poderes, iconos, efectos,
   animaciones, sonido y video en cliente real.
4. Réplica por clase, serializando cliente.
5. Árbol maestro renombrado/recoloreado.
6. Balance PvE/PvP y eventos.

Validación por poder: video con movimiento real, daño/efecto en pantalla,
icono legible, animación sin clipping grave, sonido propio, nombre propio en
inglés, comparación contra mockup/lore y checklist anti-errores de personajes
(sin alas/arma/escudo pegados; ítems solo equipados).

## 8. Decisiones aprobadas por el usuario (18-dic-2026)

1. **Tono del lore: oscuro épico** — Gota de Rubí, juramentos, deudas y heridas del mundo.
2. **Cantidad: 10 poderes por clase** — 70 principales + árbol maestro.
3. **Ultimate: solo tras la evolución final**, espectacular y con coste alto.
4. **Resets: conserva evolución y lore**; los poderes se re-aprenden por nivel/quest.

No producir poderes aún hasta orden expresa de piloto/producción.
