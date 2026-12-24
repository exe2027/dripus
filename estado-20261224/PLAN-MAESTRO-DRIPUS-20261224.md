# DRIPUS — Plan Maestro 2026-12-24

Documento maestro pedido por el usuario: arquitectura del juego, lore, poderes y todo lo
mostrado en la lluvia de ideas para que sea totalmente nuestro. Español claro, detalle por capas.
Estados honestos: **[HECHO]** verificado en cliente real, **[EN CURSO]**, **[PENDIENTE]**.
Nada se afirma listo sin evidencia en cliente jugando.

## Índice
1. Arquitectura técnica
2. Lore completo
3. Poderes (70 principales, 10 por clase) + conteo
4. Estado, fases, riesgos y decisiones
5. Pilares oficiales (05-pilares.md)

---
# Dripus — Plan maestro · 01 Arquitectura técnica

> Fecha de esta sección: 24 de diciembre de 2026.
> Escrito en español claro, por capas: primero la idea en una frase, después el detalle. Sin jerga sin traducir.
> Cada afirmación importante lleva su estado: **[HECHO]** = ya funciona y fue verificado · **[EN CURSO]** = se está haciendo ahora · **[PENDIENTE]** = falta, nadie lo ha hecho todavía. Lo que no consta, se dice que no consta; no se inventa.

---

## 1. La idea en una frase

Dripus es un juego medieval propio que se construye **reemplazando pieza por pieza** sobre una plantilla técnica interna (un cliente y un servidor de otro juego, usados solo como molde de trabajo, en local), hasta que todo lo que se ve, se lee y se juega sea de Dripus: sus 7 clases, sus mapas, su arte hand-painted, sus monedas Droins y Runas.

La regla de fondo, ordenada por el usuario el 22-dic-2026: **nada del MU queda en la identidad** — ni paleta, ni fuentes, ni textos, ni texturas. La plantilla es andamiaje; el edificio es Dripus.

---

## 2. Diagrama de flujo (cómo viaja una pieza hasta la pantalla)

```
  ARTE (lo que se ve)                          JUEGO (lo que se juega)
  ─────────────────────                         ─────────────────────────

  Imagen 2D de UNA pieza sola                   Servidor OpenMU (.NET)
  (ropa por pieza, arma, ala,                   ├─ reglas: niveles, daño,
   objeto, monstruo)                            │  poderes (387 en el
        │                                       │  inicializador), ítems
        ▼                                       ├─ cuentas y personajes
  Preparación de la imagen                      └─ Base de datos PostgreSQL
  (fondo transparente RGBA,                        (restaurable por hash:
   silueta al 86% del cuadro)                       si algo se rompe, se
        │                                            vuelve a un estado
        ▼                                            conocido y verificado)
  GPU gratuita en la nube                              │  ▲
  (Kaggle / Colab / Lightning /                        │  │  red local
   Hugging Face, en paralelo)                          ▼  │  (solo local,
        │                                       Cliente MuMain (C++)
        ▼                                       ├─ dibuja el mundo 3D
  Hunyuan3D: forma 3D + Paint                   ├─ cargador GLB propio
  (pinta la textura sobre la forma)             ├─ cámara a 850 (cerca,
        │                                       │  todo distinguible)
        ▼                                       ├─ config HD Enhanced
  QA dura de color                              └─ inventario con modelo
  (si el color no coincide con                     3D por casilla
   la imagen original, se rechaza)                    │
        │                                              ▼
        ▼                                       PANTALLA del usuario
  Proyección 2D frontal sobre                   (su ojo manda: captura
  la textura (el dibujo original                grande, de cerca, en el
  se proyecta de frente sobre                   cliente real)
  la pieza 3D)
        │
        ▼
  Archivo GLB hand-painted
  (textura EMBEBIDA dentro del
   archivo, diffuse-only,
   Metallic 0, Roughness 0.85)
        │
        ▼
  Se instala en su slot (su hueco
  exacto) en el cliente ───────────────►  aparece en el juego
```

En palabras simples: **se dibuja una pieza en 2D → una GPU gratuita la convierte en objeto 3D pintado → se revisa que el color sea el del dibujo → se mete en el hueco exacto que le corresponde en el cliente → el servidor decide qué hace esa pieza en el juego (cuánto defiende, cuánto cuesta) → el usuario la ve en pantalla y juzga.**

Ningún paso se salta la revisión: una pieza no se da por buena por existir como archivo, sino por verse bien en el cliente real, de cerca y a distancia de juego.

---

## 3. Las capas, una por una

### Capa 1 — Cliente: MuMain (C++) **[HECHO, con reemplazos en curso]**

Es el programa que corre en la pantalla: dibuja el mundo, mueve la cámara, muestra el inventario.

- **Cargador GLB propio [HECHO]:** el cliente sabe leer archivos GLB (el formato 3D que produce el pipeline de arte). Esto es lo que permite meter piezas nuevas sin depender del formato original de la plantilla.
- **Cámara a 850 [HECHO]:** instalada permanente por defecto (antes 1300). La eligió Muse bajo el requisito del usuario: todo —personajes, sets, objetos, monstruos— debe distinguirse en pantalla. Cámara más cerca = piezas más grandes y legibles; el costo es ver menos terreno a la vez.
- **Configuración HD Enhanced [HECHO]:** el modo gráfico de alta definición del cliente está activo.
- **Inventario con modelo 3D por casilla (RenderItem3D) [HECHO]:** cada casilla del inventario muestra el objeto en 3D, no un icono plano. **[PENDIENTE]** conocido: la alineación de las casillas con su marco fue observada como defectuosa por el usuario; su corrección fina sigue en la lista.
- **Regla de oro del cliente [HECHO, aprendida a golpes]:** todo material GLB debe llevar su **textura embebida** dentro del archivo. Si no la lleva, el cliente pinta la pieza **blanca**. No es un capricho estético: es cómo funciona el cargador. Por eso el QA de cada GLB revisa la textura embebida antes de instalarlo.

Lo que el cliente **no** es todavía: la barra inferior diseñada tal cual fue pedida («interfaz diseñada se pone tal cual, sin recortar ni deformar») sigue **[PENDIENTE]** de quedar correcta; el login animado estilo LoL tiene mockup listo pero **[PENDIENTE]** de entrar al cliente.

### Capa 2 — Servidor: OpenMU (.NET) **[HECHO]**

Es el cerebro invisible: decide las reglas. El cliente solo dibuja; el servidor manda.

- **Tecnología:** .NET con base de datos **PostgreSQL**.
- **Poderes:** el inicializador de habilidades (`SkillsInitializer`) trae **387 poderes** definidos. **[HECHO]** como inventario de partida; cuáles quedan, cuáles se renombran y cuáles se crean para las 7 clases de Dripus es trabajo de diseño **[EN CURSO]** en otra sección de este plan.
- **Monedas [HECHO en cliente, PENDIENTE en servidor]:** Droins (moneda normal) y Runas (moneda de tienda), nombres decididos por el usuario el 23-dic-2026, ya aplicadas en el cliente. **[PENDIENTE]:** mensajes del servidor que todavía digan «Zen» y la tienda en preview.
- **Solo local [HECHO, regla permanente]:** el servidor corre en local. Nada de Dripus está publicado en internet ni expuesto a terceros.

### Capa 3 — Base de datos: PostgreSQL restaurable por hash **[HECHO]**

Aquí viven cuentas, personajes, ítems y progreso.

- **Restaurable por hash** significa: cada estado bueno de la base de datos tiene una huella (hash) que lo identifica. Si un cambio la rompe, se restaura el estado cuya huella coincide con la conocida. No se «cree» que la restauración funcionó: se comprueba la huella.
- Traducción práctica: experimentar es seguro. Si un cambio de servidor o de datos sale mal, se vuelve atrás a un punto verificado, sin perder el trabajo anterior.

### Capa 4 — Pipeline de arte: de imagen 2D a pieza 3D hand-painted **[EN CURSO, es el frente principal]**

Esta es la fábrica. Todo el arte de Dripus pasa por aquí, sin excepción: personajes, sets, alas, armas, objetos, monstruos, mapas. **Todo hand-painted** (pintado a mano, estilo ilustrado), diffuse-only (solo color pintado, sin brillos de material realista), **Metallic 0, Roughness 0.85** en todos los materiales. Nada PBR, ninguna espalda sin pintar.

El recorrido de cada pieza:

