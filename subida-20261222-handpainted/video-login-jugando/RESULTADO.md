# Video login hasta jugando (2026-12-22)

`dripus-login-hasta-jugando.mp4` — 27,8 s, 1280×720, 30 fps, H.264+AAC,
8,7 MB, música propia `audio/musica/tema-ingreso.mp3`. Hoja de control
`frames/hoja-final.jpg` (1 fotograma cada 2 s, validada visualmente).
Montaje reproducible: `montar_video.py`.

Secuencia (rótulo quemado en cada tramo):
1. **Entrada al cliente** (0–4 s): splash/carga real del cliente
   (`corrida-serial-20261220/video-entrar-seleccionar-caminar.mp4` 15–19 s).
2. **Login animado** (4–10 s): login estilo LoL aprobado, partículas y
   transición (`login-rediseno/login-animado.mp4`, interpolado a 30 fps).
3. **Selección de héroe** (10–15 s): tarjetas 7 clases del diseño animado.
4. **Selección en cliente** (15–19 s): selección real, héroes animados.
5. **Carga del mundo** (19–23 s): transición real selección→mundo.
6. **Plaza Capital — jugando** (23–28 s): caminando en plaza real
   (`cliente-real-20261222/video-caminando-plaza.mp4`).

Movimiento real verificado por diferencia entre fotogramas (0,5 s):
entrada 0,43 (splash, barra de carga), login 1,42, selección 1,06,
selección cliente 4,45, carga 33,92, plaza 0,87. Nada de zoom/paneo
sobre imagen fija.

Honesto:
- El cliente estaba ocupado por otra corrida (build + Main en Xvfb,
  lock `/tmp/dripus-client.lock`), así que no se grabó una corrida nueva
  de una sola toma: es montaje de capturas reales recientes + login
  animado aprobado. El login LoL aún es mockup, no está implementado en
  el cliente (el login real sigue catedral + botón).
- La selección real muestra héroes montados con glow (defecto conocido)
  y la carga desemboca en mapa de nieve antes de cortar a la plaza
  Capital; el HUD de la plaza es el anterior a la barra delgada.
- Cuando el cliente quede libre, la toma única ideal: entrada → login
  implementado → selección → carga → plaza con barra delgada.
