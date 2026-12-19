# DRIPUS — Reemplazo total de audio del cliente

Orden del usuario (18-dic-2026 00:28): «Los efectos de sonidos y la música
tienes que reemplazarlos por los que están ahora, todo nuevo, busca dónde está
todo y reemplaza todo». Hecho: **todo el audio que el cliente puede pedir es
nuevo y propio** (síntesis local por código, sin samples y sin ningún asset de
Webzen/MU), en las rutas exactas que el cliente espera.

## Dónde estaba todo (inventario verificado en código y datos)

El cliente MuMain carga audio con miniaudio desde la carpeta del juego:

| Fuente de referencias | Qué pide | Archivos únicos |
|---|---|---|
| `Data/Audio/SoundFiles.json` | Efectos por ID (`SOUND_*`): ambiente, UI, jugador, armas, skills, eventos | 390 |
| `Data/Monsters/Sounds.json` | Sonidos por monstruo (idle/ataque/muerte) | 475 |
| `Data/Maps/ObjectSounds.json` | Objetos de mapa (cascadas, ruinas, engranajes) | 9 |
| Constantes `MUSIC_*` en `src/source/Core/Globals/_enum.h` | Música por mapa/pantalla/evento (`data\\music\\*.mp3`, 3 `.ogg`) | 47 constantes → 43 archivos |
| Literales en el código C++ | Rutas sueltas (algunas solo en comentarios/código desactivado) | 6 solo-en-código |

Unión sin duplicados: **875 WAV de efectos + 43 archivos de música = 918**.
En la carpeta `Data/` presente en el clon **había 0 archivos de audio**
(solo los JSON): el audio heredado de MU ni siquiera estaba; ahora cada ruta
resuelve a un archivo nuevo nuestro, así que nada de MU puede sonar.

Cómo carga: efectos `Data/Sound/**/*.wav` por ID vía `LoadGameSound`
(`src/source/Audio/DSPlaySound.cpp`), música en loop vía `PlayMp3`
(`MiniAudioBackend`, streaming). La resolución de rutas es insensible a
mayúsculas (`Core/Content/ContentStore.cpp`). El overlay `MU_DATA_OVERLAY`
solo cubre modelos glTF, no audio; por eso el reemplazo va en un overlay de
carpetas listo para copiar + instalado en la copia local del juego.

## Qué se generó (todo nuevo)

- **875 efectos WAV** mono 22050 Hz en `Data/Sound/…` (con sus subcarpetas
  `w31`, `w35`, `BattleCastle`, `Ragefighter`, etc.), clasificados por
  nombre/ID y sintetizados por categoría con variación por archivo:

  - monstruo-grunido: 323
  - muerte: 147
  - monstruo-ataque: 72
  - magia-generica: 44
  - magia-oscura: 37
  - ambiente-generico: 19
  - generico: 15
  - magia-fuego: 12
  - magia-hielo: 11
  - puerta: 10
  - impacto: 10
  - efecto-generico: 9
  - ambiente-mecanico: 9
  - flecha: 8
  - magia-curar: 8
  - grito: 8
  - explosion: 8
  - pasos-tierra: 8
  - ui-clic: 8
  - caballo: 8
  - magia-rayo: 7
  - pasos-nieve: 7
  - item: 6
  - ambiente-lluvia: 6
  - ambiente-agua: 6
  - npc: 6
  - fanfarria: 6
  - barrido-arma: 5
  - trueno: 5
  - ambiente-viento: 5
  - ambiente-electrico: 5
  - escudo: 3
  - magia-veneno: 3
  - ui-alerta: 3
  - ambiente-desierto: 2
  - pajaro: 2
  - ambiente-bosque: 2
  - arco: 2
  - magia-teletransporte: 2
  - reparar: 2
  - jugador-generico: 2
  - murcielago: 1
  - ambiente-mazmorra: 1
  - rata: 1
  - romper: 1
  - ui-error: 1
  - ui-ventana: 1
  - campana: 1
  - ui-susurro: 1
  - beber: 1
  - moneda: 1
  - comer: 1
  - corazon: 1
  - pasos-agua: 1
  - pasos-hierba: 1

