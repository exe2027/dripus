# Dripus — Protocolo ropa sola a 3D hand-painted (700 piezas)

700 = cascos 140 + guantes 140 + armaduras 140 + pantalones 140 + botas 140.
Regla madre: **piloto 1 pieza por tipo (viking-01 ×5) validado frente/perfil/espalda
antes de cualquier masa**. Masa por tipo, nunca los 700 de una: si un tipo falla,
se corrige ese tipo sin contaminar los demás.

## Por qué falló antes (causas verificadas en este proyecto)
1. Set completo con personaje: brazos pegados al torso → Hunyuan corta/fusiona,
   piezas flotando de perfil, espalda inventada, rombo repetido.
2. Rombo pecho/espalda: estaba **hardcodeado en el script de pintado**, no era Kaggle.
3. Textura intercambiada (viking-01/shadow-01): pairing modelo↔diseño sin verificar.
4. Plastilina borrosa: vertex colors como textura final + decimate antes de proyectar.
5. `transformers` 5.x renombró DINOv2 y mató los workers Kaggle en silencio.
Solución estructural: **solo la prenda, sin personaje** (ya hecho: 700 imágenes
1024×1024, fondo gris plano, luz plana) + este protocolo.

## Investigación (fuentes)
- Hunyuan3D: la imagen de entrada decide ~80% del resultado; un objeto centrado,
  silueta completa en cuadro, fondo plano/transparente, sin texto; entradas malas =
  espaldas derretidas y piezas flotando. Octree 256 preview / 384 detalle (memoria
  cúbica); post-proceso `remove_floaters` + reducir caras. Guardar imagen+seed+params.
  https://github.com/devlitus/simulator-lift/blob/HEAD/.codex/skills/hunyuan-3d-v21/SKILL.md
- Hunyuan3D-2 en Kaggle verificado: rembg → shape turbo → FloaterRemover →
  DegenerateFaceRemover → FaceReducer; decimar antes de pintar abarata el bake.
  https://github.com/h4ks-com/cloudbot/blob/HEAD/cloudbot/agent/skills/kaggle/hunyuan3d-texture.md
- Blender game-ready: limpiar piezas sueltas, guardar copia high, decimar a
  presupuesto, Smart UV con margen, bake Cycles Selected-to-Active (Diffuse solo
  Color), quitar luz horneada. https://klaygen.com/blog/ai-3d-model-game-ready-blender
- Bake: padding 16 px a 2048, extrusión 1–2% del tamaño, albedo sin luz/AO fuerte.
  https://skillmd.com/skills/anthonyhanba-boop/blender-texturing-baking.md

## Fase 0 — QA de entrada (VM, antes de Kaggle)
Por imagen, automático (`qa-700.json`): 1024×1024, esquinas ≈#808080, cobertura
de silueta 2–85%, margen ≥8 px (nada truncado en borde). Falla = regenerar imagen,
no forzar en Kaggle. Pairing por nombre exacto `<set>-<sufijo>.png` + sha256 en
registro; prohibido cargar por índice/orden de carpeta.

## Fase 1 — Forma gris en Kaggle (notebook por tipo)
Notebook: `dripus-ropa-sola-kaggle.ipynb`. Una corrida = un TIPO.
- `MODO="piloto"`: solo `viking-01-<sufijo>` de ese tipo. `MODO="masa"`: los 140.
- Versiones fijadas: `transformers==4.49.0`, `diffusers==0.32.2` (no tocar).
- 1 worker, log a archivo, sin barras de progreso, reanudable por sha256:
  si el GLB existe y el sha de la imagen coincide, se salta.
- Fondo: rembg solo si alfa opaco; validar cobertura alfa 2–85% y bbox con margen;
  si rembg se come la prenda (cobertura fuera de rango), fallback determinista:
  alpha por distancia al gris de esquina. Registrar método usado por pieza.
- Centrar y escalar silueta a ~86% del cuadro cuadrado (sin recortar).
- Hunyuan3D-2mini-turbo, steps=8, octree=380, seed determinista por id.
- Limpieza en este orden: FloaterRemover → islas → DegenerateFaceRemover → decimar.
  **Islas con criterio por tipo** (guantes/botas son pares: 2 componentes legítimos;
  armadura puede traer hombreras separadas; casco cuernos/cresta):
  conservar componente mayor + todo componente ≥1,5% de caras; registrar
  componentes antes/después y % borrado. Si se borra >5% o queda un componente
  grande desconectado (2–20%), la pieza queda marcada `revisar`, no `ok` silencioso.
