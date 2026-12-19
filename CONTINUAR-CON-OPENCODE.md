# DRIPUS — Continuar con OpenCode: identidad total, nada de MU visible

Orden del dueño (Sebastián, 2026-12-19): se sigue el juego con OpenCode en vez de Antigravity/Neon.
Mandato repetido por el dueño: **no se cambian los personajes-modelo de la plantilla; se cambia todo lo que va encima**:
texturas, caras, ropa/sets, ítems, interfaz, mapas (superficie y objetos visibles), monstruos, NPC, efectos, textos y sonidos.
Meta: entrar al juego y que **nada se vea ni se escuche MU**. Identidad Dripus completa.

## Reglas que no se negocian

1. **Textura repintada sobre el patrón real (UV), no recoloreo por fórmula.** Prohibido el método rampa de luminancia
   (`ramp3`/`repaint_multicolor`) como resultado final: ya dio lavado/café y sigue pareciendo MU.
   Cada textura se extrae del cliente real, se repinta sobre su mismo patrón (cara donde va la cara, pecho donde va el pecho)
   con la identidad Dripus del mockup aprobado, y se reintegra.
2. **Capas separadas siempre**: cuerpo base con identidad (piel/cara/pelo), set equipable encima por piezas
   (casco, pecho, pantalón, guantes, botas), alas solo como ítem equipable, arma/escudo separados.
   Nada pegado al cuerpo que tape el equipo.
3. **Evidencia en el repo o no pasó**: cada frente sube capturas del cliente real (selección y mundo, frente/espalda,
   cerca por clase/set) a su rama. Informes sin capturas no cuentan como avance.
4. **Integración al cliente jugable**: el trabajo termina cuando el cliente que abre Sebastián carga lo nuevo,
   no cuando existe una rama con scripts. Verificar en cliente real, imagen por imagen; el ojo del dueño manda.
5. **Un solo estilo visual** (dark fantasy medieval, mockups aprobados). Nada Frankenstein de packs distintos.
6. **Nada de Data de Webzen ni binarios del cliente a GitHub.** Solo material propio, parches y evidencia.
   Sin credenciales escritas en scripts (variable de entorno local).
7. **Commit + push por frente** en rama `opencode/<frente>`, desde `main` actualizada (pull antes de trabajar).
   Las ramas `gemini/*` anteriores partieron de `8fa8036`, no de main: no repetir eso.
8. Solo local. Nada público ni hosting sin sí expreso del dueño.

## Prioridad inmediata del dueño (2026-12-19 tarde): interfaz completa bien hecha
Sebastián pidió hacer ahora la interfaz completa porque se ve básica y mal: inventario, stats,
barra inferior de vida/maná, minimapa, chat, hotbar, ventanas. Norte visual: mockup generado por Muse
el 2026-12-19 (orco en Cinderhaven con panel de stats a la izquierda, inventario a la derecha, orbes
vida/maná y hotbar abajo, minimapa circular) sobre el kit Classic Dark Fantasy aprobado.
Implementación: tema RmlUi del cliente (cliente-overlay/tema-interfaz-dripus) + imágenes de Muse para
marcos/paneles/iconos; cada pantalla capturada en cliente real para juicio del dueño.
Además, el dueño autorizó instalar Flow MCP (GTAI-1/flow-mcp, revisado por Muse en commit 58487db:
sin endpoints de exfiltración, solo Google/Hugging Face, perfil Chrome dedicado, login a mano, 3 dependencias,
sin postinstall; Windows sin probar por el autor) conectado a OpenCode, para el volumen de imágenes del
PLAN-IMAGENES-DRIPUS.md. Tandas máximo 50, tope diario registrado, detener si Google avisa.

## Orden de ejecución

### Frente 0 — Inventario total con porcentaje (antes de pintar nada)
Lista en el repo de todo lo que el cliente carga hoy de la plantilla, por categoría:
personajes (7 clases × formas), sets/ítems, monstruos, NPC, interfaz, mapas/objetos, efectos/poderes, textos, sonidos.
Cada ítem marcado: reemplazado / provisional / pendiente MU. Conteo y % por categoría y total.
Sin inventario no se declara ningún porcentaje de avance.

### Frente 1 — Piloto Orc Brute solo textura (prueba del molde)
- Extraer las texturas reales del Rage Fighter del cliente de Sebastián, pieza por pieza.
- Repintar sobre el patrón UV: piel y cara de orco Dripus, ropa base propia. La generación/repintado de imagen
  lo hace Muse en el chat sobre el patrón exacto que entregue OpenCode.
