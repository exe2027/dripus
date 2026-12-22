# Piloto ropa pintado viking-01 (5 piezas) — validación

Zip Kaggle `dripus-ropa-piloto-glb-pintado.zip` (11 MB) descomprimido aquí:
`glb-pintado/` 5, `glb-gris/` 5, `texturas/` 5 difusas 2048×2048, `registro.json`
(ok 4, revisar 1 — guantes —, error 0; Paint + post hand-painted en Kaggle).

Hoja diseño|frente|perfil|espalda: `hoja-piloto-pintado-5.jpg`
(renders Cycles CPU 512² en `renders/`, script `render_piloto.py`).

## Validación visual (hoja)

- **Casco**: frente fiel al diseño (gema turquesa y anillos propios), perfil limpio,
  espalda pintada (metal + piel) pero plana, poco detalle.
- **Guantes**: frente con detalle y gemas correctas, **pero 2 fragmentos planos
  flotando bajo cada guante** (visibles frente/perfil/espalda). Espalda oscura,
  con manchas verdosas tenues; detalle bajo.
- **Armadura**: frente muy fiel (cadena, gemas, faldón), sin flotantes.
  Perfil delgado tipo cuña; espalda panel gris oscuro casi liso, pintada pero sin detalle.
- **Pantalón**: frente fiel (anillos, rodilleras), **1 pieza suelta pequeña junto a la
  espinilla** en perfil. Espalda marrón plana, poco detalle.
- **Botas**: frente y perfil fieles, sin flotantes; espalda simple con correas.
  El par es 1 solo componente (se tocan/fusionan entre sí).

## Flotantes (componentes soldados por posición, `componentes-soldados.json`)

- casco 1, armadura 1, botas 1 (par fusionado).
- guantes 4 = 2 guantes + **2 discos planos flotantes** (alto 0,10 vs 1,73 del guante).
  Coincide con estado `revisar` del registro (borró 5,75% islas y quedaron estos).
- pantalón 2 = principal + **pieza suelta de 61 vértices** (0,25×0,20×0,26).

## Rombo / pairing

- **Sin rombo fijo**: no hay rombo amarillo/cian repetido en pecho ni espalda.
  Las gemas turquesa son las del diseño de cada pieza, en su sitio.
- **Sin texturas intercambiadas**: cada pieza lleva su diseño (piel marrón, metal
  gris, dorado, turquesa coherentes en las 5).

## Detalle y defectos

- Frente: detalle alto, hand-painted legible, mucho mejor que los sets-personaje.
- Perfil/espalda: pintados, nunca en blanco, pero notablemente más planos y
  oscuros que el frente; la piel se lee como masa marrón.
- **Material GLB: Metallic 1.0 / Roughness 0.904 en las 5**, pese a que
  `registro.json` declara metallic 0.0 / roughness 0.85: el post no se aplicó al
  material exportado. Eso oscurece el render; corregir en notebook antes de masa.
- Cada pieza viene normalizada a ~2 unidades en su eje mayor: al montar en cliente
  hay que reescalar por slot (casco/armadura/botas no miden lo mismo en el cuerpo).
- Caras: casco/guantes/botas 4000, pantalón 5000, armadura 6000. Difusa 2048².

## Veredicto

Piloto **casi listo para aprobación**: forma y frente cumplen; antes de la masa hay
que (1) eliminar los flotantes de guantes y la pieza suelta del pantalón en la
limpieza de islas, (2) aplicar Metallic 0 / Roughness 0.85 reales en el GLB, y
(3) aceptar o mejorar espaldas planas (Paint inventa la trasera sin referencia).
