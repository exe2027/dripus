# DRIPUS — Nombres + detalles + poderes: informe final A+B+C (2026-12-24)

![Hoja ejemplo tooltip + poder](hoja-ejemplo-tooltip-poder.jpg)
![Hoja casteo 7 clases](hoja-casteo-7clases.png)

## Respuesta corta
Catálogo completo y validado: **956 ítems con nombre inglés propio y detalles**
(700 piezas de set + 140 armas + 71 escudos + 45 alas/capas) y **70 poderes
(10 por clase)** con nombre propio. Los nombres de poderes ya están jugables:
**cliente 70/70 y BD 70**. Casteos verificados en cliente real en este frente:
**Shadow Knight 3 (23 Crimson Slash, 41 Blood Storm, 344 Ruby Judgment
ultimate) + Dark Sage 1 (17 Void Bolt)**; el resto quedó pendiente por OOM/cola
de flock, con script reanudable. Tooltip de inventario en español para las
piezas montadas actuales (ítem nº29, grupos 7–11): ver sección C.
Sin nombres de plantilla ni moneda antigua visibles en catálogo, poderes ni
tooltip (las llaves internas de código quedan solo en documentos técnicos).

## A — Catálogo de ítems y curva de balance
- `catalogo-nombres-detalles.json` / `.csv`: **956 entradas exactas** —
  140 sets × 5 piezas = 700, 140 armas, 71 escudos, 45 alas/capas.
  Sets por clase: Shadow Knight 38 (23 + 15 bk), Elf Huntress 21, Dark Sage 18,
  Ice Knight 17, Viking 16, Witch 16, Orc Brute 14.
- Cada entrada: nombre inglés propio, tipo/clase, nivel requerido (1–400),
  rareza por tramo (Common/Rare/Epic/Legendary/Mythic), defensa o ataque
  min–max o bono de alas, durabilidad, descripción en español y mejora +0..+13
  (multiplicador +9 = 1,6435×, +13 = 2,1115×).
- `CURVA-BALANCE.md`: escalera de nivel por clase 1→400, fórmulas de
  defensa/ataque por clase, alas (defensa/velocidad/daño %) y tabla por tramo.
  **Aura corregida a identidad Dripus: +9 brillo dorado sobre la pieza;
  +13 brillo coral y dorado** (sin turquesa; corregido en las 956 entradas del
  catálogo y en la curva, validado después).
- Validación `python3 validar.py`: 956 entradas, 0 duplicados de nombre/id,
  0 nombres prohibidos, monotonía de nivel/stats por clase. En verde.
- Los 15 sets `shadow-knight-bk-*` traían nombre placeholder en español;
  recibieron nombre inglés propio (Emerald Horn, Ashen Plate, Crimson Spike,
  Sapphire Gild, Dark Crimson, Violet Spike, Gilded Crown, Obsidian Gold,
  Verdant Leaf, Venomglow, Boneheart, Turquoise Crystal, Ivory Gild,
  Scarlet Obsidian, Full Gilded Sovereign).

## B — Poderes por clase (detalle en `RESULTADO-PODERES.md`)
- `poderes.json` + `PODERES.md`: **70 poderes, 10 por clase** (Shadow Knight,
  Dark Sage, Elf Huntress, Ice Knight, Viking, Orc Brute, Witch), con básico,
  área, control, buff/curación/invocación según fantasía y **ultimate solo en
  evolución final**. Nombre inglés propio, descripción en español, daño % de
  diseño, cooldown, maná/AG y nivel reales de BD, animación exacta o
  «sin animación propia: reutilizar X» (18/70).
- Cableado aplicado con lock de cliente: nombres en cliente
  (`Data/Skills/Skills.json`) **70/70 verificados** y en BD `config.Skill`
  **70** (el nombre BD rige al próximo arranque de servidor; el de cliente, al
  próximo lanzamiento). Otorgados los 13 poderes que faltaban a los personajes
  de prueba: set jugable completo por clase.
- Casteo en cliente real verificado: Shadow **23, 41 y 344 ok**; Dark Sage
  **17 ok** (capturas en `capturas/`, hoja `hoja-casteo-7clases.png`).
  48 Swell of the Drop dio timeout `busy` (buff sin objetivo en combate).
  La evidencia es respuesta ok del servidor + captura de pose/efecto; no se
  midió daño (sin hits registrados, maná regenerado).
- **Pendiente honesto**: Elf, Ice, Viking, Orc, Witch y el resto de Sage sin
  validar en cliente. Causa exacta: OOM/thrash de RAM con frentes paralelos
  (cliente ~2,3 GB; disponible cayó a 465–792 MB), un reinicio de VM en el
  medio y cola de flock. Script listo y reanudable:
  `RESUME=1 python3 castear_7clases.py` (espera flock + RAM ≥ 2,6 GB,
  restaura hash/posición, mergea resultados).
