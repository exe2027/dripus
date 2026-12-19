# DRIPUS — Piloto comparativo: Shadow Knight Repintado (plantilla HQ) vs TripoSR

Rama: `gemini/piloto-sk-repintado` (creada desde `origin/main` `40b80ab`; **`main` intacta en `71dd860`**).
Sigue la orden vigente de `INSTRUCCIONES-PARA-GEMINI.md` (2026-12-18 23:52 y 23:55): **reemplazar sobre la plantilla, piloto primero, NO replicar a las otras 6 clases hasta el sí del dueño**.

## 1. Método aplicado (sin TripoSR)

- **Plantilla geométrica y rig nativos:** `Data/Player/Updated/{Helm,Armor,Pant,Glove,Boot}Class02.bmd` (`1,407` triángulos, `510` solo para la cabeza, rig `Bip01` y animaciones nativas exactas), activada con `UseS6PlayerModels=0` en `config.ini`.
- **Textura 100% original DRIPUS (`1024×1024`, 16× más resolución que los `256×256` base):** `out/dripus_sk_hq_1024.png` → `MuMain/Data/Player/skin_hq_class02.OZJ` (189 KB, encabezado exacto 24B verificado con PIL; respaldo original en `tools/backup_hq_skins/`, ignorado por git).
- **Aislamiento exacto por slot UV (`analizar_uv_hq_class02.py` + `repintar_sk_hq.py`):** cada isla (`Helm`, `Armor`, `Pant`, `Glove`, `Boot`) se pinta por separado usando `uv_maps_hq_class02.npz` (evita sangrado cruzado: cero piel en el hombro derecho y cero raya dorada en el pelo).
- **Identidad visual DRIPUS (NO café barroso, NO diseño MU):**
  - Acero obsidiana/grafito cepillado, cuero negro carbón, acentos carmesí sangre profundos, bronce-dorado envejecido (sin bandas amarillas planas) y emblema **Gota de Rubí** en el pecho.
  - Mangas blindadas completas (eliminados los brazos desnudos de la plantilla DK), pantalón completo de combate (eliminado el taparrabos MU), espalda dorsal limpia con costura central, cabello oscuro con mechas y nuca 100% cubierta, rostro masculino dark-fantasy pintado con sombreado Gaussiano y cejas decididas, manos vacías en tono piel cálido legible, botas con grebas, hebillas bronce y puntera con brillo legible sobre los adoquines oscuros.

## 2. Veredicto comparativo honesto en cliente real (`1280×720`)

| Criterio | TripoSR anterior (`UseS6PlayerModels=1`) | Plantilla HQ Repintada (`UseS6PlayerModels=0`) |
|---|---|---|
| Selección de personaje (`comparacion_seleccion_triposr_vs_repintado.png`) | Café/barroso, rostro borroso, pies casi fundidos al piso oscuro | **PASA claro:** acero obsidiana/carmesí/bronce nítido, Gota de Rubí legible, rostro y cabello definidos, pantalón/botas/pies/manos completamente legibles, sin arma/escudo/alas |
| Mundo caminando (`comparacion_mundo_triposr_vs_repintado.png`) | **FALLA grave:** la pantorrilla/bota derecha se recorta y desaparece al caminar (`zoom_mundo2_triposr.png`); aspecto borroso | **PASA claro:** ambas piernas, ambos pies, ambas manos vacías, espalda dorsal limpia y nuca cubierta 100% sólidas y legibles sobre adoquines nocturnos (`zoom_mundo2_repintado.png`) |
| Capas separadas / nada pegado | OK | OK (sin arma, escudo, alas, set ni mascota pegados) |
| Animaciones y calce nativos | Parcial (separa hombro / recorta pierna en caminata) | **OK exacto** (hereda rig `Bip01` y animaciones nativas HQ) |

### Video y láminas generadas
- Video real: `out/video_sk_repintado_cliente.mp4` (`7.76 MB`, `1280×720`, login DRIPUS → selección → caminando en plaza).
- Prevalidación 3D (`player.bmd` Action 1): `out/prevalidacion_sk_repintado.png`.
- Comparación selección: `out/comparacion_seleccion_triposr_vs_repintado.png`.
- Comparación mundo: `out/comparacion_mundo_triposr_vs_repintado.png`.
- Capturas completas: `out/sel_repintado_full.png`, `out/mundo_repintado_1.png`, `out/mundo_repintado_2.png`, `out/mundo_triposr_2.png` y zooms `out/zoom_*`.

## 3. Defectos que siguen pendientes (sin redondear)

