# DRIPUS — Fase 0: resultado ✅

Fecha: 2026-12-17/18 (America/Santiago). Juego: **DRIPUS** (sin renombrar binarios todavía).
Autorización: el usuario eligió «a) Compila MuMain igual» tras la advertencia de riesgo
de ejecución, y «c) Quiero verlo desde el celular»: capturas y video en
`~/workspace/openmu-test/fase0-capturas/`, sin VNC ni nada expuesto a internet.

## Veredicto

**La plantilla funciona completa**: servidor OpenMU andando, cliente MuMain compilado
con editor, conectado al servidor local, login con cuenta de prueba, selección de
personaje y **personaje dentro del mundo moviéndose** (Noria, coordenadas cambiando
en las capturas). Es la línea base «antes» de la Fase 0.

## Servidor OpenMU — andando ✅ (verificado en vivo)

- Vía directa sin Docker (runc no funciona en esta VM): imagen oficial extraída en
  `rootfs-openmu/app/`, corrida con .NET 10 local.
- PostgreSQL 16 local, cluster en `/var/lib/postgresql/dripus-pgdata` (el usuario
  `postgres` no puede atravesar `/home/hatch`), solo `127.0.0.1:5432`,
  clave local de BD: definir una propia al reconstruir.
- Arranque (desde `rootfs-openmu/app/`, log `~/workspace/openmu-test/openmu-server.log`):
  `RESOLVE_IP=loopback DB_HOST=127.0.0.1 DB_ADMIN_USER=postgres DB_ADMIN_PW=<clave-local-propia> ASPNETCORE_URLS=http://127.0.0.1:8080 dotnet MUnique.OpenMU.Startup.dll -autostart`
  - `RESOLVE_IP=loopback` es clave: sin eso el servidor anuncia la IP pública y el
    cliente se desconecta tras elegir servidor. Con loopback anuncia `127.127.127.127`.
- Verificado con `ss` + `curl`: panel `http://127.0.0.1:8080/` HTTP 200 (solo
  localhost), connect 44405/44406, game servers 45901–45906, chat 45980.
- BD `openmu` auto-inicializada con las 20 cuentas de prueba de la plantilla
  (`test0`…`test9`, `test300`, `test400`, `testgm`, etc.; clave = la misma plantilla de OpenMU, ver su documentación).
  Login probado en vivo con `testgm`.

## Cliente MuMain — compilado y corriendo ✅

- Instalado: .NET SDK 10.0.405 en `~/workspace/openmu-test/tools/dotnet`
  (primera extracción falló por el `/tmp` de 512 MB; resuelto con `TMPDIR` en el
  workspace), ninja, clang y librerías dev según `docs/build/linux/console.md`.
- Configure: preset `linux-x64-mueditor` (editor + control socket),
  `BUILD_TESTING=OFF`. Build target `Main` Release `-j 3`, exit 0.
- Binario: `MuMain/out/build/linux-x64-mueditor/src/Release/Main` (52 MB, ELF x86-64),
  con `MUnique.Client.Library.so`, `Data/`, `fonts/` y `shaders/` al lado.
- El clon trae `src/bin/Data/` (731 MB): **no hizo falta esperar la carpeta Data/
  del usuario**. Sigue siendo contenido de Webzen: prototipo privado, no publicable.
- Corrida en Xvfb 1280×800 (render 3D por software, funciona): pantalla de carga →
  lista de servidores «Valhalla» → login → selección de personaje (nivel 400 con
  alas y Fenrir) → mundo en Noria, moviéndose con clics. Botón «Open Editor» visible.
- Incidente en el camino: la VM se reinició/reemplazó a mitad de compilación
  (809/1800 objetos); se reinstalaron dependencias apt, se re-inicializó la BD
  (el cluster vivía fuera de `~` y se perdió) y la compilación se reanudó
  incremental hasta terminar. Los objetos y el workspace sobrevivieron.

## Capturas y video para el celular

En `~/workspace/openmu-test/fase0-capturas/`:

- `01-cliente.png` — pantalla de carga.
- `02-login.png` — lista de servidores (Valhalla), conectado al OpenMU local.
- `06-login.png` — formulario de login en Valhalla-1.
- `08-personajes.png` — selección de personaje de `testgm` (5 personajes nivel 400).
- `11-en-el-mundo.png` — dentro del mundo: «Welcome to Noria / testgmElf entered the game».
- `12-moviendose.png` — personaje movido (coordenadas 172,116 → 175,112).
- `dripus-en-el-mundo.mp4` — video 20 s del personaje moviéndose en Noria (10 MB).
- `cliente-login.mp4` (12 s) y `cliente-login-mundo.mp4` (25 s) — login y entrada.
- Resto de PNG numerados: evidencia intermedia del proceso.

## Estado al entregar

- Servidor OpenMU y cliente siguen corriendo en la VM (cliente en Xvfb :99,
  personaje dentro del mundo). Nada expuesto a internet: panel solo en
  127.0.0.1, BD solo en 127.0.0.1; los puertos de juego escuchan en la VM
  pero sin publicación externa.
- Si la VM se reinicia: reinstalar dependencias apt si faltan, arrancar
  PostgreSQL (`pg_ctl -D /var/lib/postgresql/dripus-pgdata`), re-lanzar el
  servidor con el comando de arriba y el cliente desde su carpeta Release.

## Siguiente paso (Fase 1 y 2 en paralelo)

1. Fase 1: tema RmlUi nuevo con HUD de orbes según el mockup de la plaza.
2. Fase 2: probar el golem de piedra .glb reemplazando un monstruo.
3. Renombrar identidad a DRIPUS (logo, login, nombres) cuando toque branding.
