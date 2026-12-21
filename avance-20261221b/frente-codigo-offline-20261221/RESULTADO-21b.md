# DRIPUS frente código offline 21b (sin correr cliente)
Parche aplicado en fuente MuMain local: `parche-21b-codigo.patch`
(7 archivos, +119/−10) + tema dripus rcss (untracked, propio) +
`scripts/nombres_dripus_overlay.py`. Tests: `tests/test_parche21b.py`
TODO PASA (25/25). Compilación: 6 objetos tocados Release ninja OK
(SkillCast, SkillExecution, CSItemOption, ControlCommandsWorld, Chat,
SlideTicker). Sin secretos, sin Data Webzen subida.

## 1) Casteo 19/23/22/44/344 — causa raíz (no era Automation ni rango)
Automation::CastSkill sí llegaba en rango; `ExecuteSkill` devolvía 0 y
eso se mapeaba a NotReady en loop hasta el deadline de 15 s:
- **19/22/23** (Falling Slash/Cyclone/Slash): skills de arma de plantilla.
  `SkillWarrior` solo los casteaba si el arma equipada los traía como
  `Special`; otorgarlos aprendidos en BD no bastaba. Ídem
  `IsNonWeaponSkillOrIsSkillEquipped` (lista de skills).
- **44** (Rush) y los anteriores **montado**: el gate de montura en
  `ExecuteSkill` no los incluía → `SkillWarrior` ni se llamaba. Los que
  pasaban el 20-dic eran untargeted (AttackKnight directo) o 43
  Deathstab, que sí estaba en la lista de montura.
- **344**: sin enum ni ruta de casteo en el cliente (hueco 339–346);
  `AttackKnight` caía en default y `SkillSuccess` quedaba false.
Arreglo mínimo propio:
- `_enum.h`: `AT_SKILL_RUBY_JUDGMENT = 344`.
- `SkillCast.cpp`: 19/20/21/22/23 (+STR/MG) y 344 entran a la rama
  aprendida de `SkillWarrior` (mana/AG/delay/CheckAttack/CastWarriorSkill);
  `UseSkillWarrior` 344 → `PLAYER_ATTACK_RUSH` (el default calculaba
  acción `SWORD1 + 344 − 19`, overflow).
- `SkillExecution.cpp`: gate montura incluye esos + Rush + 344.
- `CSItemOption.cpp`: aprendido cuenta como equipado.
- `ControlCommandsWorld.cpp` SkillAct: fail-fast tras 12 NotReady
  seguidos (~3 s) con `last_result`/`approaching`/`busy`/`not_ready`
  en el progreso, en vez de timeout ciego de 15 s.
Nota diseño: esto hace casteables los poderes base aprendidos también
en manual/helper (decisión Dripus ya tomada: poderes base por clase);
una skill solo-de-arma sigue apareciendo solo con el arma equipada.

## 2) Ticker / nombres / globo / HUD
- **Ticker**: los tips vivían en el BMD binario `Data/Local/<lang>/Slide_<lang>.bmd`
  (tienda X, Elveland/Serebis), no en BD ni resx. `SlideTicker.cpp` ahora
  rota 5 tips Dripus propios en fuente y descarta los textos del BMD
  (solo toma delay/velocidad); sin BMD ya no es error fatal.
- **Nombres skill/NPC**: `scripts/nombres_dripus_overlay.py <dir-Data>`
  idempotente con respaldo: 19 Falling Oath, 22 Cyclone Guard,
  23 Crimson Slash, 41 Blood Storm, 42 Wrath of the Oath, 43 Death Mark,
  44 Crescent Eclipse, 48 Swell of the Drop, 232 Sovereign Fall,
  344 Ruby Judgment (ya no duplica 41); NPC 241
  "Lorence Capitán Guardia Real" → "Captain of the Ruby Guard".
  Aplicar sobre el Data/overlay local de la corrida, no subir a GitHub.
- **Globo chat/NPC recortado**: `Chat.cpp` clampaba contra
  WindowWidth/WindowHeight físicos (1280×720) con coordenadas en
  referencia 640×480 → el clamp derecho/inferior nunca gatillaba.
  Ahora clamp a REFERENCE_WIDTH/HEIGHT con margen 8.
- **HUD/chat** (tema dripus, rcss propio): `#hud_layout` bottom 0→8dp,
  chat_log/chat_input left 0→12dp y bottom +8dp, orbes con brillo
  superior/anillo interior y borde de luz en el relleno (menos planos).

## Qué validar en cliente (corrida serial, otro frente)
1. Recompilar cliente completo e instalar; aplicar
   `nombres_dripus_overlay.py` al Data local antes de arrancar.
2. Casteo 19/23/22/44/344 montado y a pie, objetivo a rango−1:
   esperar `cast` + hits dealt; si falla, el error trae
   last_result/counts (ya no timeout ciego). Ojo 344: mana 87, AG 29,
   delay 10 s en cliente.
3. Ticker: solo tips Dripus en español, sin tienda X/Elveland/Serebis.
4. Skill list/tooltips: nombres EN Dripus, 344 = Ruby Judgment.
5. Globo NPC 241 cerca de borde izquierdo/abajo: nombre completo
   "Captain of the Ruby Guard" dentro de pantalla; globo chat propio
   no tapado por el nombre.
6. HUD 1280×720 y ventana real: barra inferior completa (sin recorte,
   se ve el dígito EXP), chat con margen izquierdo, orbes con volumen.
Sin validar en cliente no se afirma "listo": offline solo prueba
fuente compilada + tests + overlay idempotente.