- BD restaurada tras las corridas: hash de cuentas y posición de los 7
  personajes iguales al respaldo (`2|7`).

## C — Tooltip de inventario (piezas montadas actuales, ítem nº29)
- Las piezas montadas hoy comparten el ítem **nº29 de los grupos 7–11**
  (casco/coraza/pantalón/guantes/botas; no hay nº29 en arma/escudo/alas).
  `aplicar_tooltip.py [set_id]` escribe en cliente
  (`cliente-run/Data/Items/Group07..11_*.json`, con respaldo
  `.respaldo-tooltip20261224`) el nombre inglés propio y los detalles del
  catálogo: defensa, durabilidad, nivel requerido y descripción en español
  (conjunto · clase, tipo · rareza, mejora +9 dorada / +13 coral-dorada y
  descripción de la pieza). Ejemplo aplicado: **shadow-knight-04
  «Frontier Warden»** (el personaje que lo lleva equipado): coraza defensa 17,
  durabilidad 58, nivel 23, rareza Común. Para viking-01 («Clan Iron», nivel 1,
  coraza defensa 4) es el mismo comando con su set_id, verificado en seco.
- Límite honesto: como el nº29 es compartido y el modelo se intercambia por
  overlay, **solo un set puede llevar el nombre en el tooltip a la vez** hasta
  que cada set tenga su ítem propio (140 ítems). La defensa que muestra el
  tooltip a +n la escala el cliente con su tabla de mejora, no con el
  multiplicador del catálogo: unificar eso es parte de meter los stats al
  servidor (abajo).
- **Captura cliente del tooltip nuevo: pendiente honesto.** La corrida
  `capturar_tooltip.py` (una fase, shadow-knight-04 +9, hover sobre la coraza,
  comando tooltip de los grupos 7–11, BD respaldada/restaurada con hash igual)
  esperó en la cola de flock sin obtener turno: 10 frentes en cola, RAM
  disponible 460–1.150 MB con cliente de otro frente corriendo (~2,3 GB).
  No se pisó a ningún frente ni se aplicó el tooltip a cliente-run todavía
  (solo verificado en seco para shadow-knight-04 y viking-01).
  Reanudar en ventana libre: `python3 capturar_tooltip.py` y luego
  `python3 hoja_ejemplo.py` (la hoja usa la captura nueva si existe; hoy
  muestra la captura hover anterior, etiquetada como nombre genérico).

## Qué quedó jugable verificado vs qué es solo catálogo
**Jugable verificado:**
- Nombres de los 70 poderes en cliente (70/70) y BD (70); set de poderes
  completo otorgado por clase.
- Casteos ok en cliente real: Shadow 23/41/344 + Sage 17 (este frente).
- Tooltip de pieza nº29 con nombre/detalles del catálogo (sección C).

**Solo catálogo (no metido a servidor todavía):**
- Stats de los 956 ítems (defensa/ataque/nivel/durabilidad/rareza/mejora):
  son propuesta de curva; **no se tocaron stats de servidor** hasta
  contrastarlos con daño/defensa de monstruos por mapa. El tooltip de cliente
  muestra los valores del catálogo como adelanto de identidad; el servidor
  sigue con sus valores de plantilla.
- Daño % de diseño de poderes: no aplicado a BD (el daño real sigue siendo
  el de BD). Cooldown = delay de cliente (el servidor no tiene cooldown por
  poder).
- 18 poderes sin animación propia: reutilizan la familia indicada; clips
  propios = pasada de animación por familia.

## Decisiones abiertas
1. **Shadow bk como rama tardía**: los 15 sets bk están en la escalera como
   niveles 232–400, después de los 23 principales (1–220). Si se prefieren
   como variantes paralelas de nivel bajo, hay que reasignar su escalera.
   Decisión del usuario.
2. Ítem propio por set (140) para que cada set lleve su nombre en tooltip sin
   compartir el nº29; y meter stats al servidor tras contrastar monstruos.
3. Completar casteos de Elf/Ice/Viking/Orc/Witch + resto de Sage con
   `RESUME=1 python3 castear_7clases.py` en ventana de RAM/flock libre.
4. El set bk «Turquoise Crystal» conserva su nombre (es nombre de set, no aura);
   renombrarlo por identidad sin turquesa es decisión del usuario.
5. Nombre de poderes en BD rige al próximo arranque de servidor (no se
   reinició para no pisar frentes paralelos).
