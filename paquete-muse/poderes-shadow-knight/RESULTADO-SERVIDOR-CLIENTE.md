# DRIPUS — Piloto Shadow Knight, frente C: servidor/cliente (viabilidad)

Fecha: 2026-12-18. Alcance cumplido: **solo lectura**. No se arrancó cliente,
servidor ni Postgres; no se modificó BD ni `Data/`. Único producto: este
informe + SQL sin ejecutar en `poderes-shadow-knight/sql/`.

## Veredicto

**Viable para 9 de 10 poderes con la plantilla tal cual; el ultimate (344)
tiene bloqueador de aprendizaje.** Los 10 números existen en servidor
(`SkillNumber.cs`), en el inicializador S6 y en datos del cliente
(`Data/Skills/Skills.json`, 399 skills). El personaje de prueba ya usado en
mapas (`testgmDk`, BladeMaster nivel 400) trae aprendidas 6, una más por el
arma equipada, y faltan 19/23 (de arma, sin arma que las dé equipada) y 344
(excluida de `AddAllSkills` y sin vía maestra verificada).

Honestidad de evidencia: la BD viva **no se pudo consultar** en esta pasada
(Postgres no está corriendo: `pgdata-live/postmaster.pid` dice `stopping`,
sin proceso ni puerto 5432 escuchando, y la orden era no arrancarlo).
Todo lo de BD abajo es código inicializador + esquema EF + scripts previos;
la confirmación contra `pgdata-live` es el paso 1 de la corrida serial
(`sql/00-verificar-solo-lectura.sql`). Si la BD viva difiere del
inicializador (hubo renombrados/podas por SQL), manda la BD viva.

## 1. Los 10 números: existen, clase que califica, comportamiento

Fuentes: `OpenMU/src/Persistence/Initialization/Skills/SkillNumber.cs`,
`.../VersionSeasonSix/SkillsInitializer.cs` (líneas citadas),
`.../CharacterClasses/CharacterClasses.cs`, cliente
`MuMain/out/build/linux-x64-mueditor/src/Release/Data/Skills/Skills.json`
y `MuMain/src/source/Core/Globals/_enum.h`.
Etapas Dripus = DarkKnight (Shadow) → BladeKnight (Warden, quest 150) →
BladeMaster (Sovereign, 380/400). `AllKnights` = las tres.

| N° | Poder Dripus | Plantilla | Califica (servidor) | Tipo / comportamiento | Daño, rango, coste, nivel |
|---:|---|---|---|---|---|
| 23 | Crimson Slash | Slash | AllKnights+Lords+MGs | DirectHit, `movesToTarget+movesTarget`, **skill de arma**, combo BK paso 1 (l.142, 588) | daño 0 (multiplicador de arma), rango 2, maná 10 |
| 19 | Falling Oath | FallingSlash | AllKnights+Lords+MGs+**Fighters** | DirectHit, mueve al objetivo y al objetivo, **skill de arma**, combo paso 1 (l.138, 591) | daño 0, rango 3, maná 9 |
| 22 | Cyclone Guard | Cyclone | AllKnights+Lords+MGs | DirectHit, mueve, **skill de arma**, combo paso 1 (l.141, 589). Ojo: no es área pese al nombre "Guard" | daño 0, rango 2, maná 9 |
| 48 | Swell of the Drop | SwellLife | **AllKnights** | **Buff** `ImplicitParty`, efecto GreaterFortitude (l.57, 168) | rango —, maná 22, AG 24, **nivel 120** |
| 41 | Blood Storm | TwistingSlash | AllKnights+MGs | **AreaSkillAutomaticHits** viento, sin `AddAreaSkillSettings` → golpea 1 vez a todos en rango (`AreaSkillAttackAction.cs:179`), combo paso 2/3 (l.161, 594) | daño 0, rango 2, maná 10, AG 10 |
| 43 | Death Mark | DeathStab | **BladeKnight+BladeMaster** | DirectHit, `ExplicitWithImplicitInRange` rango implícito 1, viento, combo paso 2/3 (l.163) | daño 70, rango 2, maná 12, AG 15, **nivel 160** |
| 42 | Rageful Blow ⚠ | RagefulBlow | **BladeKnight+BladeMaster** | AreaSkillAutomaticHits tierra, 1 golpe a todos en rango, combo paso 2/3 (l.162) | daño 60, rango 3, maná 20, AG 25, **nivel 170** |
| 232 | Sovereign Fall | StrikeofDestruction | **BladeKnight+BladeMaster** | AreaSkillAutomaticHits hielo + efecto Cold 10 s (`SkillsInitializerBase.cs` ApplyElementalModifier), combo paso 2 (l.229) | daño 110, rango 5, maná 24, AG 30, **nivel 100** |
| 44 | Crescent Eclipse | CrescentMoonSlash | **AllKnights** | DirectHit, mueve al objetivo y al objetivo (l.164). Cliente: `AT_SKILL_RUSH = 44` | daño 90, rango 4, maná 15, AG 22, sin nivel |
| 344 | Ruby Judgment | **BloodStorm** | **BladeMaster+DuelMaster** | DirectHit físico en servidor (l.493); cliente: `useType: masterTreeCast`, `delay: 10000`, sin `AT_SKILL_*` propio | daño 25, rango 3, maná 87, AG 29, sin nivel |

