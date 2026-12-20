# Reset Dripus: conserva evolución/lore, re-aprende poderes — parche propuesto

## Estado verificado en código (2026-12-20)
`OpenMU/src/GameLogic/Resets/ResetCharacterAction.cs`:
- **Conserva evolución**: no toca `SelectedCharacter.CharacterClass`. ✔ diseño
- **Conserva lore/quests**: no toca estado de quests. ✔ diseño
- **NO re-aprende**: no toca `Character.LearnedSkills`; tras reset a nivel 1
  el personaje conserva todos los poderes aprendidos (incluido ultimate).
  ✘ contra diseño aprobado 18-dic («re-aprende poderes por nivel/quest»).
- Probado en vivo 18-dic solo nivel/exp/puntos/oro (`REGLAS-JUEGO.md`);
  skills tras reset nunca se verificaron en cliente.

## Parche (sobre el clon OpenMU; el binario vivo es imagen extraída
## rootfs-openmu, hay que compilar servidor desde el clon para aplicarlo)
En `ResetCharacterAction.ResetCharacterAsync`, tras `UpdateStats(...)`:

```csharp
// DRIPUS: nueva vida — conserva clase/evolución y quests (lore),
// pero los poderes se re-aprenden por nivel/quest. Las skills de arma
// vuelven solas al equipar el arma (SkillList.TryAddItemSkill).
this._player.SelectedCharacter.LearnedSkills.Clear();
```

Notas:
- `LearnedSkills` es `ICollection<SkillEntry>` (Character.cs:247); el
  contexto de persistencia borra las filas al guardar (verificar orphan
  removal en el mapeo EF antes de compilar; si no, borrar vía contexto).
- El ultimate vuelve a exigir evolución final (ya conservada) + nivel 400
  (requisito puesto en frente5 SQL) y re-aprendizaje.
- Árbol maestro: decidir si los puntos maestros se conservan (hoy sí,
  `MasterLevelUpPoints` intacto) — decisión del dueño, no tocada.
- Validación pendiente: compilar servidor, reset en cliente con personaje
  nivel 400 con skills, verificar `state.skills` vacío salvo arma, clase
  intacta, y re-aprender un poder por orbe/quest.