1. **Imagen 2D de la pieza sola.** Regla del usuario: **solo ropa por pieza** — casco, armadura, guantes, pantalón, botas, y las alas aparte —, nunca el personaje entero, nunca cortar donde Muse quiera. Lo mismo aplica a objetos y monstruos: la pieza sola, en su slot.
2. **Preparación RGBA con silueta al 86%.** La imagen se prepara con fondo transparente y la silueta ocupando el 86% del cuadro, para que la IA 3D entienda bien la forma y no recorte bordes.
3. **Hunyuan3D en GPU gratuita: forma + Paint.** Hunyuan3D genera primero la forma 3D y después pinta la textura sobre ella (Paint). Corre en GPUs gratuitas de la nube — **Kaggle, Colab, Lightning y Hugging Face en paralelo**, ninguna ociosa, por orden del usuario («tiene que ser paralelo»). Estado al 23-dic-2026 noche: Lightning ya producía (60 de 463 GLB descargados: 45 alas + 15 armas); la cuota GPU de Kaggle se agotó tras la masa de ropa; Colab conectó pero la autorización no entregó token en dos intentos, aún no aporta en paralelo. **[EN CURSO]**
4. **QA dura de color.** Si el color resultante no coincide con la imagen original, la pieza se rechaza y se regenera. No se acepta «parecido».
5. **Proyección 2D frontal sobre la textura.** El dibujo original se proyecta de frente sobre la textura de la pieza 3D, para que el frente se vea como el diseño aprobado y no como la interpretación libre de la IA. El **piloto vikingo fue aprobado** por el usuario con este método **[HECHO]**; la **masa de 140** piezas con este método está **[EN CURSO]**.
6. **GLB final con textura embebida** (ver regla de oro en Capa 1), diffuse-only, Metallic 0, Roughness 0.85.
7. **Instalación en su slot** en el cliente y verificación en pantalla (Capa 6).

Masa ya producida **[HECHO al 23-dic-2026]**: 700 piezas de ropa por Kaggle (con defectos conocidos por regenerar: 21 guantes de un solo guante —debe ir un guante en cada brazo— y 5 botas); catálogo de sets 140 + alas/capas 45 + VIP universales como diseño. Los 7 GLB de personaje los aportó el usuario («sample» = vikingo, no se repinta, hereda animaciones).

Lo que **nunca** entra en esta fábrica: assets de terceros tal cual (ej. un set de Dragon Ball pedido el 22-dic: no se descarga ni se copia exacto; se hace una versión propia con la misma idea).

### Capa 5 — Repositorio: GitHub privado `exe2027/dripus` **[HECHO]**

- Todo el trabajo de Dripus vive en el repo privado **exe2027/dripus**: código propio, arte propio, documentos e instrucciones de reconstrucción. Trabajo que no está en el repo, no está entregado.
- **Lo que nunca sube, ni siquiera a repo privado:** los datos del cliente MuMain/Data de Webzen, ni secretos (claves, tokens). El repo guarda lo de Dripus y cómo reconstruir el entorno, no el material de la plantilla.

### Capa 6 — Validación: cómo se sabe que algo está listo **[HECHO como método, se aplica siempre]**

Nada se declara listo por existir. Se declara listo cuando pasa estas tres pruebas:

1. **Cliente real:** capturas y/o video del cliente corriendo, con la pieza de cerca y grande (en miniatura el usuario no puede juzgar, y con razón: parece pixel art), y también a distancia de juego normal.
2. **Base de datos restaurada:** si el cambio tocó datos, la restauración por hash se comprueba, no se supone.
3. **Hoja grande:** las piezas se presentan en hoja grande, una por clase/formato, todas, para que el ojo del usuario juzgue el conjunto y no una muestra elegida.

El ojo del usuario en el cliente real manda sobre cualquier informe o captura de Muse.

---

## 4. Rendimiento: los límites reales de esta máquina

- **SwiftShader captura lenta [HECHO]:** en esta VM el render es por software (SwiftShader), sin GPU real. El juego corre en cámara lenta al capturar. Por eso todo se mide en **unidades de juego** (metros, velocidad del juego) y no en tiempo real, y las capturas se planifican con paciencia: un solo navegador/cliente pesado a la vez.
- **GLB de 48–62 MB [HECHO, PENDIENTE compactar]:** los archivos que salen de la fábrica pesan entre 48 y 62 MB cada uno. Es demasiado para cargar rápido y para acumular cientos. **[PENDIENTE]** la compactación sistemática (menos peso sin perder el aspecto hand-painted) antes de dar la masa por cerrada.
- **Texturas 2048 [HECHO]:** resolución de trabajo de las texturas. Es el equilibrio elegido: detalle suficiente de cerca con cámara 850, sin disparar el peso más de lo que ya pesa.

---

## 5. Seguridad

- **Credenciales solo por tarjeta segura [regla permanente]:** ninguna clave se pega en el chat ni aparece en capturas. Lo que se expone, se revoca y se rota, no se reutiliza.
- **Una cuenta Google: sebastianmontes20222 [HECHO]:** es la cuenta de trabajo para los servicios de GPU gratuita y afines. No se multiplican cuentas para saltar cuotas.
- **Solo local, nada público [regla permanente]:** servidor y cliente corren en local. Dripus no se publica, no se expone a internet y no acepta jugadores externos en esta etapa.
- **Secretos fuera del repo** (ver Capa 5).

---

## 6. La plantilla interna y el riesgo legal (dicho claro)

**Qué es la plantilla:** MuMain (cliente) y OpenMU (servidor) son software de otro juego usado como **molde técnico interno de trabajo**. No hay licencia de Webzen para usar su cliente ni sus datos, y OpenMU es un proyecto de servidor de código abierto que replica ese juego. Dripus se construye reemplazando todo lo visible y jugable sobre ese molde, en local, sin publicar.

**El riesgo, sin maquillar:**

- **Publicar Dripus con datos de Webzen (MuMain/Data, texturas, nombres, mapas originales) sería infracción** de derechos de autor y marca. Por eso: esos datos **nunca** suben a GitHub (ni privado), nunca se distribuyen, y la identidad de Dripus (nombre, clases, monedas Droins/Runas, paleta, fuentes, textos, arte hand-painted propio) reemplaza a la del MU en todo. Si algún día Dripus se publica, tiene que ser con cliente y datos propios o con licencia; con el molde actual, no.
- **Hunyuan3D tiene licencia de Tencent con territorios excluidos** (Unión Europea, Reino Unido y Corea quedan fuera si se publica globalmente). Mientras Dripus sea local y sin publicar, el riesgo práctico es bajo; si se piensa en publicar, hay que revisar esa licencia o cambiar la herramienta de generación antes, no después.
- **Assets de terceros** (personajes o sets de otras franquicias) no entran tal cual, ni siquiera pedidos por el usuario: se hace versión propia con la misma idea.

En una frase: **en local, como taller, el riesgo está controlado; publicar tal cual, no.** La arquitectura está pensada para que cada reemplazo acerque Dripus a ser 100% propio.

---

## 7. Quién decide qué

### Decide el usuario (Sebastián)

- Identidad y diseño: nombre, clases, monedas (Droins/Runas las nombró él), paleta, fuentes, aspecto de cada set, qué se aprueba y qué se rechaza. Su ojo en el cliente real es el veredicto final.
- Reglas de arte: todo hand-painted sin excepción, ropa por pieza, alas como ítem separado (nunca pegadas), sets únicos por clase (nunca recolores).
- Qué se publica, cuándo, y cualquier gasto o cuenta nueva.
- Decisiones de producto, presentadas en formato a/b/c con impacto y costo; su respuesta de una o dos palabras es final.

### Decide Muse (parámetros técnicos al servicio de un requisito ya pedido)

- Parámetros técnicos que sirven a un requisito ya declarado: ejemplo verificado, la **cámara 850** (el usuario pidió «todo distinguible en pantalla»; Muse eligió el número, el 23-dic-2026, y el usuario lo delegó explícitamente: «eso elígelo tú»).
- Método de producción: preparación RGBA 86%, QA de color, proyección frontal, reparto de lotes entre GPUs gratuitas en paralelo, orden de reemplazo slot por slot.
- Validación: cómo se captura, se mide y se presenta la evidencia (hoja grande, cliente real, hash de BD).
- Traer soluciones con evidencia, no problemas: buscar, probar y descartar herramientas es trabajo de Muse desde el 20-dic-2026 (sin Neon; Muse es el único constructor). Al usuario le llega el resultado validado, un bloqueo real, o la única decisión que es suya.

### La frontera, en una línea

Si cambia **qué es Dripus o cómo se ve**, decide el usuario. Si cambia **cómo se logra lo que ya pidió**, decide Muse y lo demuestra en pantalla.

---

## 8. Resumen de estados

| Pieza | Estado |
|---|---|
| Cliente MuMain + cargador GLB propio | HECHO |
| Cámara 850 permanente | HECHO |
| Config HD Enhanced | HECHO |
| Inventario 3D por casilla (RenderItem3D) | HECHO (alineación fina PENDIENTE) |
| Servidor OpenMU .NET + PostgreSQL | HECHO |
| 387 poderes en SkillsInitializer | HECHO (inventario; diseño por clase EN CURSO) |
| BD restaurable por hash | HECHO |
| Droins/Runas en cliente | HECHO |
| Droins/Runas en mensajes de servidor + tienda preview | PENDIENTE |
| Pipeline imagen 2D → Hunyuan3D → QA → proyección frontal | HECHO (piloto vikingo aprobado) |
| Masa 140 con proyección frontal | EN CURSO |
| Masa ropa 700 piezas (21 guantes + 5 botas por regenerar) | HECHO con defectos conocidos |
| GLB hand-painted 463 (60 descargados al 23-dic noche) | EN CURSO |
| Compactación GLB 48–62 MB | PENDIENTE |
| Barra inferior diseñada tal cual | PENDIENTE |
| Login animado estilo LoL en cliente | PENDIENTE (mockup listo) |
| Repo privado exe2027/dripus sin datos Webzen ni secretos | HECHO |
| Publicación de Dripus | NO — solo local, por diseño y por riesgo legal |


