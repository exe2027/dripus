# DRIPUS — continuación (identidad, poda, localización, audio)
Fecha: 2026-12-18. Nada expuesto a internet. Un solo cliente a la vez.

## 1. Identidad v2 en tema — APLICADA (sin captura propia aún)
- Script: aplicar_identidad_v2.py. Respaldo previo: art-antes-identidad-v2/.
- Logo v2 (1297x747) y emblema Gota de Rubí (1170x882) como OZT+PNG en ambas
  copias Data del tema dripus; fondos identidad como variantes bg-*-identidad
  (no pisan bg-login anti-fantasma del frente visual).
- Captura en cliente pendiente: cliente ocupado por frentes en curso.

## 2. Poda a 8 mapas — APLICADA en servidor
- BD viva: WarpInfo 40 -> 8 (DELETE 32), respaldo config."WarpInfo_backup_20261218" (40).
- La columna IsWarpable del doc no existe en la BD de la imagen oficial; por eso
  borrado con respaldo en vez de UPDATE.
- Quedan índices 2,4,8,11,21,23,25,30 renombrados: Valle de las Quests — Capital,
  Cumbres Heladas, Mazmorra del Inframundo, Ciudad Sumergida, Desierto de Ceniza,
  Islas del Cielo, Selva Oscura, Volcán Infernal.
- Servidor reiniciado (SIGTERM no soltó puertos; SIGKILL + relanzamiento mismo
  comando/env), panel 127.0.0.1:8080 HTTP 200, puertos 44405/44406/45901/45980.
- Cliente ya tenía Maps/Warps 37->8 por datos. Captura ventana M pendiente.

## 3. Localización + título — EN CURSO
- Título ventana MU Online -> DRIPUS (Winmain.cpp:2324).
- CMake reconfigurado con MU_LOCALIZATION_OVERLAY_DIR=renombrado/localizacion-overlay.
- Build Release interrumpido por reinicio de VM en 250/325; ninja y libcrypto++-dev
  reinstalados; falta reanudar build cuando cliente/memoria estén libres y capturar.

## 4. Audio en cliente — PENDIENTE
- Archivos reemplazados presentes en Release/Data/{music,Sound}; falta arranque
  propio registrando carga de audio (ALSA sin tarjeta en VM: evidencia por log/strace).

## Cierre 2026-12-18 (esta pasada)
- Build localizacion 372 + titulo DRIPUS: COMPLETO. Binario Release/Main
  2026-12-18 08:11 UTC (54.317.944 B), tras 3 reinicios de VM que borraron
  deps (ninja/libcrypto++/libturbojpeg/libdbus) y build compartido con
  frente fase3-capas (mismo target, incluye su equipo por capas).
  Titulo ventana verificado: xdotool getwindowname = DRIPUS.
- Config cliente: RmlTheme=dripus, Language=Spn, Locale=es, 1280x720
  (respaldo config.ini.bak-continuacion).
- Capturas validadas visualmente en continuacion/capturas/:
  01 servidor logo v2, 07 canales Dripus-1/2/3, 08 login Cuenta/Clave/
  ENTRAR, 02 seleccion (Caballero Oscuro/Mago Oscuro/Vikingo en espanol),
  03 bienvenida "Bienvenido a Valle de las Quests - Capital" + orbes,
  04 ventana M con SOLO 8 warps, comparacion-mockup-vs-cliente.png.
- Audio: strace openat registro 212 archivos distintos Data/music+Sound
  abiertos (login_theme.mp3, main_theme.mp3, ImperialGuardianFort.mp3 +
  209 WAV), sin ENOENT en esas rutas; ALSA sin tarjeta, no escucha real.
  Log: continuacion/strace-audio.log.
- Defectos que quedan (nombrados, no mandar como listo final):
  boton verde Open Editor (build con editor); seleccion: Elf/Commoner/
  Create/Menu/Connect/Delete en ingles y personajes chicos/oscuros;
  mundo: textos superiores solapados (quest en ingles + tip en espanol),
  "entered the game" en ingles; ventana M recortada a la izquierda,
  nombres truncados/solapados con nivel, "Warp Command Window"/"Close"
  en ingles; canales "(Gold Non-PvP)" del servidor en ingles.
- Cliente propio cerrado; servidor local sigue en 44406/8080, nada
  expuesto a internet.
