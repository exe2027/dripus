# Auditoría y lluvia de ideas — Qué más cambiar en el juego

Juego medieval dark fantasy sobre **OpenMU Season 6** (plantilla de todo) +
cliente **MuMain** modificado. Ya decidido y en producción (no se repite
como novedad): 7 clases × 3 evoluciones con alas, pack Blender→glTF de
personajes/monstruos/NPC, solo 8 mapas 256×256, ítems por clase con
iconos y armas 3D, interfaz nueva con orbes, arquitectura del cliente
(`ARQUITECTURA-Y-PLAN-CLIENTE.md`).

Esta auditoría revisa **todo lo demás** contra el código real: clon local
de OpenMU (`~/workspace/openmu-test/OpenMU`, completo) y clon local de
MuMain (`~/workspace/openmu-test/MuMain`, ya completo, 1,2 GB, verificado
en esta auditoría). Cada sistema citado lleva su ruta real; lo que no
existe se marca **«no existe, habría que crearlo»**.

Fecha: 17-dic-2026. Prototipo privado: MuMain no tiene licencia limpia
(fork de fuentes filtradas Season 5.2) y la carpeta `Data/` es de
Webzen; ver frente 13.

---

## 1. Tabla de auditoría por frente

Esfuerzo: **B**ajo (datos/textos/config) · **M**edio (datos + algo de
código o arte) · **A**lto (sistema nuevo o reescritura). Impacto: cuánto
cambia la percepción de «es otro juego» y la jugabilidad.