---

# DRIPUS — Lore v2: el mundo de la Gota

> **Actualización lore v3 (24-dic-2026):** gancho «Un dios murió, su sangre
> latió, y tu nombre ya está en la lista de cobro», tagline **«Las alas se
> ganan. El nombre se paga»**, misterio central de la última palabra,
> Casimir Vell con la Corona del Consejo sobre la silla vacía, orbes como
> deuda pequeña, reset 600 como seiscientos latidos que dejan eco, y final
> abierto por temporadas. Versión completa y vendible en
> `lore-v3-20261224/01-lore-completo-v3.md`, resumen publicitario de 30 s en
> `02-resumen-30s-publicitario.md` y textos de creación en
> `03-creacion-personaje.md`. Pendiente el sí del usuario a tagline y corona.


> Fecha: 24-dic-2026. Reescritura pedida por el usuario: misma profundidad
> estructural que el lore de League of Legends (eras, regiones-cultura,
> personajes insignia, tensiones, antagonista, arco central), identidad
> 100% Dripus. Nada de LoL entra aquí: ni nombres, ni regiones, ni
> campeones, ni historias.
>
> Marcas: **[Aprobado]** decisión cerrada del usuario · **[Implementado]**
> verificado en cliente/servidor · **[Propuesto]** diseño nuevo esperando
> su sí. Regla de idioma vigente: clases, poderes, sets y nombres propios
> en inglés; textos de juego en español.

## La frase del mundo

**La Gota no concede deseos. Presta pulso, y cobra.**

Todo en Dripus responde a una pregunta: ¿qué relación tiene con la Gota?
Si no puede responderla, no es de Dripus. **[Aprobado: núcleo]**

---

## 1. Historia por eras

### Era 0 — Antes del Latido

El mundo era frío y correcto. Los dioses viejos repartían estaciones como
quien reparte deudas, y los mortales vivían sin alas, sin magia y sin
nombre propio: cada pueblo era «los de abajo», «los del río», «los que
cavan». Nadie recuerda esta era con cariño. Se la recuerda como se
recuerda una casa sin fuego.

### Era 1 — La Primera Noche **[Aprobado: núcleo]**

Una gota de rubí —la primera sangre de los dioses caídos— cayó sobre el
valle y no se rompió: **latió**. El primer latido levantó la Capital. El
segundo despertó a las siete estirpes. El tercero hizo algo que nadie
había visto: a los que estaban cerca les crecieron alas de luz por un
instante, y luego se apagaron. Por eso el emblema es una gota alada y por
eso todo héroe nace sin alas: **las alas se ganan, no se heredan**.

Cada estirpe escuchó el latido distinto, y de esa diferencia nace todo el
conflicto del juego:

- La guardia escuchó una orden: *proteger*.
- Los eruditos escucharon una frase: *completar*.
- Las hijas de la selva escucharon una semilla: *cuidar*.
- Los del hielo escucharon un corazón dormido: *no despertar*.
- Los clanes escucharon una manada: *seguir*.
- Los de la mina escucharon una cadena: *romper*.
- Las mujeres del cuervo escucharon una deuda: *cobrar*.

### Era 2 — La Edad del Juramento

La guardia rodeó la Gota con un anillo de piedra y juró no tocarla jamás,
ni siquiera para salvarla. Los eruditos fundaron la primera biblioteca
para transcribir el latido. La selva germinó árboles que recuerdan
nombres. En el norte, un fragmento se congeló antes de tocar tierra. Fue
la única edad casi feliz, y duró lo que dura un juramento sin hambre.

### Era 3 — El Sangrado

La Gota empezó a sangrar hacia los bordes. Su luz se filtró a la nieve, al
mar, a la selva, a la ceniza, al cielo, al volcán y a lo profundo: nacieron
las **ocho heridas**. Las criaturas tocadas por esa luz se volvieron los
monstruos; los guardianes que abrazaron un fragmento demasiado fuerte se
volvieron los jefes. La magia dejó de ser un milagro y se volvió un
recurso, y todo recurso crea ladrones.

### Era 4 — La Guerra de los Fragmentos

Clanes, cultos y pretendientes pelearon por pedazos de la Gota. La ciudad
de Mirath quiso terminar la frase y el mar la ahogó. La fragua del volcán
encadenó mineros para templar fragmentos robados. Un capitán de la guardia
vendió el primer fragmento y descubrió que había compradores: así nacieron
los **Fragment Brokers**, los Corredores. La guerra no la ganó nadie; la
detuvo el cansancio y un hombre que vendió su nombre para pagar la paz.
De él se habla en la sección del antagonista.

### Era 5 — La Tregua Vigilada **[Aprobado: Capital neutral]**

La Capital impuso la tregua: dentro de sus muros ninguna estirpe manda
sobre otra, se comercia en **Droins** acuñados con la Gota grabada y las
**Runas** de la tienda circulan como piedras con una palabra de la frase.
Fuera de la Capital, cada herida favorece a una estirpe y castiga a otra.
La tregua no es paz: es un juramento vigilado, y romperlo matando
inocentes hace que la Gota retire su pulso. **[Aprobado: PvP libre con
castigo]**

### Era 6 — El Latido Acelerado (hoy)

La Gota late más rápido cada año. Los cronistas cuentan los latidos como
otros cuentan tormentas. Algo se mueve dentro: no un monstruo, dicen las
brujas, sino **la frase queriendo terminarse**. Cada héroe nuevo es una
respuesta posible: guardián, ladrón, sabio o deuda cobrada. Ahí empieza
el jugador.

### Era 7 — La que viene **[Propuesto: arco central]**

El arco central del juego: **La Segunda Caída**. Si la frase se completa,
la Gota caerá por segunda vez, y esta vez no habrá valle que la reciba.
Las facciones ya están tomando posición, los Corredores ya están
comprando, y el Primer Deudor ya está cobrando. El jugador decide, mapa a
mapa, si la frase se completa, se sella o se reescribe.

---

## 2. Las ocho regiones-herida

Cada mapa es una cultura, no solo un bioma: quién manda, qué se valora,
qué está prohibido, qué se pelea adentro y cómo mira a la Capital.
Niveles y estirpe ligada **[Aprobado]**; cultura y nombres **[Propuesto]**.

### 2.1 Rubyheart Vale — Valle de las Quests, la Capital (1–40)

- **Frase:** «Aquí nadie manda, y todos vigilan.»
- **Manda:** el Consejo de la Tregua, un asiento por estirpe y uno vacío
  que nadie se atreve a ocupar: el del Primer Deudor.
- **Valora:** el juramento, el comercio honesto, la palabra dada.
- **Prohibido:** tocar la Gota, vender fragmentos, matar inocentes.
- **Conflicto interno:** los Corredores compran en los callejones lo que el
  Consejo prohíbe en la plaza; la guardia lo sabe y no siempre puede
  probarlo.
- **Jefe:** The Oathbreaker Captain, el capitán que vendió el primer
  fragmento. Primer jefe del juego: enseña que el enemigo también fue
  héroe.

### 2.2 Frostspire Peaks — Cumbres Heladas (40–120) · Ice Knight

- **Frase:** «Un corazón lento no se rompe.»
- **Manda:** los duelistas del amanecer; quien gana el duelo del alba
  decide el día.
- **Valora:** la paciencia, la precisión, el juramento en hielo.
- **Prohibido:** fundir hielo sagrado, gritar en la tormenta, despertar lo
  dormido.
- **Conflicto interno:** saqueadores del deshielo quieren fundir el
  fragmento congelado y venderlo; los guardianes prefieren morir
  congelados antes que verlo latir.
- **Jefe:** Vesskar, the Frozen Warden, que se congeló abrazando el
  fragmento.

### 2.3 Sunken City of Mirath — Ciudad Sumergida (80–160) · Dark Sage / Witch

- **Frase:** «Toda página se paga.»
- **Manda:** nadie vivo. El Archivista Ahogado sigue catalogando muertos y
  la ciudad obedece su índice.
- **Valora:** el saber, el silencio, los nombres exactos.
- **Prohibido:** leer la última página, decir un nombre al revés, salir
  debiendo.
- **Conflicto interno:** Buscadores de la Frase quieren bajar a leer;
  Guardianes quieren sellar la cúpula para siempre; las brujas solo
  quieren cobrar lo que la ciudad debe.
- **Jefe:** The Drowned Archivist.

### 2.4 Gloomgrove Wilds — Selva Oscura (120–200) · Elf Huntress

- **Frase:** «Pide permiso, o la raíz cobra.»
- **Manda:** la Madre de Espinas cuando está limpia; el Círculo de Raíz
  cuando está corrupta.
