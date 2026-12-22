# Rediseño login + selección — mockup (2026-12-22)

Estado actual (cliente real): login = fondo catedral + logo DRIPUS + un solo botón «Dripus», sin campos visibles; selección = 5 héroes plantilla montados con glow/alas, nombres testgm*, botones Crear/Menú/Conectar/Borrar abajo.

Propuesta en hoja-login-rediseno.jpg (validada visualmente):
- Login: mismo fondo plaza/catedral oscurecido, logo Dripus propio, lema «Forja tu leyenda», panel central oscuro/dorado con usuario, clave, servidor (Capital — PvP libre), botón carmesí «Entrar al mundo», crear cuenta y estado servidor en línea.
- Selección: título «Elige a tu héroe», 7 tarjetas (una por clase: Blade Sovereign, Archmage, Elf Queen, Wolf Emperor, Frost Duelist, Fist Tyrant, Void Witch) con arte hand-painted de los sets piloto, seleccionado con borde dorado brillante, botones Crear/Conectar/Borrar.
- Paleta: negro cálido, dorado envejecido, carmesí. Sin logos MU/Webzen.

Honesto: es mockup compuesto local (PIL sobre captura real + sets piloto), no cliente modificado. En cliente real las tarjetas serían los modelos 3D a pie sin montura/glow, y el panel se implementa en UI ZSS. Esperando sí del usuario antes de tocar cliente.

## Versión animada estilo LoL (2026-12-22, aprobada dirección por usuario)
- `mockup-animado.html` interactivo 1280×720: fondo splash con paneo
  lento + parallax mouse, partículas doradas ascendentes (canvas),
  logo DRIPUS con brillo que recorre, panel que entra subiendo,
  botón carmesí con pulso+hover glow+franja de luz, transición
  login→selección con flash dorado, 7 tarjetas con entrada escalonada,
  idle respiración desfasado, hover lift, seleccionado elevado con
  borde dorado animado + flecha que rebota + glow de fondo por clase.
  Demo automática rota el héroe seleccionado; clics también funcionan.
- `login-animado.gif` (4,4 MB) y `login-animado.mp4` (554 KB): captura
  real del mockup, 36 fotogramas a 3,33 fps (~10,8 s), validada en
  `hoja-login-animado.jpg` (login, transición, selección rotando).
- Fondo limpio derivado de bg-login-identidad del tema dripus (la
  captura fondo.png traía logo/botón quemados; no se usa en animado).
- `PLAN-ANIMACIONES.md`: viabilidad en cliente. UI es RmlUi y el tema
  classic ya usa @keyframes: casi todo va solo en RCSS del tema dripus.
  Partículas = divs generados o motor 3D; parallax mouse = C++ o paneo;
  shaders/blur/video de fondo NO viables en RmlUi.
- Cliente NO tocado; esperando sí para implementar en RCSS.
