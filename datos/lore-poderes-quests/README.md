# DRIPUS — Datos offline de lore, 70 poderes y quests de evolución

Rama: `gemini/lore-poderes-quests` (trabajo en paralelo sin pisar `main` ni el frente en vivo de Muse).

## Contenido del paquete

- `clases-y-evoluciones.json` — Las 7 clases oficiales en inglés, sus 18 etapas visuales (4×3 + 3×2), reglas de modelo base (sin alas/arma/escudo/set/mascota pegados; Dark Sage y Witch sin túnica larga), mascotas exclusivas separadas (lobo Viking, cuervo Witch) y regla de reset.
- `poderes-70.json` — Los 70 poderes activos principales (10 por clase), distribución 4/3/2/1 (clases de 2 evoluciones) y 6/3/1 (clases de 1 evolución), ultimate estrictamente tras evolución final, familias de animación Blender y mapeo a números internos de plantilla.
- `quests-evolucion.json` — Quests 150 (4 clases), Quest 220 marcada explícitamente como no-evolución, cadenas 380/400 (7 clases), NPCs mentores, ítems de quest no comerciables y regla estricta de alas entregadas solo como ítem ligado al inventario (`auto_equipa_alas: false`).
- `lore-mundo.json` — Mito fundacional (*La Gota de Rubí*), los 8 mapas cerrados 256×256 con su herida/lugares/boss, los 21 NPCs de estirpe en la Capital (mentor, rival y cronista por clase) y los eventos renombrados.
- `dialogos-npcs-lore.json` — Textos completos de diálogo in-game en español para los 21 NPCs (mentores, rivales y cronistas): saludo, quests 150/220/380-400, aviso explícito de alas entregadas en inventario sin auto-equipar y registro de `/reset` como nueva vida.
- `balance-poderes-pve-pvp.json` — Tabla de balance PvE/PvP para los 70 poderes: costos objetivo Mana/AG, cooldowns, rango, protección contra salpicadura accidental a inocentes en PvP libre sin Ctrl, resistencia creciente a CC en PvP y nivel de reaprendizaje tras reset.
- `arbol-maestro-7-clases.json` — Estructura del árbol maestro para las 7 clases (21 ramas temáticas en inglés, 3 por clase) preservando la estructura de puntos de plantilla OpenMU y vinculada a los 70 poderes.
- `sql/01_respaldo_previo_skills_quests.sql` — Respaldo previo obligatorio en PostgreSQL (NO ejecutado).
- `sql/02_renombrado_skills_y_verificacion_offline.sql` — Renombrado seguro de skills no ambiguas + consultas `SELECT` de auditoría para números compartidos/`*`, alas ligadas y recompensas de quest (NO ejecutado).
- `validar_lore_poderes_quests.py` — Validador automático Python contra todas las decisiones cerradas del proyecto.

## Cómo validar en local

```bash
python datos/lore-poderes-quests/validar_lore_poderes_quests.py
```

## Estado verificado (honesto, sin redondear)

- **Verificado offline:** estructura, conteos exactos (7 clases, 18 etapas, 70 poderes, 4 quests 150, 7 cadenas 380/400, 8 mapas, 21 NPCs), cero términos prohibidos MU/Webzen/Dragon Ball, ultimate solo tras evolución final, quest 220 no evoluciona, alas solo como ítem ligado al inventario sin auto-equipar.
- **Pendiente en servidor OpenMU (NO ejecutado aquí):** confirmar en `SkillNumber.cs` / `QualifiedCharacters` los **12 poderes** con número marcado con `*` o rango (`344`, `40`, `30-36`, `426`, `77`, `16`, `495`, `39`, `521`, `76`, `62`, `224`) y aplicar los SQL solo tras respaldo en pausa del servidor.
- **Pendiente en cliente MuMain real (frente Muse):** piloto Shadow Knight con video de casteo real de sus 10 poderes, prueba en vivo de entrega de alas en inventario al completar quest de evolución y prueba de reaprendizaje de poderes tras `/reset`.
