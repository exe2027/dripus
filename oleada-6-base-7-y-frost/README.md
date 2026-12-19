# Oleada 6 — 7 clases BASE a pie + `Frost Duelist` + Skill 344 `Ruby Judgment`

Rama: `gemini/oleada-6-base-7-y-frost` (sobre `origin/main`, sin tocar `main`).

## Cambios aplicados y verificados en cliente real (`MuMain/Main.exe`, `37,152,256 B`, `0` errores/fatal/TurboJPEG)

1. **Etiqueta `Frost Duelist`:**
   - `"Dual Master"` → `"Frost Duelist"` actualizado en `tools/loc-overlay-dripus/Game.es.resx` y `tools/loc-overlay-dripus/Game.en.resx`.
   - `Main.exe` recompilado y verificado en `testgm`: `testgmMg` ahora muestra **`Frost Duelist 400`** (las 5 evoluciones GM con nombres oficiales DRIPUS: `Blade Sovereign 400`, `Archmage 400`, `Elf Queen 400`, `Wolf Emperor 400`, `Frost Duelist 400`).
2. **3 clases BASE a pie en `testunlock`:**
   - Creados `baseIce` (`Ice Knight`, 12), `baseWitch` (`Witch`, 20) y `baseOrc` (`Orc Brute`, 24) nivel 1, sin alas, sin montura y sin equipo GM, en `Valle de las Quests`.
   - Captura verificada: `out/01_seleccion_testunlock_base3.png` — las 3 clases con sus nuevas texturas HQ V4 (`2048×2048 MUX\x02`), piernas, botas/pies y manos claramente visibles, sin objetos pegados.
   - Hoja conjunta de las **7 clases BASE a pie**: `out/hoja_7_clases_base_a_pie.png` (`test0` + `testunlock`).
3. **Skill `344` (`Ruby Judgment`) en BD local (`dripus-db`):**
   - Insertada `config."Skill"` `Number=344` (`Ruby Judgment||es=Ruby Judgment`), ahora **10/10** skills del piloto Shadow Knight presentes en BD.
   - Vinculada en `config."SkillCharacterClass"` a `Blade Sovereign` (`7`) y `Frost Duelist` (`13`).
   - Otorgada a `testgmDk` (respaldo en `data."SkillEntry_backup_poderes_sk"`).
   - `dripus-openmu` reiniciado.

## Pendientes honestos (sin redondear)

- Los **10 sonidos `SOUND_DRIPUS_SK_*`** requieren declararse en `DSPlaySound.h` (enum C++) y engancharse al casteo en C++ (`ZzzCharacter.cpp`) para reproducirse por poder; hoy `SoundFiles.json` se mantiene limpio con los 391 IDs existentes.
- Siguiente frente natural: prueba en vivo de casteo de los 10 poderes SK con `testgmDk` y piloto de sets/armas/alas equipables por capa (o replicar modelos/texturas de los 55 monstruos).
