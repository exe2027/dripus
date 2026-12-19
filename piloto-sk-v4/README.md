# DRIPUS — Piloto Shadow Knight HQ V4 (`gemini/piloto-sk-v4-graficos`)

Fecha: 2026-12-19.

## Qué se corrigió respecto a V3 (rechazada por pixel art)
1. **Arreglo gráfico global verificado en `MuError.log`:**
   - Cliente anterior: `Look Classic` → `0 mipmapped` (causa principal del pixel art).
   - Cliente actual: **`Look=Enhanced`, `Anisotropy=16`, `Antialiasing=8` (8× MSAA), `EdgeSmoothing=1` (FXAA), `PostProcessing=1`, `1600×900`**, **`1718/1718` texturas de mundo mipmapped** (`396 HDR scene pipelines at 8x, R11G11B10`).
2. **Textura nativa `2048×2048 MUX\x02`** (`skin_hq_class02.OZJ`, `802 KB`, **`errs: []`** en `MuError.log` — cargó sin fallback ni errores de decodificación).
3. **Pintado suave anti-aliased sin ruido fino (V4):**
   - Eliminada la cota de malla de `12px` y el ruido de alta frecuencia `128×128` que pixelaban en V3.
   - Placas grandes y biseladas con oro bruñido ancho, tela carmesí limpia, **Gota de Rubí** facetada legible desde cámara de juego.
   - **Rostro cálido claramente iluminado**, ojos expresivos, cejas suaves y cabello castaño oscuro por mechones (cero cicatriz espejo).
   - **Botas estrictamente oscuras** (carbón/obsidiana + correas de cuero café + bronce oscuro, con **clamp de luminancia `≤ 92`** para evitar reflejos blancos).
   - **Capas separadas intactas:** manos vacías, espalda limpia, cero alas/arma/escudo/set/mascota pegados.

## Verificado visualmente en cliente real (`out/`)
- `v4_zoom_validacion.png` — **PASA:** comparativa cercana en Selección y Plaza (`Valle de las Quests`); cero pixel art, rostro legible, botas oscuras no blancas.
- `v4_seleccion.png` — **PASA:** `DRIPUS — Elige a tu héroe`, `test0Dk (Shadow Knight 1)`.
- `v4_mundo_frente.png` — **PASA:** `Valle de las Quests (132, 122)`, `Bienvenido a Valle de las Quests`, ambos orbes HP/MP esféricos, minimapa circular dorado.
- `v4_mundo_espalda.png` / `v4_inventario.png` — **PASA (espalda y caminando):** espalda limpia sin objetos pegados.
- `v4_ventana_m_8_mapas.png` — **PASA (8 mapas):** la ventana `M` muestra **exactamente los 8 mapas Dripus** (`ValleQuests 1`, `CumbresHeladas 40`, `CiudadSumergida 80`, `SelvaOscura 120`, `DesiertoCeniza 150`, `IslasDelCielo 180`, `VolcanInfernal 200`, `MazmorraInframundo 250`).

## Defectos menores honestos aún visibles
- En `v4_ventana_m_8_mapas.png` el aviso flotante de texto del servidor aún menciona `Bóveda de Lorencia: (173, 95)` (texto heredado del servidor) y la cabecera `Mapa / Mín. Nivel / Costo` + `MazmorraInframundo` queda algo justa horizontalmente (se ensancha en Oleada 5).
- El cursor aún es el guantelete plantilla (se reemplaza en Oleada 5 Chrome + Audio 100%).
- **Estado:** pendiente de juicio visual final de Sebastián; los 6 personajes restantes se replican en paralelo como **versión provisional** (orden 01:55).