- **Valora:** la memoria larga, la poda justa, la canción de caza.
- **Prohibido:** talar sin pedir, cazar por deporte, quemar un claro.
- **Conflicto interno:** leñadores de fragmentos cortan árboles que
  recuerdan nombres para vender la madera que susurra; la selva poda a
  quien no puede curar.
- **Jefe:** Mother of Thorns, la selva con forma de reina y una semilla
  mala clavada.

### 2.5 Ashen Desert — Desierto de Ceniza (150–250) · Viking / Orc Brute

- **Frase:** «El agua se paga, la deuda también.»
- **Manda:** quien controla los pozos y las rutas; hoy, un cobrador de
  peaje.
- **Valora:** la caravana que llega, la deuda pagada con trabajo, seguir
  al lobo cuando el mapa no sirve.
- **Prohibido:** negar agua a un moribundo, abandonar una caravana,
  vender rutas a los Corredores.
- **Conflicto interno:** clanes vikingos y cargadores orcos se necesitan y
  se desprecian; ambos odian al peaje más de lo que se odian entre sí.
- **Jefe:** Kharzul, Tollkeeper of the Ash Road.

### 2.6 Skyward Isles — Islas del Cielo (180–280, requiere alas) · Todas

- **Frase:** «El cielo se merece.»
- **Manda:** el viento y quien porta alas; no hay rey, hay nidos.
- **Valora:** merecer la altura, defender los nidos, no robar en el aire.
- **Prohibido:** volar con alas robadas, cazar dragones menores, mirar
  abajo con miedo (dicen que el cielo lo nota).
- **Conflicto interno:** la Reina Sin Alas arranca las de otros para
  recuperar las suyas; los Corredores perdieron su ruta aérea y quieren
  comprarla de vuelta.
- **Jefe:** Vhalia, the Wingless Queen. *(Renombrada: el nombre anterior
  coincidía con un campeón de LoL; fuera.)*

### 2.7 Embermaw Volcano — Volcán Infernal (200–320) · Shadow Knight / Orc Brute

- **Frase:** «Aquí todo se templa o se rompe.»
- **Manda:** la fragua mayor y quien tenga la cadena más larga.
- **Valora:** el trabajo que libera, el acero honesto, levantarse.
- **Prohibido:** templar fragmentos robados, encadenar a un inocente,
  golpear a quien no puede defenderse fuera de guerra.
- **Conflicto interno:** mineros orcos contra cultos del volcán que
  compran fragmentos; caballeros caídos venden lo que juraron proteger.
- **Jefe:** Thrennok, the Chainforger, que encadena mineros, bestias y
  fragmentos por igual.

### 2.8 The Hollow Below — Mazmorra del Inframundo (250–600) · Witch / Shadow Knight

- **Frase:** «Abajo, todo nombre tiene precio.»
- **Manda:** el Cobrador de Nombres, acreedor de todos los muertos.
- **Valora:** pagar, perdonar o maldecir con claridad; nada gratis.
- **Prohibido:** bajar sin nombre, subir debiendo, leer la lista entera.
- **Conflicto interno:** los muertos que aún deben algo empujan hacia
  arriba; las brujas negocian; los caballeros descienden y vuelven sin
  pedir permiso.
- **Jefe:** The Collector of Names. No pelea por un fragmento: pelea por
  la lista entera, y el nombre del jugador ya está en ella.

---

## 3. Los siete linajes y su personaje insignia

Cada clase es un linaje con una cara: el personaje insignia es mentor,
rival o leyenda viva de su estirpe, aparece en quests, en la cinemática de
la Primera Noche y en la pantalla de creación. Clases y evoluciones
**[Aprobado]**; insignias **[Propuesto]**. Alas, arma y escudo son ítems
equipables separados, nunca aparecen por evolucionar **[Aprobado]**.

### 3.1 Shadow Knight → Blade Warden → Blade Sovereign

- **Linaje:** la guardia que rodeó la Gota la primera noche. Armadura
  negra porque juraron no brillar más que la Gota; el rojo aparece cuando
  la promesa sangra.
- **Insignia: Kaelith Vane, the First Warden.** Sostuvo la puerta de la
  Capital durante la Guerra de los Fragmentos sin matar a nadie: solo
  aguantó. Su defecto: cree que aguantar siempre alcanza. Su rival: el
  Capitán Rompejuramentos, que fue su escudero.
- **Frase:** «Mi espada no decide. Mi juramento sí.»
- **Ultimate:** Ruby Judgment — la Gota juzga a través de su espada.

### 3.2 Dark Sage → Soul Sage → Archmage

- **Linaje:** eruditos que escucharon la Gota como una frase incompleta.
  No la adoran: la estudian. Su peligro es querer terminarla.
- **Insignia: Orin Thale, the Unfinished.** Leyó media página en Mirath y
  volvió hablando en preguntas. Busca la última página para cerrarla, no
  para leerla; nadie le cree del todo, ni él.
- **Frase:** «Toda respuesta es una deuda con la siguiente pregunta.»
- **Ultimate:** Eighth Wound — abre las ocho heridas a la vez por un
  instante.

### 3.3 Elf Huntress → Elf Muse → Elf Queen

- **Linaje:** hijas de la selva donde la luz germinó. No cazan por
  deporte: podan lo que la selva no puede curar.
- **Insignia: Lirien Thornsong.** La selva le devolvió una canción con su
  propia voz y desde entonces canta antes de disparar, para que la presa
  sepa quién la poda. Su defecto: perdona demasiado tarde.
- **Frase:** «La raíz recuerda lo que la flecha olvida.»
- **Ultimate:** Queen's Canopy.

### 3.4 Ice Knight → Frost Duelist

- **Linaje:** nacidos junto al fragmento congelado; su corazón late lento
  para no derretirlo. Nacen como segunda clase: ya vienen templados.
- **Insignia: Iseult Marr, the Dawn Duelist.** Gana el duelo del alba
  desde los quince años y cada mañana elige no mandar. Su rival: su
  hermano, que quiere fundir el fragmento y ser rey del deshielo.
- **Frase:** «Lento no es débil. Lento es exacto.»
- **Ultimate:** Absolute Zero Oath.

### 3.5 Viking → Wolf Emperor

- **Linaje:** clanes que aprendieron a seguir lobos cuando los mapas
  dejaron de servir. El lobo no es mascota: es testigo, hermano y juez.
- **Insignia: Ragna Wolfmother.** Cruzó el Desierto de Ceniza guiada por
  una loba ciega y fundó la ruta que hoy cobra peaje Kharzul. Su defecto:
  no sabe pedir ayuda, solo ofrecerla.
- **Frase:** «La manada no abandona. A veces espera.»
- **Ultimate:** Night of the Pack.

### 3.6 Orc Brute → Fist Tyrant

- **Linaje:** forjados en minas donde la luz endureció piel y voluntad.
  Primera ley: no golpear a quien no puede defenderse, salvo en guerra.
- **Insignia: Urzha Chainbreaker.** Rompió la cadena de la mina mayor con
  las manos y liberó a otros antes de liberarse. Los cultos del volcán la
  llaman tirana; los mineros, madre.
- **Frase:** «La cadena se rompe empezando por la del otro.»
- **Ultimate:** Tyrant Slam.

### 3.7 Witch → Blood Witch → Void Witch

- **Linaje:** mujeres que escucharon lo que la Gota escondió bajo tierra.
  Su cuervo trae nombres de muertos que aún deben algo. Cobran, perdonan
  o maldicen según el precio. Nada gratis.
- **Insignia: Vespera Noct, Keeper of the Ledger.** Lleva el Libro del
  Cuervo y conoce el nombre que el Primer Deudor vendió. Su defecto:
  nunca perdona una deuda propia.
- **Frase:** «Todo precio se dice antes. El mío también.»
- **Ultimate:** Raven Court.

---

## 4. Facciones en tensión **[Propuesto]**

Órdenes transversales: cualquier clase puede jurar lealtad menor a una.
Dan reputación, quests, títulos y cosméticos; nunca poder que rompa el
balance. Lo nuevo en v2: cada una tiene un enemigo declarado y un precio.

| Facción | Cree que la Gota… | Enemigo declarado | Precio de jurar |
|---|---|---|---|
| Wardens of the Drop | debe protegerse, nunca tocarse | Fragment Brokers | No puedes vender fragmentos jamás |
| Seekers of the Sentence | es una frase por completar | Wardens (los acusan de ceguera) | Debes entregar toda página que encuentres |
| Rootbound Circle | germinó y hay que cuidarla | Leñadores y Corredores | No puedes quemar ni talar sin permiso |
| Ash Road Clans | es ruta, agua y deuda pagada | Kharzul y su peaje | Debes escoltar caravanas cada ciclo |
| The Raven Ledger | esconde deudas por cobrar | The Collector of Names | Tu nombre entra en el Libro |
| Fragment Brokers | es mercancía | Todas las demás, en secreto | Marca de Juramento Roto si te descubren |

