# DRIPUS — Piloto Shadow Knight → Blade Warden → Blade Sovereign

Rama: `gemini/piloto-shadow-knight` (creada desde `main` y actualizada con merge de `main` `71dd860`; **`main` intacta**).

## 1. Verificación de mockups canónicos

- `main` actualizada hasta `71dd860` (`Dripus: manifiesto 61 y README/handoff sets con cascos canonicos`).
- Reconstrucción verificada con `python mockups/reconstruir_mockups.py`: **`OK 61/61 mockups reconstruidos y verificados SHA256`**.
- Serie canónica de sets: `mockups/mockup-sets-15/multicolor-con-cascos/` (105/105 con casco).
- Logo oficial aplicado al cliente local: `mockups/identidad/logo-dripus.png` (cabeceras `.OZT` 4B y `.OZJ` 24B verificadas con PIL).

## 2. Pipeline 3D local (GTX 980M CUDA) + Exportador nativo BMD v10

- **Herramientas verificadas en este PC:** Blender `5.3.1`, FFmpeg `9.1`, Docker `29.6.1`, PyTorch `2.5.1+cu118` (`CUDA: True`, NVIDIA GeForce GTX 980M 8 GB VRAM), TripoSR local (MIT).
- **Atlas frontal+trasero `1024×1024` (`rig_y_validar_piloto.py`):**
  - Mitad izquierda (`U ∈ [0.008, 0.492]`): referencia frontal recortada + dilatación RGB de 20 pasadas tras erosión de 1 px.
  - Mitad derecha (`U ∈ [0.508, 0.992]`): espalda coherente con cabello oscuro texturizado en toda la nuca (cero piel, cero gema roja), placas dorsales oscuras con costura central, cinturón trasero liso (sin hebilla ni rubí frontal) y corvas oscuras.
- **Modelos `.glb` finales (`out/glb_final/`):**
  - 3 evoluciones base riggeadas (sin alas/arma/escudo/casco/mascota; pantalón y botas completos visibles): `shadow_knight_base.glb` (1481 KB), `blade_warden_base.glb` (1507 KB), `blade_sovereign_base.glb` (1595 KB).
  - 4 piezas equipables separadas: `sk_casco_sovereign.glb` (1177 KB, escalado `0.50 m` y `+0.035 m` en Z), `sk_espada_oathbreaker.glb` (675 KB), `sk_escudo_bastion.glb` (1222 KB), `sk_alas_epicas.glb` (942 KB).
- **Exportación nativa BMD v10 para `Main.exe v1.51.0` (sin recompilar C++):**
  - `preparar_slots_bmd.py` (Blender 5.3.1): divide cada `.glb` escalado a `186.0` unidades MU en 5 slots anatómicos (`Helm`, `Armor`, `Pant`, `Glove`, `Boot`, ~`559–735` vértices y `685–910` triángulos por slot).
  - `exportar_bmd_v10.py`: respalda los 15 originales en `tools/backup_bmd/` (ignorado por git), descifra `player.bmd` (`BMD\x0c`) para obtener Action 1 (`PLAYER_STOP_MALE`) y alinea la A-pose mediante swing mínimo `q_between` sobre los ejes `Bip01`, exportando los 15 `BMD\x0a` (`*Class02.bmd`, `*Class202.bmd`, `*Class302.bmd`) con sus texturas `.OZJ` `1024×1024` (encabezado exacto 24B, `V_bmd = 1 - V_blender` verificado contra `HelmClass02.bmd`).
  - Prevalidación matemática con matrices reales de `player.bmd` Action 1: `out/renders/prevalidacion_bmd_action1.png`.

## 3. Parche local de `World1` → Valle de las Quests (Capital nocturna)

- Script: `parchear_mundo_valle_quests.py` (respaldo local en `tools/backup_world1/`, ignorado por git).
- Todos los `Tile*.OZJ` / `Tile*.OZT` de `MuMain/Data/World1/` reemplazados por texturas seamless de adoquines pizarra nocturna, cantería gótica, musgo oscuro, madera carbonizada y agua obsidiana inspiradas en `mockups/referencias/ciudad-plaza-ui.jpg`.
- `TerrainLight.OZJ` regradado a noche azul-acero con focos cálidos de antorchas en la plaza central `(134, 127)`.
- `lorencia.OZT` (`Data/Local/Spn/ImgsMapName/` y `Data/Interface/`, `166×90` RGBA, 4B hdr) reemplazado por cartel dorado **"VALLE DE LAS QUESTS — CAPITAL DRIPUS"**.
- `test0Dk` reposicionado en `dripus-db` en la plaza exterior abierta `(134, 127)` (5 tiles al oeste de la fuente central, fuera de la taberna, 0 ítems equipados en slots `0..11`).