| # | Frente | Qué trae la plantilla (verificado) | Qué hay que cambiar / falta | Esfuerzo | Impacto |
|---|---|---|---|---|---|
| 1 | Skills y master tree | ~294 skills definidas en `VersionSeasonSix/SkillsInitializer.cs` (Twisting Slash, Evil Spirit, Ice Storm, Death Stab…), comportamientos en `SkillBehaviours.cs`, master tree en `Persistence/Initialization/MasterSkillTree.xml` (nombres por clase: Protection/Blessing/Solidity…) | Renombrar todas las skills a la fantasía de nuestras 7 clases, reasignar efectos visuales por clase, rebalancear daño/cooldown para 8 mapas, podar skills de clases que no usamos tal cual, traducir el master tree y re-tematizar sus ramas | M | Alto |
| 2 | Quests | Solo quests de clase: nivel 150/220/380/400 en `VersionSeasonSix/Quests.cs` (Broken Sword, Tear of Elf, Soul Shard…), modelo en `DataModel/Configuration/Quests/` (matar X monstruos, entregar ítem, recompensa). **No hay** historia principal, diarias ni cadena por mapa | Renombrar y re-escribir las de evolución (son nuestro corazón: alas), crear cadena de historia por mapa (8 capítulos), diarias repetibles con el sistema existente (`Repeatable=true` ya soportado), recompensas atadas a ítems propios | M | Alto |
| 3 | Eventos | Mucho: Blood Castle 1–8, Chaos Castle 1–7, Devil Square, Illusion Temple, Doppelganger, Imperial Guardian, Kanturu, Crywolf, Castle Siege (`VersionSeasonSix/Events/`, lógica en `GameLogic/MiniGames/` y `GameLogic/CastleSiege/`), invasiones (`InvasionMobsInitialization.cs`) | Quedan demasiados para 8 mapas: elegir 3–4, renombrarlos a nuestro lore, reubicarlos (ya no hay Lorencia/Devias donde entrar), ajustar horarios/niveles/recompensas. El resto se apaga en datos | M | Alto |
| 4 | Economía | Moneda Zen, tiendas NPC (`MerchantStores.cs`: Pasi, Elf Lala, Izabel, Eo…), trade, tienda personal de jugador (`GameLogic/PlayerActions/PlayerStore/`), baúl/vault, Chaos Machine (`ChaosMixes.cs`, `LordsMix.cs`), joyas Bless/Soul/Life/Chaos (`Items/Jewels.cs`), mejora +0..+15, opciones excellent (`Items/ExcellentOptions.cs`), ancient sets (`Items/AncientSets.cs`), harmony, sockets (`Items/SocketSystem.cs`), cash shop (`CashShopInitializer.cs`) | Renombrar moneda y joyas, rehacer surtido de tiendas por mapa, decidir si la mejora puede romper el ítem (frustración clásica de MU), tasas de drop para población chica, apagar o re-tematizar cash shop. **No existe** auction house/mercado global: habría que crearlo (la tienda personal sí existe) | M | Alto |
| 5 | Progresión | Nivel máx. 400 + master 200, `ExperienceRate=1.0` (`GameConfigurationInitializerBase.cs`), party con bonus (`PartyExperienceBonusDefaults.cs`), guilds (`GuildServer/`), duelos, guerra de guilds, karma PK (`Character.cs`: PlayerKiller1st/2ndStage), Gens (facciones, `Items/GensRewardItems.cs`). **No existe** sistema de resets (solo frutas de reset de stats) | Curva de experiencia para que 1→400 calce con los 8 mapas sin grind eterno ni salto vacío, decidir resets sí/no (habría que crearlos), reglas PvP por mapa, karma con consecuencias visibles, party como forma principal de leveo en spots | M | Alto |
| 6 | Mascotas y monturas | Pets en `Items/Pets.cs`: Uniria, Dinorant, Dark Horse, Dark Raven, Fenrir (negro/azul/dorado), anillos de transformación (`TransformationRingConfiguration.cs`). Alas como ítem crafteable (`WingsInitializerBase.cs`, mixes de alas en `ChaosMixes.cs`) | Nuestro diseño dice alas = evolución, pero la plantilla las da como ítem: hay que unificar (alas de evolución no comerciables + alas cosméticas crafteables, o solo evolución). Lobo del vikingo y cuervo de la bruja ya tienen equivalente (Fenrir/Dark Raven): renombrar y remodelar. Montura voladora: **no existe** | M | Medio |
| 7 | Mundo vivo | Warps/gates (`VersionSeasonSix/Gates.cs`, `Data/Maps/Warps.json` en cliente), NPC con tiendas y quests (`NpcInitialization.cs`), zonas seguras por atributo de tile. **No existe** ciclo día/noche global ni clima por bioma en el servidor (solo clima puntual en Imperial Guardian: `ImperialGuardianWeather.cs`); en cliente hay `docs/light-mood.md` y `enhanced-look-map-environments.md` | Día/noche y clima serían trabajo de cliente (luz/niebla/partículas por mapa), diálogos de NPC con lore propio, ciudad capital como hub social, portales con nivel requerido entre los 8 mapas | M–A | Medio |
| 8 | Audio | Cliente: `src/source/Audio/` (`DSPlaySound`, `SoundMixer`, `SoundPlaces` = música por lugar, `SoundIds`), editor de sonido en MuEditor. Los archivos de audio viven en `Data/Audio/` (de Webzen) | Música propia por mapa (8 temas), sonidos de skills por clase, ambiente por bioma, jingle de login/evolución. Sin esto, el juego «suena a MU» aunque se vea distinto | M | Alto |
| 9 | Textos, idioma y lore | Nombres en recursos: `MonsterNames.resx`, `ItemNames.resx` (inglés, alemán, chino; **sin español** en servidor). Cliente sí trae español: `src/Localization/Game.es.resx`, `Dialog.es.resx`. Captions configurables (`Persistence/Initialization/Captions/`) | Renombrar TODO: clases, mapas, monstruos, ítems, skills, NPC, eventos. Crear `MonsterNames.es.resx`/`ItemNames.es.resx` o reescribir los base. Escribir lore: por qué hay 7 clases, qué son las evoluciones, qué pasó en cada mapa. Sin esto sigue pareciendo MU con otra piel | M | **Muy alto** |
| 10 | Jugador nuevo | Creación de personaje y login existen; cuentas de prueba en `VersionSeasonSix/TestAccounts/` (nivel 300/400, quest 150/220/400: útiles para probar). **No existe** tutorial guiado ni ayuda en juego más allá de ventanas clásicas | Tutorial en el Valle de las Quests (primeros 10 niveles guiados), creación de personaje mostrando evoluciones, pantalla de carga con arte propio, ayuda F1 con controles y sistemas | M | Alto |
| 11 | Operación | Panel admin web (`src/Web/AdminPanel`, con `ItemEditor` y editor de mapa), launcher clásico (`src/ClientLauncher/`, WinForms), Discord integrado (`src/Discord/`: chat bridge y comandos), bots de prueba (`GameLogic/Bots/`), anti-speedhack básico (`PlugIns/AttackSpeedCheck.cs`), PostgreSQL | Hosting real (la VM no corre Docker: servidor directo o VPS), backups de la BD, launcher con auto-update propio, cuentas/registro, anti-trampas serio si hay público, rendimiento con muchos monstruos glb. Los bots sirven para probar población | M–A | Medio |
| 12 | Identidad | Cliente trae `WebzenScene` (logo inicial), copyright Webzen en login (`LoginScene.cpp`: `CCopyright2001Webzen`), logo MU en `Data/Logo/` | Nombre del juego, logo, pantalla de login propia, quitar toda marca Webzen/MU visible. Es lo primero que ve cualquiera | B–M | **Muy alto** |
| 13 | Monetización y legal | Cash shop funcional en plantilla (`CashShopInitializer.cs`, script del cliente en `Data/InGameShopScript/`), monedas de cuenta (`GameLogic/PlayerShopCurrencies/`) | Legal: OpenMU es MIT (servidor usable), pero MuMain no tiene licencia y `Data/` es de Webzen: **no se puede publicar ni cobrar** con esta base. Monetizar exige cliente propio limpio (p. ej. Godot + protocolo OpenMU + assets propios) o licencia. Mientras tanto: prototipo privado, sin cobros, sin distribución pública | A (si se publica) | Crítico a futuro |

