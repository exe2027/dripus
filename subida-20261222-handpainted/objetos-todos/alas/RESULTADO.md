# Dripus — Alas y capas (objetos solos)

Conteo: **45/45** imágenes PNG 1024×1024 en `imagenes/<id>.png`, fondo normalizado a gris plano #808080 (flood-fill PIL/scipy desde bordes).

Método: piloto 2×2 (`piloto/piloto-2x2.jpg`: ala-01, ala-05, ala-20 capa, ala-06) validado sin personaje; luego 3 hojas 4×4 (`hojas/hoja-1..3.jpg`, 16+16+13, última con 3 celdas vacías), recorte por celda y upscale a 1024. Alas: vista trasera, par simétrico desplegado con montura central. Capas (ala-20, 27, 29, 30, 31, 36–40): vista trasera, prenda vacía. Sin personaje/cuerpo ni texto en ninguna.

## Defectos (19 con observación, 26 sin defecto mayor)

- ala-01 Alas del Juramento Carmesí (alas): par separado, sin montura central visible.
- ala-04 Alas del Crepúsculo Azul (alas): puntas muy largas, cerca del borde inferior de la celda.
- ala-05 Alas del Rey Seráfico (alas): plumas inferiores blancas fragmentadas tras normalizar fondo.
- ala-08 Alas del Rey Glacial (alas): par separado, sin montura central visible.
- ala-10 Alas del Dragón Verde (alas): montura con cabeza de dragón, puede leerse como criatura.
- ala-15 Alas del Caballero Caído (alas): montura con calavera central.
- ala-19 Alas de la Mariposa Ámbar (alas): cuerpo fino de mariposa en el centro.
- ala-26 Alas de la Estrella Caída (alas): centro tipo araña.
- ala-30 Manto del Límite (capa): capa muy estrecha, poca presencia.
- ala-33 Alas del Desengaño Verde (alas): pequeña separación central, monturas laterales no unidas.
- ala-34 Alas del Destino Rosa (alas): pequeña separación central, monturas laterales no unidas.
- ala-36 Manto de Luz Azul (capa): capa translúcida, bordes difusos por energía.
- ala-37 Manto del Juramento Dorado (capa): cuello/hombreras sugieren prenda vestida (sin cuerpo).
- ala-39 Manto del Ángel de Marfil (capa): cuello/hombreras sugieren prenda vestida (sin cuerpo).
- ala-41 Alas de Lava Negra (alas): pequeña separación central.
- ala-42 Alas del Zafiro Glacial (alas): pequeña separación central.
- ala-43 Alas de la Rosa Carmesí (alas): pequeña separación central.
- ala-44 Alas del Juicio Dorado (alas): pequeña separación central.
- ala-45 Alas del Origen Ígneo (alas): pequeña separación central.

Observación general: estilo hand-painted diffuse-only con detalle alto (no vector plano); en varios pares la montura quedó partida en dos mitades laterales con pequeña separación central en vez de una placa única. Ninguna imagen contiene personaje, cuerpo, arma ni texto.

Entregables: `hoja-completa-45.jpg` (9×5 en orden ala-01..ala-45), `catalogo.json`, `catalogo.csv`, `dripus-alas-45.zip`.