## 4. Validación visual 3D y en cliente real (imagen por imagen)

### Renders Cycles CUDA (GTX 980M)
| Archivo | Qué muestra | Veredicto honesto |
|---|---|---|
| `out/renders/validacion_3_evoluciones_base.png` | Shadow Knight → Blade Warden → Blade Sovereign sin ítems | **PASA** (frente nítido, pantalón/botas completos, sin armas/alas) |
| `out/renders/validacion_capas_equipables.png` | Base → +Casco → +Espada/Escudo → +Alas Épicas | **PASA** (casco envuelve el cabello sin hundirse; espada, escudo y alas separados) |
| `out/renders/closeup_pies_botas.png` | Primer plano de piernas, pantalón y botas | **PASA** (costuras, rodilleras y filigrana nítidas; talones limpios) |
| `out/renders/closeup_manos.png` | Primer plano de manos vacías, antebrazos y cinturón | **PARCIAL** (manos vacías sin arma ni escudo; interior de la curva pulgar-índice aún retiene un leve resto gris de la malla TripoSR) |
| `out/renders/closeup_espalda.png` | Vista trasera completa (3 bases sin alas) | **PASA con salvedad menor** (nuca 100% cabello oscuro sin piel ni gema roja, espalda dorsal limpia sin pecho ni hebilla espejada; en SK/BW la malla raw TripoSR conserva una pequeña protuberancia dorsal y las líneas de ribete se ven ligeramente difusas) |
| `out/renders/vista_seleccion_sin_armas_ni_alas.png` | Composición oscura estilo selección (3 bases limpias) | **PASA** |
| `out/renders/prevalidacion_bmd_action1.png` | 5 slots `.bmd` exportados posados con `player.bmd` Action 1 | **PASA** (frente, perfil y espalda alineados; leve separación menor en unión hombro/cuello de perfil) |

### Video real en cliente `MuMain` (`out/video_piloto_shadow_knight_cliente.mp4`, 11.53 MB, 1280×720)
- `01_login_dripus.png` y `02_servidores.png`: logo oficial **DRIPUS** en oro/rubí sobre escena 3D (cero logo MU), servidores `Dripus-1..3 (no PvP Oro)`.
- `03_dialogo_login.png`: diálogo `DRIPUS [Dripus-1 (no PvP Oro)]` con botón `DE ACUERDO` en una sola línea.
- `04_seleccion_personaje.png` y `04b_test0Dk_seleccionado.png`: **`test0Dk` renderiza NUESTRO Shadow Knight 3D real** (no el Dark Knight antiguo de MU), con túnica de cuero oscuro/correas, pantalón y botas visibles, manos vacías, sin arma ni alas, junto a las otras clases vanilla para contraste directo.
- `05_mundo_inicio.png` → `06_caminando_1.png` → `08_caminando_3.png` → `10_caminando_5.png`: **`test0Dk` (nuestro Shadow Knight 3D) caminando al aire libre sobre adoquines nocturnos oscuros** (fuera de la taberna, junto a la fuente): `(134,127)` → `(136,129)` → `(137,125)` → `(135,127)`.

## 5. Qué sigue pendiente (honesto, sin redondear)

1. **Etiquetas de texto compiladas/heredadas en `Main.exe v1.51.0`:** en pantalla de inicio aparece `(c) Copyright 2001 Webzen`, la barra de ventana sigue siendo `MU Online`, y el HUD superior/chat aún muestran el texto `lorencia (134 , 127)` / `Bienvenido a lorencia` (viene de `Text`/servidor y recompilar `Main.exe` con overlay de localización sigue pendiente).
2. **Edificios y fuente de `World1` (`Object1/`):** el **suelo y la iluminación** ya son de plaza oscura nocturna (Valle de las Quests), pero las mallas 3D de la taberna y la fuente del dragón siguen siendo las originales de `Object1/`.
3. **Pequeño cuadro de UI amarillo en HUD izquierdo** en `05..10`: defecto menor del tema RmlUi `dripus` sobre `v1.51.0`.
4. **Detalle fino de manos interiores (gris residual) y protuberancia dorsal raw en SK/BW:** visibles solo en close-up extremo; para escalar a las otras 6 clases conviene refinar las máscaras de `rembg` / vistas traseras reales antes de TripoSR o pasar a malla con retopología limpia.
5. **Solo `test0Dk` (clase DK base) aparece con nuestro modelo en el video** porque `test0Dw`, `test0Elf` y `test0Dl` corresponden a otras clases fuera de este piloto (Shadow Knight / Blade Warden / Blade Sovereign sí quedaron exportados en `*Class02/202/302.bmd`).
