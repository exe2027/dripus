# DRIPUS — manifiesto de respaldo GitHub (frente 6, 20-dic-2026)
Repo privado `exe2027/dripus`, rama `main`.

## Qué sube este frente (todo propio, texto)
- `frente6/AUDITORIA-FRENTE6.md` — interfaz/HUD/audio/textos, defectos.
- `frente6/LORE-GOTA-RUBI-CONECTADO.md` — lore conectado a datos reales.
- `frente6/MANIFIESTO-RESPALDO.md` — este archivo.
- `frente6/cliente-parches-propios.patch.part-00..02` — diff de código
  propio del cliente (25 archivos, 56.102 B, sha256
  b6e376f3a8886f8d2d5143dccecc663d3fbbdbdcbe0ac92eedadeea3fb83a434),
  sin Data; en partes <28 KB por límite de push, unir con cat en orden.
- `frente6/preparar_overlay_resx.py` — generador de localización con
  Zen→Oro, Crywolf→Fortaleza del Lobo, Mu Online→DRIPUS y fixes por
  clave exacta (antes manuales y se perdían al regenerar).
- `frente6/grabar_video_frente6.py` — grabación entrar→seleccionar→
  caminar bajo lock serial, credenciales solo por variables de entorno.

## Qué queda FUERA y por qué
- **MuMain completo y su `Data/` (731 MB)**: fork de fuentes filtradas
  Season 5.2 sin licencia y assets de Webzen. No se redistribuye ni en
  repo privado. Solo va el patch de cambios propios.
- **Audio overlay (92 MB, 918 archivos) y arte del tema (26 MB)**:
  propios, pero binarios grandes; ya están en el paquete Muse previo
  del repo y se regeneran con sus scripts (`audio/scripts/`,
  `themes/dripus/art/generar_arte.py`). Subirlos de nuevo por
  push_files (texto UTF-8, límites de tamaño) los corrompería.
- **Video .mp4**: binario grande, no cabe en push_files de texto;
  queda local en `openmu-test/frente6-interfaz-audio-lore/video/` con
  fotogramas validados; se entrega por el chat, no por GitHub.
- **Credenciales, BD PostgreSQL, servidor corriendo, claves locales**:
  secretos/estado vivo, nunca al repo. El script de video lee la cuenta
  de prueba de variables de entorno, sin literal en el archivo.
- **OpenMU**: se clona de su repo oficial MIT, no se copia.
- **Herramientas pesadas** (Blender/.NET/TripoSR): se reinstalan.

## Verificación de vuelta
Tras push a main: leer cada archivo con get_file_contents y comparar
con el local; registrar commit SHA en la entrega del frente.
