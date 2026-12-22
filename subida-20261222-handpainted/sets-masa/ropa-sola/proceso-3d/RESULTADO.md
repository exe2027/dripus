# Resultado — proceso 3D ropa sola 700 (2026-12-22)

## Hecho y validado en disco
- `PROTOCOLO.md`: proceso sin fallas investigado (Hunyuan entrada/floaters/octree,
  Blender high→low bake) + causas verificadas de fallos anteriores.
- `dripus-ropa-sola-kaggle.ipynb`: notebook masa **por tipo** (TIPO + MODO piloto/masa),
  piloto = viking-01 de ese tipo, masa = 140. Versiones fijadas
  transformers==4.49.0/diffusers==0.32.2, 1 worker log a archivo, reanudable sha256,
  rembg validado por cobertura alfa con fallback gris-esquina, silueta centrada 86%,
  steps 8 / octree 380, islas ≥1,5% conservadas (pares guantes/botas legítimos) con
  estado `revisar` si borra >5% o queda desconectado grande, caras por tipo
  4000/4000/6000/5000/4000, registro con seed/params/componentes/sha.
  Validado: nbformat 4, AST de 6 celdas de código y del worker OK.
- `pintar_ropa.py` + `prep_crops.py`: pintado hand-painted por tipo, pairing
  nombre+sha, limpieza material/color_attributes, sin rombo fijo, high→low
  decimate presupuesto tipo, Smart UV, rebake difusa 2048 Selected-to-Active,
  Metallic 0 / Roughness 0.85, GLB sin vertex colors, renders frente/perfil/espalda.
  Validado: py_compile OK; prep_crops probado con viking-01-casco (crop 726×744).
- Piloto 1 pieza por tipo listo para Kaggle: `dripus-piloto-ropa-5.zip`
  (5 PNG viking-01: casco/guantes/armadura/pantalon/botas) +
  `piloto-5/hoja-piloto-5.jpg`.
- QA 700 imágenes (`qa-700.json`, sha256 por pieza): 140/140 por tipo,
  1024×1024, cobertura silueta 0,09–0,61.

## Defecto real encontrado (no maquillar)
22 imágenes truncadas en el borde (silueta toca el marco, verificado bbox):
cascos ice-knight-15, ice-knight-17, shadow-knight-16, viking-07;
guantes dark-sage-06, dark-sage-07, orc-brute-03;
armaduras dark-sage-18, elf-huntress-05/06/11/12/14, ice-knight-17,
shadow-knight-bk-05/06/08/10, witch-04/06/15/16.
Pantalones y botas: 0 truncadas. Esas 22 hay que regenerarlas con margen antes
de su masa; el piloto viking-01 no está afectado.

## No hecho (requiere navegador Kaggle del padre)
Correr el piloto en Kaggle (5 corridas, una por TIPO, o dataset piloto-5 y
cambiar TIPO), descargar GLB grises, pintar con pintar_ropa.py y hoja
diseño|frente|perfil|espalda para aprobación. Sin esa aprobación no va masa.
Estimado forma masa: ~40–52 s/pieza medido antes → 140/tipo ≈1,5–2 h,
700 ≈8–10 h GPU total.

## Actualización Kaggle pinta (2026-12-22)
Notebook reescrito: forma → Hunyuan Paint → post hand-painted, todo en Kaggle,
piloto 5 piezas en una corrida. Validado local: nbformat 4, AST de 6 celdas +
2 workers, función `handpainted` probada con imagen sintética (posterizado/
saturación/delineado sin error). No corrido en Kaggle desde subagente: lo corre
el padre en navegador (subir zip piloto-5 + notebook, GPU T4, Run All,
descargar `dripus-ropa-piloto-glb-pintado.zip`).

## Corrección v2 notebook (2026-12-22, antes de masa aprobada)
Usuario aprobó el piloto pintado («Perfecto»). Corregidos en
`dripus-ropa-sola-kaggle.ipynb` los 2 defectos del piloto: flotantes
guantes/pantalón (islas por tipo+geometría, doble pasada pre/post decimate,
guarda en pintura) y Metallic 0/Roughness 0.85 reales (parche JSON GLB +
verificación al exportar y en celda final). Más: reanudación por
PIPELINE_VERSION (piezas v1 se regeneran), tipo por sufijo, setup.py Paint.
Validación local: AST celdas/workers OK, decidir() 8/8 con números del
piloto, fijar_material_glb() 5/5 GLB piloto (BIN intacto). Detalle en
PROTOCOLO.md «Corrección v2». No corrido en Kaggle desde subagente: lo corre
el padre; primera corrida v2 debe confirmar registro (componentes_despues,
flotantes_eliminados, material_verificado) antes de declarar masa buena.
