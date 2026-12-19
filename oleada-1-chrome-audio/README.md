# Oleada 1 — Chrome DRIPUS + Audio 100% + Limpieza de errores de arranque

Rama: `gemini/oleada-1-chrome-audio-100` (sobre `origin/main`, sin tocar `main`).

## Diagnóstico exacto de las 3 capturas enviadas por Sebastián

Todas las capturas enviadas mostraban título de ventana **`MU Online`** y correspondían a la **ejecución antigua** (`AppData/Roaming/MuMain/MuMain-94271f78/`, build `v1.51.0` commit `87d5465d`, `2026-12-18 21:18–22:13`), **NO** al cliente actual reconstruido (`c:\Users\2026\Desktop\dripus\MuMain\Main.exe`, `37,151,744 B`, `2026-12-19 02:42:27`, `AppData/Roaming/MuMain/MuMain-8c941458/`, título **`DRIPUS`**):

1. **`Monster data error: Data/Monsters/Sounds.json: sound set Shadow Knight name: is in the list more than once`**
   - Registrado en `MuMain-94271f78/MuError.log` el `2026-12-18 21:18:06`.
   - En el cliente actual: `MuMain/Data/Monsters/Sounds.json` tiene **157 sets**, **1× `Shadow Knight`**, **0 duplicados**. Carga limpia (`Loaded 157 monster sound sets from Data/Monsters/Sounds.json in 13.5 ms`).
2. **`LoadBitmap Failed: Data\Logo\MU-logo_g.jpg`**
   - Registrado en `MuMain-94271f78/MuError.log` el `2026-12-18 22:13:20` (error `tjDecompressHeader3` de TurboJPEG).
   - En el cliente actual: `MuMain/Data/Logo/MU-logo_g.OZJ` fue reemplazado con arte DRIPUS (`512x256 RGB`, cabecera OZJ de 24 bytes válida `hdr24_match=True`). **0 errores** de `MU-logo`, `TurboJPEG` o `LoadBitmap Failed`.
3. **Pantalla de selección `BITSONER` / `xdxd` / `xdxdxd` / `dxddxdxd` / `dxdxdxdxdx` (`MU Online`)**
   - Verificado directamente en PostgreSQL `dripus-db`: la cuenta **`BITSONER` no existe** en `dripus-db` (solo existen `ancient`, `quest1–3`, `socket`, `test0–9`, `test300`, `test400`, `testgm`, `testgm2`, `testunlock`). Las **7 clases sí existen** en `dripus-db` (`testgm` tiene `Dk/Dw/Elf/Dl/Mg`; `testgm2` tiene `Sum/Rf`).

## Cambios aplicados en `MuMain/` (respaldados en `tools/backup_chrome/`)

- **Audio 100.0% (`aplicar_y_validar.py`):** respaldados y eliminados los 4 WAV heredados con nombres coreanos (`aý┐ñÙæö.wav`, `eý£áýä▒.wav`, `mÝ×êÙô£ÙØ╝Û│ÁÛ▓®1.wav`, `pÛ©░Ýò®.wav`). Queda `918/918` (100.0%) audio propio DRIPUS.
- **8 logos (`Data/Logo/`):** `MU-logo.OZT`, `MU-logo_g.OZJ`, `MuBlue_logo.OZT`, `MuBlue_logo_g.OZJ`, `Webzenlogo.OZJ`, `logo.OZJ`, `logo2.OZJ`, `mulogo_01.OZJ` → identidad DRIPUS.
- **31 texturas de carga (`Data/Interface/lo_*`, `New_lo_*`) + 4 losetas `LSBg01..04.OZJ` (`arreglar_mosaico_carga.py` + `completar_y_validar_live.py`):**
  - Se detectó visualmente en la primera captura en vivo que `WebzenScene.cpp` compone `im01..06` como panorama continuo `1280×735` (no tiles repetidos). Se corrigieron los 3 juegos (`lo_back_im01..06`, `lo_back_im01..06_Blue`, `lo_back_s5_im01..06`), `lo_back_01..02` (`800×478`), barras obsidiana/oro (`New_lo_back_01..02`, `lo_back_s5_03..04`), barra `lo_lo.OZJ` (`4×15` rubí/oro) e insignias heredadas limpiadas en transparente.
  - `LSBg01..04.OZJ` (`loading.rml`) reemplazadas conservando tamaño exacto `400×512` / `400×88`.
- **14 cursores (`Data/Interface/*Cursor*`):** cursor gótico obsidiana + oro + gema rubí DRIPUS.
- **Correcciones de errores reales encontrados en `MuMain-8c941458/MuError.log`:**
  - `Data/Render/Look.json` map `[0]`: `mood.figures` ajustado de `1.05` → `1.0` (rango válido `0.2..1.0`).
  - `Data/Interface/RmlUi/themes/{dripus,modern}/lucky_coin.rcss`: agregada regla `.lucky_coin_noop { display: none; }` para evitar error de hoja vacía en RmlUi.
  - `Data/Buffs/Buffs.json` (`199,122 → 201,672 B`) y `Data/Skills/MasterSkills.json` (`1,899 → 24,256 B`): sincronizados desde `tools/MuMain-src/src/bin/Data/` (`defenseRatePvmIncrease=0`).

Total reemplazado en esta oleada (assets locales fuera de git): **+57 archivos de chrome** (`8` logos + `35` carga + `14` cursores) + **4 WAV heredados eliminados** → Audio `100.0%`.

## Validación en cliente real (`MuMain/Main.exe`, `1600×900`, DPI-aware)

- **`01_carga_dripus.png` (`1618×947`):** título **`DRIPUS`**, panorama continuo único con logo DRIPUS dorado/rubí, barras obsidiana/oro, sin logo MU/Webzen ni diálogo de error.
- **`02_login_dripus.png` (`1618×947`):** título **`DRIPUS`**, castillo nocturno + logo DRIPUS + botón `Dripus` + cursor gótico visible.
- **`03_seleccion_test0_sk_v4.png` (`1618×947`):** título **`DRIPUS`**, `test0Dk` (`Shadow Knight 1`) con textura V4 HQ, cursor gótico visible sobre `test0Elf`, marco dorado/rubí.
- **Log nuevo (`MuMain-8c941458/MuError.log`):**
  - `Loaded 157 monster sound sets from Data/Monsters/Sounds.json in 13.5 ms`
  - `[0]` `MU-logo`, `[0]` `TurboJPEG`, `[0]` `LoadBitmap Failed`, `[0]` `Look profile: fatal`, `[0]` `lucky_coin.rcss`, `[0]` `Buffs error`, `[0]` `MasterSkills error`, `[0]` `RmlTheme`.
  - **`Total [error]/fatal líneas nuevas: 0`**.

## Qué sigue pendiente (sin redondear)

- Las **6 clases restantes** (`Dark Sage`, `Elf Huntress`, `Ice Knight`, `Viking`, `Orc Brute`, `Witch`) siguen con modelos/texturas plantilla MU (visible en `test0Dw`, `test0Elf`, `test0Dl` de `03_seleccion_test0_sk_v4.png`) → siguiente frente (Oleada 4 `gemini/clases-6-provisionales`).
- Etiquetas de clase en español en selección siguen mostrando nombres MU (`Mago Oscuro 1`, `Elfa 1`, `señor oscuro 1`).
- La barra de carga de `01_carga_dripus.png` mantiene un ligero tinte violeta/dorado (proviene del sombreado/tinte del motor sobre la barra de progreso).
- Sets/armas/alas/poderes SK, monstruos/NPC/población 886/38 y objetos de los 8 mapas pendientes en oleadas siguientes.
