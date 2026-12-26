# Dripus — Estado Kaggle y decisiones del usuario (2026-12-25)

## Producción GPU: Kaggle Hunyuan3D-2.1 (T4 x2)

Método validado: forma en GPU0, textura/PBR en GPU1, fases
secuenciales (en paralelo muere por RAM), octree 380, QA con
componentes ≤ 30. Notebook del usuario en Kaggle (cuenta única
autorizada; no cambiar de cuenta sin orden suya).

### Conteos exactos por corrida

| Corrida | Lote | Forma | GLB final | QA ok |
|---|---|---|---|---|
| v19 | piloto 4 alas + clase | 5/5 | 5/5 | 5/5 |
| v19 | alas 01–20 | 20/20 | 20/20 | 16/20 |
| v20/v21 | piloto 7 clases | 7/7 | 7/7 | 4/7 (falla solo fragmentación) |
| v23 | monstruos 01–20 | 20/20 | 20/20 | 5/20 |
| v24 | monstruos 21–40 | 20/20 | 20/20 | 9/20 |
| v25 | «mascotas» (error, ver abajo) | 4/4 | 4/4 | 1/4 |
| v26 | monstruos 41–60 | corriendo desde 2026-12-25 07:42 Chile | | |

Acumulado monstruos volumétricos: 01–40 = forma 40/40, final 40/40,
QA 14/40. Ojo: el criterio QA «blob» (extents casi iguales) castiga
monstruos chunky; los GLB existen aunque QA marque fallo. Se juzgan en
foto en cliente, no solo por el QA.

### El error de la v25 (no repetir)

La v25 «mascotas dragón oso lobo unicornio» filtró el dataset
`dripus-objetos-463` por palabras clave y agarró solo 4 piezas, las 4
monstruos lobo (`monstruo-043-bloody-wolf`, `093-werewolf-hero`,
`101-splinter-wolf`, `124-werewolf2`; QA 1/4). Causa: ese dataset
solo contiene alas, armas, escudos y monstruos; las imágenes de
monturas nunca se subieron. Cero dragones, cero osos, cero unicornios.

Corrección ya hecha: las 7 imágenes reales de monturas están
identificadas una por una, renombradas y empaquetadas como dataset
nuevo `dripus-mascotas-correctas` para subirlo a Kaggle. Orden de la
cadena: termina v26 (monstruos 41–60) → v27 mascotas correctas (las
7 exactas por nombre) → v28 monstruos 61–80 → 81–100 → … → 201–207.
Los monstruos 093, 101 y 124 ya se hicieron en v25: excluirlos cuando
lleguen sus rangos y completar el lote con los siguientes números,
para no gastar cuota repitiendo.

### Cuota

Corregida al lanzar la v29 (2026-12-25 17:42 Chile, cuenta
sebamontes): quedan **~1 h 28 min de 30 h** antes del reinicio
de cuota hoy 21:00 Chile (sábado 00:00 UTC). Las cifras anteriores
de 22 h 37 min (mañana) y ~3 h 52 min (tarde) ya no rigen: la
cadena v26-v28 consumió la mayor parte de la cuota de la semana.
La v28 monstruos 61–80 terminó 20/20 GLB, QA ok 7/20; la v29
monstruos 81–90 (lote chico de 10 para usar la cuota restante)
quedó corriendo, y tras el reinicio la cadena sigue desde
monstruo-091 excluyendo 093, 101 y 124. Tiempo medido por lote de 20: v24 = 2 h 36 min,
v23 = 3 h 23 min (incluía piloto de clases). Orden del usuario:
aprovechar las 30 horas, Kaggle no queda parado entre lote y lote.
Colab ya no está vigente (cortó GPU, quedó 1/104 en su shard), así
que Kaggle hace la cadena completa de monstruos sin solape.
Hugging Face: cuota de la cuenta principal volvía el 2026-12-25
10:03 Chile; sirve para pilotos, no para masa.

## Mapeos corregidos (fuente de errores si se usan los viejos)

### Imágenes de clase → clase real

Las etiquetas originales estaban cruzadas. El mapeo correcto,
verificado imagen por imagen:

- `1000019640` = **Dark**
- `1000019641` = **Witch**
- `1000019642` = **Elf**
- `1000019643` = **Viking**
- `1000019644` = **Orc**
- `1000019645` = **Ice**
- `1000019646` = **Shadow**

Todo GLB de clase generado en Kaggle con la etiqueta vieja debe
renombrarse según este mapeo antes de montarlo.

### Mascotas/monturas correctas (diseños hand-painted)

- Fenrir rojo → **dragón rojo**
- Fenrir azul → **dragón azul**
- Fenrir negro → **dragón negro dorado**
- Fenrir dorado → **dragón violeta** (ocupa el slot dorado; el
  nombre UI no calza, renombrar en SQL pendiente)
- Caballo Oscuro → **lobo con armadura**
- Dinorant → **oso con armadura** (el usuario confirmó cuál es el
  oso: la imagen 2 de la serie que se le mostró el 2026-12-25;
  dos archivos anteriores se le enviaron mal rotulados como oso y
  los rechazó — no volver a usarlos como oso)
- Uniria → **unicornio** plata/oro

Las 7 montadas hoy en el merge son proyección 2D inflada:
**PLACEHOLDER**, se ven 2D y el usuario lo rechazó como final. Las
volumétricas salen de la v27 de Kaggle. Las 14 mascotas de clase
(cuervo, búho, zorro…) no tienen slot en el cliente: pendientes.

## Decisiones del usuario (no re-litigar)