La tensión central: Guardianes y Buscadores se necesitan y se desprecian;
el Libro del Cuervo le debe algo al Cobrador; los Corredores le compran a
todos y le venden al Primer Deudor.

## 5. El antagonista: el Primer Deudor **[Propuesto]**

**Casimir Vell, the First Debtor.** Cuando la Guerra de los Fragmentos
estaba por quemar la Capital, Casimir —cronista de la tregua, un hombre
sin estirpe ni alas— hizo lo único que nadie se atrevía: bajó a The Hollow
Below y vendió su nombre al Cobrador a cambio de que la guerra se
detuviera. Funcionó. La tregua se firmó. Y Casimir volvió sin nombre,
sin sombra en los espejos y con una silla vacía en el Consejo que nadie
puede ocupar.

Ahora el Cobrador le cobra intereses: cada fragmento que los Corredores
compran, cada nombre que un héroe pierde al resetear mal, cada latido
acelerado de la Gota acorta su plazo. Casimir no quiere destruir el
mundo; quiere **completar la frase** para que la Gota caiga por segunda
vez y, en el caos, recuperar su nombre antes de que la lista se cierre.
Es un antagonista trágico, no un monstruo: salvó al mundo una vez y el
mundo le debe la paz que disfruta. Por eso duele pelear contra él, y por
eso algunos NPC lo defienden.

Señales desde el nivel 1: la silla vacía del Consejo, un comprador sin
rostro en los callejones, el cuervo de Vespera mirando a alguien que no
está. Su nombre verdadero solo lo conoce el Libro del Cuervo.

## 6. Arco central y eventos

**Arco de temporada: La Segunda Caída [Propuesto].** Tres actos jugables:
(1) *El Comprador* — los Corredores acaparan fragmentos, eventos de
caravana y mercado negro; (2) *El Latido* — la Gota acelera, jefes de
mapa reforzados, la Reina Sin Alas y Kharzul caen o se venden; (3) *La
Frase* — descenso final a The Hollow Below con el nombre del jugador en
juego y tres desenlaces según reputación de facción: sellar, completar o
reescribir. Cinemática de apertura: la Primera Noche contada por los
siete insignia, cada uno escuchando algo distinto.

Eventos con nombre propio **[Aprobado que se quedan y se renombran]**:
La Caída de la Gota, Castillo Carmesí, Plaza del Juicio, Castillo del
Abismo, Torre de la Fragua, La Ruta de Ceniza, Noche de la Manada, El
Libro Abierto y Cielo en Disputa. Cada evento alimenta el arco: quien gana
la Ruta de Ceniza decide si los Corredores reciben fragmentos esa semana.

## 7. Resets, evoluciones y alas en la historia

- **Evoluciones [Aprobado]:** no es «subir de clase», es cargar una parte
  mayor de la Gota sin romperse. Quest 150, juramento 220, etapa final
  380/400. Cambia rostro y ropa base; alas/arma/escudo no aparecen solos.
- **Resets [Aprobado: conserva evolución y lore; reset al nivel 600,
  decisión del usuario el 24-dic-2026, aplicada en configuración]:**
  el nivel máximo normal es 600 y el reset exige nivel 600 (ya no 400);
  la etapa final 380/400 y el ultimate de nivel 400 se conservan, y el
  tramo 400–600 es la vida madura previa a la nueva vida. una nueva vida, no amnesia. En el lore, el
  héroe devuelve su pulso a la Gota y lo recibe de nuevo: por eso los
  cronistas cuentan vidas y los NPC tratan distinto a un alma vieja. El
  riesgo narrativo: cada reset deja un eco de tu nombre abajo, y el
  Cobrador colecciona ecos. Resetear mucho te hace fuerte y te hace
  visible para el antagonista.
- **Alas [Aprobado: ítem equipable separado]:** el don visible de la
  Primera Noche. Se forjan con materiales de las heridas, no se compran
  hechas con Runas; la tienda vende apariencias de alas ya ganadas.
  Familias por herida: escarcha, hoja, ceniza, vacío y rubí.

## 8. Economía y tono

**Droins** (moneda normal, implementado el nombre) y **Runas** (tienda,
implementado el nombre): el droin vale porque la tregua lo respalda; la
runa es una piedra con una palabra de la frase y no se falsifica. Regla
anti-pay-to-win propuesta: Runas compran cosméticos y comodidad, nunca
fragmentos, evoluciones, ultimates ni alas hechas.

**Tono:** dark fantasy adulto, registro por región: crónica solemne en la
Capital, duelo y silencio en el hielo, horror de archivo en Mirath,
canción y poda en la selva, deuda y viento en la ceniza, vértigo en el
cielo, guerra y forja en el volcán, precio y silencio abajo. Humor seco
de NPC, nunca chiste que rompa el mundo.

## 9. Estado

| Pieza | Estado |
|---|---|
| Gota de Rubí, 8 heridas, 7 estirpes, tono oscuro épico | **Aprobado** |
| Clases/evoluciones, alas ítem separado, PvP con castigo | **Aprobado** |
| Droins / Runas (nombres en cliente) | **Implementado** |
| Eras 0–7, culturas por región, 7 insignia con nombre | **Propuesto** (v2) |
| Antagonista Primer Deudor y arco La Segunda Caída | **Propuesto** (v2) |
| Facciones con enemigo y precio | **Propuesto** (v2) |
| Reset a nivel 600 como «seiscientos latidos» | **Aplicado en configuración BD 24-dic-2026** (MaximumLevel 600, RequiredLevel 600); falta reinicio servidor + prueba cliente |
| Cinemática Primera Noche con los 7 insignia | **Propuesto**; login animado aprobado en dirección |

Pendiente de su sí: nombres de insignia, antagonista, arco central y
culturas por región. Con su aprobación, esta v2 reemplaza la sección de
lore del plan maestro como biblia vigente.

---
# DRIPUS — Poderes por clase (10 por clase, 70 total)

Fecha 2026-12-24. Nombres reutilizados de `ARQUITECTURA-LORE-Y-PODERES.md` (aprobado 18-dic);
renombrados los que eran nombre de plantilla visible y reasignados los números compartidos
entre clases a números calificados propios verificados en BD viva (`bd-skills-por-clase-final.txt`).
Ultimate solo tras evolución final (etapa final, nivel diseño 400).

**Cómo leer:** daño % = diseño propuesto sobre el básico (no aplicado; el daño real hoy es
`AttackDamage` de BD, 0 = multiplicador de arma). Cooldown = `delay` del cliente en ms
(OpenMU servidor no tiene cooldown por skill; 0 = ritmo de animación). Maná/AG/nivel BD = reales.
Animación = acción `PLAYER_*` exacta en `MuMain/src/source/Core/Globals/_enum.h` asignada en
`GameLogic/Combat/ClassAttack.cpp`/`SkillCast.cpp`, o «sin animación propia: reutilizar X».

## Shadow Knight → Blade Warden → Blade Sovereign

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 23 | **Crimson Slash** | Shadow Knight | basico | 100% (0) | 0 | 10/0 | 1 (—) | PLAYER_ATTACK_SKILL_SWORD1; AT_SKILL_SLASH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Corte carmesí del juramento contra un enemigo cercano. |
| 19 | **Falling Oath** | Shadow Knight | directo | 130% (0) | 0 | 9/0 | 20 (—) | PLAYER_ATTACK_SKILL_SWORD2; AT_SKILL_FALLING_SLASH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Golpe descendente que castiga desde arriba y empuja al objetivo. |
| 22 | **Cyclone Guard** | Shadow Knight | directo | 120% (0) | 0 | 9/0 | 40 (—) | PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_CYCLONE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Tajo circular corto: nadie cruza el círculo del guardia. |
| 48 | **Swell of the Drop** | Shadow Knight | buff | 0% (0) | 0 | 22/24 | 80 (120) | PLAYER_SKILL_VITALITY; AT_SKILL_SWELL_LIFE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La Gota presta su pulso: aumenta la vida máxima propia y del grupo. |
| 41 | **Blood Storm** | Blade Warden | area | 160% (0) | 0 | 10/10 | 150 (150) | PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_TWISTING_SLASH; srv AreaSkillAttackAction.cs | Giro de frontera que hiere a todos los enemigos alrededor. |
| 43 | **Death Mark** | Blade Warden | directo | 180% (70) | 0 | 15/12 | 160 (160) | PLAYER_ATTACK_DEATHSTAB; AT_SKILL_DEATHSTAB; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Estocada que marca a quien rompió el juramento. |
| 42 | **Wrath of the Oath** | Blade Warden | area | 190% (60) | 0 | 25/20 | 170 (170) | PLAYER_ATTACK_SKILL_FURY_STRIKE; AT_SKILL_RAGEFUL_BLOW; srv AreaSkillAttackAction.cs | Ira contenida que estalla en un arco frente al caballero. |
| 232 | **Sovereign Fall** | Blade Sovereign | area | 240% (110) | 0 | 30/24 | 380 (380) | PLAYER_SKILL_BLOW_OF_DESTRUCTION; AT_SKILL_STRIKE_OF_DESTRUCTION; srv AreaSkillAttackAction.cs | Una hoja cae como sentencia sobre una zona amplia. |
| 44 | **Crescent Eclipse** | Blade Sovereign | area | 230% (90) | 0 | 22/15 | 390 (380) | PLAYER_ATTACK_RUSH; AT_SKILL_RUSH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Arco de eclipse rojo que barre a los enemigos cercanos. |
| 344 | **Ruby Judgment** | Blade Sovereign | ultimate | 350% (180) | 10000 | 87/29 | 400 (400) | PLAYER_ATTACK_RUSH; AT_SKILL_RUBY_JUDGMENT; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La Gota juzga a través de su espada: golpe final devastador. |

