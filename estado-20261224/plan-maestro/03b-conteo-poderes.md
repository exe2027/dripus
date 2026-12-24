# Conteo de poderes Dripus — 2026-12-24

Respuesta corta: **en la plantilla existen 387 poderes definidos en el
servidor; el diseño Dripus usa 70 principales (10 por clase × 7 clases)
más el árbol maestro; casteados y verificados en cliente real hoy hay 5
distintos.** El resto de la plantilla es jugable en potencia pero no está
verificado uno por uno ni renombrado todo a identidad Dripus.

## Definidos en plantilla (servidor OpenMU)

- **387 poderes** creados en
  `OpenMU/src/Persistence/Initialization/VersionSeasonSix/SkillsInitializer.cs`
  (387 llamadas `CreateSkill(SkillNumber.X)` únicas; el enum
  `Skills/SkillNumber.cs` declara 389 nombres, números hasta 617).
- Por tipo (`SkillType`): DirectHit 151, PassiveBoost 157 (árbol maestro,
  no se castean: son mejoras pasivas), AreaSkillAutomaticHits 37,
  AreaSkillExplicitTarget 10, Buff 17, SummonMonster 7, Regeneration 2,
  Other 6.
- Activos casteables en potencia: 387 − 157 pasivos − 6 Other = **224**.
- Normales (número <300): 116; maestros (≥300): 271, de los cuales 157
  pasivos y 114 activos de árbol maestro.

## Cliente MuMain

- `MuMain/src/bin/Data/Skills/Skills.json`: **399 entradas** (110 normales
  <300 + 289 maestras ≥300), 393 con requisito de clase.
- Por clase plantilla (normales + maestras): Magic Gladiator 39+75,
  Dark Wizard 32+73, Dark Lord 28+75, Fairy Elf 27+74, Summoner 26+67,
  Dark Knight 24+73, Rage Fighter 13+66.
- Animación/efecto: 271 constantes `AT_SKILL_*` en
  `MuMain/src/source/Core/Globals/_enum.h` (268 números únicos) y 68
  acciones `PLAYER_*SKILL*` de casteo. No todo poder definido tiene
  constante propia; algunos reutilizan familia.
- Árbol maestro cliente: `MasterSkills.json` 289, `MasterSkillTree.json`
  293 nodos, `MasterSkillTooltips.json` 299.

## Base de datos viva (clases finales Dripus)

- `bd-skills-por-clase-final.txt` (este frente, BD viva): **276 poderes
  únicos** calificados para las 7 clases finales, 491 filas clase×poder:
  Frost Duelist 82, Archmage 76, Wolf Emperor 71, Blade Sovereign 69,
  Elf Queen 69, Void Witch 66, Fist Tyrant 58. De los 276, 103 normales
  y 173 maestros.

## Diseño Dripus (catálogo)

- **70 poderes principales: 10 por clase** (Shadow Knight, Dark Sage, Elf
  Huntress, Ice Knight, Viking, Orc Brute, Witch), ultimate solo tras
  evolución final, más árbol maestro aparte. Aprobado 18-dic-2026 en
  `PLAN-PODERES.md`; catálogo con nombre, animación `PLAYER_*` y efecto en
  `PODERES.md` / `poderes.json` de esta carpeta (70 filas verificadas).
- Es catálogo sobre números de plantilla reales, no 70 poderes nuevos de
  motor: cada uno reutiliza lógica/animación existente.

## Jugables verificados en cliente real

- **5 poderes distintos casteados y verificados**: 19 Falling Oath, 23
  Crimson Slash, 22 Cyclone Guard, 44 Crescent Eclipse y 344 Ruby
  Judgment, 10/10 a pie y montado
  (`casteo-npc-hud-20261221/RESULTADO.md`); 19/22/23/44 además en el video
  leveleando del 23-dic con respuesta ok del servidor
  (`video-leveleo-20261223/RESULTADO.md`).
- Los demás activos de plantilla no tienen verificación individual en
  cliente: no se afirma que los 224 casteen bien hasta probarlos.