### Huecos transversales que la tabla no muestra

- **Nombres MU por todas partes**: Lorencia, Devias, Kundun, Balgass,
  Zen, Jewel of Bless, Blood Castle… Aunque cambiemos modelos y mapas,
  si el texto dice eso, es MU. El frente 9 es el cambio con mejor
  relación esfuerzo/impacto de todo el proyecto.
- **Demasiado contenido para 8 mapas**: la plantilla trae ~30 mapas y
  8+ eventos; con 8 mapas hay que podar y reubicar, no solo renombrar.
  Lo que quede encendido pero inalcanzable (entradas en mapas que ya no
  existen) es deuda y confusión.
- **Balance pensado para miles de jugadores**: drops raros, mejora que
  rompe, grind largo. Con población chica (amigos/prueba) eso mata el
  juego: hay que re-tasar todo a población pequeña.
- **Alas duplicadas**: evolución (nuestro diseño) vs ítem crafteable
  (plantilla). Si no se decide, un jugador sin evolucionar podría
  comprar alas y romper la fantasía central.
- **Clases con 2 etapas en plantilla** (Magic Gladiator, Dark Lord):
  ya anotado en la arquitectura; afecta quests y skills de esas clases.

---

## 2. Lluvia de ideas priorizada

**Imprescindible** = sin esto el juego no se siente propio o no se puede
jugar bien. **Recomendable** = gran mejora con esfuerzo razonable.
**Lujo** = cuando lo demás esté listo.

### Imprescindible

1. **Renombrado total + español** — clases, mapas, monstruos, ítems,
   skills, NPC, moneda y joyas con nombres propios en español; es el
   cambio que más separa el juego de MU por menos esfuerzo.
2. **Identidad propia** — nombre del juego, logo, login sin Webzen/MU;
   lo primero que se ve define si «es otro juego».
3. **Podar eventos y mapas de plantilla** — dejar 3–4 eventos
   re-tematizados y apagar el resto; contenido inalcanzable confunde.
4. **Quests de evolución re-escritas** — las dos evoluciones con alas
   son el corazón del juego; deben sentirse épicas, no un trámite de
   nivel 150/220 heredado.
5. **Curva de experiencia y drops para población chica** — rates
   pensados para pocos jugadores, no para un servidor oficial.
6. **Decidir alas: evolución vs ítem** — unificar para que las alas
   signifiquen evolución y no se compren.
7. **Tutorial de primeros niveles** — el Valle de las Quests guía hasta
   nivel 10; sin esto, un jugador nuevo se pierde.
8. **Música y sonidos propios por mapa** — el audio de Webzen delata el
   origen aunque todo lo demás cambie.
9. **Tiendas NPC por mapa con surtido propio** — la economía temprana
   (pociones, equipo base) debe funcionar en los 8 mapas.
10. **Reglas PvP y karma claras por mapa** — dónde se puede pelear y
    qué cuesta matar; evita que la capital sea un caos.

### Recomendable

11. **Cadena de historia por mapa** — 8 capítulos cortos que explican
    el mundo y empujan a avanzar de bioma en bioma.
12. **Quests diarias** — repetibles con el sistema existente; dan razón
    para entrar cada día.
