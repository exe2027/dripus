# DRIPUS — Piloto Shadow Knight → Blade Warden → Blade Sovereign

Rama: `gemini/piloto-shadow-knight` (creada desde `main` y actualizada con merge de `main` `71dd860`; **`main` intacta**).

## 1. Verificación de mockups canónicos (punto 1)

- `main` actualizada hasta `71dd860` (`Dripus: manifiesto 61 y README/handoff sets con cascos canonicos`).
- Reconstrucción verificada con `python mockups/reconstruir_mockups.py`: **`OK 61/61 mockups reconstruidos y verificados SHA256`**.
- Serie canónica de sets: `mockups/mockup-sets-15/multicolor-con-cascos/` (105/105 con casco; revisada la hoja `shadow-knight-15-sets-multicolor-con-cascos.webp`).
- Logo oficial aplicado al cliente local: `mockups/identidad/logo-dripus.png` (cabeceras `.OZT` 4B y `.OZJ` 24B verificadas con PIL).

## 2. Pipeline 3D local en NVIDIA GeForce GTX 980M (CUDA)

- **Herramientas verificadas en este PC:** Blender `5.3.1`, FFmpeg `9.1`, Docker `29.6.1`, PyTorch `2.5.1+cu118` (`CUDA: True`, NVIDIA GeForce GTX 980M 8 GB VRAM), TripoSR local (MIT) con `transformers==4.46.3` y `tokenizers==0.20.3`.
- **Referencias A-pose limpias:** `refs/01_shadow_knight_base.jpg`, `refs/02_blade_warden_base.jpg`, `refs/03_blade_sovereign_base.jpg` + 4 piezas equipables separadas (`refs/ref_casco_sovereign.jpg`, `refs/ref_espada_oathbreaker.jpg`, `refs/ref_escudo_bastion.jpg`, `refs/ref_alas_epicas.jpg`).
- **Modelos `.glb` finales (`out/glb_final/`):**
  - 3 cuerpos base riggeados (sin alas, sin arma, sin escudo, sin casco, sin mascota; pantalón y botas completos visibles): `shadow_knight_base.glb` (934 KB), `blade_warden_base.glb` (948 KB), `blade_sovereign_base.glb` (1034 KB).
  - 4 piezas equipables separadas: `sk_casco_sovereign.glb` (914 KB), `sk_espada_oathbreaker.glb` (411 KB), `sk_escudo_bastion.glb` (905 KB), `sk_alas_epicas.glb` (691 KB).

## 3. Validación visual 3D Cycles GPU (imagen por imagen)

| Archivo | Qué muestra | Veredicto honesto |
|---|---|---|
| `out/renders/validacion_3_evoluciones_base.png` | Shadow Knight → Blade Warden → Blade Sovereign sin ítems | **PASA** (frente nítido, marca carmesí en mejilla, gema rubí en frente, pantalón/botas visibles, sin ítems pegados) |
| `out/renders/validacion_capas_equipables.png` | Base → +Casco → +Espada/Escudo → +Alas Épicas | **PARCIAL** (espada/escudo/alas épicas excelentes sin recortes; el yelmo queda parcialmente hundido en el cabello frontal) |
| `out/renders/closeup_pies_botas.png` | Primer plano de piernas, pantalón y botas (3 bases) | **PARCIAL** (costuras, rodilleras y filigrana nítidas; ligero reborde gris en talones/borde exterior por proyección frontal) |
| `out/renders/closeup_manos.png` | Primer plano de manos vacías, antebrazos y cinturón | **PARCIAL** (manos vacías sin arma ni escudo; interior de dedos muestra color gris de fondo `rembg`) |
| `out/renders/closeup_espalda.png` | Vista trasera completa (3 bases sin alas) | **NO PASA como arte final** (nuca mapeada a píxel erróneo: color piel en SK/BW y rojo gema en Blade Sovereign; espalda muestra proyección frontal espejada) |
| `out/renders/vista_seleccion_sin_armas_ni_alas.png` | Composición oscura estilo selección (3 bases limpias) | **PASA** (sin armas ni alas pegadas) |

## 4. Docker aislado y video real en cliente `MuMain`

- **Docker aislado de otros proyectos:** proyecto Compose `-p dripus` con contenedores `dripus-db`, `dripus-openmu`, `dripus-nginx` y volumen nuevo `dripus_dbdata` (el volumen `all-in-one_dbdata` del proyecto externo no se borró ni se mezcló).
- **Verificación en `dripus-db`:** `total_accounts = 20` (solo plantilla OpenMU), **0 cuentas externas** (`BITSONER`, `xdxd`).
- **Personaje de prueba `test0Dk`:** slots equipados `0..11` eliminados (`DELETE 6`) y movido a plaza despejada `(125, 125)` para aparecer sin arma ni alas en selección y visible en el mapa.
- **Video real grabado (`out/video_piloto_shadow_knight_cliente.mp4`, 13.92 MB, 1280×720):**
  - `01_login_dripus.png` y `03_dialogo_login.png`: logo oficial **DRIPUS** en oro/rubí sobre escena 3D (cero logo MU), diálogo `DRIPUS [Dripus-1 (no PvP Oro)]` en español y botón `DE ACUERDO` corregido en una sola línea (`cliente-overlay/tema-interfaz-dripus/login.rcss`).
  - `04b_test0Dk_seleccionado.png`: pantalla `DRIPUS — Elige a tu héroe`, `test0Dk` seleccionado **sin arma, sin escudo y sin alas**.
  - `05_mundo_inicio.png` → `06_caminando_1.png` → `08_caminando_3.png` → `10_caminando_5.png`: **`test0Dk` 100% visible y caminando**: `lorencia (125,125)` → `(127,126)` → `(124,128)` → `(127,126)`.

## 5. Qué NO pasa todavía (honesto, sin redondear)

1. **El modelo 3D propio de Shadow Knight aún NO se muestra dentro de `Main.exe v1.51.0`:** comprobado en el binario precompilado que la tabla `ModelFiles.json` (548 entradas) solo permite reemplazar **monstruos y NPC**, **no** `MODEL_PLAYER` ni `MODEL_BODY_ARMOR/HELM/PANTS/GLOVES/BOOTS`. Verlo dentro del cliente real exige compilar MuMain desde código fuente con el parche C++ propio de Dripus (`cliente-codigo/parche-dripus-cliente.patch`, pendiente en el repo).
2. **Residuos MU/Webzen en el binario precompilado `v1.51.0`:** título de ventana `MU Online` (`1 UTF-8 / 125 UTF-16LE` en `Main.exe`), pie `(c) Copyright 2001 Webzen` (`4 UTF-8 / 8 UTF-16LE` en `Main.exe`) y etiqueta de mapa `lorencia` (exige recompilar con `MU_LOCALIZATION_OVERLAY_DIR` y aplicar terrenos propios de los 8 mapas).
3. **Interfaz en mundo:** en `05..10` aparece una pequeña caja rectangular con cuadros amarillos sobre el lado izquierdo (defecto del overlay de tema `dripus` sobre `v1.51.0`).
4. **Espalda y bordes de proyección 3D:** `closeup_espalda.png` **no pasa** para replicar en masa (hay que generar vista trasera/lateral o pintar espalda dedicada), los dedos internos y talones muestran leve borde gris, y el casco debe escalarse/ajustarse para no hundirse en el cabello frontal.
5. **Primera pasada procedural descartada:** `build_shadow_knight_piloto.py` quedó en el historial del experimento pero fue rechazada por aspecto plástico; los modelos válidos son los generados con `run_triposr_gtx980m.py` + `rig_y_validar_piloto.py`.