- **Merge general, no parches sueltos**: un solo Data, un solo
  `ModelFiles.json`, quedan todos los reemplazos GLB dichos.
- **Todo hand-painted**, difuso mate, sin identidad MU y sin turquesa
  dominante. Mockup aprobado el 2026-12-24: «Así estaría genial».
- **Monstruos y mascotas volumétricos 3D** como los personajes; la
  proyección plana es placeholder etiquetado, nunca arte final.
- **Alas opacas** con plumas separadas, ítem equipable aparte, nunca
  fusionadas al cuerpo. Igual arma, escudo, set y mascota.
- **Guantes y brazos juntos**, continuos hombro→muñeca. El set va
  sobre el cuerpo; cara/pelo/brazos/piel fuera del set se ven.
- **Monedas: Droins** (normal) y **Runas** (tienda). **Reset nivel
  600.** PvP libre con castigo, rates generosos, sin cajas.
- **GPU en paralelo, cliente en serie** (la VM tiene ~8 GB RAM; dos
  clientes a la vez = OOM). Kaggle no se deja parado.
- **Validar antes de decir listo**: foto grande en cliente real, en
  sus condiciones; su vista en vivo manda sobre cualquier reporte.
  Nada antiguo como progreso; un cambio de tono no es un fondo nuevo;
  un set no es un cuerpo.
- **Entregas en .md** con links en texto plano copiable cuando hay
  descargas. Explicaciones completas, nunca telegráficas.
- Credenciales solo por tarjeta segura / campos seguros; nunca
  claves en chat, memoria ni repo. Nada pago ni con tarjeta sin su
  sí. Una sola cuenta Google para Kaggle/Colab salvo orden contraria.
- El repo es público por orden suya; aun así nunca suben Data,
  MuMain, assets de plantilla, secretos ni dumps.

## Actualización 2026-12-25 tarde

- **Mascotas volumétricas repintadas montadas**: las 7 correctas
  (dragón rojo/azul/negro-dorado/violeta, oso de guerra, lobo
  blindado, unicornio) salieron de Kaggle, se repintaron desde su
  imagen fuente (color de diseño legible, alfa 255), dragones
  reescalados (alto MU 160–165) con jinete visible, nombres UI
  Dripus (Cuerno del Dragón, Lobo Blindado de Dripus, Cuerno del
  Oso de Guerra, Cuerno del Unicornio), validadas en cliente real
  1600×900. Merge general actualizado con estos GLB.
- **Pasto piloto validado sin instancing**: el cliente no tiene
  instancing en su camino de dibujo; piloto propio con parches de
  geometría fusionada en slots Grass01..08, hojas ramificadas
  12 tris/hoja, viento por clip de huesos, LOD por densidad,
  validado en cliente real. Aún no entra en el merge.
- **Kaggle v28 terminada** (monstruos 61–80: 20/20 GLB, QA ok
  7/20) y **v29 monstruos 81–90 corriendo** (lote chico de 10
  para usar la cuota restante de ~1 h 28 min / 30 h en sebamontes
  antes del reinicio hoy 21:00 Chile; las cifras de 22 h 37 min
  y ~3 h 52 min ya no rigen). Tras el reinicio la cadena sigue
  desde monstruo-091 excluyendo 093, 101 y 124. Kaggle no queda
  parado entre lote y lote.
- **Paquete merge PC v2** reempaquetado con mascotas volumétricas
  repintadas, nombres UI Dripus y dragones reescalados (14 partes
  zip ≤55 MB + SHA256, reconstrucción verificada: 791 entradas,
  448 GLB, ModelFiles 581 modelos 0 faltantes). El binario y sus
  links de descarga van aparte, nunca en este repo público.

## Actualización 2026-12-26 — merge PC v3

- Kaggle: v26 monstruos 41–60 (20/20, QA 5/20), v27 mascotas
  correctas (7/7, QA 2/7), v28 monstruos 61–80 (20/20, QA 7/20),
  v29 falló por validación de nombres con sufijo (0 piezas), v30
  monstruos 81–90 (10/10, QA 5/10), v31 monstruos 91–112 sin
  093/101 (20/20, QA 5/20). Generados volumétricos: 110/207.
  Cadena sigue con 113–207 sin 124: 94 por generar. Cuota tras
  reinicio 2026-12-25 21:00 Chile: 27 h 31 min disponibles tras v31.
- Montados en cliente/merge: monstruos volumétricos 41–112 = 70
  piezas (0 rechazados; repintados 14 de 41–80 y 18 de 81–112),
  mascotas 7 volumétricas repintadas. 01–40 generados aún sin montar;
  113–207 placeholder proyectado. Candidatos a regenerar montados:
  050, 052, 068, 071, 077, 086, 105, 106, 108.
- **Paquete merge PC v3** (2026-12-26): 16 partes zip ≤55 MB +
  SHA256, reconstrucción verificada 792 entradas, 449 GLB,
  ModelFiles 582 modelos 0 faltantes, guía y diagnóstico de
  personajes antiguos incluidos. Links van aparte, nunca en repo.
- Recorrido cliente real grabado (selección cuerpos nuevos sin
  sepia, Capital, pasto piloto, dragón rojo, combate 081/089).
  Defectos en arreglo: objeto turquesa flotante, minimapa grande,
  «Happy Hour» sin localizar, pasto sobre losa, arma/escudo poco
  legibles, cielo selección negro, catedral chica.
- Si se ven personajes antiguos en PC: el ejecutable lee otra Data,
  copia anidada Data/Data o parche viejo pisó ModelFiles.json.
  Verificar 35 GLB en Data/Player y 582 modelos; recopiar merge
  encima de la Data del .exe y reverificar.
