# Dripus — frente herramientas sin Neon (20-dic-2026)

Reglas cumplidas: nada de MuMain/Data Webzen ni secretos en el repo; a Colab
solo PNG propios; cliente no tocado (sin flock necesario); Mazat no duplicado
(otro frente). VM: 4 CPU, 7,8 GB RAM, **sin GPU** (`nvidia-smi` ausente).
PC dueño: GTX 980M 8 GB.

## Veredicto por herramienta

| # | Herramienta | Licencia | Pasa / No pasa | Evidencia |
|---|---|---|---|---|
| 1 | TRELLIS.2 (Microsoft) casco/arma 512 | MIT código+pesos (deps nvdiffrast con términos propios) | **NO PASA hoy / LISTO para Colab** | Exige Linux + NVIDIA ≥24 GB (A100/H100; L4 24 mínimo). T4 16 no sirve, 980M 8 tampoco. En esta VM no hay sesión Colab verificable sin arrancar un runtime (eso ya consume), así que **no se quemó ni una unidad**. Notebook+script con compuerta dura listos y probados: sin GPU aborta exit 2 antes de instalar. Inputs propios 1024² fondo transparente (renders del GLB propio; los iconos 256 con marco/silueta se descartaron como input). |
| 2 | xulek/muonline-bmd-viewer 1.1.0 | ISC | **PASA como visor (no ejecutado aquí)** | TypeScript+Three.js+Vite, Node ≥22 (VM tiene 24): visor BMD con texturas OZJ/OZT, animaciones, huesos, Character Viewer con slots casco/armadura/arma/alas y brillo +0..+15, export GLB/PNG/GIF, panel diagnóstico (vértices/huesos/clips). Clonado y leído; **no se compiló/ejecutó en la VM** porque el contenido clonado no pasó la revisión de riesgo de ejecución del entorno. Inspección de plantilla hecha por otra vía (parser propio, abajo). Uso correcto: inspección local; el export GLB de un BMD de plantilla NO vuelve propio ese asset. |
| 3a | Material Maker | MIT | **PASA en PC dueño, NO en VM** | Binario Linux/Win gratis (itch; Steam de pago). Es autoría procedural de materiales PBR por nodos; pintura 3D experimental, no es pintor a mano. En VM sin GPU/EGL (Blender EEVEE ya falla por `libEGL.so.1`) no es viable. Sirve para generar mapas (rugosidad/metal/normal) desde las máscaras de zona. |
| 3b | ArmorPaint | zlib (fuente); binarios oficiales US$19 | **PASA en PC dueño si se paga/compila, NO gratis-listo** | Pintor PBR por capas sobre el modelo (lo más cercano a Substance). Fuente libre pero compilarlo (Kinc/C, GPU) no es viable en esta VM ni trivial en la 980M; builds no redistribuibles según comparativas. Decisión de gasto del dueño, no se compró nada. |
| 3c | Repintado por zonas (script propio) | propio | **PASA (probado)** | `scripts/repintado_zonas.py` sobre casco Shadow propio: zonas rubí 0,77% / dorado 3,47% / acero 16,75% / oscuro 71,39% (la textura 1024² es mayormente fondo UV sin usar), máscaras PNG importables en Material Maker/ArmorPaint y GLB repintado reinyectado. Render antes/después en hoja de evidencia: acero más azulado, rubí/dorado vivos; cambio sutil, no arte final. Esto reemplaza la rampa de luminancia provisional por zonas reales. |
| 4 | UniRig (VAST-AI/Tsinghua) | MIT código+checkpoint HF | **NO PASA local, plan B Colab** | Oficial: CUDA ≥8 GB VRAM, Python 3.11, PyTorch, spconv+flash_attn+torch_scatter. VM sin GPU: imposible. 980M 8 GB = mínimo exacto pero Maxwell sin flash-attn (requiere Ampere+) y spconv de su época: no realista. Además para Dripus el rig correcto es heredar el de la plantilla (56 huesos), no predecir uno nuevo; UniRig solo serviría para monstruos/NPC propios sin plantilla, en la misma sesión Colab ≥24 GB del piloto TRELLIS si sobra tiempo. Sucesor SkinTokens anotado, no probado. |
| 5 | glTF Transform 4.5.1 | MIT | **PASA (probado, el ganador del frente)** | Instalado en VM. Casco: 2.138.760 → 200.776 B (-91%, webp 512+meshopt) y arma: 603.752 → 59.612 B (-90%), `validate` sin errores (solo info: validador no conoce EXT_meshopt). Conservador (dedup+prune+resize 512, sin extensiones): casco 1.322.796 B, arma 341.316 B. `simplify --ratio 0.08 --error 0.01`: casco 25.864 → 2.068 tris y la silueta se mantiene en render. Ojo: meshopt/webp exigen decodificador en el destino; para el conversor a BMD usar la variante conservadora + simplify. |

## Inspección BMD plantilla (local, solo estadísticas)
Parser propio del proyecto, sin copiar assets: pieza de armadura masculina
plantilla = 4 meshes, 126 vértices, 156 tris, 56 huesos (46 reales), 1 acción
de 1 key; espada plantilla = 1 mesh, 42 vértices, 68 tris, 1 hueso.
Contraste que manda: el casco propio tiene 25.864 tris (≈165× una pieza de
plantilla). Sin `simplify` a ~1–2k tris por pieza, ningún set entra bien al
cliente; con simplify+optimize sí es viable.

## Siguiente piloto exacto (uno solo)
**Piloto TRELLIS.2 casco Shadow 512 en Colab**, en este orden:
1. Abrir `trellis-colab/TRELLIS2-casco-arma-shadow-512.ipynb` en Colab con la
   cuenta del dueño, runtime GPU, subir los 2 PNG propios.
2. La compuerta imprime la GPU: si es T4/<24 GB aborta sola → detener runtime
   y reportar; si es L4/A100/H100 corre casco+arma a 512³ (no 1024).
3. Descargar los 2 GLB, detener el runtime, anotar unidades gastadas.
4. Acá: `gltf-transform simplify` a ~2k tris + optimize conservador, render
   contra mockup y contra el casco actual, y recién ahí cliente real con
   `flock /tmp/dripus-client.lock`. Sin sí del dueño no se replica a sets.
Si Colab nunca da ≥24 GB: el camino que ya pasa hoy es plantilla repintada
por zonas (3c) + simplify/optimize (5), sin esperar GPU.

## Paquete local (binarios no van al repo por el límite UTF-8 del push)
`~/workspace/dripus-herramientas/`: evidencia/hoja-herramientas.jpg,
pruebas-glb/ (original/optimize/conservador/simplify + inspect/validate),
repintado-zonas/ (máscaras, basecolor antes/después, GLB repintado),
trellis-colab/ (notebook, script, 2 inputs PNG), bmd-inspeccion/ (stats
locales con nombres de textura de plantilla: NO subir), tools/ (clones e
instalación glTF, no subir).
