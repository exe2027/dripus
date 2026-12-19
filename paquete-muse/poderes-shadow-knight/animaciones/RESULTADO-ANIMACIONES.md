# Dripus piloto Shadow Knight — Frente B: animaciones de casteo

Fecha: 18-dic-2026. Alcance: solo esta carpeta. No se modificó cliente,
Data, BD ni `piloto-dk`. Los clips **no están integrados** en el cliente
todavía: falta mapearlos en `ModelFiles.json` (acción → clip) y validarlos
en cliente real con video, según el plan de poderes.

## Qué se inspeccionó

- `PLAN-PODERES.md` y `ARQUITECTURA-LORE-Y-PODERES.md` §4.1: los 10 poderes
  del Shadow Knight con su número interno de plantilla.
- `hibrido-local/glb-v11/`: 4 GLB (cuerpo, set, alas, arma) sobre el rig
  `rig_dripus` de 14 huesos, clips `idle/walk/attack/die`.
- `assets-medieval-v2-capas/cuerpos/glb/caballero_oscuro_cuerpo.glb`: mismo
  rig de 14 huesos, mismos 4 clips.
- `fase3-capas/overlay/Data/Player/caballero_oscuro_cuerpo.glb`: el que usa
  el cliente hoy. Trae doble esqueleto: andamiaje `Bip01` (57 nodos, sin
  pesos de malla ni animación) + rig real `dripus_*` (14 huesos) con los
  4 clips base. `ModelFiles.json` mapea las 290 acciones `PLAYER_*` a solo
  `idle` (100), `attack` (134), `walk` (54) y `die` (2).
- Pesos verificados por vértice: el arma-ítem
  (`Item/caballero_oscuro_arma_base.glb`) pesa 100% a `dripus_forearm.L` y
  el escudo a `dripus_forearm.R`. Por eso los clips mueven la mano izquierda
  y **no llevan arma ni alas en la malla**.

## Qué se produjo

- `shadow_knight_casts.glb` (2.279.152 bytes): cuerpo DK del overlay fase3
  (6 mallas, 6 materiales, esqueleto completo de 71 joints con andamiaje
  Bip01 intacto) con **14 clips**: los 4 base + 10 de casteo nuevos.
- `shadow_knight_casts.blend`: fuente editable en Blender 4.2.3 portable.
- `scripts/crear_clips.py`: autoría reproducible (importa el cuerpo, crea
  los clips, exporta). `scripts/render_hoja.py`: reimporta el GLB
  exportado y renderiza la hoja.
- `hoja-poses.png` + `renders/` (30 PNG): 3 poses por clip (22/52/82% del
  clip), Cycles CPU. El arma visible en los renders es el ítem real
  importado solo para renderizar, con la misma acción aplicada a su
  armature; no forma parte del GLB de clips.

Convenciones del rig medidas en Blender (frente = −Y, arma en +X): brazo
ax0<0 sube al frente; `upperarm.L` ax2<0 / `upperarm.R` ax2>0 abren
lateral; torso ax0>0 inclina al frente, ax1>0 gira el lado L atrás; muslo
ax0<0 pierna al frente; canilla ax0>0 dobla la rodilla; location del root
= (lateral, arriba, frente). Todos los clips parten y terminan en la misma
pose de guardia para encadenar con idle/attack.

## Mapeo poder → clip → acción PLAYER_* probable

Acciones verificadas en `MuMain/src/source/Core/Globals/_enum.h` (ordinal
desde `PLAYER_SET`=0) y en el código de casteo. Las skills 19–23 caen en la
fórmula `PLAYER_ATTACK_SKILL_SWORD1 + skill − AT_SKILL_FALLING_SLASH`
(`SkillCast.cpp:353`).

| Poder | N° | Familia | Clip | Dur. | Acción PLAYER_* probable | Evidencia |
|---|---:|---|---|---:|---|---|
| Crimson Slash | 23 | tajo | `cast_crimson_slash` | 1,04 s | `PLAYER_ATTACK_SKILL_SWORD5` (64) | fórmula `SkillCast.cpp:353` |
| Falling Oath | 19 | caída | `cast_falling_oath` | 1,29 s | `PLAYER_ATTACK_SKILL_SWORD1` (60) | fórmula `SkillCast.cpp:353` |
| Cyclone Guard | 22 | giro área | `cast_cyclone_guard` | 1,54 s | `PLAYER_ATTACK_SKILL_SWORD4` (63) | fórmula `SkillCast.cpp:353` |
| Swell of the Drop | 48 | buff | `cast_swell_of_the_drop` | 1,54 s | `PLAYER_SKILL_VITALITY` (67) | `ClassAttack.cpp:1012` |
| Blood Storm | 41 | tormenta giro | `cast_blood_storm` | 1,54 s | `PLAYER_ATTACK_SKILL_WHEEL` (65) | `SkillCast.cpp:321` |
| Death Mark | 43 | estocada | `cast_death_mark` | 1,04 s | `PLAYER_ATTACK_DEATHSTAB` (71) | `SkillCast.cpp:313` |
| Rageful Blow | 42 | golpe pesado | `cast_rageful_blow` | 1,29 s | `PLAYER_ATTACK_SKILL_FURY_STRIKE` (66) | `ClassAttack.cpp:1034` |
| Sovereign Fall | 232 | sentencia | `cast_sovereign_fall` | 1,54 s | `PLAYER_SKILL_BLOW_OF_DESTRUCTION` (176) | `ClassAttack.cpp:1059` |
| Crescent Eclipse | 44 | eclipse | `cast_crescent_eclipse` | 1,29 s | `PLAYER_ATTACK_RUSH` (137) | `SkillCast.cpp:343`; en cliente 44 = `AT_SKILL_RUSH`, en servidor `CrescentMoonSlash = 44` |
| Ruby Judgment | 344* | ultimate | `cast_ruby_judgment` | 2,04 s | **sin verificar**: provisional `PLAYER_SKILL_BLOW_OF_DESTRUCTION` (176) | 344 = `BloodStorm` en `SkillNumber.cs` del servidor, pero el cliente no tiene `AT_SKILL_* = 344`; falta decidir número/acción en producción |