Cliente (`Skills.json`, nombres visibles actuales en español de plantilla):
23 Azote, 19 Azote descendente, 22 Ciclón, 48 Aumentar Vida (buff 8),
41 Azote Tornado, 43 Puñalada de la Muerte, 42 Golpe Furioso,
232 Ataque de Destrucción, 44 Azote de Medialuna,
344 "Blood Storm" (solo inglés, `darkKnight: 3`, `magicGladiator: 3`).
`MasterSkills.json` trae 344 con `rank: 8, magicIcon: 44`, pero
`MasterSkillTree.json` **no tiene nodo 344** y el inicializador servidor
**no crea `MasterSkillDefinition` para BloodStorm** (solo `CreateSkill`):
no hay vía normal de aprendizaje verificada hoy.

### Desajustes con el diseño por etapas (decisión, no bloqueador técnico)

- **La plantilla no impone la etapa del plan** en 41, 44 (AllKnights, sin
  nivel: disponibles desde Shadow Knight) ni en 232 (BladeKnight nivel 100,
  no solo Sovereign). 43/42 sí calzan con Warden (160/170 tras quest 150) y
  48 con base tardía (120). Si se quiere gating estricto por evolución hay
  que tocar `QualifiedCharacters`/requisitos en BD (SQL aparte, no incluido)
  o aceptar desbloqueo temprano. No forzar sin decisión.
- **19/22/23 son skills de arma**: no se aprenden por orbe; las da el arma
  equipada (ej. 22: Blade, Light Saber, Bone Blade…; 23: Giant Sword,
  Dark Breaker…; 19: hachas/mazas, `Items/Weapons.cs`). El "poder base"
  depende del arma puesta: para el piloto hay que equipar armas que las den
  o aceptar que el video de esos 3 se hace con armas distintas.
- ⚠ **42 "Rageful Blow" es el nombre de plantilla tal cual** y **41 "Blood
  Storm" colisiona con el nombre interno de 344**. Tras renombrar ambos no
  se ve en pantalla, pero 42 necesita nombre propio antes de mostrarse.
- 22 Cyclone Guard no es área ni guardia: es golpe directo que mueve al
  objetivo. Si el diseño quiere círculo defensivo, el número no calza.

## 2. Personaje de prueba

`testgm` / **`testgmDk`** (ya usado en `mapas-8/capturar_arte_final.py` y
`capturar_plaza.py`, login con clave = nombre de cuenta, plantilla local):

- Clase **BladeMaster** (= Sovereign), **nivel 400**, `MasterLevelUpPoints
  = 100`, GM (`TestAccounts/GameMaster.cs` + `Level400.CreateKnight`).
- `AddAllSkills = true`: aprende toda skill que califica, `Number < 300`,
  sin skills de arma ni de evento (`AccountInitializerBase.cs:273`).
  Resultado esperado para los 10: **aprendidas 41, 42, 43, 44, 48, 232**;
  **no aprendidas 19, 22, 23** (arma) **ni 344** (≥300).
- Equipado de plantilla: AA Sword (grupo 0, n°19) + Bone Blade (0, n°22),
  **ambas dan Cyclone (22)** → 22 casteable tal cual. Para 23/19 no consta
  arma en inventario: verificar con `state` (inventario) en la corrida; si
  no hay, opciones: (a) sacar arma del baúl/otro personaje, (b) otorgar
  `SkillEntry` por SQL solo para la prueba (cambia la semántica de arma,
  decisión), (c) grabar 19/23 con otro personaje que tenga el arma.
- Nivel/clase reales en BD viva: el nivel vive en `StatAttribute`, no en
  columna de `data."Character"`; se confirma con `state` en cliente
  (`class_name`, `level`, `skills[]`) y con `sql/00-...` para aprendidas.

## 3. Renombrar en BD local (SQL escrito, NO ejecutado)

En `poderes-shadow-knight/sql/`:

- `00-verificar-solo-lectura.sql` — existencia, clases que califican y
  aprendidas de testgmDk. Correr primero, guardar salida.