13. **Invasiones programadas** — la plantilla ya las trae
    (`InvasionMobsInitialization.cs`): oleadas en la capital con aviso.
14. **Boss mundial semanal** — un boss de mapa final con horario y
    drop único; crea el evento social del servidor.
15. **Guerra de guilds por el castillo** — Castle Siege existe; con
    población chica, versión simplificada por la capital.
16. **Mejora de ítems sin destrucción total** — que fallar +13 baje a
    +10 en vez de borrar el ítem; menos frustración, misma emoción.
17. **Crafting propio en la fragua** — usar Chaos Machine como fragua
    de la plaza del mockup, con recetas renombradas.
18. **Sets ancient/excellent re-tematizados por clase** — el endgame de
    equipo con identidad visual de cada clase.
19. **Party como forma principal de leveo** — bonus de party más fuerte
    y spots diseñados para grupos en cada mapa.
20. **Resets con recompensa cosmética** — no existe: crear reset a
    nivel 1 con puntos extra o aura; alarga la vida del juego.
21. **Ciclo día/noche en cliente** — luz que cambia por hora; la plaza
    nocturna del mockup ya pide faroles encendidos.
22. **Clima por bioma** — nieve en Cumbres, lluvia en Selva, ceniza en
    Volcán; partículas de cliente, impacto visual enorme.
23. **NPC con diálogos y lore** — herrero, mercader, guardia y
    sacerdote cuentan el mundo, no solo venden.
24. **Pantalla de carga con arte y consejos** — cada mapa con su
    ilustración; profesionaliza la experiencia.
25. **Ayuda en juego (F1) y glosario** — sistemas explicados en
    español dentro del cliente.
26. **Launcher con auto-update** — parchear cliente sin reinstalar;
    imprescindible si algún día juega alguien más.
27. **Discord integrado** — OpenMU ya trae bot y chat bridge
    (`src/Discord/`): avisos de invasión/boss al Discord.
28. **Bots para poblar y probar** — `GameLogic/Bots/` permite simular
    jugadores en la capital y probar balance/economía.
29. **Ranking en panel web** — niveles, guilds y bosses muertos; el
    AdminPanel ya existe como base.
30. **Logros/títulos** — no existe: títulos visibles («Matadragones»)
    por bosses y evoluciones; identidad barata de implementar.

### Lujo

31. **Auction house global** — no existe; la tienda personal alcanza
    para población chica, esto es para cuando haya mucha gente.
32. **Montura voladora** — no existe; dragón montable en Islas del
    Cielo sería el premio final perfecto, pero es sistema nuevo.
33. **Mascotas que suben de nivel** — lobo y cuervo que crecen con el
    jugador y desbloquean habilidades.
34. **Clima que afecta gameplay** — tormenta de arena que baja visión,
    lava que sube; bonito y riesgoso de balancear.
35. **Eventos de temporada** — Halloween/invierno medieval con drops
    cosméticos; contenido vivo sin tocar sistemas.
36. **Casas de guild** — instancia propia por guild en la capital.
37. **Modo foto y emotes** — social y capturas para compartir.
38. **Duelos con apuestas** — duelos existen; apostar moneda/ítems les
    da vida propia.
39. **Pesca/minería/recolección** — profesiones tranquilas en el Valle;
    sistema nuevo completo.
40. **Voz de NPC y cinemática de evolución** — la evolución con cámara
    y voz sería el momento «wow» del juego.
41. **Cliente limpio en Godot** — la única vía legal a publicar/cobrar;
    proyecto grande, decisión estratégica, no tarea suelta.
42. **App/companion web** — ver personaje, ranking y mercado desde el
    navegador usando la BD de OpenMU.

---

## 3. Top 10 recomendado, en orden

Con la decisión a/b/c para el usuario donde aplica (impacto y costo).

1. **Identidad + renombrado total en español** (ideas 1–2).
   - a) Nombre nuevo inventado + todo renombrado — impacto máximo,
     costo medio (textos y recursos, sin código duro).
   - b) Solo quitar marcas Webzen/MU y traducir — costo bajo, pero
     seguirá sonando a MU (Lorencia, Kundun, Zen).
   - c) Dejar nombres de MU por ahora — costo cero, el juego se percibe
     como un servidor privado más.
2. **Quests de evolución épicas** (idea 4): re-escribir las dos
   evoluciones como hitos con historia y recompensa visual inmediata.
