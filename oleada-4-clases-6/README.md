# Oleada 4 — 6 clases restantes HQ V4 (2048×2048 MUX\x02) + Etiquetas + Poderes SK + Población 8 mapas

Rama: `gemini/oleada-4-clases-6-y-poblacion` (sobre `origin/main`, sin tocar `main`).

## Cambios aplicados

### 1. Replicación HQ V4 (2048×2048 `MUX\x02`) a las 6 clases restantes (`generar_6_clases_v4.py`)
Respaldo de originales en `tools/backup_hq_skins/` (local, fuera de git). Todos los atlas pasan de `256×256` a `2048×2048 MUX\x02` anti-aliased (sin ruido de 1px / cero pixel art), respetando rostro/ojos/pelo/manos/pantalón/botas:
- **Dark Sage** (`skin_hq_class01.OZJ`, 575 KB): índigo/violeta oscuro + oro.
- **Elf Huntress** (`skin_hq_class03.OZJ`, 808 KB): verde esmeralda/bosque + oro/cuero.
- **Ice Knight** (`skin_hq_class04.OZJ`, 592 KB): azul escarcha/acero + plata fría.
- **Viking** (`skin_hq_class05.OZJ`, 640 KB): cuero oscuro/bronce + pelo rubio envejecido.
- **Witch** (`Skinclass106.OZJ`, 670 KB): burdeo/púrpura oscuro + plata pálida.
- **Orc Brute** (`LevelClass107.OZJ`, 624 KB): piel verde oliva orco + cuero/hierro rojizo.

### 2. Etiquetas oficiales DRIPUS de clases y evoluciones (`loc-overlay-dripus/` + BD `config."CharacterClass"`)
- Actualizadas **16 etiquetas** en `Game.es.resx` y **16 etiquetas** en `Game.en.resx` (`0` restantes de `Lorencia`, `MU Online`, `Zen`).
- Actualizadas **18 filas** en `config."CharacterClass"` (con respaldo `config."CharacterClass_backup_dripus"`).

### 3. Piloto poderes Shadow Knight (`paquete-muse/poderes-shadow-knight/scripts/instalar.py --apply`)
- Aplicado sobre `MuMain/Data/` (respaldo en `MuMain/Data/_respaldo-dripus-sk/20261219-041643/`):
  - `Skills.json` (nombres + iconos), `MasterSkillTooltips.json` (344 Ruby Judgment).
  - 6 atlas OZJ (`skill1`, `skill2`, `master`, lit+grey).
  - 9 familias de efectos PNG+OZJ en `Data/Effect/`.
  - 10 sonidos `dripus_sk_*.wav` en `Data/Sound/` + 10 IDs en `SoundFiles.json`.
- Renombradas en BD (`config."Skill"`) las **9 skills existentes** (`19, 22, 23, 41, 42, 43, 44, 48, 232`) con respaldo `config."Skill_backup_poderes_sk"`.
  - **Nota honesta:** el número `344` (`BloodStorm` / `Ruby Judgment`) no existe en `config."Skill"` de esta BD (solo existen 9 de los 10 números).

### 4. Población v2 de los 8 mapas (`monstruos-mapas-poblacion/aplicar-poblacion.sql`)
- Aplicado en una transacción sobre `dripus-db` (con respaldo `config."MonsterSpawnArea_backup_poblacion_20261218"` de las 5,228 filas previas):
  - **886 spawns de monstruos + 38 NPC = 924 entidades** en **113 áreas** entre los 8 mapas (`0, 1, 2, 7, 8, 10, 33, 38`).
  - `dripus-openmu` reiniciado para cargar los nuevos spawns, nombres de clases y skills.
