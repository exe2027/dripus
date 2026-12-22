# Login/selección animados estilo LoL — plan de implementación en cliente

Mockup: `mockup-animado.html` (interactivo) + `login-animado.gif/.mp4` (captura).
Sin tocar cliente todavía. Hecho clave verificado en el repo: la UI del
cliente es **RmlUi** (tema `themes/dripus/`: login.rml/rcss,
char_sel_main.rml/rcss) y RmlUi ya se usa con `@keyframes`/`animation`
en el tema classic (login-rise, plate-drop, charmake-drop). Es decir,
casi todo el mockup es portable a RCSS sin tocar C++.

## Viable tal cual en RmlUi/RCSS (solo tema dripus)
| Animación del mockup | Cómo en cliente |
|---|---|
| Panel login entra suave (sube+fade) | `@keyframes` translateY+opacity en login.rcss, igual que classic-login-rise |
| Tarjetas entran escalonadas | animation con delay por tarjeta en char_sel_main.rcss, igual que classic-plate-drop |
| Botón hover glow + pulso | `:hover` + keyframes de box-shadow/border-color; RCSS soporta transitions |
| Borde dorado del seleccionado pulsante | keyframes border-color/box-shadow sobre la tarjeta sel |
| Flecha ▼ que rebota sobre el elegido | elemento decorativo con keyframes translateY |
| Fondo con paneo lento (zoom/pan) | keyframes transform scale/translate sobre el div de fondo (bg-login-identidad) |
| Transición login→selección (fade) | animation de entrada en char_sel + fade de salida si la escena lo permite; si no, solo entrada |
| Logo con brillo que recorre | NO con background-clip:text (RmlUi no lo soporta igual): usar logo-dripus.png + una franja de luz PNG semitransparente que se desplaza con keyframes translateX y overflow hidden |
| Idle tarjetas (respiración) | keyframes scale/translateY sobre la imagen, desfasado por tarjeta |
| Glow de color por clase tras tarjetas | div con decorator radial/gradiente o PNG de resplandor teñido por clase, transition al cambiar selección (requiere que la selección actualice una clase en el RML: binding ya existente de selección, verificar) |

## Viable con trabajo extra (C++/sprites)
- **Partículas doradas ascendentes**: RmlUi no tiene canvas. Opciones:
  a) ~40 divs pequeños con keyframes (barato, sin C++, posiciones/delays
  fijos en RCSS generado por script); b) sistema de partículas del motor
  3D en la escena de login (más código, se ve mejor). Recomendado: (a)
  para login, (b) solo si se quiere en mundo.
- **Parallax con mouse**: RmlUi no expone mouse a RCSS; requiere C++
  que mueva el fondo según cursor (poco código en la escena login) o
  conformarse con el paneo lento automático. Recomendado: paneo solo.
- **Flash dorado al entrar/conectar**: div pantalla completa con
  keyframes opacity disparado por clase; viable en RCSS si el flujo
  login→selección pasa por un estado intermedio visible; si el cambio
  de escena es instantáneo, queda solo el fade de entrada.
- **Héroes 3D a pie con idle real** (en vez de tarjetas con arte):
  es lo que ya hace la escena de selección con modelos plantilla;
  al reemplazar por los GLB propios heredan animación idle del rig.
  Las tarjetas del mockup son la alternativa 2D; decisión del usuario:
  3D a pie (más MU) vs tarjetas splash (más LoL).

## No viable / no recomendado
- Shaders personalizados en UI (brillo especular real, distorsión):
  RmlUi renderiza con su propio pipeline; no hay shader por elemento.
  Todo brillo debe ir horneado en PNG o simulado con franjas/gradientes.
- Blur animado (filter: blur) sobre elementos: no soportado en RCSS.
- Video de fondo tipo splash animado LoL: sin soporte de video en
  RmlUi; alternativa = secuencia de sprites/PNG por keyframes
  (pesado) o paneo+partículas (recomendado).

## Orden sugerido de implementación (cuando haya sí)
1. RCSS login: entrada panel/logo, botón pulso+hover, franja de luz logo.
2. RCSS selección: entrada escalonada, idle, borde sel pulsante, flecha.
3. Partículas divs generadas por script en login y selección.
4. Glow por clase + fade de transición (verificar binding selección).
5. Captura en cliente real 1280×720 y video corto para validar con el
   usuario antes de dar por listo.
