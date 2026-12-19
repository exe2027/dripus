# DRIPUS — Reglas de juego (decisiones cerradas 2026-12-18)

Decisiones del usuario: alas ambas vías, todos los eventos, rates generosos,
PvP libre con castigo, con resets. Solo local, nada expuesto a internet.

## Aplicado y verificado (BD local + servidor reiniciado)

Script reproducible: `reglas/aplicar_reglas.sql`. Respaldo previo en tablas
`config.*_backup_20261218_reglas` (GameConfiguration, DropItemGroup,
PlugInConfiguration, MiniGameDefinition, GameServerDefinition).
Servidor reiniciado tras aplicar: panel 127.0.0.1:8080 HTTP 200,
puertos 44405/44406 y 45901–45906 escuchando.

### Rates generosos
- `GameConfiguration.ExperienceRate`: 1 → **100** (×100 experiencia).
- `MasterExperienceRate`: 1 → **50**.
- `GameServerDefinition.ExperienceRate` queda 1 (multiplica sobre el global;
  subirlo duplicaría el efecto).
- Drop: `DropItemGroup.Chance` ×2 con tope 1 (101 grupos), y
  `MaximumItemOptionLevelDrop` 3 → 4.

### PvP libre con castigo
- Ya venía de plantilla y se reafirmó: `PvpEnabled=true` en los 3 canales.
- Castigo activo por plugins de plantilla: estado PlayerKiller/karma
  (3 h por etapa, `HeroStateRules`), defensa propia y pérdida de experiencia
  al morir; guardias atacan PK. No requirió código.
- Excepción: el plugin `PlayerKillerStatePlugIn` del clon de código no tiene
  fila en la BD de la imagen oficial (binario y clon difieren de versión);
  el karma funciona igual por el resto de plugins activos. Verificar en juego
  matando un personaje de prueba antes de darlo por probado en vivo.

### Todos los eventos, renombrados
- 34/34 minijuegos activos (`MiniGameDefinition.IsActive=true`), nombres en
  BD ya Dripus: Castillo Carmesí 1–8, Plaza del Juicio 1–7,
  Castillo del Caos 1–7, La Caída de la Gota 1–4, Torre de la Fragua,
  Guardia Imperial Lunes–Domingo. Guerra de castillo con su agenda (10 filas).
- Excepción: los mapas de evento son terrenos heredados fuera de los 8 mapas
  principales (la poda fue de warps, no de terrenos de evento); su arte propio
  entra en la fase de mapas. Nombres visibles en cliente ya renombrados antes.

### Resets
- La plantilla ya trae el sistema completo; estaba desactivado.
  Activado `ResetFeaturePlugIn` (GUID 6a9d585d…) en `PlugInConfiguration`.
  Comando `/reset` y NPC de reset ya estaban activos.
- Configuración aplicada: nivel requerido 400, nivel tras reset **1**,
  costo 1.000.000 de Oro × número de reset, stats vuelven a base,
  1500 puntos × número de reset (reemplaza), vuelve a casa y a selección.
  Sin límite de resets (`ResetLimit=null`).
- Probado en vivo el 2026-12-18, ver sección «Resets» más abajo.

### Alas crafteables (vía B)
- Ya existen en la máquina de mezcla (`ItemCrafting`): alas nivel 1 (#11),
  nivel 2 (#7), nivel 3 etapas 1–2 (#38/#39) y capa de Vikingo/Orco (#24).
  No requirió código. Falta renombrar recetas/ítems visibles a nombres Dripus
  en BD (hoy siguen en inglés ahí; el cliente ya muestra nombres propios).

### Alas por evolución (vía A) — aplicadas 2026-12-18
Script reproducible e idempotente: `reglas/alas_evolucion.sql`
(respaldos `config.*_backup_20261218_alas`; segunda corrida no duplica).
- **14 ítems propios** (7 clases × evo1/épica) clonados de la definición
  equivalente por clase con el mismo Group/Number, para que el cliente use
  el glTF del pack por capas ya mapeado en el overlay Fase 3. Nombres en
  español: «Alas de evolución — <clase>» / «Alas épicas — <clase>»
  (Vikingo/Orco evo1: «Capa de evolución»).
- **Bound nativo, sin código nuevo**: `IsBoundToCharacter=true`,
  `IsTradable=false`, `IsSellableToNpc=false`,
  `IsPersonalStoreSellable=false`, `IsDroppable=false`,
  `DropsFromMonsters=false`, valor 0. Verificado por consulta: 14/14.
- **QuestReward tipo Item (3), 14 recompensas verificadas por consulta**:
  evo1 en «Gain Hero Status» (grupo 0 núm 2) para Caballero Oscuro, Mago
  Oscuro, Elfa y Bruja, y en «Clearing a Path to Icarus» (grupo 18 núm 88)
  para Caballero de Hielo, Vikingo y Orco (no tienen primera evolución).
  Épica: la quest final de tercera clase (grupo 0 núm 6, sin clase) se
  clonó en 7 copias calificadas por clase maestra copiando requisitos y
  recompensas, y la original se borró; cada clase recibe sus alas épicas.
- Excepción: no se completó una quest de evolución en vivo para ver la
  entrega en inventario; la verificación es de BD (ítems, flags, recompensas)
  más servidor reiniciado cargando la configuración (44405/44406 y
  45901–45906 escuchando). Falta esa prueba en cliente.

### Resets — probado en vivo 2026-12-18
Cliente real, cuenta de prueba nivel 400: `/reset` devolvió a selección;
BD: experiencia 3.822.148.080 → 0 (nivel 1), 1500 puntos, oro
10.000.000 → 9.000.000. Capturas en `reglas/capturas/reset-*.png`
(selección muestra test400Dk nivel 1). Script: `reglas/probar_reset.py`.

### Karma PvP — NO probado en vivo todavía
Dos intentos con dos clientes (atacante 400 + víctima nivel 11, mismo mapa):
cada vez un cliente murió por memoria al entrar el segundo al mundo
(cada cliente ~2,9 GB, VM 8 GB). BD sin cambios: PlayerKillCount 0 en
ambos. El castigo sigue activo por configuración/plugins de plantilla,
pero **no está probado en vivo**; falta repetir con memoria libre o
víctima por protocolo.

### Restauración tras reemplazo de VM (2026-12-18)
La VM se reemplazó y el cluster en `/var/lib/postgresql` se perdió.
Se restauró: Postgres en `pgdata-live/` (workspace, persiste), servidor
autoinicializó BD fresca y se reaplicaron poda a 8 warps con nombres
Dripus + `aplicar_reglas.sql` + `alas_evolucion.sql`. Ojo: personajes y
conversiones de prueba anteriores volvieron a plantilla.

### Pendientes menores
- Probar en vivo: entrega de alas completando quest de evolución,
  karma PK matando inocente, entrada a un evento renombrado.
- Renombrar en BD recetas e ítems de alas crafteables (inglés).
- Refrescar respaldo GitHub con este documento y los scripts.