- **43 archivos de música** estéreo en `Data/music/…`, loopables (~42 s los
  nuevos): ingreso y plaza son los temas aprobados por el usuario el 18-dic;
  el resto son temas medievales nuevos por mapa/evento (cuerdas/coro/laúd/
  flauta/corno/campanas/percusión sintetizados, carácter según bioma).
  Los 8 mapas de Dripus quedan cubiertos: Capital = `main_theme.mp3`
  (tema plaza aprobado), Cumbres Heladas = `Devias.mp3`, Ciudad Sumergida =
  `atlans.mp3`, Selva Oscura = `Aida.mp3`, Desierto de Ceniza =
  `tarkan.mp3`, Islas del Cielo = `icarus.mp3`, Volcán Infernal =
  `kanturu_1st/2nd.mp3` + `Balgas*.mp3`, Mazmorra del Inframundo =
  `Dungeon.mp3` + `lost_tower_a/b.mp3`.

### Música: archivo → uso en Dripus

- `Data/music/Aida.mp3` (MUSIC_BC_ADIA): Selva Oscura
- `Data/music/BalgasBarrack.mp3` (MUSIC_BALGAS_BARRACK): Cuartel de Balgass
- `Data/music/BalgasRefuge.mp3` (MUSIC_BALGAS_REFUGE): Refugio de Balgass
- `Data/music/Church.mp3` (MUSIC_CHURCH): Templo de la Capital
- `Data/music/Devias.mp3` (MUSIC_DEVIAS): Cumbres Heladas
- `Data/music/DuelArena.mp3` (MUSIC_DUEL_ARENA): Arena de duelos
- `Data/music/Dungeon.mp3` (MUSIC_DUNGEON): Mazmorra del Inframundo
- `Data/music/ImperialGuardianFort.mp3` (MUSIC_EMPIREGUARDIAN1, MUSIC_EMPIREGUARDIAN2, MUSIC_EMPIREGUARDIAN3, MUSIC_EMPIREGUARDIAN4): Fortaleza imperial
- `Data/music/KanturuMayaBattle.mp3` (MUSIC_KANTURU_MAYA_BATTLE): Jefe del volcan
- `Data/music/KanturuNightmareBattle.mp3` (MUSIC_KANTURU_NIGHTMARE_BATTLE): Pesadilla del volcan
- `Data/music/KanturuTower.mp3` (MUSIC_KANTURU_TOWER): Torre del volcan
- `Data/music/Karutan_A.mp3` (MUSIC_KARUTAN1): Ruinas del desierto A
- `Data/music/Karutan_B.mp3` (MUSIC_KARUTAN2): Ruinas del desierto B
- `Data/music/Mutheme.mp3` (MUSIC_MUTHEME): Tema de ingreso aprobado por el usuario (18-dic)
- `Data/music/Noria.mp3` (MUSIC_NORIA): Bosque del Valle de las Quests
- `Data/music/PK_Field.mp3` (MUSIC_PKFIELD): Campo de batalla
- `Data/music/Pub.mp3` (MUSIC_PUB): Taberna de la Capital
- `Data/music/Raklion.mp3` (MUSIC_RAKLION): Guarida helada
- `Data/music/Raklion_Hatchery.mp3` (MUSIC_RAKLION_BOSS): Jefe helado
- `Data/music/Santa_Village.mp3` (MUSIC_SANTA_TOWN): Aldea festiva
- `Data/music/SwampOfCalmness.mp3` (MUSIC_SWAMP_OF_QUIET): Pantano de la Selva Oscura
- `Data/music/atlans.mp3` (MUSIC_ATLANS): Ciudad Sumergida
- `Data/music/castle.mp3` (MUSIC_CASTLE_PEACE): Castillo en paz
- `Data/music/charge.mp3` (MUSIC_CASTLE_BATTLE_START): Asalto al castillo
- `Data/music/crywolf1st.mp3` (MUSIC_BC_CRYWOLF_1ST): Fortaleza del lobo
- `Data/music/crywolf_back-03.ogg` (MUSIC_CRYWOLF_BACK): Retirada
- `Data/music/crywolf_before-01.ogg` (MUSIC_CRYWOLF_BEFORE): Antes del asalto
- `Data/music/crywolf_ready-02.ogg` (MUSIC_CRYWOLF_READY): Fortaleza lista
- `Data/music/cursedtempleplay.mp3` (MUSIC_CURSEDTEMPLE_GAME): Templo maldito, juego
- `Data/music/cursedtemplewait.mp3` (MUSIC_CURSEDTEMPLE_WAIT): Templo maldito, espera
- `Data/music/elbeland.mp3` (MUSIC_ELBELAND): Pradera elfica
- `Data/music/huntingground.mp3` (MUSIC_BC_HUNTINGGROUND): Coto de caza
- `Data/music/iDoppelganger.mp3` (MUSIC_DOPPELGANGER, MUSIC_UNITEDMARKETPLACE): Evento del doble
- `Data/music/icarus.mp3` (MUSIC_ICARUS): Islas del Cielo
- `Data/music/kalima.mp3` (MUSIC_KALIMA): Templo sellado
- `Data/music/kanturu_1st.mp3` (MUSIC_KANTURU_1ST): Volcan Infernal, ruinas
- `Data/music/kanturu_2nd.mp3` (MUSIC_KANTURU_2ND): Volcan Infernal, nucleo
- `Data/music/lastend.mp3` (MUSIC_CASTLE_BATTLE_ING): Batalla final del castillo
- `Data/music/login_theme.mp3` (MUSIC_LOGIN_THEME): Tema de ingreso aprobado por el usuario (18-dic)
- `Data/music/lost_tower_a.mp3` (MUSIC_LOSTTOWER_A): Torre de la Mazmorra
- `Data/music/lost_tower_b.mp3` (MUSIC_LOSTTOWER_B): Torre profunda
- `Data/music/main_theme.mp3` (MUSIC_MAIN_THEME): Tema de plaza aprobado por el usuario (18-dic)
- `Data/music/tarkan.mp3` (MUSIC_TARKAN): Desierto de Ceniza

