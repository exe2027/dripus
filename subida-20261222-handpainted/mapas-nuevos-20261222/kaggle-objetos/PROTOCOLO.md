# Dripus — Objetos de mapa en Kaggle (forma + Paint hand-painted)

Orden usuario 2026-12-22: «También nos puede hacer los mapas» + Kaggle hace todo
(forma, textura y hand-painted) con instrucciones al pie de la letra.

## Catálogo: 64 objetos
8 biomas × 8 objetos (`catalogo.json` / `catalogo.csv`):

| Bioma | Mapa |
|---|---|
| capital | Capital / Valle de Quests |
| cumbres | Cumbres Heladas |
| sumergida | Ciudad Sumergida |
| selva | Selva Oscura |
| desierto | Desierto de Ceniza |
| islas | Islas del Cielo |
| volcan | Volcán Infernal |
| mazmorra | Mazmorra del Inframundo |

Por bioma: `casa-01`, `casa-02`, `arbol-01`, `arbol-02`, `fuente`, `estatua`,
`prop-01`, `prop-02`. Id = `<bioma>-<tipo>` (ej. `capital-casa-01`).
En biomas sin árbol literal el slot es equivalente: coral/kelp (sumergida),
obsidiana/carbonizado (volcán), árbol muerto/hongo gigante (mazmorra).

Esto reemplaza la geometría plantilla actual (casa = caja de techo plano,
ver `../RESULTADO-casas-arboles.md`) por modelos propios por bioma.

## Imagen de entrada (decide ~80% del resultado)
- Objeto **solo**, completo, con margen; nada truncado en el borde.
- Vista 3/4 elevada: frente + un lado + techo/copa (en objetos de mapa la
  vista frontal pura aplasta la profundidad; el 3/4 le da volumen a Hunyuan).
- Fondo plano uniforme `#808080`, luz plana tipo albedo, sin sombras
  dramáticas ni brillos quemados.
- Hand-painted diffuse-only, silueta gruesa legible en isométrica
  (LoL/WoW clásico/Torchlight). Sin suelo, personas, animales, texto ni letras.
- PNG 1024×1024 en `imagenes/<id>.png`, hojas 2×2 en `hojas/`.
- QA antes de Kaggle: esquinas ≈#808080, cobertura de silueta 2–85%,
  margen ≥8 px. Falla = regenerar imagen, no forzar en Kaggle.

## Kaggle: todo en una corrida
Notebook: `dripus-objetos-mapa-kaggle.ipynb` (adaptado del de ropa sola,
validado nbformat + AST de celdas y workers).

1. **Config**: `MODO="piloto"` = solo `capital-casa-01`.
   `MODO="masa"` + `BIOMA="todos"` = 64, o un bioma = 8.
2. **Forma** (worker 1): rembg validado por cobertura alfa con fallback
   gris-esquina, silueta centrada al 86%, Hunyuan3D-2mini-turbo steps=8,
   octree=380, seed determinista por id, versiones fijadas
   `transformers==4.49.0` / `diffusers==0.32.2` (no tocar: 5.x mata DINOv2).
   Limpieza: FloaterRemover → islas (conservar mayor + ≥1,5% de caras;
   cristales flotantes/faroles/cadenas son componentes legítimos) →
   DegenerateFaceRemover → decimar a presupuesto por tipo
   (casa 12000, estatua 10000, árbol/fuente 8000, prop 6000).
   Si se borra >5% o queda componente grande desconectado: estado
   `revisar`, nunca `ok` silencioso. Registro con sha256 de imagen,
   seed, componentes, caras y **bbox** (para apoyar el objeto en el suelo
   al montarlo: base = bbox_min).
3. **Pintura** (worker 2, proceso separado para liberar VRAM en la T4):
   compila `custom_rasterizer` + `differentiable_renderer` y **falla en
   voz alta** si no compilan (nunca entregar gris como pintado).
   `Hunyuan3DPaintPipeline` (`tencent/Hunyuan3D-2`) sobre el GLB gris +
   la misma imagen preparada de la etapa forma, difusa 2048, 6 vistas
   (espalda incluida).
4. **Post hand-painted en Kaggle**: saturación ×1.22, contraste ×1.08,
   posterizado 14 niveles (bandas pintadas), delineado suave solo en
   interior del objeto (excluye fondo del atlas y costuras UV; sin rombo
   ni marcas fijas). Material Metallic 0 / Roughness 0.85.
5. **Salida**: zip `dripus-objetos-mapa-<piloto|bioma>-glb-pintado.zip`
   con `glb-pintado/` + `glb-gris/` + `texturas/<id>-diffuse.png` +
   `registro.json`. Estado `ok` solo si el GLB pintado valida;
   error de pintura = `error`, no gris silencioso. Reanudable por sha256.

## Compuertas (sin excepción)
- **Piloto primero**: `capital-casa-01` → hoja diseño|frente|perfil|espalda
  → aprobación del usuario. Sin aprobación no va masa de ningún bioma.
- Rechazo por objeto: fragmentos flotando, agujero, textura de otro objeto,
  rombo/marca repetida, espalda en blanco, texto/letras, base imposible de
  apoyar. Rechazado = regenerar forma o imagen, nunca maquillar.
- Montaje en cliente (frente aparte): escala por bioma, apoyo por bbox_min,
  colisión `.att` y captura en cliente real antes de declarar listo.
  Kaggle no hace interfaz, animaciones, rigging ni código del cliente.

## Tiempos estimados
Forma medida en sets: ~40–52 s/objeto. Piloto 1 ≈ instalación + ~1 min forma
+ pintura (a medir en el piloto). Masa 64 ≈ 1–1,5 h forma + pintura,
dentro de las 30 h/semana de Kaggle. Ojo: 1 sola sesión GPU simultánea;
si la ropa sola está corriendo, esto espera o se detiene aquella con orden.
