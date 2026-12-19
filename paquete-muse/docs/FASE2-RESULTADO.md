# Fase 2 — glTF en el cliente: golem integrado, personaje con límite exacto

Fecha: 2026-12-18 (madrugada, hora de Chile). Todo local, nada expuesto a internet.
Servidor OpenMU de Fase 0 intacto; cliente propio en Xvfb :98 con overlay y
control socket, sin tocar el cliente de Fase 1 (:99) ni los datos shipped.

## 1) Golem de piedra: INTEGRADO y verificado en cliente ✅

- Modelo: `assets-medieval/glb/golem_piedra.glb` adaptado a
  `fase2-gltf/overlay/Data/Monster/GolemPiedraDripus.glb` (261.136 B).
- Tabla: `fase2-gltf/overlay/Data/Models/ModelFiles.json` con
  `MODEL_STONE_GOLEM` → ese archivo; acciones BMD 0/1 stop→`idle`,
  2 walk→`walk`, 3/4 attack→`attack`, 5 shock→`idle`, 6 die→`die`.
- Lanzamiento: `MU_DATA_OVERLAY=~/workspace/openmu-test/fase2-gltf/overlay`
  + `MU_CONTROL_SOCKET=/tmp/dripus-fase2.sock` + config propia.
- Log del cliente (MuError.log):
  - `Data overlay .../fase2-gltf/overlay/Data is searched before Data`
  - `Model MODEL_STONE_GOLEM is drawn from .../Monster/GolemPiedraDripus.glb`
  - Sin línea de rechazo (`is not used`).
- En el mundo: login `testgm2`/`testgm2Rf`, teleport a Noria (mapa 3),
  `/createmonster 32 1` junto al personaje. `nearby` confirmó
  monster 32 «Gólem de Piedra». Se vio caminando, atacando al personaje
  (Miss/Miss) y muriendo de un golpe con su clip `die`.
- Evidencia en `fase2-capturas/`:
  - `02-golem-junto-personaje.png` — de espaldas atacando.
  - `03-golem-en-mapa.png` — de frente, núcleo rúnico celeste visible.
  - `golem-en-cliente.mp4` — 12 s, 1024×768, ataque + muerte.
  - `video-fotogramas.png` — 3 fotogramas del video.

### Cómo se adaptó (contrato glTF de MuMain)

El contrato exige que cada hueso del BMD exista como joint con el mismo
nombre y padre. El Stone Golem es `Data/Monster/Monster26.bmd`
(slot `MONSTER_MODEL_STONE_GOLEM`, 31 huesos, 7 acciones, headBone 5).
En vez de deformar nuestra malla a las proporciones del BMD, el conversor
`fase2-gltf/scripts/adapt_glb.py` (genérico, reutilizable para todo el pack):

1. Incluye los 31 huesos BMD exactos bajo `mu_root` Rx(-90), locales =
   acción 0 del BMD, igual que los GLB de test del repo. Esos huesos dan
   head/link bones y checks del juego.
2. Agrega nuestro rig de 14 joints como **joints extra** (el contrato los
   permite appendidos tras los del BMD), colgando de la raíz de la escena:
   el loader aplica `GltfToMu` a esa raíz y nuestro espacio y-up cae en
   espacio MU (x, -z, y). Proporciones y animación propias intactas.
3. Hornea la escala (×100) en vértices y traslaciones; omite canales
   scale; IBM = inversa del mundo rest real.
4. El loader **no lee `baseColorFactor`**: solo textura PNG embebida o
   textura nombrada. Genera PNG de ruido piedra/ruina desde el color de
   cada material y la embebe.
5. Clips propios `idle/walk/attack/die` mapeados por acción en la tabla.

Validación offline (`fase2-gltf/scripts/validar_glb.py`, simulando el
loader): 31/31 huesos BMD presentes, 45 joints totales, bounds MU rest
min [-167, -58, -1] max [167, 43, 274], alto 275 (BMD original ~315),
pies en el suelo, frente hacia -y como MU. 45 mallas ≤ MAX_MESH 50.

Límites honestos: es el pack base low-poly, no arte final (se ve caja de
cerca, textura plana). Escala ×100 lo deja algo más bajo y más ancho que
el golem original; ajustable con `--scale`. El clip shock usa `idle`
(no tenemos reacción). Head/link bones usan la pose BMD, no la malla
extra: efectos anclados a la cabeza pueden quedar desfasados.

## 2) Personaje jugable: NO soportado por esta vía (límite exacto)

El cuerpo del caballero oscuro con ropa
(`assets-medieval-v2-capas/cuerpos/glb/caballero_oscuro_cuerpo.glb`)
**no puede entrar como personaje jugable** con `ModelFiles.json` hoy:

- `docs/glb-models.md` y la tabla son solo de monstruos: `model` debe ser
  un code name `MODEL_MONSTER01 + N`.
- `src/source/Data/GameData/ModelData/ModelFileSymbols.cpp`: la lista de
  símbolos aceptados es solo monstruos (`MODEL_BULL_FIGHTER` …
  `MODEL_STONE_GOLEM` …); ningún `MODEL_PLAYER` ni partes de clase.
- `src/source/Data/DataHandler/MonsterData/MonsterModelLoader.cpp`:
  `ApplyModelFile` solo se llama si `monsterRange` (slot de monstruo);
  NPC y jugador quedan fuera.
- El jugador se carga aparte en
  `src/source/Engine/Object/ZzzOpenData.cpp` (`OpenPlayers`):
  `MODEL_PLAYER` = `Data/Player/Player.bmd` (esqueleto + acciones, sin
  mallas) y 5 partes BMD por clase (`HelmClass/ArmorClass/PantClass/
  GloveClass/BootClass` + sufijo, ver `docs/player-base-models.md`),
  sin pasar por la tabla glTF.

### Prueba parcial que sí se hizo

El mismo cuerpo, adaptado con el conversor (escala ×95, alto 198), entró
como monstruo `MODEL_DARK_KNIGHT` (`CaballeroOscuroDripus.glb`, 364.900 B,
48 huesos BMD Monster04 + 14 extra). Log: `Model MODEL_DARK_KNIGHT is
drawn from .../CaballeroOscuroDripus.glb`. En cliente con
`/createmonster 10 1` se vio caminando/atacando junto al personaje
(`fase2-capturas/04-caballero-como-monstruo.png`; ropa muy oscura, se
distingue poco contra el pasto). Esto prueba que la malla/rig rinde en el
cliente, **no** que sea jugable.

### Plan B concreto (en orden de preferencia)

**B1. Extender glTF a modelos de jugador** (recomendado, es el camino
data-driven del repo):
1. Leer `MuMain/docs/CODING_RULES.md` antes de tocar código (regla del repo).
2. Agregar símbolos de jugador a `ModelFileSymbols.cpp` (p. ej.
   `MODEL_PLAYER` y partes por clase) o una tabla hermana
   `Data/Models/PlayerModelFiles.json` con clase/parte → archivo.
3. En `OpenPlayers`/`OpenPlayerClassBodyParts` (ZzzOpenData.cpp), tras
   cargar cada BMD de parte, llamar `ApplyModelFile` igual que hace
   `MonsterModelLoader::Open`, con fallback al BMD si el GLB se rechaza.
4. El esqueleto/acciones siguen viniendo de `Player.bmd` (decenas de
   acciones: stop/walk/run/ataques por arma/skills/montura); nuestros
   clips idle/walk/attack/die cubren solo 4: mapear el resto a idle/walk
   en la tabla como primera prueba y producir clips por acción después.
5. Equipo equipado (armas, alas, sets) se ancla a link bones del
   esqueleto BMD: verificar desfase igual que con el golem.
6. Verificar con captura en cliente: selección de personaje + mundo,
   caminando y atacando, con y sin equipo.

**B2. Exportar BMD por parte** (sin tocar código, más trabajo por pieza):
1. Partir cada cuerpo en 5 mallas (cabeza/torso/pantalón/guantes/botas)
   skineadas al esqueleto exacto de `Player.bmd`.
2. Escribir BMD v10 con el parser propio invertido
   (`fase2-gltf/scripts/bmd.py` ya lee el formato) + texturas OZJ/OZT.
3. Reemplazar `Data/Player/{Helm,Armor,Pant,Glove,Boot}Class02.bmd`
   vía overlay/copia local y verificar en cliente.
4. Contra: formato heredado, texturas OZJ, y cada set/alas futuro exige
   el mismo trabajo; glTF B1 reutiliza el pipeline ya probado.

## Archivos de esta fase

- `fase2-gltf/overlay/Data/Models/ModelFiles.json` — tabla (golem + DK).
- `fase2-gltf/overlay/Data/Monster/GolemPiedraDripus.glb`
- `fase2-gltf/overlay/Data/Monster/CaballeroOscuroDripus.glb`
- `fase2-gltf/scripts/adapt_glb.py` — conversor genérico pack → MuMain.
- `fase2-gltf/scripts/validar_glb.py` — validación offline estilo loader.
- `fase2-gltf/scripts/bmd.py` — parser BMD. `ctrl.py` — control socket.
- `fase2-gltf/config.ini` — config propia del cliente de prueba.
- `fase2-capturas/` — PNG/JPG, video y logs del cliente.
- Datos shipped de MuMain: **sin tocar** (todo por overlay).