## Dónde quedó instalado

- Overlay maestro: `audio/overlay-dripus/Data/{Sound,music}/` (92,1 MB).
- Instalado en la copia local del juego: `MuMain/src/bin/Data/Sound/`
  (875 WAV, 57 MB) y `MuMain/src/bin/Data/music/` (43 archivos, 33 MB).
  No se tocó código ni binarios; la compilación de Fase 0 siguió en paralelo.
- Instalador repetible: `audio/scripts/instalar_reemplazo.sh [carpeta]`
  (borra cualquier audio heredado bajo `Data/Sound`/`Data/music` que no sea
  nuestro y copia el overlay). Generador: `audio/scripts/generar_reemplazo.py`.
  Manifiesto archivo por archivo (viejo → nuevo, categoría, duración):
  `audio/manifiesto-reemplazo.json`.

## Verificación ejecutada (`audio/scripts/verificar_reemplazo.py`)

- Rutas presentes: **918/918** en overlay y **918/918** en destino; faltan 0.
- `ffprobe` válido en **918/918**; duración total de audio: 50,3 min.
- Picos WAV: máximo 0,700 (−3,1 dB), **sin clipping**; sin silencios
  (RMS mínimo revisado por archivo).
- Música (muestra Devias/atlans/tarkan): pico −3,3 dB, media −16 a −19 dB.
- Extras no referenciados en el overlay: 0. Audio fuera de
  `Data/Sound`+`Data/music` en la carpeta del juego: 0 archivos.
- Cero archivos de audio heredados: no había ninguno y el instalador borra
  cualquiera que aparezca fuera del manifiesto.

## Límites honestos

- Es síntesis local: monstruos, gritos y skills son gruñidos/efectos
  sintetizados por categoría, no grabaciones ni librerías profesionales.
  Cada archivo varía (semilla por ruta), pero los de una misma categoría
  comparten receta: se distinguen, no son únicos de autor.
- 6 WAV solo se referencian en comentarios o código desactivado
  (`a.wav`, nombres en coreano, `ePhoenixFire.wav`); igual se generaron para
  que ninguna ruta quede vacía.
- Los nombres de archivo conservan la ruta que pide el cliente (p. ej.
  `Devias.mp3`); el contenido es 100% nuevo. Renombrar rutas exigiría tocar
  código/JSON y va con el renombrado total a Dripus.
- Todavía no se escuchó dentro del cliente corriendo: falta la prueba en
  vivo de Fase 0 (login con tema de ingreso, plaza con tema y efectos).

