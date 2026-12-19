# Oleada 10 — Replicación HQ V4 de ítems y poderes a las 6 clases restantes

Rama: `gemini/oleada-10-6-clases-y-poderes` (sobre `origin/main`, sin tocar `main`).

## Cambios aplicados

### 1. 50 poderes restantes renombrados (`Skills.json` + `dripus-db`)
- Aplicados los nombres oficiales de `docs/ARQUITECTURA-LORE-Y-PODERES.md` para `Dark Sage`, `Elf Huntress`, `Ice Knight`, `Viking`, `Orc Brute` y `Witch` en `MuMain/Data/Skills/Skills.json` (`50/50`) y en `config."Skill"` (`renombrar_poderes_6_clases.sql`, con respaldo `config."Skill_backup_6_clases"`).

### 2. Replicación HQ V4 de sets, armas, escudos y alas para las 6 clases (`generar_6_clases_items_hq.py`)
- Respaldo de originales en `tools/backup_6clases_items/` y `tools/backup_6clases_jsons/` (sin tocar las 139 texturas del piloto Shadow Knight).
- **490 texturas únicas repintadas en HQ V4** (`1024×1024 MUX\x02` en `.OZJ` y `.OZT` con alfa intacto) usando las paletas multicolor de `sets-kits-produccion/`:
  - **Dark Sage:** `79` sets + `28` armas + `5` alas (`112` tex).
  - **Elf Huntress:** `90` sets + `36` armas + `4` alas (`130` tex).
  - **Ice Knight:** `36` sets + `14` armas + `4` escudos + `2` alas (`56` tex).
  - **Viking:** `46` sets + `31` armas + `2` escudos + `4` alas (`83` tex).
  - **Witch:** `60` sets + `17` armas + `7` alas (`84` tex).
  - **Orc Brute:** `17` sets + `5` armas + `3` alas (`25` tex).
- **354 ítems renombrados** en `MuMain/Data/Items/Group*.json` y aplicados en `config."ItemDefinition"` (`aplicar_items_6_clases.sql`, con respaldo `ItemDefinition_backup_6_clases`).
- `dripus-openmu` reiniciado.

## Validación en cliente real (`1618×947`, `0` errores/fatal/TurboJPEG)

- **`01_seleccion_test400_sets_v4.png` (`test400`):** `Blade Sovereign 400`, `Archmage 400`, `Elf Queen 400`, `Wolf Emperor 400` y `Frost Duelist 400` con sets/armas/alas HQ V4.
- **`02_seleccion_testgm2_sets_v4.png` (`testgm2`):** `Void Witch 400` y `Fist Tyrant 400` con sets/armas/alas HQ V4.
- Hoja comparativa de texturas: `out/hoja_6_clases_sets_v4.png`.