- Presupuesto caras: casco 4000, guantes 4000, armadura 6000, pantalón 5000,
  botas 4000 (set ≈23k tris; la textura lleva el detalle, no la malla).
- Salida: `glb-gris/<id>.glb` + `registro.json` (sha imagen, seed, params,
  componentes, caras, segundos, estado) + zip. GLB gris sin textura a propósito.

## Fase 2 — Pintado hand-painted (VM, Blender)
Orden obligatorio (invertirlo causó la plastilina):
1. Proceso Blender nuevo por pieza (factory settings): cero caché entre piezas.
2. Verificar pairing: nombre GLB == nombre imagen y sha12 registrado.
3. Limpiar material y `color_attributes` heredados **antes** de proyectar.
   Prohibido cualquier emblema/gema/rombo fijo en el script.
4. Malla high: subdividir simple ×1, proyectar color del diseño (frente por normal
   -Y, espalda espejada por +Y, laterales mezcla), posterizar, saturación +18%,
   bandas de luz pintadas, delineado por curvatura suave. Espalda pintada siempre,
   nunca en blanco ni rombo.
5. Copia low: decimar al presupuesto del tipo, Smart UV (66°, margen 0,003 ≈
   padding 16 px a 2048), rebake Cycles EMIT Selected-to-Active a **difusa 2048**,
   cage extrusion 0,02 / max ray 0,08 / margin 8.
6. Material final: Principled, difusa 2048 a Base Color, **Metallic 0,
   Roughness 0.85**, sin vertex colors en el GLB final.
7. Renders frente/perfil/espalda por pieza + hoja de contacto por lote.
   Sin hoja revisada no hay «listo».

## Fase 3 — Validación y compuertas
- Piloto: 5 piezas (1/tipo) → hoja diseño|frente|perfil|espalda → aprobación
  del usuario. Sin aprobación no se corre masa de ningún tipo.
- Masa por tipo: 140 → hoja completa + conteo ok/error/revisar. Errores se
  reintentan solo esos ids (reanudable por sha).
- Criterio de rechazo por pieza: fragmentos flotando, agujero, textura de otra
  pieza, rombo/marca repetida, espalda en blanco, prenda con cuerpo/piel,
  cobertura alfa anómala. Rechazada = regenerar forma o imagen, nunca maquillar.
- Cliente: montar set completo equipado +0/+13 y capturar antes de declarar
  el set listo. (Fuera de este protocolo: rigging/slots ya definidos aparte.)

## Tiempos estimados (medidos en piloto anterior: 40–52 s/pieza forma)
Forma: piloto 5 ≈ 5 min + instalación; masa 140/tipo ≈ 1,5–2 h por tipo en
1 worker (700 ≈ 8–10 h GPU total, dentro de 30 h/semana Kaggle si se reparte).
Pintado VM: minutos por pieza en Blender headless; lote por tipo.

## Actualización 2026-12-22 — Kaggle también pinta hand-painted (orden usuario)
La Fase 2 deja de ser Blender en VM como camino principal: **todo en Kaggle**.
Notebook actualizado (misma ruta, validado nbformat + AST celdas y workers):
1. **Forma** (worker 1): igual que Fase 1; además guarda la imagen preparada
   RGBA por pieza (`preparadas/<id>.png`) para que Paint use exactamente la
   misma silueta que generó la forma (pairing sin deriva).
2. **Pintura** (worker 2, proceso separado: la VRAM de forma se libera antes
   de cargar Paint en la T4 16 GB): compila `custom_rasterizer` +
   `differentiable_renderer` en la celda de instalación y **falla en voz alta**
   si no compilan (nunca entregar gris como pintado). `Hunyuan3DPaintPipeline`
   de `tencent/Hunyuan3D-2` sobre el GLB gris limpio/decimado + imagen preparada;
   difusa 2048, 6 vistas (frontales pesan más, espalda incluida).
3. **Post hand-painted en Kaggle** sobre la difusa, sin marcas fijas:
   saturación ×1.22, contraste ×1.08, posterizado 14 niveles/canal (bandas
   pintadas), delineado suave (bordes fuertes de luminancia solo en interior
   de prenda, oscurece 35% con máscara difuminada; excluye fondo del atlas y
   costuras UV). Material final Metallic 0 / Roughness 0.85.