## Dark Sage → Soul Sage → Archmage

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 17 | **Void Bolt** | Dark Sage | basico | 100% (3) | 0 | 1/0 | 1 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_ENERGYBALL; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Una palabra lanzada: proyectil arcano rápido y barato. |
| 4 | **Ember Word** | Dark Sage | directo | 120% (8) | 0 | 3/0 | 20 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_FIREBALL; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Primera sílaba de fuego contra un solo enemigo. |
| 7 | **Frost Script** | Dark Sage | control | 90% (10) | 0 | 38/0 | 40 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_ICE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Escritura que congela y frena al objetivo. |
| 16 | **Soulward Veil** | Dark Sage | buff | 0% (0) | 0 | 70/22 | 80 (—) | PLAYER_SKILL_FLASH; AT_SKILL_SOUL_BARRIER; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Su alma como escudo: reduce el daño recibido. |
| 40 | **Soul Nova** | Soul Sage | area | 200% (0) | 0 | 15/45 | 150 (100) | PLAYER_SKILL_HELL_BEGIN/PLAYER_SKILL_HELL_START; AT_SKILL_NOVA; srv NovaSkillStartPlugin.cs/NovaSkillStopPlugin.cs | El alma se expande y detona alrededor del sabio. |
| 3 | **Syllable of Storms** | Soul Sage | directo | 150% (17) | 0 | 15/0 | 160 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_LIGHTNING; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Un rayo pronunciado que cae sobre el enemigo nombrado. |
| 10 | **Hellfire Lecture** | Soul Sage | area | 210% (120) | 0 | 160/0 | 170 (—) | PLAYER_SKILL_HELL; AT_SKILL_HELL_FIRE; srv AreaSkillAttackAction.cs | Una lección que quema el suelo frente al sabio. |
| 2 | **Starfall Ruin** | Archmage | area | 240% (21) | 0 | 12/0 | 380 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_METEO; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Hace caer una frase del cielo sobre una zona. |
| 39 | **Thesis of Winter** | Archmage | area | 230% (80) | 0 | 100/5 | 390 (—) | PLAYER_SKILL_FLASH; AT_SKILL_ICE_STORM; srv AreaSkillAttackAction.cs | Tesis final del invierno: tormenta de hielo en área. |
| 14 | **Eighth Wound** | Archmage | ultimate | 350% (100) | 0 | 200/0 | 400 (—) | PLAYER_SKILL_INFERNO; AT_SKILL_INFERNO; srv AreaSkillAttackAction.cs | Abre por un instante la herida completa de la Gota. |

## Elf Huntress → Elf Muse → Elf Queen

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 24 | **Triple Bloom Shot** | Elf Huntress | basico | 110% (0) | 0 | 5/0 | 1 (—) | PLAYER_ATTACK_BOW; AT_SKILL_TRIPLE_SHOT; srv AreaSkillAttackAction.cs | Tres flores, tres blancos: abanico de flechas. |
| 52 | **Piercing Arrow** | Elf Huntress | directo | 170% (70) | 0 | 7/9 | 20 (130) | PLAYER_ATTACK_BOW; AT_SKILL_PENETRATION; srv AreaSkillAttackAction.cs | Flecha que pide permiso y atraviesa en línea. |
| 26 | **Healing Bloom** | Elf Huntress | curacion | 0% (0) | 0 | 20/0 | 40 (—) | PLAYER_SKILL_ELF1; AT_SKILL_HEALING; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La selva cierra la herida de un aliado. |
| 27 | **Rootward Blessing** | Elf Huntress | buff | 0% (0) | 0 | 30/0 | 80 (—) | PLAYER_SKILL_ELF1; AT_SKILL_DEFENSE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Raíz que sostiene: aumenta la defensa del grupo. |
| 28 | **Song of Edges** | Elf Muse | buff | 0% (0) | 0 | 40/0 | 150 (—) | PLAYER_SKILL_ELF1; AT_SKILL_ATTACK; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Canción que afila: aumenta el daño del grupo. |
| 32 | **Summon Grove Spirit** | Elf Muse | invocacion | 0% (0) | 0 | 110/0 | 160 (—) | PLAYER_SKILL_ELF1; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Llama a un espíritu menor de la selva a pelear a su lado. |
| 51 | **Frostnote Arrow** | Elf Muse | control | 140% (105) | 0 | 10/12 | 170 (—) | PLAYER_ATTACK_BOW; AT_SKILL_ICE_ARROW; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Nota fría que detiene al enemigo con hielo. |
| 235 | **Arrow Rain** | Elf Queen | area | 220% (40) | 0 | 10/7 | 380 (100) | PLAYER_SKILL_FLAMESTRIKE; AT_SKILL_MULTI_SHOT; srv AreaSkillAttackAction.cs | La copa del árbol llueve flechas sobre una zona. |
| 234 | **Grove of Mending** | Elf Queen | curacion | 0% (0) | 0 | 40/10 | 390 (100) | PLAYER_RECOVER_SKILL; AT_SKILL_RECOVER; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Un claro seguro en plena guerra: cura al grupo. |
| 77 | **Queen's Canopy** | Elf Queen | ultimate | 0% (0) | 200 | 50/10 | 400 (220) | PLAYER_SKILL_ELF1; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | El cielo se vuelve bosque: flechas sin pausa por un tiempo. |

## Ice Knight → Frost Duelist

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 56 | **Frost Strike** | Ice Knight | basico | 120% (0) | 0 | 15/0 | 1 (—) | PLAYER_FENRIR_ATTACK_MAGIC; AT_SKILL_POWER_SLASH; srv AreaSkillAttackAction.cs | Corte de escarcha en línea corta frente al duelista. |
| 57 | **Spiral Frost** | Ice Knight | area | 140% (75) | 0 | 20/15 | 20 (—) | sin animación propia: reutilizar PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_SPIRAL_SLASH; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Torbellino de nieve que barre a su alrededor. |
| 55 | **Ember Denied** | Ice Knight | area | 150% (80) | 0 | 15/20 | 40 (—) | PLAYER_ATTACK_SKILL_WHEEL; AT_SKILL_FIRE_SLASH; srv AreaSkillAttackAction.cs | Fuego robado y apagado: arco ígneo domado por el hielo. |
| 18 | **Ice Vein Guard** | Ice Knight | buff | 0% (0) | 0 | 30/0 | 60 (—) | PLAYER_DEFENSE1; AT_SKILL_BLOCKING; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Sangre fría, defensa alta: guardia personal de escarcha. |
| 11 | **Frostwave Pulse** | Ice Knight | directo | 130% (14) | 0 | 5/0 | 80 (—) | PLAYER_ATTACK_DEATH_CANNON; AT_SKILL_POWERWAVE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Pulso de onda helada contra un enemigo. |
| 47 | **Frostspike Impale** | Ice Knight | directo | 150% (15) | 0 | 8/0 | 100 (28) | PLAYER_ATTACK_SKILL_SPEAR; AT_SKILL_IMPALE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Estaca de hielo que ensarta y empuja al objetivo. |
| 67 | **Frozen Prison** | Frost Duelist | control | 60% (0) | 0 | 70/50 | 380 (—) | PLAYER_ATTACK_STUN; sin AT_SKILL: reutilizar familia; srv AreaSkillAttackAction.cs | Jaula de hielo que aturde y detiene al enemigo. |
| 73 | **Glacier Lance** | Frost Duelist | directo | 190% (85) | 0 | 130/7 | 385 (—) | sin animación propia: reutilizar PLAYER_ATTACK_DEATH_CANNON; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Lanza de glaciar de energía concentrada a distancia. |
| 237 | **Glacier Break** | Frost Duelist | area | 240% (110) | 0 | 120/10 | 390 (220) | PLAYER_SKILL_GIGANTICSTORM; AT_SKILL_GIGANTIC_STORM; srv AreaSkillAttackAction.cs | El glaciar se parte: tormenta helada sobre una zona. |
| 12 | **Absolute Zero Oath** | Frost Duelist | ultimate | 350% (80) | 0 | 140/0 | 400 (—) | PLAYER_SKILL_FLASH; AT_SKILL_FLASH; srv AreaSkillAttackAction.cs | Todo se detiene menos su juramento: haz de frío absoluto. |

