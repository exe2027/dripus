# Dripus — Objetos todos: ARMAS (140)

Fecha: 2026-12-22. Fuente: `~/workspace/openmu-test/sets-masa/catalogo.json` (140 sets).
Método: 9 hojas grid 4×4 (2048×2048, `media.image_gen`) + 1 piloto 2×2 alta calidad;
recorte de celdas a PNG 1024×1024, fondo conectado a los bordes normalizado a #808080 exacto con PIL/numpy.
Estilo pedido en cada hoja: objeto solo (sin personaje/mano), diagonal completa con margen,
fondo gris plano #808080, luz plana albedo, hand-painted diffuse-only dark fantasy, silueta gruesa, sin texto.
No se duplicó ropa ni mapas.

## Conteo validado (PIL)
- **140/140 PNG** en `imagenes/<set-id>-arma.png`, todos 1024×1024, **0 corruptos** (`Image.verify()` + reapertura).
- Esquinas: **140/140 exactas (128,128,128) = #808080** tras normalización.
- Por clase/tipo: Shadow Knight 38 espadas (23 + 15 BK), Dark Sage 18 báculos, Elf Huntress 21 arcos,
  Ice Knight 17 espadas de hielo, Viking 16 hachas, Orc Brute 14 garras/puños, Witch 16 cetros. Total 140.
- Cobertura no-gris por imagen: mín 9,8% / mediana 19,7% / máx 36,0% (ninguna celda vacía ni saturada).
- Borde tocado por el arma (>20 px de borde no-gris): solo 2 — `viking-13` (48 px) y `orc-brute-01` (41 px); recorte leve de punta/filo en el borde.
- Piloto: `piloto/` 4 PNG nativos 1024×1024 (celdas sin upscale): `viking-01-arma.png` (hacha),
  `shadow-knight-01-arma.png`, `elf-huntress-01-arma.png`, `dark-sage-01-arma.png`.
- Zip `dripus-armas-140.zip` (55,2 MB): `imagenes/` (140 PNG) + `catalogo.json` + `catalogo.csv` (142 entradas).
- `catalogo.json`/`catalogo.csv`: id, nombre_arma (derivado del set: nombre sin «Set» + Blade/Staff/Bow/Frostblade/Axe/Claws/Scepter),
  clase, tipo_arma, set_origen, paleta, imagen, hoja, celda, prompt (prompt completo de la celda).
- `hoja-completa-140.jpg`: contact sheet 14×10 con id bajo cada arma, en orden de catálogo.
- Hojas fuente en `hojas/` (hoja-01..09.webp + piloto-2x2.webp) y prompts en `prompts/hoja-01..09.txt`.
  La hoja 9 trae 12 armas + 4 celdas grises vacías (140 = 8×16 + 12), no recortadas.

## Notas de datos
- Los sets Mastery/Awakened/etc. venían con paleta y rasgo vacíos en el catálogo fuente: se derivó la paleta
  del último set con paleta de su clase + «escalated mastery glow, brighter trim», y el motivo según el sufijo
  (Mastery I/II/III = 1/2/3 gemas, Awakened, Frost Eye, Silver Oath, Beast Crown, Brilliant Dawn).
  Queda registrado así en `paleta` del catálogo de armas.
- Las variantes BK traían motivos de armadura (hombreras/casco/faldón): se tradujeron a motivos de guarda/pomo
  para que saliera solo la espada.

## Defectos honestos (revisión visual del contact sheet)
- Resolución real de celda: 512×512 nativos escalados a 1024 (las hojas 4×4 son 2048). El piloto sí es 1024 nativo.
  Para textura final de juego conviene regenerar las elegidas en 2×2 o individual.
- Arcos elfos: varios salieron finos/ondulados y la cuerda es tenue o falta en algunos
  (sobre todo elf-huntress-08 a 15, que leen casi como hojas curvas); elf-huntress-19 salió alado/cristalino.
- Báculos Dark Sage 01–09: varios traen paños/banderines colgando del cabezal (no es solo el báculo);
  dark-sage-16/17/18 (Mastery I–III) se parecen mucho entre sí, cambia el nº de gemas.
- Hachas vikingas con mucha piel/pelo en la cabeza (viking-02, 08, 12, 15, 16): el filo queda parcialmente tapado;
  viking-14 salió oscura y simple para su tier.
- shadow-knight-19 (Awakened) salió verde con alas, se aleja de la paleta plata/carmesí de su línea.
- ice-knight-10 es un cristal grueso tipo cleaver, menos «espada» que el resto.
- Cetros witch con cintas rojas en varios (04, 07, 15, 16): adorno extra, no defecto grave.
- Pseudo-runas decorativas en algunas hojas/báculos (no es texto legible). Sin personajes, manos ni texto en las 140.
- Luz no 100% plana: hay sombreado pintado y brillos de gema (hand-painted), aunque sin sombras proyectadas ni fondo con glow.