3. **Podar y re-tematizar eventos** (idea 3).
   - a) 3 eventos: asalto (Blood Castle), arena (Chaos Castle) e
     invasión — costo medio, foco total.
   - b) Todos los eventos renombrados — costo alto de balance/ubicación,
     más variedad.
   - c) Sin eventos al inicio — costo bajo, endgame pobre.
4. **Balance para población chica** (idea 5): experiencia, drops y
   mejora sin destrucción (idea 16).
   - a) Rates generosos (levear rápido, equipo alcanzable) — diversión
     inmediata, riesgo de quedarse sin meta.
   - b) Rates medios tipo servidor clásico — más duración, más grind.
   - c) Rates oficiales x1 — fiel a MU, probablemente aburrido con
     pocos jugadores.
5. **Alas solo por evolución** (idea 6).
   - a) Alas = evolución, no comerciables; cosméticas aparte — protege
     la fantasía central.
   - b) Alas crafteables como en MU — economía de alas, evolución
     pierde peso.
   - c) Ambas: evolución da alas base, crafteo las mejora — costo medio.
6. **Tutorial + historia por mapa** (ideas 7 y 11): primeros niveles
   guiados y un capítulo por bioma.
7. **Audio propio** (idea 8): 8 temas de mapa + skills + ambiente.
   - a) Música generada/procedural propia — costo bajo, calidad media.
   - b) Librerías libres de música medieval — costo bajo, hay que
     curar bien.
   - c) Dejar audio de plantilla — costo cero, delata el origen y es
     material de Webzen.
8. **Economía temprana sana** (ideas 9 y 17): tiendas por mapa, fragua
   de crafting, moneda y joyas renombradas.
9. **Mundo vivo** (ideas 21–23): día/noche, clima por bioma, NPC con
   diálogos. Es lo que hace que los 8 mapas se sientan lugares.
10. **Operación mínima seria** (ideas 26–28): hosting estable, backups,
    launcher con update y Discord con avisos; sin esto no hay prueba
    con amigos que aguante.

---

## 4. Riesgos si no se cambia cada cosa

| Si no se cambia… | Riesgo |
|---|---|
| Nombres/textos (frente 9) | Sigue pareciendo MU con otra piel; cualquier captura lo delata (Lorencia, Zen, Kundun) |
| Identidad/logo/login (12) | Marca Webzen visible: problema legal y de percepción desde el primer segundo |
| Eventos sin podar (3) | Entradas a eventos en mapas que ya no existen; contenido roto o inalcanzable |
| Quests de evolución (2) | La fantasía central (alas) se siente un trámite heredado, no un logro |
| Balance/rates (5) | Grind de servidor oficial con población chica = abandono en días |
| Alas como ítem (6) | Se compran alas sin evolucionar y la progresión visual pierde sentido |
| Tutorial (10) | Jugador nuevo perdido; solo juega quien ya conoce MU |
| Audio (8) | Suena a MU y es material de Webzen: delata origen y suma riesgo legal |
| Economía/tiendas (4) | Sin surtido por mapa, la progresión se corta; joyas con nombres MU rompen la inmersión |
| PvP/karma (5) | Capital insegura o PvP sin consecuencias: frustración y griefing |
| Operación (11) | Sin backups/hosting estable, una caída borra personajes y la confianza |
| Legal/monetización (13) | Publicar o cobrar con MuMain + `Data/` de Webzen expone a reclamos de copyright; la vía publicable exige cliente propio limpio |

---

## 5. Decisiones pendientes del usuario

1. **Nombre del juego** — sin esto no hay logo, login ni renombrado
   completo (Top 1, opción a/b/c arriba).
2. **Eventos**: ¿3 eventos con foco o todos renombrados? (Top 3)
3. **Rates**: ¿generosos, medios u oficiales? (Top 4)
4. **Alas**: ¿solo evolución, crafteables o ambas? (Top 5)
5. **Audio**: ¿generado propio, librerías libres o plantilla por
   ahora? (Top 7)
6. **PvP**: ¿mapas con PvP libre, solo duelos/guild, o PvP en todos
   menos la capital?
7. **Resets**: ¿sí con recompensa, o progresión única hasta 400+master?
8. **Alcance**: ¿prototipo privado para jugar con amigos, o meta de
   publicar algún día? Define si el cliente limpio (idea 41) entra al
   plan o no.