- Integrar al cliente, capturar selección + mundo, cerca y lejos, frente y espalda.
- **Compuerta**: juicio visual de Sebastián. Si pasa, el molde se replica; si no, se corrige el molde, no se replica.

### Decisión provisional del dueño (2026-12-19): Vikingo y Orco comparten cuerpo
Por tamaño, Viking (Dark Lord) y Orc Brute (Rage Fighter) pueden usar el mismo cuerpo 3D voluminoso de la plantilla,
diferenciados solo por las imágenes encima: piel, cara, pelo/barba vs mohawk/colmillos pintados, ropa y paleta.
Ventaja: un solo patrón de máscaras y sets compartidos entre ambas clases. Verificar en cliente: compatibilidad de
animaciones de cada clase sobre ese cuerpo, escala y que a distancia de juego se distingan sin dudar.
Si se ven gemelos, se separan cuerpos; el juicio es del dueño sobre captura comparativa lado a lado.

### Frente 2 — Las 7 clases y evoluciones
Mismo molde: Shadow Knight, Dark Sage, Elf Huntress, Ice Knight, Viking, Orc Brute, Witch + evoluciones.
Identidad en cuerpo base; sets por piezas encima.

### Frente 3 — Sets e ítems
105 sets multicolor con casco, mejora +0 a +13, brillo desde +9. Textura por pieza sobre patrón real + iconos propios.
Ningún set pobre ni lavado; comparación contra mockup set por set con láminas en el repo.

### Frente 4 — Interfaz completa
Login, selección, HUD, inventario, ventanas, minimapa, chat, tooltips: tema Dripus en cada pantalla.
Auditoría pantalla por pantalla con captura; cero resto visible de MU (logos, marcos, textos, nombres viejos).

### Frente 5 — Mapas, monstruos y NPC
8 mapas 256×256 con superficie/objetos propios visibles, monstruos y NPC repintados sobre su patrón,
población y spawns. Captura por mapa en cliente real.

### Frente 6 — Efectos, poderes, textos y sonidos
Iconos y efectos de los 10 poderes por clase + árbol maestro, nombres/textos Dripus en todo el cliente,
audio propio (ya es 100% propio: verificar que suene en cliente).

## Definiciones y seguridad (revisión goldfish 2026-12-19)

- **Respaldo antes de tocar el cliente jugable**: copia verificable de la carpeta del cliente y procedimiento de
  restauración escrito. Sin respaldo no se sobrescribe nada.
- **Estados del inventario**: *reemplazado* = textura/identidad Dripus integrada en el cliente jugable y capturada;
  *provisional* = aplicado pero sin juicio del dueño o con método temporal; *pendiente MU* = sigue cargando plantilla.
  El % se calcula por ítem inventariado dentro de cada categoría, sin mezclar categorías en un solo número engañoso.
- **Alcance honesto**: cambiar textura no cambia silueta, animaciones ni geometría. "Nada de MU visible" significa
  identidad visual propia en todo lo que se ve y escucha; si una silueta sigue delatando la plantilla, se anota como
  provisional y se decide con el dueño si se toca el modelo.
- **Integración y merge**: una rama `opencode/<frente>` se mergea a `main` solo cuando su evidencia está en la rama,
  el cliente jugable carga lo nuevo y el dueño lo juzgó (o lo dejó provisional explícito). Mergear papeles sin
  integración al cliente no cuenta. Las ramas `gemini/*` NO se mergean en bloque: se rescata de cada una solo lo
  verificado, sin la credencial de los validadores 5/6 y sin el método rampa como final.
- **Antes de cada push**: verificar que no van Data de Webzen, binarios del cliente ni credenciales; que van las
  capturas del frente y el inventario actualizado.
- **Entrega Muse ↔ OpenCode**: OpenCode entrega el patrón UV extraído (imagen + pieza + formato/tamaño/alfa);
  Muse devuelve el repintado en el mismo patrón y tamaño; OpenCode reintegra y captura. Si el repintado desplaza
  ojos/costuras, se corrige sobre la captura, no se declara listo.

## Cierre de cada frente
Capturas en la rama + inventario actualizado con % + commit/push + aviso a Muse para revisión y juicio del dueño.
Si un paso se bloquea, se documenta el bloqueo con evidencia y se sigue con el siguiente frente independiente.