Descripción de cada clip:

- **Tajo**: carga con giro de torso y tajo horizontal cruzando el frente.
- **Caída**: agachada, salto (root +58 u), corte vertical al caer.
- **Giro área**: brazos abiertos horizontales, 1 vuelta completa de root.
- **Buff**: brazos cruzados al pecho y alzada amplia con cabeza arriba.
- **Tormenta giro**: 2 vueltas con el brazo del arma extendido al frente y
  torso inclinado (se diferencia del giro área por velocidad y postura).
- **Estocada**: retroceso del brazo y embestida con zancada (root +19 al frente).
- **Golpe pesado**: alza a dos manos sobre la cabeza y golpe al suelo.
- **Sentencia**: se eleva con el arma en alto, cae y queda de rodilla.
- **Eclipse**: arco horizontal amplio tipo luna, con medio giro de root.
- **Ultimate**: carga agachado con brazos cruzados, se eleva (+48 u) con
  brazos abiertos, gira cayendo y sentencia de rodilla a dos manos.

## Validación hecha

- Parseo GLB por script (JSON del chunk glTF): 14 animaciones con nombre,
  duraciones 1,04–2,04 s, 213 canales por clip, **toda la interpolación
  LINEAR** (2.982 samplers). Esto importa: el loader del cliente
  (`GlbLoader.cpp::ReadChannel`) rechaza interpolación no-LINEAR y escala
  de joint ≠ 1. La primera exportación salió con samplers STEP en canales
  constantes y habría sido rechazada; se corrigió con
  `export_bake_animation=True` + `export_optimize_animation_size=False`.
- Reimportación del GLB en Blender: las 14 acciones vuelven (el importador
  les sufija `_dripus_skin`; en el archivo los nombres son los de la tabla).
- Trayectoria de la mano del arma medida por clip (distancia máxima entre
  poses): 109–185 unidades sobre un personaje de ~177 de alto; ningún clip
  es estático.
- Hoja de poses revisada imagen por imagen: los 10 gestos se leen
  (tajo cruzado, salto, giros con brazos fuera, buff alzado, estocada con
  zancada, golpe al suelo, rodilla de sentencia, arco, ultimate aéreo) y
  el arma-ítem sigue a la mano sin despegarse.
- Poses de reposo del rig idénticas al original (traslaciones de huesos
  `dripus_*` comparadas contra el GLB de fase3).

## Defectos honestos

- **No validado en cliente real.** Sin video en MuMain no se puede afirmar
  que calcen con la velocidad de ataque, el facing ni el daño en pantalla.
  Es el paso siguiente obligado antes de darlos por listos.
- El cuerpo base es el low-poly de cajas actual (torso bloque, pelo lámina,
  ojos rojos, brazos segmentados con huecos en los codos al doblar). Los
  clips heredan ese aspecto; no es arte final.
- Rig de solo 14 huesos: sin hueso de mano/muñeca, sin clavículas, sin
  pies. La orientación de la hoja depende solo del antebrazo; no hay
  contacto de pies con el suelo (los pies patinan en zancada y giros) ni
  IK. Los pesos son rígidos por segmento, así que hombros y cadera se
  quiebran en poses extremas.
- Los giros rotan el root 1–2 vueltas completas; si el cliente además
  orienta al personaje hacia el objetivo, puede verse doble giro o
  desalineación al terminar. Verificar en cliente; si molesta, se reduce a
  giro de torso.
- Caída, sentencia y ultimate mueven el root en vertical (+58/+30/+48 u).
  `PoseExtraJoints` aplica traslación, pero no está probado cómo se ve con
  la cámara y el terreno reales ni si el servidor acepta esa altura visual.
- Buff y golpe pesado: con el torso-caja ancho, los brazos alzados quedan
  parcialmente tapados por cabeza/torso desde algunos ángulos.
- El GLB pesa 2,28 MB porque el bake hornea los 71 joints (incluido el
  andamiaje Bip01 sin uso) en cada clip. Si el tamaño importa, se puede
  podar a los 14 huesos `dripus_*` + andamiaje mínimo, pero eso exige
  probar que el cliente sigue aceptando el modelo.
- Ruby Judgment (344) no tiene acción de cliente verificada; el mapeo a
  176 es provisional y compartiría acción con Sovereign Fall, lo que en
  `ModelFiles.json` obligaría a elegir un solo clip por acción. Hay que
  resolver el número del ultimate antes de integrarlo.
- Los clips base `idle/walk/attack/die` se re-exportaron horneados; su
  contenido no se tocó, pero conviene comparar en cliente contra el GLB de
  fase3 antes de reemplazar cualquier archivo del overlay.
