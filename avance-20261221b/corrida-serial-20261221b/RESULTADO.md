# Corrida serial Dripus 2026-12-21b (cliente único, flock)
3 fases seriales, un MuMain a la vez (flock /tmp/dripus-client.lock):
A Shadow limpio, B equipado + casteo montado, C casteo a pie.
Credencial solo en entorno del proceso, no registrada. Sin masa.

## Preparación aplicada
- **Cliente parche21b**: ninja completo inviable (CMake reconfiguró y
  pedía 1806 objetos); se recompilaron los 6 TU del parche
  (ControlCommandsWorld, SkillCast, SkillExecution, CSItemOption, Chat,
  SlideTicker) + 4 objetos faltantes, se rearchivó libMuClient.a y se
  enlazó Main con la línea de enlace de ninja (build.log/link.log).
  Verificado en binario: tip ticker Dripus y `not_ready` presentes.
  Instalado en cliente-run (respaldo Main-previo-serial21b).
- **Nombres**: `nombres_dripus_overlay.py` sobre Data local:
  skills renombradas 10, npc 241 renombrado 1 (respaldos
  *.respaldo-offline21b, restaurados al final, sha iguales).
- **Overlay arte**: `MU_DATA_OVERLAY=arte-offline-20261221/overlay`
  (MODEL_ITEM_8_29/10_29/11_29 + MODEL_SMITH). OZJ
  blackdrager_head/lower copiados a Data/Player con respaldo
  .respaldo-serial21b y restaurados.

## Pasa
- **Casteo montado y a pie 4/5**: 19 Falling Oath, 23 Crimson Slash,
  22 Cyclone Guard y 344 Ruby Judgment castean en ambas fases
  (respuesta ok, distancia 1,0–2,24 tiles, objetivo Esqueleto en campo
  de Capital; daño visible en captura: 19 montado 1670, 23 montado
  1344, 344 a pie 2178). Antes era 0/5.
- **344 costos**: a pie AG 285→256 (−29 exacto), mana 220→160 neto
  (costo 87 menos regeneración); montado mana 420→400, AG 285→272.
  Delay no medido por separado (se esperaron 11 s tras castear).
- **Shadow set29 limpio en cliente** (04-*, sin alas/arma/escudo/
  montura, +0): GLB carga — hombreras en capas con gemas, faldón de
  placas, capa carmesí visible caminando, familia
  marfil/dorado/carmesí/turquesa. Caminar y atacar funcionan
  (05: ataque limpio mata Esqueleto, daño 260/377 visible).
- **Equipar separados** (08-*): alas Wing of Storm visibles como ítem
  aparte sin fusionarse con la capa; espada visible al castear
  montado (09-montado-*); escudo temporal Dragon Shield equipado por
  comando `equip` slot 64→1 (ok).
- **Ticker solo Dripus**: tip visible «Consejo: guarda tus alas y
  armas grandes en el baul…» y «Dripus: cada clase evoluciona con su
  quest…»; sin tienda X/Elveland/Serebis en ninguna captura.
- **Globo NPC 241** (07): «Captain of the Ruby Guard» completo dentro
  de pantalla, sin recorte; nearby confirma el nombre EN.
- **Chat/HUD 1280×720** (02/03): chat propio en globo sobre la cabeza
  y línea inferior con margen izquierdo; TIENDA/HÉROE/BOLSA/AMIGOS/
  MENÚ, minimapa circular, orbes con número (910/220) completos.

## No pasa (exacto, imagen por imagen)
- **44 Crescent Eclipse no castea** ni montado ni a pie:
  `skill_refused`, last_result=not_ready ×11, approaching 0, busy 0,
  en rango (1,0 y 2,0 tiles). El parche lo metió al gate de montura
  pero no a la rama aprendida de SkillWarrior como 19/22/23/344, y
  ningún ítem en BD otorga la 44: sigue dependiendo de una ruta de
  arma que no existe. Fail-fast del parche sí funciona (error en ~3 s
  con counts, no timeout ciego de 15 s).
- **Shadow no nivel mockup #14**: frente y espalda se leen casi
  idénticos (facing apenas cambia, capa no se lee de espalda en
  reposo), rostro no legible tras el casco, manos sin dedos legibles
  a esta distancia, placas planas tipo tarjeta, gema roja de buff
  sobre la cabeza y objeto tipo cañón a los pies persisten,
  personaje chico en pantalla. Mejora real vs serial 21 (faldón/
  hombreras/capa ahora existen en cliente), pero no mockup.
- **Arma/escudo en reposo equipado** (08 frente/espalda): alas sí,
  pero espada y escudo no se leen en las manos en reposo; el estado
  tras `equip` seguía listando Espada de Hueso en slot 1 (la espada
  sí se ve al castear). Escudo no verificado visualmente.
- **Herrero no legible** (06-*): sigue figura oscura moteada junto al
  puesto, sin rostro/manos/pantalón/botas legibles de frente ni de
  espalda en cliente, pese a la textura corregida del overlay.
- **Globo NPC con NPC fuera de cámara** (06-plaza): el texto se
  recorta contra el borde izquierdo/orbe; el clamp solo lo salva
  cuando el NPC está en pantalla (07).
- **HUD**: barra inferior sigue pegada al borde, el dígito EXP «0»
  se ve cortado abajo; orbes con degradado pero aún planos.
- **Nombres skill EN en UI**: overlay aplicado (10 renombradas) pero
  la lista de skills no se capturó en pantalla; no verificado visual.
- Hits dealt no llegaron por eventos del socket (solo eventos scene);
  la evidencia de daño es visual en capturas 05/09.

## Estado seguro restaurado
Cliente, servidor OpenMU y Postgres detenidos. Hash original =
respaldo (t), ítems distintos 0, posición 150,215, escudo temporal
borrado, texturas OZJ y nombres Skills/Monsters restaurados (sha
iguales). Quedan a propósito: Main parche21b instalado en
cliente-run (respaldo Main-previo-serial21b) y respaldos BD
*_backup_serial21b.
