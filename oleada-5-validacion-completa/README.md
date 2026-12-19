# Oleada 5 — Validación en vivo de las 7 clases DRIPUS + Plaza abierta + Limpieza de warnings

Rama: `gemini/oleada-5-validacion-completa` (sobre `origin/main`, sin tocar `main`).

## Resultados verificados en cliente real (`MuMain/Main.exe`, `1618×947`, `0` errores/fatal/TurboJPEG)

1. **`01_seleccion_test0.png` (`test0`):**
   - `Shadow Knight 1`, `Dark Sage 1`, `Elf Huntress 1` y `Viking 1` renderizados con sus texturas HQ V4 (`2048×2048 MUX\x02`) y etiquetas oficiales DRIPUS.
2. **`02_valle_plaza_npcs.png` (`test0Dk`):**
   - Spawn corregido de `(134, 140)` (techo de estructura) a `(130, 128)` en la plaza abierta de **Valle de las Quests**.
   - Minimapa circular dorado poblado de puntos verdes (NPCs y entidades de la población v2).
   - Sin errores de carga ni texto MU visible.
3. **`03_seleccion_testgm2_witch_orc.png` (`testgm2`):**
   - `Void Witch 400` (`testgm2Sum`) y `Fist Tyrant 400` (`testgm2Rf`) con etiquetas DRIPUS.
4. **`04_seleccion_testgm_evoluciones.png` (`testgm`):**
   - `Blade Sovereign 400`, `Archmage 400`, `Elf Queen 400`, `Wolf Emperor 400` y `testgmMg` (`Doble Maestro 400` → clave `"Dual Master"` corregida a `"Frost Duelist"` en `tools/loc-overlay-dripus/Game.es.resx`; falta recompilar `Main.exe` para verla reflejada).
5. **Hoja conjunta:** `out/hoja_7_clases_en_cliente.png` (local, fuera de git).

## Fixes aplicados en esta oleada

- **BD `data."Character"`:** `test0Dk` movido a `(130, 128)`; los 4 personajes Elf (`test0Elf`, `test300Elf`, `test400Elf`, `testgmElf`) movidos fuera del mapa podado `Noria` (`3`) a `Valle de las Quests` (`0`, `(132, 124)`).
- **`Data/Skills/Skills.json`:** acortado `skills[396].displayName.es` de 51 → 44 caracteres (`'Incrementar Prob. de Ignorar Defensa Enemiga'`) para eliminar el warning de truncado.
- **RmlUi (`themes/modern/`):** corregidos `trade.rcss` (`border-radius: 50%` → `999px`), `siege_warfare.rcss` (4× `border-radius: token(radius-sm)px;`) y `mu_helper_config.rcss` (3× `order:` comentados).
- **`tools/loc-overlay-dripus/Game.es.resx`:** `"Dual Master"` → `"Frost Duelist"`.

## Pendientes honestos (sin redondear)

- Recompilar `Main.exe` para que `"Dual Master"` muestre `"Frost Duelist"` en `testgmMg`.
- `testgm` y `testgm2` vienen de fábrica con montura Fenrir/Uniria, alas y sets equipados (cuenta GM); para evaluar los cuerpos base de `Witch`, `Orc Brute` e `Ice Knight` sin montura/alas hay que quitarles el equipo o crear personajes nivel 1.
- La skill `344` (`Ruby Judgment`) sigue ausente en `config."Skill"` de esta BD (9/10 presentes) y los 10 sonidos `SOUND_DRIPUS_SK_*` requieren declararse en el enum C++ (`_enum.h`).
