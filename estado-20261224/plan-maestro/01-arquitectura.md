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
