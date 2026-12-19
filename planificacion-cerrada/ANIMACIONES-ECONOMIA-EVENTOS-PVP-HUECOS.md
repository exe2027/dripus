# DRIPUS — Animaciones, Economía, Eventos, PvP y Auditoría de Huecos vs Mockups

Estado: **Planificación cerrada** (2026-12-19). Sin oficios (cero pesca/minería/crafteo). Juego nuevo, solo/party/clan, reset tope 50, PvP ambos.

## 1. Matriz de Animaciones Visibles (sobre rig plantilla / glTF)
- **Locomoción base (7 clases):** idle respirando, idle combate, caminar (desarmado / 1 mano / 2 manos / arco / bastón / puños), correr, salto/caída, muerte, resurrección, sentarse, apoyo.
- **Por arma:**
  - Espada/Hacha 1M + Escudo (SK, IK, Viking): corte horizontal, tajo diagonal, guardia.
  - Espada/Hacha 2M (SK, Viking): arco pesado de dos manos.
  - Bastón/Cetro (Dark Sage, Witch): canalización elevada, descarga frontal, giro arcano.
  - Arco/Ballesta (Elf Huntress): tensado, disparo rápido, abanico.
  - Puños/Guanteletes (Orc Brute): jab izquierdo/derecho, gancho, pisada.
- **Por poder (70 poderes):** mapeados sobre clips `PLAYER_*` existentes + **10 clips glTF propios piloto en `paquete-muse/poderes-shadow-knight/animaciones/shadow_knight_casts.glb`**; tras validar SK, replicar clips a las otras 6 clases en oleadas.
- **Monturas y vuelo:** pose sentado en montura (sin atravesar silla/piernas), pose de vuelo con alas equipadas (oscilación suave + inclinación al girar en Islas del Cielo).
- **Gestos (emotes):** saludo, victoria, provocación, respeto, risa, oración, aplauso (sin identidad MU).

## 2. Economía (Oro — Cero Oficios)
- **Moneda única visible:** **Oro** (cero `Zen` en HUD, inventario, tiendas y mensajes).
- **Fuentes de Oro:** monstruos en los 8 mapas (escalado `12×` generoso respecto a vanilla para progresión ágil), venta de equipo excedente a NPC, recompensas de quests y eventos.
- **Sumideros de Oro (control de inflación):**
  - Coste de warps entre mapas (`2,000 → 12,000 Oro` según nivel).
  - Mejora de equipo `+0 a +13` (coste progresivo en Oro + Joyas).
  - Reparación de armadura/arma/mascota.
  - Pociones medianas/grandes en NPC mercaderes.
  - Limpieza de estado PK o tarifa de re-entrada a eventos.
- **Comercio entre jugadores:** intercambio directo 1v1 en Capital + tienda personal (etiquetada en **Oro**). **Cero subasta compleja ni crafteo.**
- **Rates generosos (solo local / servidor privado Dripus):**
  - EXP: `25×` base (`+10%..+40%` en party) → nivel 400 alcanzable rápido y resets 1–50 fluidos.
  - Drop de Oro: `12×`.
  - Drop de Joyas (Bless/Soul/Life/Chaos): frecuente en mapas nivel 80+ y bosses.
  - Mejora `+0→+6` (`100%`), `+7→+9` (`85%→70%`), `+10→+13` (`60%→40%` — con opción de protección vía evento, nunca pay-to-win).

## 3. Eventos Organizados con Recompensas (Renombrados DRIPUS)
| Evento Dripus | Reemplaza plantilla | Modalidad | Frecuencia | Recompensas |
|---|---|---|---|---|
| **Fortaleza de la Gota** | Blood Castle | Solo / Party PvE | cada 2h | Oro grande + Joyas + caja de set |
| **Foso del Eclipse** | Devil Square | Solo / Party supervivencia | cada 2h | EXP masiva + Oro + joyas |
| **Arena del Juramento** | Chaos Castle / Duel | PvP libre sin karma | cada 3h | Joyas `+9/+13` + título + Oro |
| **Asedio de la Capital** | Castle Siege | Clanes | semanal | Buff de territorio + tesoro del clan |
| **Jefes del Valle / Mundo** | Bosses plantilla | Solo / Party | cada 4h | Sets Excelentes + alas quest + joyas |

## 4. Auditoría de Huecos contra Mockups (`mockups/`)
| Área | Estado actual (2026-12-19) | Hueco detectado | Ola asignada |
|---|---|---|---|
| **Identidad / Marca / Textos** | En cierre (Wave 1 `Main.exe` compilando + loc overlay) | Verificar barra de título `DRIPUS`, `Oro` en inventario, 0 `Webzen`/`MU`/`lorencia` | Wave 1 (`paquete-muse-mapas-loc`) |
| **Audio (SFX + Música)** | `875/879` SFX + `43/43` música propios | 4 WAV coreanos heredados en `Data/Sound` | Wave 5 (`oleada-1-chrome-audio-100`) |
| **Logos, Carga, Cursor, Fuentes** | Theme `dripus` aplicado; cursors/logos/loading aún plantilla | Reemplazar 14 cursors + 31 loading + logos `MU-logo*`/`Webzenlogo*` + fuente | Wave 5 (`oleada-1-chrome-audio-100`) |
| **Shadow Knight base (V4)** | V3 rechazada por pixel art | Fix global (`Enhanced`, `Aniso=16`, `AA=8`) + V4 `2048×2048 MUX\x02` sin pixel art, rostro iluminado, botas oscuras | Wave 3 (`piloto-sk-v4-graficos`) |
| **Otras 6 clases base** | Pendientes (compuerta levantada 01:55) | Repintar 6 clases provisionales sobre plantilla HQ (`2048×2048`), ropa real, sin túnicas en Sage/Witch, sin armas/alas/mascotas pegadas | Wave 4 (`clases-6-provisionales`) |
| **Sets multicolor con casco (105 sets / 630 piezas)** | Solo mockups + catálogo | Piloto SK (set multicolor + espada + escudo + alas + brillo `+9..+13` Excelente), luego masa | Wave 6+ (`piloto-sk-sets-poderes`) |
| **Kits universales (21, incl. Despertar Solar)** | Solo mockups | Falta piloto de alas invisibles + aura + círculo solar | Wave 8+ |
| **70 Poderes (iconos/efectos/sonidos/anim)** | 10 SK offline (bug OZJ 24B detectado) | Arreglar header 24B OZJ, instalar e inyectar en cliente SK; luego 6 clases restantes | Wave 6+ |
| **8 Mapas 256×256 (terreno/luz/minimapa)** | Sincronizados en cliente + BD | Verificar visualmente los 8 en cliente real (incl. Islas del Cielo sin exclusión) | Wave 1 + Wave 7 |
| **Objetos y edificios de los 8 mapas (`Object1..39`)** | Objetos plantilla Webzen filtrados | Reemplazar texturas/modelos de casas, fuente, árboles, faroles, puentes y cielo | Wave 8+ |
| **55 Monstruos + 38 NPCs** | Población 886 lista en SQL sin aplicar | Aplicar SQL 886/38 + repintar texturas/modelos sobre plantilla por oleadas | Wave 7 (`oleada-3-monstruos-npc-valle`) |
