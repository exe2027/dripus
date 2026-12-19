# Oleada 7 — 10 sonidos `SOUND_DRIPUS_SK_*` en C++ + Reparación de 6 atlas de iconos OZJ + Validación en vivo

Rama: `gemini/oleada-7-sonidos-poderes-sk` (sobre `origin/main`, sin tocar `main`).

## Cambios aplicados

### 1. Enganche C++ de los 10 sonidos dedicados del Shadow Knight (`parche-sonidos-sk-cpp.patch`)
- **`DSPlaySound.h` + `SoundIds.cpp`:** declarados y registrados los 10 IDs `SOUND_DRIPUS_SK_19`, `22`, `23`, `41`, `42`, `43`, `44`, `48`, `232` y `344`.
- **`ZzzOpenData.cpp`:** precargados con `LoadGameSound(SOUND_DRIPUS_SK_*)`.
- **`WSclient.cpp` + `ZzzCharacter.cpp`:** conectados al casteo real de cada poder:
  - `19` (`Falling Oath`) → `SOUND_DRIPUS_SK_19`
  - `22` (`Cyclone Guard`) → `SOUND_DRIPUS_SK_22`
  - `23` (`Crimson Slash`) → `SOUND_DRIPUS_SK_23`
  - `41` (`Blood Storm`) → `SOUND_DRIPUS_SK_41`
  - `42` (`Rageful Blow`) → `SOUND_DRIPUS_SK_42`
  - `43` (`Death Mark`) → `SOUND_DRIPUS_SK_43`
  - `44` (`Crescent Eclipse`) → `SOUND_DRIPUS_SK_44`
  - `48` (`Swell of the Drop`) → `SOUND_DRIPUS_SK_48`
  - `232` (`Sovereign Fall`) → `SOUND_DRIPUS_SK_232`
- **`MuMain/Data/Audio/SoundFiles.json`:** registradas las 10 entradas `SOUND_DRIPUS_SK_*` (`401` sonidos totales, `0` errores en arranque).
- **`Main.exe`:** recompilado incrementalmente (`37,152,768 B`) y copiado a `MuMain/Main.exe`.

### 2. Reparación de los 6 atlas de iconos de skills y Árbol Maestro (`Data/Interface/`)
- Se detectó en vivo (`03_testgmDk_master_tree.png` primera pasada) que `paquete-muse/poderes-shadow-knight/scripts/instalar.py` abría los `.OZJ` con `Image.open(p)` sin saltar los **24 bytes de cabecera OZJ**, corrompiendo las demás celdas en negro.
- Se reconstruyeron los 6 atlas (`newui_skill.OZJ`, `newui_non_skill.OZJ`, `newui_skill2.OZJ`, `newui_non_skill2.OZJ`, `new_Master_Icon.OZJ`, `new_Master_non_Icon.OZJ`) desde el respaldo original (`raw[24:]`), pegando los 10 iconos DRIPUS del Shadow Knight y guardando con cabecera OZJ de 24 bytes válida (`subsampling=0`).
- Copiado `loading.rml` a `Data/Interface/RmlUi/themes/dripus/loading.rml` para silenciar el aviso `[RmlTheme] Failed to open 'themes/dripus/loading.rml'`.

## Validación en cliente real (`1618×947`, `0` errores/fatal/TurboJPEG)

- **`01_testgmDk_barra_skills_sk.png`:** bandeja de poderes desplegada mostrando los iconos rubí/obsidiana propios de DRIPUS y el tooltip **`Cyclone Guard`** (`Daño de habilidad: 533~662`, `Rango: 2`, `Maná: 9`, `combinado`).
- **`02_testgmDk_casteo_en_vivo.png`:** `testgmDk` en zona de combate `Valle de las Quests (185, 128)`.
- **`03_testgmDk_master_tree.png`:** ventana de Árbol Maestro (`Blade Sovereign`, `Punto de nivel: 100`) con **todos los iconos visibles** tras la reparación de los atlas OZJ.
