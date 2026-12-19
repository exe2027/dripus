# DRIPUS — Planificación de imágenes: Muse + Flow MCP

Orden del dueño (Sebastián, 2026-12-19): aprovechar el generador de imágenes de Muse y Flow MCP
para reemplazar todas las imágenes que van encima de la plantilla (máscaras/texturas, cara, identidad),
en el juego completo, sin nada visible de MU. Complementa `CONTINUAR-CON-OPENCODE.md`.

## Los dos motores y para qué sirve cada uno

### 1. Muse (este chat) — imágenes héroe e identidad crítica
- Genera y **edita** imágenes sin gastar cuota de Nano Banana ni saldo de Sebastián.
- Uso: caras y piel de las 7 clases, ropa base, piezas clave de sets altos, arte de entrada/login,
  elementos principales de interfaz, correcciones finas sobre captura (ojos, costuras, proporciones).
- Método: OpenCode entrega el patrón UV real extraído del cliente (imagen + pieza + tamaño/formato/alfa);
  Muse devuelve el repintado sobre ese mismo patrón; OpenCode reintegra y captura en cliente real.

### 2. Flow MCP (en el PC, vía OpenCode) — volumen en tandas
- Flow con Google AI Pro personal: hasta **150 imágenes/día en 1K** (75 en 2K) con Nano Banana, 0 créditos,
  según lo verificado el 2026-12-17. La cuota se renueva 24 h tras la primera imagen del día.
- Flow MCP (repo GTAI-1/flow-mcp, revisado superficialmente el 2026-12-17: maneja Flow en un Chrome propio
  con la sesión del usuario, tandas de hasta 50) **no consta instalado**: primer paso es verificar si está
  en el PC/OpenCode y, si no, instalarlo con revisión de su código antes de darle la sesión.
- Riesgo declarado: automatizar la web de Flow puede chocar con términos de Google y arriesgar la cuenta.
  Mitigación: tandas moderadas, ritmo humano, solo la cuenta personal AI Pro, y si Google avisa o bloquea,
  se detiene Flow MCP y el volumen pasa a Muse + generación manual en Flow.
- Uso: variantes de sets por color/nivel, monstruos y NPC en serie, iconos de ítems/poderes, tiles y objetos
  de mapa, efectos. Todo con la biblia de estilo y prompts cerrados por categoría (abajo).

## Biblia de estilo (una sola identidad, no Frankenstein)
- Dark fantasy medieval, paleta Dripus de los mockups aprobados, detalle pintado en formas grandes
  (nada de pixel art ni detalle fino que se pierda a distancia de juego).
- Cada categoría tiene prompt base fijo + variables (clase, pieza, color, nivel). El prompt base se aprueba
  en el piloto y no cambia sin juicio del dueño.
- Referencia visual obligatoria: mockup aprobado de la clase/set. Sin mockup, primero se genera el mockup
  con Muse y lo aprueba Sebastián; recién después va la tanda.

## Flujo por tanda (siempre igual)
1. OpenCode extrae patrones reales del cliente y arma la lista de la tanda desde el inventario (Frente 0).
2. Generación: héroe en Muse, volumen en Flow MCP. Nombre de archivo = pieza/ID del inventario.
3. Control de calidad automático de OpenCode: tamaño, formato, alfa, nombre, ID; rechazo si no calza el patrón.
4. Integración al cliente jugable (con respaldo previo) y capturas en cliente real: cerca/lejos, frente/espalda.
5. Juicio de Sebastián sobre captura. Lo que no pasa se corrige en la imagen, no se declara listo.
6. Commit/push de evidencia + inventario actualizado (% por categoría). Merge a main solo con lo integrado y juzgado.

## Orden y tamaño estimado (a confirmar con el inventario del Frente 0)
1. **Piloto Orc Brute** (Muse): máscaras completas de una clase. Valida costuras/ojos/proporciones.
2. **Vikingo sobre el mismo cuerpo** (Muse): prueba la decisión de cuerpo compartido, captura lado a lado.
3. **Las 7 clases + evoluciones** (Muse héroe + Flow apoyo): caras, piel, ropa base por etapa.
4. **Sets e ítems** (Flow volumen + Muse sets altos): 105 sets × 5 piezas ≈ 525 máscaras + iconos.
   A 150 imágenes/día de Flow, solo esta categoría es del orden de 4 días de cuota si todo saliera a la primera;
   con correcciones, planificar por tandas semanales y medir el rendimiento real de la primera tanda.
5. **Interfaz completa** (Muse): login, selección, HUD, ventanas, minimapa, iconos de poderes.
6. **Monstruos y NPC** (Flow volumen, Muse bosses): repintado sobre patrón de cada uno.
7. **Mapas y objetos** (Flow + Muse arte clave): tiles, edificios, props de los 8 mapas.
8. **Efectos y poderes** (Flow/Muse): iconos y texturas de efectos de los 10 poderes por clase + maestro.

## Ajustes tras revisión goldfish (2026-12-19)
- **Lo más incierto es el repintado exacto sobre el patrón**: por eso el piloto orco valida costuras/ojos antes de
  cualquier volumen. Si el repintado desplaza piezas, se corrige el método (guías, recortes por zona) antes de seguir.
- **Flow MCP no se instala a ciegas**: revisión de código y de cómo guarda la sesión, y decisión explícita de
  Sebastián de asumir el riesgo sobre su cuenta personal AI Pro. Sin ese sí, el volumen lo hace Muse y Flow manual.
- **Tanda moderada definida**: máximo 50 imágenes por tanda Flow y tope diario registrado en el inventario;
  pausas entre tandas. Si Google avisa, se detiene Flow MCP de inmediato.
- **Rendimiento medido, no prometido**: la primera tanda de volumen mide imágenes útiles/día y tasa de corrección;
  recién con ese número se estiman plazos del resto. La cifra de 525 máscaras es inventario estimado, no compromiso.
- **Frontera héroe/volumen**: héroe = caras, piel, ropa base, sets altos, arte de entrada, interfaz principal y
  bosses (Muse). Volumen = variantes de color/nivel, monstruos comunes, NPC, iconos, tiles y efectos (Flow).
  Ante duda, lo juzga Sebastián sobre captura comparativa.
- **Validación de costuras antes de integrar**: OpenCode monta cada máscara en vista previa sobre el modelo
  (o captura en cliente de prueba) y Muse revisa cara/costuras antes de tocar el cliente jugable.
- **Deriva de estilo entre motores**: toda tanda Flow se compara contra la pieza héroe Muse de su categoría;
  si el estilo diverge, esa categoría pasa a Muse.
- **Material derivado**: las máscaras repintadas propias y la evidencia pueden ir al repo; los patrones originales
  de la plantilla y cualquier Data quedan solo locales.
- **Respaldo probado**: antes de la primera integración se prueba restaurar el cliente desde el respaldo.

## Reglas
- Nada de recoloreo por rampa como final. Toda imagen nace repintada sobre el patrón real o como arte nuevo aprobado.
- Capas separadas: cuerpo con identidad, set por piezas, alas/arma/escudo/mascota como ítem aparte.
- Sin Data de Webzen ni binarios del cliente a GitHub; evidencia sí, credenciales nunca.
- Cuota Flow se registra por día en el inventario; no se quema cuota en imágenes sin patrón ni mockup aprobado.
- Si un motor se bloquea (cuota, aviso de Google, error), el otro sigue con la siguiente tanda independiente.