1. **Aún NO es arte final 1:1 del mockup de concept art:** la plantilla HQ tiene `1,407` triángulos; aunque se lee muchísimo mejor que TripoSR, el rostro en `1280×720` a distancia de selección aún es low-poly pintado (no nivel render 2D del mockup) y la hombrera izquierda sigue siendo asimétrica (una sola hombrera en la malla base `Updated/ArmorClass02.bmd`).
2. **Textos heredados del cliente precompilado `Main.exe v1.51.0`:** en `mundo_repintado_1.png` aparece el banner grande de `lorencia`, el HUD superior/chat siguen diciendo `lorencia` / `Bienvenido a lorencia`, y la selección muestra `caballero oscuro 1`. Además quedan `MU Online` (título de ventana), `Webzen` (pie login) y `zen`. Resolver esto al 100% requiere **recompilar `Main.exe`** (toolchain ya listo en este PC: **Visual Studio 2022 Build Tools `VCTools` instalado exit 0**, `ninja 1.13.2`, `C:\vcpkg\vcpkg.exe`, `dotnet 10.0.405` y `tools/MuMain-src/` clonado con `cliente-codigo/parche-dripus-cliente.patch` aplicado limpio).
3. **Edificios y fuente de `World1`:** el suelo ya es adoquín nocturno, pero las mallas 3D de la taberna y la fuente del dragón siguen siendo `Object1/`.
4. **En `sel_repintado_full.png` el cursor quedó sobre el logo DRIPUS** (no tapa al personaje, solo detalle menor de captura).
5. **Solo `test0Dk` (Shadow Knight base) fue repintado en este piloto.** Las otras 6 clases y evoluciones (`Blade Warden`, `Blade Sovereign`, `Dark Sage`, `Elf Huntress`, `Ice Knight`, `Viking`, `Orc Brute`, `Witch`) **no se tocaron todavía**, respetando `INSTRUCCIONES-PARA-GEMINI.md`.

## 5. V3 Alta Definición (PBR-baked relief) — respuesta al juicio de Sebastián

Juicio recibido: *"le gustó cómo quedó, pero quiere mayor definición... placas con bordes definidos, remaches, correas, pliegues de tela, musculatura sombreada, rostro y pelo con más definición, guantes y botas marcados — nada de superficies planas ni borrosas."*

- **Cambios en `repintar_sk_hq.py` (V3):** motor de relieve PBR-baked (`shade_with_heightmap` con heightmap `1024×1024` → normales tangentes → luz clave cálida + rim fría + AO de grietas + edge-wear metálico).
  - Pecho/espalda: cota de malla en uniones, lames pectorales y dorsales articulados, correas cruzadas con doble costura pespunteada, remaches 3D, Gota de Rubí facetada y biselada.
  - Hombrera/mangas: 3 capas escalonadas, musculatura sombreada de deltoides/bíceps bajo cuero acolchado con diamantes en relieve, bandas de acero y remaches.
  - Guantes/manos: brazales articulados, doble correa con remaches, protectores de nudillos, manos vacías con tendones y dedos separados sin halo gris.
  - Pantalón: escarcelas remachadas, pliegues profundos de tela, sombreado muscular de muslos, correas de muslera y rodilleras multicapa.
  - Botas: cresta central brillante en espinillera, 3 correas pespunteadas con hebillas 3D, puntera de acero biselada con desgaste y suela estriada gruesa.
  - Rostro/cabello: cejas firmes separadas, ojos con iris/pupila/brillo, barba corta texturizada (folículos), cuello muscular y mechones individuales de cabello (sin cicatriz duplicada simétricamente).
- **Textura V3:** `out/dripus_sk_hq_1024.png` → `skin_hq_class02.OZJ` (`383 KB`, `1024×1024`, 24B hdr OK).
- **Láminas Antes (V2) vs Después (V3) en cliente real (`1280×720`, `UseS6PlayerModels=0`, solo HQ):**
  - `out/comparacion_sk_v2_vs_v3_seleccion.png`: **PASA claro** — salto enorme de definición en coraza, cota de malla, hombrera, correas, mangas, rodilleras y botas; manos vacías legibles.
  - `out/comparacion_sk_v2_vs_v3_mundo.png` y `out/sk_v3_frente_y_espalda_mundo.png`: **PASA claro** — frente y espalda con relieve metálico nítido, botas y manos legibles sobre los adoquines oscuros.
  - `out/mundo_v3_abierto.png`: inventario abierto confirma **0 ítems equipados** (alas/arma en la mochila, nada pegado al cuerpo).
- **Defectos menores honestos que siguen en V3:** en `mundo_v3_abierto.png` se coló un texto temporal de chat (`vvvvbbv`) al perder/recuperar foco durante la captura automática; todavía salen `lorencia`, `ZEN`, `caballero oscuro`, `MU Online` y `Webzen` del binario precompilado (se resuelven en el siguiente frente `gemini/paquete-muse-mapas-loc` al aplicar `paquete-muse/` y recompilar `Main.exe`).

