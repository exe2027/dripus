#!/usr/bin/env python3
"""Recorta hojas 4x4 a PNG 1024 y normaliza fondo a #808080 exacto (solo fondo conectado al borde)."""
import csv, json, shutil, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = Path.home() / "workspace/openmu-test/objetos-todos/npc-props"
BG = (128, 128, 128)

NOMBRES = [
    "yunque", "forja", "mesa herrero con herramientas", "mostrador tienda",
    "estantería pociones", "estantería libros", "caldero alquimia", "mesa encantamiento",
    "altar bendición", "puesto mercado", "barril cerveza/taverna", "mesa taverna",
    "cama posada", "baúl banco", "caja fuerte gremio", "tablón misiones",
    "cartel tienda (sin texto)", "farola ciudad", "pozo", "carro mercancías",
    "jaula mascotas", "establo mini", "puesto armas", "puesto armaduras",
    "horno pan", "telar sastre", "mesa joyero", "atril mago",
    "jaula pájaro mensajero", "campana torre", "reloj plaza", "buzón correo",
]
SLUGS = [
    "yunque","forja","mesa-herrero","mostrador-tienda","estanteria-pociones","estanteria-libros",
    "caldero-alquimia","mesa-encantamiento","altar-bendicion","puesto-mercado","barril-cerveza",
    "mesa-taverna","cama-posada","baul-banco","caja-fuerte-gremio","tablon-misiones",
    "cartel-tienda","farola-ciudad","pozo","carro-mercancias","jaula-mascotas","establo-mini",
    "puesto-armas","puesto-armaduras","horno-pan","telar-sastre","mesa-joyero","atril-mago",
    "jaula-pajaro-mensajero","campana-torre","reloj-plaza","buzon-correo",
]
NOTAS = {
    2: "fuelle lateral con forma de bolsa/cofre, legible pero imperfecto",
    5: "etiquetas de pociones en blanco, sin texto",
    9: "motivo dorado decorativo en el paño, sin símbolo religioso ni texto",
    17: "jarra tallada como pictograma, sin texto",
    21: "percha interior visible; jaula vacía, sin animal",
    22: "briznas de paja sueltas en la base",
    24: "escudo con león heráldico dorado, sin texto",
    31: "esfera con marcas de hora, sin números",
}

def normaliza(img: Image.Image) -> tuple[Image.Image, tuple, float]:
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    # color de fondo muestreado en esquinas
    esquinas = np.concatenate([a[:40,:40].reshape(-1,3), a[:40,-40:].reshape(-1,3),
                               a[-40:,:40].reshape(-1,3), a[-40:,-40:].reshape(-1,3)])
    bg = np.median(esquinas, axis=0)
    dist = np.abs(a - bg).max(axis=2)
    # candidato fondo: cerca del gris muestreado y poco saturado
    sat = a.max(axis=2) - a.min(axis=2)
    cand = (dist <= 22) & (sat <= 18)
    lab, _ = ndimage.label(cand)
    borde = set(np.unique(np.concatenate([lab[0,:], lab[-1,:], lab[:,0], lab[:,-1]]))) - {0}
    fondo = np.isin(lab, list(borde))
    out = a.astype(np.uint8)
    out[fondo] = BG
    return Image.fromarray(out), tuple(int(x) for x in bg), float(fondo.mean())

def procesa_hoja(src: Path, destino_png: Path, n: int, ids: list[int], outdir: Path, prefijo: str):
    img = Image.open(src)
    norm, bg, frac = normaliza(img)
    norm.save(destino_png)
    w, h = norm.size
    cw, ch = w // n, h // n
    registros = []
    for i, idx in enumerate(ids):
        r, c = divmod(i, n)
        cell = norm.crop((c*cw, r*ch, (c+1)*cw, (r+1)*ch))
        # bbox del objeto (píxeles != #808080) para verificar margen
        arr = np.asarray(cell)
        mask = np.abs(arr.astype(np.int16) - 128).max(axis=2) > 10
        ys, xs = np.where(mask)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None
        margen = min(bbox[0], bbox[1], cw-1-bbox[2], ch-1-bbox[3]) if bbox else None
        nombre = f"{prefijo}{idx:02d}.png"
        cell.resize((1024, 1024), Image.LANCZOS).save(outdir / nombre)
        registros.append({"id": idx, "archivo": nombre, "fila": r+1, "columna": c+1,
                          "bbox_celda_512": bbox, "margen_min_px_celda": margen})
    print(destino_png.name, "bg muestreado", bg, "fraccion fondo", round(frac,3),
          "margen min global", min(r["margen_min_px_celda"] for r in registros))
    return registros

