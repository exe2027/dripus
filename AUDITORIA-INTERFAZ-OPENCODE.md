# DRIPUS — Auditoría de interfaz antes de rehacer (orden del dueño, 2026-12-19)

Sebastián ordenó dejar esta auditoría como PRIMER paso de OpenCode en el frente de interfaz.
Motivo: Neon ya hizo parte de la interfaz y quedó aplicada en el cliente local, pero las
capturas nunca subieron al repo. No rehacer desde cero ni mergear ramas `gemini/*` en bloque.

## Lo que Neon afirma aplicado en el cliente local (verificar, no dar por bueno)
- Login gótico DRIPUS y modal Cuenta/Clave/ENTRAR; selección "Elige a tu héroe" con marco dorado/rubí.
- Orbes HP/MP esféricos corregidos y minimapa circular dorado (paquete-muse-validacion).
- 8 logos DRIPUS, 31 texturas de carga + 4 losetas, 14 cursores góticos (oleada-1-chrome-audio).
- Capturas locales citadas: paquete-muse-validacion/out/ (01_login, 01b_login_modal,
  02_seleccion_sk_hq_v3, 04_valle_plaza_nocturna_orbes) y oleada-1-chrome-audio/out/
  (01_carga, 02_login, 03_seleccion_test0_sk_v4). Subirlas al repo como evidencia.

## Lo que NO consta terminado ni validado
- Inventario (el propio Neon: sin captura limpia), stats, barra inferior completa,
  hotbar, chat, tooltips y ventanas. Nombres viejos visibles: Mago Oscuro, Elfa,
  señor oscuro, (Plebeyo). Textos en inglés de plantilla (SHOP/CHAR/INV/FRIEND/MENU,
  "entered the game").

## Auditoría obligatoria antes de tocar la interfaz
1. Respaldo verificable del cliente jugable antes de sobrescribir nada.
2. Capturar el estado actual pantalla por pantalla en cliente real: carga, login,
   selección, HUD en mundo, inventario, stats, barra vida/maná, hotbar, minimapa,
   chat, ventanas y tooltips. Subir capturas a la rama del frente.
3. Tabla por pantalla: qué ya es Dripus y se acepta / qué es provisional / qué sigue MU,
   contra el mockup objetivo de interfaz completa. El dueño juzga qué acepta y qué no.
4. Rescatar de las ramas `gemini/*` solo lo verificado en cliente; sin credencial de
   validadores oleada-5/6 y sin método rampa como final. Nada de merge en bloque.
5. Recién después: completar solo lo que falta (inventario, stats, barra, hotbar, chat,
   ventanas, nombres/textos Dripus) con imágenes de Muse sobre el tema RmlUi,
   captura antes/después por pantalla y juicio del dueño.

## Juicio del dueño sobre las capturas (2026-12-19 19:04)
Sebastián vio las 4 capturas rescatadas y dictaminó:
- Selección de héroe: "Igual al mu" — NO aceptada.
- HUD en mundo: "La interfaz básica, el mapa es vago" — NO aceptada; el minimapa
  también queda rechazado por vago.
- Carga y login: sin juicio todavía.
Conclusión: lo de Neon no se rescata como interfaz terminada; sirve solo como
referencia de qué existe. La interfaz se rehace completa sobre el mockup objetivo.

## Modo de trabajo decidido (2026-12-19 19:03)
Sebastián eligió seguir con DeepSeek gratis en OpenCode, con tareas acotadas:
una pantalla o frente chico por vez, evidencia en repo (captura cliente real +
commit/push) y reporte corto al terminar cada tarea antes de seguir con la siguiente.
Nada de frentes gigantes en una sola corrida.
