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

## 4. Qué NO se subió al repo
- Nada de `MuMain/`, `OpenMU/`, `tools/` (incluyendo `tools/backup_hq_skins/` y `tools/bmd_debug/ref_layout_local.png`), binarios `.exe`, assets de Webzen ni secretos.
