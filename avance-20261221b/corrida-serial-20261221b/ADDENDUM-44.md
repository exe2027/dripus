# Addendum 44 — Crescent Eclipse castea (montado y a pie)
Corrida serial cliente único (flock `/tmp/dripus-client.lock`), credencial
temporal solo en entorno del proceso. Evidencia en `addendum44/`
(capturas, `resultados44-casteo.json`, logs, `corrida44.py`).

## Causa raíz (corrección al diagnóstico 21b)
La rama aprendida de `SkillWarrior` **ya incluía** `AT_SKILL_RUSH` (44) de
la plantilla, y el parche 21b ya la había metido al gate de montura. El
gate que faltaba era otro, anterior a ambos: `IsCanBCSkill()` en
`ZzzInterface.cpp` trataba 44/45/46/57/73/74/Occupy como skills solo de
Battle Castle. Fuera de Battle Castle eso hacía fallar
`CheckSkillUseCondition` → `CanExecuteSkill` → `ExecuteSkill` devolvía 0
→ `skill_refused not_ready ×11`; además `SendRequestMagic` ni enviaba y
la lista de skills la pintaba gris. Ningún ítem BD otorga 44 porque no es
skill de arma: es poder base aprendido (servidor: `CrescentMoonSlash=44`,
físico, rango 4, mana 22, AG 15, movesToTarget).

## Parche (2 archivos, +9/−2, mismo patrón 21b)
- `src/source/Engine/Object/ZzzInterface.cpp`: 44 sale de la lista
  Battle Castle de `IsCanBCSkill` (45/46/57/73/74/Occupy quedan solo BC).
- `src/source/UI/HUD/Skills/SkillTooltipModel.cpp`: `AT_SKILL_RUSH` sale
  de `IsCastleSiegeOnlySkill` (el tooltip decía «Sólo en Castle Siege»).
Compilación Release: 2 TU con el comando exacto de ninja
(`build-Release.ninja -t commands`), rearchivo de `libMuClient.a` y
enlace de Main con la línea de ninja (sin reconfigurar CMake).
Main `9395eaa5…` → `8ac1f2d5…` (casteo) → `1e997bbb…` (+tooltip),
instalado en cliente-run (respaldo `Main-previo-add44`).

## Validación en cliente (1280×720, Esqueleto en campo de Capital)
- **Montado (Fenrir)**: `skill 44` ok, objetivo muerto (alive=false,
  hp 0%), daño **2235** visible en `10-montado-casteo-044-a.png`, icono
  luna creciente seleccionado en HUD.
- **A pie**: `skill 44` ok a 2,24 tiles, objetivo muerto (alive=false,
  hp 0%) en `10-apie-casteo-044-a/b.png` (número de daño no quedó en
  foto; en b se ven «Miss» del monstruo). Mana/AG ya regenerados al
  medir (420/285 montado, 220/285 a pie); costo no medido por separado.
  Hits dealt por socket siguen sin llegar (solo eventos scene), igual
  que en 21b: la evidencia de daño es visual + objetivo muerto.
- **Skill list EN**: grilla abierta (`15-skill-list-abierta.png`) y
  tooltips EN verificados en foto: Falling Oath, Crimson Slash, Death
  Mark, Wrath of the Oath, **Crescent Eclipse** (daño 623~797, rango 4,
  maná 22, AG 15), Swell of the Drop, Sovereign Fall. Tras el segundo
  parche el tooltip de Crescent ya no trae «Sólo en Castle Siege»
  (`17-crescent-tooltip-sin-castle.png`; antes en
  `16-crescent-antes-tooltip-castle.png`). Nota: el click que abre la
  grilla es el icono de skill actual en ~(865,655); a (925,665) no abre.
- **Herrero zoom cerca** (`12-herrero-cerca-*-recorte.png`, 1–2 tiles +
  recorte ×3): sigue figura oscura moteada, rostro apenas insinuado,
  sin manos/pantalón/botas legibles. No nivel mockup; sin cambio vs 21b.

## Estado seguro restaurado
Cliente y servidor OpenMU de esta corrida detenidos, Postgres detenido.
Hash original = respaldo (t), ítems distintos 0, posición 150,215,
nombres Skills/Monsters restaurados (sha iguales) tras cada fase.
Quedan a propósito: Main con parche 44 instalado en cliente-run y
respaldos BD `*_backup_add44`. Sin secretos registrados; Data ajena no
subida.
