# Oleada 9 — 55 tipos de monstruos + 10 modelos NPC HQ V4 (`1024×1024 MUX\x02`)

Rama: `gemini/oleada-9-monstruos-y-npcs` (sobre `origin/main`, sin tocar `main`).

## Cambios aplicados

### 1. Repintado HQ V4 por bioma (`procesar_55_monstruos_y_npcs.py`)
- Respaldo de originales en `tools/backup_monstruos_npcs/` y `tools/backup_monstruos_npcs_json/Monsters.json` (fuera de git).
- **119 texturas únicas de monstruos** repintadas en `1024×1024 MUX\x02` (`.OZJ`) y `.OZT` conservando tamaño exacto y alfa, con paletas cohesivas por bioma DRIPUS (`valle`, `heladas`, `sumergida`, `selva`, `desierto`, `cielo`, `volcan`, `mazmorra`).
- **34 texturas únicas de los 10 NPCs** (`226, 229, 235, 237, 240, 241, 242, 247, 251, 253`, incluyendo `GirlHead01/Upper01/Lower01`) repintadas con estética DRIPUS obsidiana/oro/bronce y **preservación de piel humana natural**.
- Total: **153 texturas HQ V4**. Hoja comparativa BEFORE vs AFTER en `out/hoja_bosses_y_npcs_v4.png`.

### 2. Nombres oficiales DRIPUS en `MuMain/Data/Monsters/Monsters.json`
- **60 entradas de monstruos** (= los 55 tipos del catálogo `monstruos-mapas-poblacion/catalogo-55-tipos.csv` más variantes numéricas `341, 344, 421, 438, 532`) actualizadas en `en` y `es`.
- **10 NPCs** renombrados en `en` y `es` eliminando `Lorence`, `Hanzo`, `Amy`, `Sebina`, `Charon` y `Elfa Lala`:
  - `226` `Runa la Adiestradora` · `229` `Marlon el Errante` · `235` `Sevina de las Pruebas` · `237` `Caron el Mercader` · `240` `Baz el del Baúl` · `241` `Maestro Corvin` · `242` `Lala la Guía` · `247` `Capitán Aldric` · `251` `Bram el Herrero` · `253` `Sella la Mercader`.

## Validación en cliente real (`1618×947`, `0` errores/fatal/TurboJPEG, `1636/1636` texturas mipmapped, `73.4 fps`)

- **`01_plaza_npcs_hq_v4.png`:** `test1Dl` (`Eternal Oath +13`) junto a `Bram el Herrero` (`118, 112`) en la plaza de `Valle de las Quests`.
- **`02_boss_y_monstruos_valle_v4.png`:** `testgmDk` en combate contra el boss **`Sibila de Piedra del Valle` (`Gorgon`)** en `(232, 222)` con su nueva textura obsidiana/bronce HQ V4 y el banner superior DRIPUS activo (`Mazmorra del Inframundo (nv 250-400): derrota al Soberano del...`).

## Notas honestas (sin redondear)

- `M14` (`SkeletonWarrior`), `M15` (`SkeletonArcher`), `M16` (`EliteSkeleton`) y `M34` (`CursedWizard`) usan `model: "player"` (se renderizan con piezas de armadura de jugador, ya cubiertas parcialmente por el piloto SK).
- El consumo de VRAM subió de `304 MiB` → `853 MiB` al cargar las `153` texturas `1024×1024` nuevas (mantiene `73.4 fps` fluidos).
- Siguiente frente natural: replicar el pipeline HQ V4 de sets/armas/alas a las **6 clases restantes** + **21 kits universales** (`sets-kits-produccion/`) y renombrar los **60 poderes restantes** (`docs/PLAN-PODERES.md`).