4. Salida zip: `glb-pintado/` + `glb-gris/` + `texturas/<id>-diffuse.png` +
   `registro.json` (etapas forma/pintura, post, sha). Estado `ok` solo si el
   GLB pintado existe y valida; error de pintura = `error`, no gris silencioso.
5. `MODO="piloto"` ahora corre las **5 piezas viking-01 en una sola corrida**
   (dataset `dripus-piloto-ropa-5.zip`); masa sigue por tipo tras aprobación.
   `pintar_ropa.py` (Blender VM) queda como respaldo/ajuste fino, no principal.
Riesgos a validar en el piloto: compilación de extensiones Paint en Kaggle,
VRAM T4 en etapa Paint, tiempo/pieza pintada (estimar masa con ese dato) y
que el delineado no ensucie costuras. Sin hoja diseño|frente|perfil|espalda
aprobada no va masa, igual que antes.

## Corrección v2 (2026-12-22, piloto aprobado por el usuario, antes de masa)
Piloto viking-01: frente aprobado; defectos a corregir en el notebook antes de
la masa: discos flotantes bajo guantes, pieza suelta del pantalón y material
GLB Metallic 1.0 (ausente = default glTF) / Roughness 0.904 pese al registro.
Notebook `dripus-ropa-sola-kaggle.ipynb` v2
(`PIPELINE_VERSION="v2-sin-flotantes-metallic0"`):
1. **Islas por tipo y geometría** (ya no umbral único 1,5%, que dejaba pasar
   discos de 4,4–4,6% y la pieza del pantalón de 1,5%): guantes/botas solo
   conservan el par (≥25% de caras del mayor, altura Z ≥60% del total, no
   plano min/max ≥0,15, máx. 2); pantalón solo mayor o pierna separada
   (≥20%, altura ≥60%); casco/armadura conservan ornamentos ≥1,5% salvo disco
   plano bajo (altura <12% y plano <0,18) y quedan `revisar` si el ornamento
   va desconectado. El "mayor" también debe parecer prenda (tras decimar un
   disco puede tener más caras que el guante). Limpieza antes Y después de
   FaceReducer. Registro: detalle por componente (caras, %total, %mayor,
   altura_rel, plano, decisión), flotantes_eliminados, motivos_revisar.
   `revisar` si: componente grande eliminado (≥20% del mayor), >2 componentes
   en par/pantalón, ornamento desconectado, o borrado >25%.
2. **Material real**: parche del chunk JSON del GLB tras exportar
   (metallicFactor 0.0 explícito, roughnessFactor 0.85, sin
   metallicRoughnessTexture, doubleSided) + verificación releyendo el archivo
   en el paint worker y otra vez en la celda final (si no calza, `error`).
   El setattr sobre el material de Paint no llegaba al export: prohibido
   confiar en él. Registro trae `material_verificado` leído del GLB.
3. **Guarda en pintura**: gris de guantes/botas/pantalón con >2 componentes
   soldados = error en voz alta, nunca pintar flotantes.
4. **Reanudación por versión**: piezas de pipeline anterior no se saltan
   aunque el sha coincida; se regeneran forma y pintura.
5. `tipo` por sufijo en registro (pantalón/botas salían "cascos" en piloto) y
   compilación Paint con `setup.py install` si falta `compile_mesh_painter.sh`
   (no existe en el repo actual, verificado en la corrida piloto).
Validado local (sin Kaggle): nbformat 4 + AST celdas y 2 workers; `decidir()`
extraída del notebook probada con los números reales del piloto (guantes
keep=2 sin discos, pantalón keep=1 sin pieza suelta, par/piernas legítimos
conservados, cuerno/hombrera conservados con revisar) 8/8;
`fijar_material_glb()` sobre copias de los 5 GLB del piloto: Metallic
ausente→0.0, Roughness 0.904→0.85, chunk BIN intacto, 5/5.
Pendiente: primera corrida Kaggle v2 (piloto 5 o primer tipo de masa)
confirma end-to-end; revisar en el registro `componentes_despues`,
`flotantes_eliminados` y `material_verificado` antes de dar la masa por buena.