- `01-renombrar-shadow-knight.sql` — transacción idempotente: respaldo
  `config."Skill_backup_poderes_sk"` creado una sola vez (conserva el
  original aunque se re-ejecute), freno si no hay exactamente 10 filas
  únicas, `UPDATE config."Skill" SET "Name"='Crimson Slash||es=Crimson
  Slash' …` solo donde difiere, verificación dentro de la transacción.
  `Name` es `LocalizedString` serializado (`Neutro||es=…||@src=…`); se
  escribe sin `@src/@stamp` para que una resincronización desde recursos
  no revierta el nombre propio.
- `02-revertir-renombrado.sql` — restaura desde el respaldo, idempotente.
- `03-opcional-otorgar-344-testgmDk.sql` — aparte y opcional: otorga 344 a
  testgmDk solo para probar casteo, con respaldo de `SkillEntry`.

Condiciones: **servidor detenido** al aplicar (la configuración se carga al
arrancar; renombrar en vivo no se ve y puede pisarse). Y ojo de alcance:
**el nombre visible en barra/ventana/tooltip lo pone el cliente**
(`Data/Skills/Skills.json` `displayName`, hoy en español); el renombrado en
BD solo cubre mensajes del servidor. Sin el frente cliente/datos, en
pantalla seguirá "Azote", "Ciclón", etc.

## 4. Arranque serial exacto (cuando toque, un solo cliente)

Estado al revisar: sin Postgres, sin servidor, sin cliente corriendo;
VM cargada por otros frentes (TripoSR/Blender, load ~3–6, RAM libre ~1,9 GB
de 8 GB). **No arrancar hasta que la coordinación serial libere la VM**;
cliente+servidor+Postgres con esa carga va a ir a tirones y el video no
probará movimiento real.

1. **Postgres** (cluster `pgdata-live`, PG16, dueño `postgres`, socket en
   `pgrun-live`). Comando que quedó registrado en `postmaster.opts`:
   `~/workspace/tools-bin/pginstall/bin/postgres -D ~/workspace/openmu-test/pgdata-live -p 5432 -k ~/workspace/openmu-test/pgrun-live -h 127.0.0.1`
   vía `pg_ctl … start` como usuario `postgres`. Verificar antes
   `pg_ctl status` y que `postgres` puede atravesar `/home/hatch`
   (2770 root:nogroup; en Fase 0 ese fue el bloqueador y el cluster vivía
   fuera de `~`; la corrida del 18-dic 20:17 UTC sí levantó `pgdata-live`,
   así que reproducir ese método, no chmod a ciegas). `pg_hba.conf` local
   está en `trust` solo localhost/socket.
2. **Verificación BD** (solo lectura): `psql -h 127.0.0.1 -U postgres -d openmu -f sql/00-verificar-solo-lectura.sql`.
   Si se renombra: aplicar `01-…` ahora, con servidor aún detenido.
3. **Servidor OpenMU** (imagen extraída, como en `FASE0-RESULTADO.md`):
   cwd `~/workspace/openmu-test/rootfs-openmu/app`,
   `RESOLVE_IP=loopback DB_HOST=127.0.0.1 DB_ADMIN_USER=postgres DB_ADMIN_PW=<clave local registrada en FASE0> ASPNETCORE_URLS=http://127.0.0.1:8080 ~/workspace/openmu-test/tools/dotnet/dotnet MUnique.OpenMU.Startup.dll -autostart`
   con log a archivo del frente. Verificar: panel `127.0.0.1:8080` HTTP 200,
   puertos 44405/44406, 45901–45906, 45980 (patrón de
   `mapas-8/servidor-arte.log`, arranque ~16 s). `RESOLVE_IP=loopback` es
   clave; sin eso el cliente se desconecta tras elegir servidor.
4. **Cliente** (patrón probado `mapas-8/capturar_un_mapa.sh`): cwd
   `MuMain/out/build/linux-x64-mueditor/src/Release` (binario `Main` 52 MB,
   preset mueditor = socket de control compilado), `config.ini` ya en
   1280×720, `Locale=es`, tema `dripus`, puerto 44406. Para video hace
   falta DISPLAY fijo (ver §5), no `xvfb-run -a`.
5. **Cierre**: `quit` por socket o `pkill -x Main` (nunca `pkill -f` con el
   patrón en la propia línea), servidor con SIGTERM y verificar puertos
   libres; Postgres se deja o se baja según coordinación, no por defecto.

## 5. Automatizar casteo + grabar video Xvfb