## Viking → Wolf Emperor

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 60 | **Wolf Charge** | Viking | basico | 130% (10) | 0 | 10/0 | 1 (—) | PLAYER_ATTACK_RUSH; AT_SKILL_FORCE; srv ForceSkillAction.cs | El lobo abre camino: embestida que empuja al enemigo. |
| 66 | **Clanwave Shove** | Viking | control | 110% (50) | 0 | 10/0 | 20 (—) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; sin AT_SKILL: reutilizar familia; srv ForceSkillAction.cs (ForceWave) | Golpe que empuja como viento de clan. |
| 61 | **Forgebrand Burst** | Viking | directo | 160% (100) | 0 | 25/0 | 40 (—) | sin animación propia: reutilizar PLAYER_ATTACK_SKILL_SWORD3; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Hacha de fragua y ceniza contra un enemigo lejano. |
| 64 | **War Howl** | Viking | buff | 0% (0) | 0 | 50/50 | 60 (—) | sin animación propia: reutilizar PLAYER_SKILL_ATT_UP_OURFORCES; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Aullido de clan: sube el daño crítico del grupo. |
| 62 | **Packquake Stomp** | Viking | area | 200% (150) | 10000 | None/50 | 80 (—) | sin animación propia: reutilizar PLAYER_ATTACK_STUN; sin AT_SKILL: reutilizar familia; srv EarthShakeSkillPlugIn.cs | La tierra escucha las botas: sismo alrededor del vikingo. |
| 78 | **Ashen War Cry** | Viking | area | 190% (130) | 0 | 45/10 | 100 (—) | sin animación propia: reutilizar PLAYER_SKILL_FLAMESTRIKE; sin AT_SKILL: reutilizar familia; srv AreaSkillAttackAction.cs | Grito de guerra ardiente que quema en área. |
| 63 | **Call the Witness** | Wolf Emperor | invocacion | 0% (0) | 30000 | 70/30 | 380 (—) | sin animación propia: reutilizar PLAYER_SKILL_ATT_UP_OURFORCES; sin AT_SKILL: reutilizar familia; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Llama a su compañero de manada, testigo y juez. |
| 76 | **Pack Hunt** | Wolf Emperor | area | 220% (60) | 1500 | 50/20 | 385 (110) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; AT_SKILL_PLASMA_STORM_FENRIR; srv AreaSkillAttackAction.cs | Lobos espectrales cazan en tormenta sobre la zona. |
| 238 | **Storm of the Alpha** | Wolf Emperor | area | 240% (190) | 0 | 50/15 | 390 (100) | PLAYER_SKILL_FLAMESTRIKE; AT_SKILL_CHAOTIC_DISEIER; srv AreaSkillAttackAction.cs | Tormenta del alfa que arrasa el campo cercano. |
| 65 | **Night of the Pack** | Wolf Emperor | ultimate | 350% (250) | 5000 | None/100 | 400 (—) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; sin AT_SKILL: reutilizar familia; srv AreaSkillAttackAction.cs (ElectricSpikeSkillId) | Toda la manada ataca a la vez en una descarga brutal. |

## Orc Brute → Fist Tyrant

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 260 | **Bone Crush** | Orc Brute | basico | 120% (0) | 0 | 9/0 | 1 (—) | PLAYER_ATTACK_FIST; AT_SKILL_KILLING_BLOW; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Hueso contra hueso: puñetazo múltiple a quemarropa. |
| 261 | **Beast Uppercut** | Orc Brute | directo | 140% (0) | 0 | 9/0 | 20 (—) | PLAYER_ATTACK_FIST; AT_SKILL_BEAST_UPPERCUT; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Golpe de bestia noble que levanta al enemigo. |
| 262 | **Chain of the Mine** | Orc Brute | directo | 160% (0) | 700 | 15/20 | 40 (150) | sin animación propia: reutilizar PLAYER_SKILL_HAND1; AT_SKILL_CHAIN_DRIVE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | La cadena ahora obedece: azote que arrastra. |
| 263 | **Greenshadow Rush** | Orc Brute | area | 180% (0) | 0 | 70/0 | 60 (180) | PLAYER_SKILL_DARKSIDE_ATTACK; AT_SKILL_DARKSIDE; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Sombra verde en carga contra los enemigos cercanos. |
| 266 | **Armorbreaker Oath** | Orc Brute | buff | 0% (0) | 0 | 50/10 | 80 (120) | PLAYER_SKILL_ATT_UP_OURFORCES; AT_SKILL_ATT_UP_OURFORCES; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | No pregunta por la armadura: penetra la defensa enemiga. |
| 267 | **Mineheart Vigor** | Orc Brute | buff | 0% (0) | 0 | 50/10 | 100 (80) | PLAYER_SKILL_ATT_UP_OURFORCES; AT_SKILL_HP_UP_OURFORCES; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Cuerpo de mina y volcán: más vida para él y su grupo. |
| 268 | **Ironhide Stance** | Fist Tyrant | buff | 0% (0) | 0 | 50/10 | 380 (50) | PLAYER_SKILL_ATT_UP_OURFORCES; AT_SKILL_DEF_UP_OURFORCES; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Piel de hierro: más bloqueo y aguante. |
| 264 | **Roar of the Deep Mine** | Fist Tyrant | area | 210% (0) | 700 | 50/30 | 385 (150) | sin animación propia: reutilizar PLAYER_SKILL_DRAGONLORE; AT_SKILL_DRAGON_ROAR; srv DragonRoarSkillPlugIn.cs | La mina entera ruge y aturde a su alrededor. |
| 270 | **Ember Fist Volley** | Fist Tyrant | area | 220% (0) | 1200 | 30/0 | 390 (—) | sin animación propia: reutilizar PLAYER_SKILL_HAND2; AT_SKILL_PHOENIX_SHOT; srv AreaSkillAttackAction.cs | Lluvia de puños de brasa sobre una zona. |
| 269 | **Tyrant Slam** | Fist Tyrant | ultimate | 350% (90) | 0 | 20/15 | 400 (—) | sin animación propia: reutilizar PLAYER_ATTACK_RUSH; AT_SKILL_OCCUPY; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Carga rompiendo filas: el suelo recuerda quién manda. |

## Witch → Blood Witch → Void Witch

| # | Poder | Etapa | Tipo | Daño % diseño (base BD) | CD ms | Maná/AG | Nivel diseño (BD) | Animación / efecto | Descripción |
|---:|---|---|---|---:|---:|---|---:|---|---|
| 214 | **Raven Curse** | Witch | basico | 120% (35) | 0 | 50/0 | 1 (—) | PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_ALICE_DRAINLIFE; srv DrainLifeSkillPlugIn.cs | El cuervo cobra una deuda: drena vida del enemigo. |
| 221 | **Blood Hex** | Witch | control | 60% (0) | 4000 | 50/15 | 20 (—) | PLAYER_SKILL_FLASH; AT_SKILL_ALICE_WEAKNESS; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Marca de sangre que debilita el ataque enemigo. |
| 219 | **Sleep of Ashes** | Witch | control | 40% (0) | 0 | 20/3 | 40 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_ALICE_SLEEP; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Ceniza en los ojos: duerme al objetivo. |
| 222 | **Shattered Certainty** | Witch | control | 60% (0) | 4000 | 70/15 | 80 (—) | PLAYER_SKILL_FLASH; AT_SKILL_ALICE_ENERVATION; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Rompe la certeza enemiga: baja su defensa. |
| 215 | **Bloodbound Lightning** | Blood Witch | area | 190% (70) | 0 | 85/0 | 150 (—) | PLAYER_SKILL_CHAIN_LIGHTNING_UNI; AT_SKILL_ALICE_CHAINLIGHTNING; srv ChainLightningSkillPlugIn.cs | Rayo firmado en sangre que salta entre enemigos. |
| 218 | **Debt of Fury** | Blood Witch | buff | 0% (0) | 5000 | 100/50 | 160 (—) | PLAYER_SKILL_LIGHTNING_SHOCK; AT_SKILL_ALICE_BERSERKER; srv TargetedSkillDefaultPlugin.cs / MagicEffect (buff) | Poder a crédito: más daño a cambio de defensa. |
| 223 | **Debt Detonation** | Blood Witch | area | 200% (40) | 4000 | 90/5 | 170 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_SUMMON_EXPLOSION; srv SkillExplosion.cs | La deuda estalla sobre los enemigos marcados. |
| 224 | **Void Rift** | Void Witch | area | 230% (65) | 4000 | 110/10 | 380 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; sin AT_SKILL: reutilizar familia; srv RequiemSkillPlugIn.cs | Abre una grieta negociada con el vacío. |
| 225 | **Rot of Names** | Void Witch | area | 240% (80) | 4000 | 120/15 | 390 (—) | sin animación propia: reutilizar PLAYER_SKILL_DRAIN_LIFE_UNI; AT_SKILL_SUMMON_POLLUTION; srv PollutionSkillPlugIn.cs | Nombres podridos en el aire que corroen en área. |
| 230 | **Raven Court** | Void Witch | ultimate | 350% (95) | 0 | 115/7 | 400 (—) | PLAYER_SKILL_LIGHTNING_SHOCK; AT_SKILL_LIGHTNING_SHOCK; srv AreaSkillAttackAction.cs | El cuervo trae a todos los muertos en una descarga final. |


