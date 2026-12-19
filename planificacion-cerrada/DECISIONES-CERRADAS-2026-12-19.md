# DRIPUS — Decisiones de Diseño Cerradas (2026-12-19)

Estado: **CERRADAS** por Sebastián (2026-12-19, 02:11). Aplican a toda planificación, dato de servidor, balance, interfaz, arte, audio y código cliente/servidor del proyecto. Ningún frente futuro puede reabrirlas sin instrucción explícita del dueño.

## 1. Modalidad de juego: Solo, Party y Clanes
- **Todo el contenido principal debe poder completarse en solitario** (leveo 1–400, las 3 etapas de evolución de cada una de las 7 clases, las quests de alas, los 8 mapas y los 8 jefes de mapa).
- **Ventaja real y contenido extra en party y clan, nunca obligación:**
  - **Party (hasta 5 jugadores):** bonificación de EXP escalada (+10% por miembro adicional distinto en el mismo mapa, tope +40%), drop de Oro compartido sin pérdida neta, y soporte cruzado de buffs/curas.
  - **Clan (Gremio):** acceso a eventos de clan (Guerra de Clanes / Asedio de la Capital), depósito compartido de Oro/ítems, emblema propio y buffs pasivos de territorio (+5% defensa/daño PvE en el mapa controlado).
- **Criterio de validación:** ningún jefe, portal ni requisito de quest exige más de 1 jugador vivo en sala.

## 2. PvP: Ambos (Mundo abierto con Karma + Duelos y Eventos Organizados)
- **PvP libre en el mundo con sistema de Karma y castigo:**
  - Fuera de las zonas seguras (`safezone` de cada aldea/plaza), cualquier jugador de nivel ≥ 40 puede atacar a otro.
  - **Estados de Karma:**
    - `Héroe` (+karma por defender o eliminar PK) → nombre azul, 0 penalidad de muerte.
    - `Neutral` (0) → nombre blanco, sin penalidad de drop de ítems equipados.
    - `Advertencia` (1–2 asesinatos injustificados) → nombre ámbar, +50% costo de warp/pociones en NPC.
    - `Criminal / PK` (3+ asesinatos injustificados) → nombre rojo carmesí, restringido en safezone (los guardias atacan), no puede usar warps a Capital ni tiendas normales, pierde **5% del Oro** y tiene probabilidad aumentada de soltar ítems no equipados al morir.
    - **Limpieza de karma:** decae por tiempo activo conectado fuera de safezone (15 min por punto) o matando monstruos de nivel ≥ propio − 30 (50 bajas por punto). Prohibido limpiar matando cuentas de nivel bajo.
- **PvP organizado:**
  - **Duelos 1v1** por invitación directa (`/duelo <nombre>`) en instancia/arena dedicada, sin pérdida de karma ni Oro.
  - **Eventos periódicos:** Arena de Duelos (eliminatoria), Torneo de la Gota (PvPvE por puntos), Asedio de la Capital (Clanes). Recompensas en Oro, joyas de mejora y títulos cosméticos, nunca ítems exclusivos imposibles de conseguir en PvE.

## 3. Reset con Tope: **50 Resets**
- **Decisión cerrada:** Reset habilitado al alcanzar **nivel 400** con **tope máximo de 50 Resets**.
- **Qué conserva el Reset:**
  - Etapa de evolución alcanzada (2ª y 3ª evolución permanecen).
  - Inventario, sets, armas, escudos, alas, joyas y mascotas.
  - Oro, clan, reputación y progreso del Árbol Maestro (se desbloquea nuevamente al volver a nivel 400).
- **Qué reinicia el Reset:**
  - Nivel vuelve a **1** (en Valle de las Quests — Capital).
  - Atributos base vuelven al inicial de clase + **1,500 puntos libres × cantidad de resets**.
  - **Los poderes se re-aprenden** al cumplir el nivel/atributo requerido (con los pergaminos/quest ya completados registrados para no obligar a repetir el lore completo).
- **Justificación matemática del tope de 50 Resets:**
  - Cada reset otorga `1,500` puntos libres → en el reset `50` el jugador dispone de `50 × 1,500 = 75,000` puntos extra.
  - En una arquitectura de atributos de `16 bits` con tope efectivo por atributo de `32,767` (4 atributos principales: Fuerza, Agilidad, Vitalidad, Energía; ~`131,068` techo teórico), `75,000` puntos permiten **maximizar 2 atributos y llevar 1–2 más a un nivel alto (o una build equilibrada de ~18,750 por stat)** sin saturar los 4 atributos al máximo.
  - **Preserva la diversidad de builds** (un Shadow Knight tanque vs DPS sigue tomando decisiones reales en el endgame).
  - **Evita la degeneración por one-shot en PvP** y mantiene relevante el equipamiento **`+9 a +13` + opciones Excelentes** y las elecciones del **Árbol Maestro 70/70** en lugar de que todo dependa solo de resets infinitos.
  - **Duración objetivo:** con rates generosos de DRIPUS, llegar a 50 resets es una meta alcanzable y satisfactoria en semanas/meses sin volverse una carrera infinita que expulse a jugadores nuevos.

## 4. Sin Oficios
- **Decisión cerrada:** DRIPUS **no tiene oficios** de recolección ni manufactura.
  - **NO** pesca.
  - **NO** minería.
  - **NO** crafteo ni recetas de profesiones secundarias.
- La progresión proviene exclusivamente de: combate, exploración de los 8 mapas, misiones de historia/evolución, jefes, eventos, comercio directo entre jugadores, y mejora directa de equipo (`+0 a +13` con Joyas de Mejora en el Herrero / botón de mejora).

## 5. Identidad de JUEGO NUEVO (no nostalgia MU con cara nueva)
- **Decisión cerrada:** DRIPUS debe sentirse desde el primer segundo como un **juego nuevo y propio**, nunca como un skin nostálgico de MU Online.
- **Aplicación obligatoria en todos los frentes:**
  - **Nombre, marca y lore propios:** DRIPUS, emblema Gota Rubí, moneda **Oro** (cero `Zen`), **Valle de las Quests — Capital** (cero `Lorencia`), cero `MU Online`, cero `Webzen`, cero nombres heredados (`Devias`, `Atlans`, `Noria`, `Tarkan`, `Icarus`, `Aida`, `Kanturu`, `Dungeon`, `Blood Castle`, `Devil Square`, `Chaos Castle`).
  - **Interfaz propia:** tema oscuro piedra/oro/rubí (`themes/dripus`), minimapa circular dorado permanente, pantallas de carga y login propias, cursor y tipografía propios, textos 100% en español natural.
  - **Audio propio:** 100% música y SFX sintetizados/originales DRIPUS (meta: 0 archivos de audio heredados).
  - **Arte propio:** las 7 clases (con capas separadas, ropa real por defecto, sin túnicas en Dark Sage/Witch), los 105 sets multicolor con casco, los 55 monstruos + 38 NPC, los 8 mapas y sus objetos/edificios/cielo reemplazados sobre plantilla.
  - **Presentación:** ningún elemento visible debe invocar nostalgia o branding de MU; toda pantalla nueva o corregida se valida en cliente real con capturas antes/después.