# --- renombrar originales generados ---
piloto_src = next((BASE/"piloto").glob("media-generation-*.webp"))
hojas_src = sorted((BASE/"hojas").glob("media-generation-*.webp"))
# orden verificado visualmente: 26c8ec52 = hoja 01 (1-16), 4c4f3ec8 = hoja 02 (17-32)
hoja1_src = next(p for p in hojas_src if "26c8ec52" in p.name)
hoja2_src = next(p for p in hojas_src if "4c4f3ec8" in p.name)
shutil.copy(piloto_src, BASE/"piloto/piloto-hoja-2x2.webp")
shutil.copy(hoja1_src, BASE/"hojas/hoja-01.webp")
shutil.copy(hoja2_src, BASE/"hojas/hoja-02.webp")
for p in [piloto_src, hoja1_src, hoja2_src]:
    p.unlink()
for p in list((BASE/"piloto").glob("*.json")) + list((BASE/"hojas").glob("*.json")):
    p.unlink()

# --- piloto 2x2 ---
reg_piloto = procesa_hoja(BASE/"piloto/piloto-hoja-2x2.webp", BASE/"piloto/piloto-hoja-2x2.png",
                          2, [1,2,3,4], BASE/"piloto", "piloto-")
# --- hojas 4x4 ---
reg1 = procesa_hoja(BASE/"hojas/hoja-01.webp", BASE/"hojas/hoja-01.png", 4, list(range(1,17)),
                    BASE/"imagenes", "npc-prop-")
reg2 = procesa_hoja(BASE/"hojas/hoja-02.webp", BASE/"hojas/hoja-02.png", 4, list(range(17,33)),
                    BASE/"imagenes", "npc-prop-")
regs = reg1 + reg2

# --- hoja completa 8x4 (celda 512) ---
completa = Image.new("RGB", (8*512, 4*512), BG)
for i in range(32):
    im = Image.open(BASE/"imagenes"/f"npc-prop-{i+1:02d}.png").resize((512,512), Image.LANCZOS)
    completa.paste(im, ((i % 8)*512, (i // 8)*512))
completa.save(BASE/"hoja-completa.png")

# --- catálogo ---
catalogo = []
for i, reg in enumerate(regs):
    catalogo.append({
        "id": i+1, "nombre": NOMBRES[i], "slug": SLUGS[i],
        "archivo": f"imagenes/npc-prop-{i+1:02d}.png",
        "hoja": 1 if i < 16 else 2, "fila": reg["fila"], "columna": reg["columna"],
        "tamano_px": "1024x1024", "fondo": "#808080",
        "estilo": "hand-painted diffuse-only, luz plana, vista 3/4, sin texto ni personas",
        "margen_min_px_celda_512": reg["margen_min_px_celda"],
        "notas": NOTAS.get(i+1, ""),
    })
(BASE/"catalogo.json").write_text(json.dumps(
    {"coleccion": "Dripus objetos-todos: props NPC/ciudad", "total": 32, "objetos": catalogo},
    ensure_ascii=False, indent=2), encoding="utf-8")
with open(BASE/"catalogo.csv", "w", newline="", encoding="utf-8") as f:
    wtr = csv.DictWriter(f, fieldnames=list(catalogo[0].keys()))
    wtr.writeheader(); wtr.writerows(catalogo)

# --- verificación fondo exacto en esquinas de cada PNG ---
mal = []
for i in range(32):
    im = Image.open(BASE/"imagenes"/f"npc-prop-{i+1:02d}.png").convert("RGB")
    esquinas = [im.getpixel(p) for p in [(0,0),(1023,0),(0,1023),(1023,1023),(512,2),(2,512)]]
    if im.size != (1024,1024) or any(px != BG for px in esquinas):
        mal.append((i+1, im.size, esquinas))
print("PNG verificados:", 32-len(mal), "/32 fondo #808080 exacto en bordes; fallos:", mal)
print("margenes min por objeto:", [r["margen_min_px_celda"] for r in regs])