---

# Conteo de poderes Dripus — 2026-12-24

Respuesta corta: **en la plantilla existen 387 poderes definidos en el
servidor; el diseño Dripus usa 70 principales (10 por clase × 7 clases)
más el árbol maestro; casteados y verificados en cliente real hoy hay 5
distintos.** El resto de la plantilla es jugable en potencia pero no está
verificado uno por uno ni renombrado todo a identidad Dripus.

## Definidos en plantilla (servidor OpenMU)

- **387 poderes** creados en
  `OpenMU/src/Persistence/Initialization/VersionSeasonSix/SkillsInitializer.cs`
  (387 llamadas `CreateSkill(SkillNumber.X)` únicas; el enum
  `Skills/SkillNumber.cs` declara 389 nombres, números hasta 617).
- Por tipo (`SkillType`): DirectHit 151, PassiveBoost 157 (árbol maestro,
  no se castean: son mejoras pasivas), AreaSkillAutomaticHits 37,
  AreaSkillExplicitTarget 10, Buff 17, SummonMonster 7, Regeneration 2,
  Other 6.
- Activos casteables en potencia: 387 − 157 pasivos − 6 Other = **224**.
- Normales (número <300): 116; maestros (≥300): 271, de los cuales 157
  pasivos y 114 activos de árbol maestro.

## Cliente MuMain

- `MuMain/src/bin/Data/Skills/Skills.json`: **399 entradas** (110 normales
  <300 + 289 maestras ≥300), 393 con requisito de clase.
- Por clase plantilla (normales + maestras): Magic Gladiator 39+75,
  Dark Wizard 32+73, Dark Lord 28+75, Fairy Elf 27+74, Summoner 26+67,
  Dark Knight 24+73, Rage Fighter 13+66.
- Animación/efecto: 271 constantes `AT_SKILL_*` en
  `MuMain/src/source/Core/Globals/_enum.h` (268 números únicos) y 68
  acciones `PLAYER_*SKILL*` de casteo. No todo poder definido tiene
  constante propia; algunos reutilizan familia.
- Árbol maestro cliente: `MasterSkills.json` 289, `MasterSkillTree.json`
  293 nodos, `MasterSkillTooltips.json` 299.

## Base de datos viva (clases finales Dripus)

- `bd-skills-por-clase-final.txt` (este frente, BD viva): **276 poderes
  únicos** calificados para las 7 clases finales, 491 filas clase×poder:
  Frost Duelist 82, Archmage 76, Wolf Emperor 71, Blade Sovereign 69,
  Elf Queen 69, Void Witch 66, Fist Tyrant 58. De los 276, 103 normales
  y 173 maestros.

## Diseño Dripus (catálogo)

- **70 poderes principales: 10 por clase** (Shadow Knight, Dark Sage, Elf
  Huntress, Ice Knight, Viking, Orc Brute, Witch), ultimate solo tras
  evolución final, más árbol maestro aparte. Aprobado 18-dic-2026 en
  `PLAN-PODERES.md`; catálogo con nombre, animación `PLAYER_*` y efecto en
  `PODERES.md` / `poderes.json` de esta carpeta (70 filas verificadas).
- Es catálogo sobre números de plantilla reales, no 70 poderes nuevos de
  motor: cada uno reutiliza lógica/animación existente.

## Jugables verificados en cliente real

- **5 poderes distintos casteados y verificados**: 19 Falling Oath, 23
  Crimson Slash, 22 Cyclone Guard, 44 Crescent Eclipse y 344 Ruby
  Judgment, 10/10 a pie y montado
  (`casteo-npc-hud-20261221/RESULTADO.md`); 19/22/23/44 además en el video
  leveleando del 23-dic con respuesta ok del servidor
  (`video-leveleo-20261223/RESULTADO.md`).
- Los demás activos de plantilla no tienen verificación individual en
  cliente: no se afirma que los 224 casteen bien hasta probarlos.


---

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


---



## Actualización 2026-12-24 — Poderes por raza y de arma

Los 387 poderes quedan repartidos por raza: 224 activos = 32 por clase, 157 pasivos maestro 23/23/23/22/22/22/22, 6 utilidad. Orbe color por clase. Aparte, 85 armas con poder propio (14 poderes, 32 armas generales) sin romper el reparto. Detalle en `poderes-por-raza-20261224/RESULTADO.md`.

---

## Actualización 2026-12-24 — Planificación VFX de poderes

Sí hay VFX gratuitos que sirven, con licencia verificada en página oficial
(detalle en `plan-vfx-20261224/LICENCIAS-VERIFICADAS.md`):

- **CGHEVEN**: 118 flipbooks gratis (59 magia, 27 fuego, 13 tornados),
  uso comercial y recolor permitidos; salvedad: no redistribuir archivos
  crudos (fuera de GitHub) y descarga free en 1K/2K por navegador en vivo.
- **Kenney Particle Pack**: CC0, 80 sprites 512×512 para partículas.
- **OpenGameArt**: solo por asset CC0 verificado (ej. Cethiel arcano/sangre).
- **PVFX Foundry**: CC0 pero pixel-art, descartado por estilo.

Estrategia: no VFX desde cero salvo los 7 ultimates. Fases: (1) recolor de
efectos actuales al color de orbe por clase, (2) flipbooks CGHEVEN por
familia visual (~20 familias para 224 poderes, atlas ≤512), (3) partículas
Kenney, (4) proyectiles OGA puntuales, (5) ultimates propios con medición
de fps. Piloto de tubería hecho: frame CGHEVEN recoloreado rojo rubí y
textura OZJ lista en `plan-vfx-20261224/piloto/`; casteo comparativo en
cliente pendiente de lock libre y de descargar el sheet de producción.
Plan completo en `plan-vfx-20261224/PLAN-VFX.md`.

---
## Regla visual personajes y mapas (aprobada 2026-12-24)

Aprobada por el usuario con ❤️ sobre la lluvia visual de personajes y mapas
(24-dic-2026), con el listón explícito: **«Los mapas se tienen que ver súper
bien»** — no solo correctos. Esta regla manda sobre cualquier recoloreo
suelto: si en captura de cliente real algo se ve plano, repetido o
plantilla, se itera antes de entregar y se dice honesto qué falta.

### Personajes
- Silueta única por clase: se reconoce la clase por la forma, sin leer el nombre.
- Color de clase presente siempre (acento que identifica la estirpe).
- Contorno oscuro fino que separa al personaje del suelo.
- Sombra de contacto bajo los pies (nunca flota).
- Pelo y capa con movimiento; estela del arma con el color de la clase.
- +9: aura a los pies. +13: halo que no tapa al personaje.
- Alas de plumas pintadas (ítem separado, nunca pegadas al cuerpo).
- Rostro legible a distancia de juego; escala pareja entre clases.

### Mapas
- Suelo de manchas grandes, no repetido: nada de hexágono ni grilla visible.
- Caminos y plaza de piedra cálida legible contra el pasto.
- Casas con techo del color de la región.
- Árboles de copa pintada con su sombra.
- Agua con brillo y espuma.
- Niebla del color del bioma; luz cálida de día, faroles de noche.
- Props que cuentan historia (fogata, carros, estatua, faroles, puestos).
- Minimapa ilustrado igual al mapa real (misma geografía y paleta).
- Bordes del mapa: montañas pintadas, no vacío ni corte seco.

### Lectura en pantalla (cámara 850)
- Todo se juzga a cámara 850 en cliente real: contraste personaje–suelo en
  los 8 mapas, monstruos oscuros con jefes con aura, NPC de quest dorado,
  loot con luz según rareza.
- Piloto de referencia: Capital (World1/Object1), plaza 124,110, antes/después
  mismo encuadre — ver `regla-visual-mapas-20261224/RESULTADO.md`.

---

## Actualización 2026-12-24 — Pilares oficiales de Dripus

Orden del usuario: «Eso tiene que tener el juego Dripus», sobre lo que
tienen en común WoW y LoL. Quedan como pilares oficiales, con estado
real, qué falta, puerta de salida y orden en
`plan-maestro-20261224/05-pilares.md`:

1. Identidad visual propia — HUD dorada/cámara 850 hechas; faltan
   login en cliente, textos servidor, aura +13 limpia.
2. Personajes memorables — 7 clases/orbes/lore hechos; falta base
   igual a las imágenes y 140 sets montados.
3. Lore por capas — v3 llamativo hecho; faltan quests jugables.
4. Mundo vivo — 8 mapas hechos; faltan colisión, clima, rutinas.
5. Progresión clara — reset 600 y 32 poderes/clase definidos;
   falta vivo probado y casteo 224 (hoy 5).
6. Comunidad — solo diseño; pilar más débil, juego solo local.
7. Actualizaciones constantes — fases/repo parcial; falta estado
   actual en GitHub y versionado.
8. Arte hand-painted — regla y pilotos hechos; falta masa montada.

Orden: arte+identidad → personajes → progresión → lore jugado →
mundo vivo → comunidad → actualizaciones de cara a jugadores.
