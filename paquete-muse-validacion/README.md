# DRIPUS — Validación Paquete Muse + Nuevo `Main.exe` (`gemini/paquete-muse-mapas-loc`)

Fecha: 2026-12-19.

## Qué se compiló, aplicó y verificó en cliente real
1. **`Main.exe` Win64 Release compilado desde código propio (`3c9b548` + `cliente-codigo/parche-dripus-cliente.patch` + `loc-overlay-dripus`):**
   - Tamaño: `37,151,744 B`, instalado en `MuMain/` con respaldo previo en `tools/backup_main_exe/`.
   - **Barra de título real:** **`DRIPUS`** (sin `MU Online`).
   - **Arreglo gráfico global verificado en `MuError.log`:** la causa exacta del aspecto pixel art en el cliente anterior era `Look Classic` → `0 mipmapped`. Con el nuevo ejecutable y config global (`Look=Enhanced`, `Anisotropy=16`, `Antialiasing=8`, `EdgeSmoothing=1`, `PostProcessing=1`, `1600×900`):
     - `Texture filtering (world loaded): Enhanced, anisotropy 16; 1718 world textures (1718 mipmapped)` (100% mipmapped).
     - `Anti-aliasing at start-up: 8x multisampling`.
     - `396 HDR scene pipelines at 8x, R11G11B10`.
2. **Mapas y localización (`Maps.json`, `Warps.json`, `gate.bmd`, `Look.json`, `dripus-db`):**
   - 8 mapas `256×256` sincronizados con `integrar_mapas.py`, `plaza_nocturna.py`, `arte_final_a/b/c.py` y `gate.bmd` (`400–419`).
   - **`Maps.json` corregido (campo `"maps"`):** `lorencia` eliminado del HUD superior y del chat de bienvenida (`Valle de las Quests (123, 113)` y `Bienvenido a Valle de las Quests` verificados en captura real).
   - **`Look.json` mapa 0 ajustado** (`mood.base=0.82`, `figures=1.05`, `sun=0.52`) para plaza nocturna atmosférica y legible.
   - **`config."WarpInfo"` en `dripus-db` respaldado (`WarpInfo_backup_pre8`, 40 filas) y podado a solo 8 mapas Dripus** (`1 / 40 / 80 / 120 / 150 / 180 / 200 / 250`) y `dripus-openmu` reiniciado.
3. **Interfaz DRIPUS (`themes/dripus` + minimapa circular):**
   - Login gótico con logo DRIPUS (`01_login_dripus.png`) y modal `Cuenta / Clave / ENTRAR` (`01b_login_modal.png`).
   - Pantalla de selección `DRIPUS — Elige a tu héroe` (`02_seleccion_sk_hq_v3.png`).
   - Orbes HP (rojo) y MP (azul) corregidos en `main_frame.rcss` (`overflow: hidden; clip: always;`, ya no sale cuadrado el orbe azul).
   - Minimapa circular dorado en esquina superior derecha (`corner_minimap.rml` + `themes/dripus/corner_minimap.rcss`, con comentario `bound-geometry`).
   - `lucky_coin.rcss` faltante copiado desde `modern/` a `dripus/`.
4. **Audio original DRIPUS:** `875` WAV + `43` pistas de música sintetizadas e instaladas en `MuMain/Data/{Sound,Music}` (`391` archivos cargados en `SoundFiles.json` sin errores de audio). Quedan 4 WAV coreanos heredados fuera del overlay que se eliminan en la oleada Chrome + Audio 100%.

## Capturas verificadas imagen por imagen (`out/`)
- `01_login_dripus.png` — **PASA:** barra `DRIPUS`, catedral gótica nocturna, botón `Dripus`, cero `MU Online`/`Webzen`.
- `01b_login_modal.png` — **PASA:** modal `Cuenta / Clave / ENTRAR`, paleta obsidiana/oro.
- `02_seleccion_sk_hq_v3.png` — **PASA (base UI):** `DRIPUS — Elige a tu héroe`, `test0Dk` (`Shadow Knight 1`). *(Nota: las texturas de DW/Elfa/DL aún son plantilla antes de Oleada 4; las botas de SK V3 aún se ven claras y se corrigen en **SK V4**.)*
- `04_valle_plaza_nocturna_orbes.png` — **PASA:** `Valle de las Quests (123, 113)`, `Bienvenido a Valle de las Quests`, ambos orbes HP/MP esféricos, minimapa circular dorado con NPCs/fuente, iluminación nocturna legible.

## Pendiente honesto (no ocultado)
- Ventana `M` con 8 mapas y panel de inventario (`Oro`) no quedaron en captura limpia en esta corrida porque la pulsación `Esc` abrió `MENÚ DEL SISTEMA` y `Alt+Tab` apareció brevemente en `03`; **se validan visualmente en la siguiente corrida**.
- El cursor en pantalla aún es el guantelete plantilla (se reemplaza en Oleada 5 Chrome + Audio 100%).
- Textos residuales de plantilla en selección de clases (`Mago Oscuro 1`, `Elfa 1`, `señor oscuro 1`) y algunos avisos de servidor (`I have nothing to do for you`, `Happy Hour`, `Crywolf`).
- **Shadow Knight V3 sigue pendiente de reemplazo por V4** (sin pixel art, `2048×2048 MUX\x02`, rostro iluminado, botas oscuras no blancas).
