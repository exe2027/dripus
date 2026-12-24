# Identidad no-MU — capa cálida sin turquesa (2026-12-23 noche)

Referencia del usuario: foto `workspace/user/files/1000019747_8_ya2e.jpg`
(HUD clásico tipo WoW: marcos oscuros cálidos, dorado envejecido, minimapa
circular grande arriba a la derecha, chat abajo a la izquierda, barras
abajo, misiones a la derecha) + «El color turquesa no le da un toque muy
bueno». Identidad propia Dripus, sin copiar WoW.

![Antes / después](sandbox://workspace/openmu-test/identidad-no-mu-20261223/hoja-antes-despues.jpg)

## Auditoría del video leveleo (qué se leía MU)
1. **Suelo plaza hexagonal verde-petróleo** en todos los frames de plaza.
2. **HUD turquesa dominante**: marcos de pociones/poderes, minimapa y orbe
   de maná turquesa saturado.
3. **Banner «VALLE DE LAS QUESTS — CAPITAL»** grande en el centro,
   repetido en casi todos los frames, cruzando al personaje.
4. **Alas de dragón + espada plantilla** verdes con glow turquesa +9.
5. **Puestos/madera naranja plantilla**, barriles y carro de la plaza.
6. **Textos en inglés**: «Miss», «Congratulations, you are Level 100 now».
7. Campo verde saturado, esqueletos plantilla chicos, slots vacíos,
   barra negra de consejos arriba, minimapa beige/gris.

## Qué se aplicó hoy (sin GPU, validado en cliente real)
Script idempotente `aplicar.py` desde `respaldo/` (237 archivos
respaldados), instalado en las 3 copias Data (src/bin, Release, Debug,
hashes idénticos verificados) + overlay sets-completos World/Object:
- **Tema HUD oscuro cálido**: `tokens.ini` piedra oscura cálida
  (#120d08/#211910), dorado envejecido (#c9a227/#f0d078), rubí vida,
  zafiro maná. Turquesa fuera como acento dominante en todo el tema
  dripus (rcss + arte de barra/minimapa/paneles recoloreado a dorado).
- **Orbe de maná azul profundo** (antes turquesa), vida coral/rubí.
- **Minimapa circular con aro dorado** arriba a la derecha (distribución
  de la foto de referencia); chat sigue abajo a la izquierda, barras
  abajo con pociones circulares y poderes cuadrados.
- **Banner de mapa arriba y chico** (top 13%, 300dp, fuente 34dp; antes
  centro 45,8%, 384dp, 50dp): ya no cruza al personaje.
- **Causa del suelo verde encontrada**: la LUT de grading
  (`Data/Grading/World*.png`) teñía todo verde-petróleo. Reemplazada por
  LUT identidad cálida suave en los 8 mapas. Tiles World1: plaza piedra
  cálida marrón, pasto apagado natural, tierra cálida; objetos plaza
  (Object1) madera naranja desaturada a marrón cálido.
- **Glow +9 dorado en código** (`ZzzObject.cpp`, TurquoiseRim →
  {1.0, 0.72, 0.25}); +13 sigue coral.

## Validación
Cliente real HD 1600×900, cámara 850, mismo encuadre antes/después:
plaza (124,110) y campo (223,128), set shadow-knight-04 +9 con
espada/escudo/alas como en el video. Capturas en `capturas/`, hoja
`hoja-antes-despues.jpg`. BD restaurada verificada en cada corrida
(hash igual, 0 ítems distintos, posición 124,114).

## Honesto / pendiente
- **El glow dorado no se ve aún en captura**: el binario no se pudo
  recompilar hoy (faltan libs del sistema, libcurl, tras reemplazo de
  VM); el cambio quedó en código fuente y entra en la próxima
  compilación. En la captura el aura +9 a los pies sigue turquesa.
- Sigue leyéndose plantilla: **geometría** de plaza/puestos/casas,
  patrón hexagonal en la textura del suelo (ahora piedra cálida),
  alas/espada/escudo plantilla, esqueletos plantilla, «Miss» y mensaje
  de nivel en inglés (servidor/plantilla), barra de consejos negra,
  slots de poderes vacíos. Eso sale con la masa 3D (alas/armas/
  monstruos/objetos mapa) y textos servidor, no con recoloreo.
- No se afirma «ya no se parece al MU»: se quitó la capa turquesa/verde
  que dominaba HUD y plaza; la silueta de fondo sigue siendo plantilla
  hasta reemplazar modelos.