El socket de control ya trae todo (`MuMain/docs/control-socket.md`,
`ControlCommandsWorld.cpp:829`): JSON por línea sobre socket Unix
`MU_CONTROL_SOCKET`, comandos `login`, `select-char`, `state` (incluye
`skills[]`, clase, nivel, `safe_zone`), `teleport` (GM), `nearby`,
`skill` (`{"cmd":"skill","skill":41}` o con `"target":{"monster":N}` /
id de `nearby`), `events` (`hit` con daño), `screenshot`. Errores útiles:
`no_such_skill` (no la tiene), `skill_refused`, `insufficient_mana`,
`not_allowed` (zona segura). `xdotool` ya no está instalado: no hace falta.

Guion de corrida (adaptar de `mapas-8/capturar_arte_final.py`, que ya hace
login `testgm` → `select-char testgmDk` → teleport → screenshot):

```bash
# DISPLAY fijo para poder grabar; un solo cliente
Xvfb :97 -screen 0 1280x720x24 &
cd ~/workspace/openmu-test/MuMain/out/build/linux-x64-mueditor/src/Release
MU_CONTROL_SOCKET=/tmp/dripus-poderes.sock DISPLAY=:97 ./Main > cliente-poderes.log 2>&1 &
# esperar a que exista /tmp/dripus-poderes.sock (bucle 60x2s como capturar_un_mapa.sh)
ffmpeg -y -f x11grab -video_size 1280x720 -framerate 25 -i :97 \
  -c:v libx264 -pix_fmt yuv420p -preset veryfast poderes-shadow-knight.mp4 &
```

```python
# casteo: mismo cmd() de capturar_arte_final.py, SOCK=/tmp/dripus-poderes.sock
cmd({"cmd":"login","account":"testgm","password":"<clave-cuenta-plantilla-openmu>"})
cmd({"cmd":"select-char","name":"testgmDk"})   # esperar scene=world con state
st = cmd({"cmd":"state"})                      # verificar skills, nivel, safe_zone
# ir a zona con monstruos fuera de zona segura (teleport GM, mapa/coords de
# capturar_arte_final.py; confirmar con nearby que hay monstruos vivos)
cmd({"cmd":"teleport","x":128,"y":140,"map":2})
for n in (23,19,22,48,41,43,42,232,44,344):
    if n in (48,41,42,232):        # buff/área: sin target, donde está parado
        r = cmd({"cmd":"skill","skill":n})
    else:                          # directo: target de nearby
        r = cmd({"cmd":"skill","skill":n,"target":{"monster":<nro cercano>}})
    print(n, r)                    # ok / no_such_skill / skill_refused
    time.sleep(4)                  # animación+efecto; 344 tiene delay 10 s
print(cmd({"cmd":"events"}))       # hits con daño = prueba de impacto
```

Notas de grabación: `ffmpeg`+`libx264`+`Xvfb` están instalados (verificado
con `which`); grabar a 25 fps calza con el timing del cliente. Detener
ffmpeg con `q`/SIGINT para cerrar el mp4 bien. Validar el video imagen por
imagen antes de mostrarlo (regla del proyecto): casteo completo, efecto,
daño en pantalla; una captura fija no prueba el poder. Si la VM sigue
cargada por TripoSR/Blender, el framerate cae y el video no sirve como
prueba: esperar turno serial real.

## 6. Bloqueadores y decisiones pendientes

1. **344 sin vía de aprendizaje** (sin `MasterSkillDefinition` servidor,
   sin nodo en árbol cliente, excluida de `AddAllSkills`). Para el video:
   SQL opcional 03 y probar; si el cliente rechaza (`masterTreeCast`), el
   arreglo es de árbol/datos, no de BD. Para el diseño final: definir
   desbloqueo ultimate (evolución final + maestro) como trabajo aparte.
2. **19/23 dependen del arma equipada** y testgmDk solo trae armas de
   Cyclone. Verificar inventario en `state`; decidir vía (arma de baúl /
   otorgar por SQL / otro personaje).
3. **Gating por etapa no impuesto** en 41/44/232 (ver §1). Decisión a/b:
   aceptar desbloqueo temprano o ajustar clases/nivel en BD.
4. **Nombre 42** idéntico a plantilla; **41** colisiona con nombre interno
   de 344. Renombrar 42 antes de mostrar.
5. **Nombre visible = cliente**, no BD: sin tocar `Skills.json`
   (displayName/icono) el piloto se verá con nombres en español de
   plantilla aunque el servidor ya diga Crimson Slash.
6. **BD viva sin verificar** en esta pasada (Postgres detenido por orden):
   la primera acción de la corrida es `sql/00-…`; si difiere del
   inicializador, este informe se corrige con esa salida.
7. **Coordinación serial**: VM con TripoSR/Blender corriendo y ~1,9 GB
   libres al revisar; cliente+servidor+video exigen turno exclusivo.
   Postgres como usuario `postgres` atravesando `/home/hatch` ya fue
   bloqueador en Fase 0: confirmar método de la corrida 20:17 UTC.
