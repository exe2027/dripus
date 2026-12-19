#!/usr/bin/env python3
"""DRIPUS — plaza Capital nocturna como mockup (solo datos, sin codigo).

- TerrainLight.OZJ World1: noche azulada + charcos calidos en faroles,
  fragua, pociones y casas; brillo frio en la fuente.
- EncTerrain1.obj: pozo rustico (106) -> Waterspout/fuente de piedra (105),
  faroles extra en anillo interior, FireLight en fragua/fuente, velas.
- Look.json mapa 0: mood nocturno (base/sun bajos, shadeCool alto).
Respaldo previo en mapas-8/respaldo-antes-plaza-nocturna/. Idempotente.
"""
import json, math, os, shutil, sys
import numpy as np
sys.path.insert(0, os.environ.get("DRIPUS_MAPAS", os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","mapas-8")))
from integrar_mapas import ozj_bytes, read_obj, write_obj, DATA_COPIES, MAPAS
import generar_mapas as gen

BACKUP = os.path.join(MAPAS, "respaldo-antes-plaza-nocturna")
S = 256
Y, X = np.mgrid[0:S, 0:S].astype(np.float64)

LANTERNS = [(116,106),(140,106),(116,130),(140,130),(128,96),(128,140),
            (106,118),(150,118),(128,70),(128,44),(128,166),(128,196),
            (84,118),(58,118),(172,118),(202,118),
            (120,110),(136,110),(120,126),(136,126)]  # + anillo interior nuevo
HOUSES = [(112,101),(119,99),(137,99),(144,101),(149,110),(149,127),
          (144,135),(137,137),(119,137),(112,135),(107,127),(107,110)]

def backup(path, tag):
    if not os.path.exists(path):
        return
    dst = os.path.join(BACKUP, tag, os.path.basename(path))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        shutil.copy2(path, dst)

def pool(cx, cy, r):
    d2 = (X-cx)**2 + (Y-cy)**2
    return np.exp(-d2/(2*(r/2.2)**2))

def night_lightmap():
    (h, walk, rgb), _ = gen.mapa1()
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    slope = np.clip(1.0 - (gx*1.2 + gy*1.6), 0.75, 1.15)
    # base noche azulada (mockup: piedra azul-gris, sombras frias)
    light = np.zeros((S, S, 3))
    light[..., 0] = 52 * slope
    light[..., 1] = 64 * slope
    light[..., 2] = 104 * slope
    # luna suave desde el norte
    light[..., 2] += np.clip(1 - Y/256, 0, 1) * 10
    # charcos calidos de faroles
    for x, y in LANTERNS:
        w = pool(x, y, 11)
        light[..., 0] += w*205; light[..., 1] += w*126; light[..., 2] += w*42
    # fragua: fuego fuerte naranja
    w = pool(114, 108, 13)
    light[..., 0] += w*190; light[..., 1] += w*88; light[..., 2] += w*18
    # puesto de pociones: calido suave
    w = pool(140, 110, 12)
    light[..., 0] += w*120; light[..., 1] += w*74; light[..., 2] += w*34
    # ventanas de casas
    for x, y in HOUSES:
        w = pool(x, y, 9)
        light[..., 0] += w*70; light[..., 1] += w*42; light[..., 2] += w*12
    # fuente: brillo frio azulado en el centro
    w = pool(128, 118, 10)
    light[..., 0] += w*26; light[..., 1] += w*52; light[..., 2] += w*86
    # plaza en general apenas mas legible que el campo
    w = pool(128, 118, 46)
    light[..., 0] += w*16; light[..., 1] += w*16; light[..., 2] += w*14
    return np.clip(light, 0, 255).astype(np.uint8)

def patch_objects(recs, hb):
    def z(x, y):
        return float(hb[int(round(y)), int(round(x))] * 1.5)
    out, changed = [], 0
    for r in recs:
        t, px, py = r[0], r[1]/100, r[2]/100
        if t in (105, 106) and abs(px-128) < 1 and abs(py-118) < 1:
            # pozo rustico -> fuente de piedra (Waterspout)
            out.append((105, r[1], r[2], r[3], 0.0, 0.0, 0.0, 1.15)); changed += 1
        else:
            out.append(r)
    have = {(r[0], round(r[1]/100), round(r[2]/100)) for r in out}
    def add(t, x, y, ang=0.0, scale=1.0):
        nonlocal changed
        if (t, x, y) in have:
            return
        out.append((t, x*100.0, y*100.0, z(x, y), 0.0, 0.0, float(ang), float(scale)))
        have.add((t, x, y)); changed += 1
    # faroles anillo interior (mockup: faroles en pedestal rodeando la plaza)
    for x, y in [(120,110),(136,110),(120,126),(136,126)]:
        add(90, x, y)
    # fuego fragua + brasas, luz de fuente
    add(50, 114, 107, 0, 1.2)   # FireLight01 fragua
    add(51, 115, 109, 0, 1.0)   # FireLight02
    add(130, 128, 114, 0, 1.0)  # Light01 sobre fuente
    # velas puesto pociones y fragua
    for x, y in [(138,110),(141,112),(117,110),(120,107)]:
        add(150, x, y)
    return out, changed

def main():
    (h, walk, rgb), _ = gen.mapa1()
    from integrar_mapas import height_byte
    hb = height_byte(h)
    light = night_lightmap()
    os.makedirs(os.path.join(MAPAS, "capturas-plaza-nocturna"), exist_ok=True)
    from PIL import Image
    Image.fromarray(light).resize((512, 512), Image.NEAREST).save(
        os.path.join(MAPAS, "capturas-plaza-nocturna", "lightmap-nocturno.png"))
    for i, base in enumerate(DATA_COPIES):
        w1 = os.path.join(base, "World1")
        backup(os.path.join(w1, "TerrainLight.OZJ"), f"data{i}/World1")
        backup(os.path.join(w1, "EncTerrain1.obj"), f"data{i}/World1")
        with open(os.path.join(w1, "TerrainLight.OZJ"), "wb") as f:
            f.write(ozj_bytes(light))
        ver, mp, recs = read_obj(os.path.join(w1, "EncTerrain1.obj"))
        recs2, changed = patch_objects(recs, hb)
        with open(os.path.join(w1, "EncTerrain1.obj"), "wb") as f:
            f.write(write_obj(ver, mp, recs2))
        # Look.json mood nocturno mapa 0
        look = os.path.join(base, "Render", "Look.json")
        if os.path.exists(look):
            backup(look, f"data{i}/Render")
            data = json.load(open(look, encoding="utf-8"))
            for m in data.get("maps", []):
                if m.get("maps") == [0]:
                    m["name"] = "Valle de las Quests — Capital"
                    m.update({"mood.base": 0.34, "mood.figures": 0.52,
                              "mood.background": 0.34, "mood.sun": 0.22,
                              "mood.shadeCool": 0.55, "mood.brightScale": 0.72,
                              "mood.dynamicGain": 2.2})
            json.dump(data, open(look, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        # adoquin/camino nocturno: tinte azul oscuro sobre textura propia
        from PIL import Image
        import io as _io
        for tile, tint in [("TileGround02", (0.42, 0.48, 0.66)),
                           ("TileGround03", (0.50, 0.52, 0.68)),
                           ("TileGround01", (0.45, 0.50, 0.66))]:
            p = os.path.join(w1, tile + ".OZJ")
            if not os.path.exists(p):
                continue
            backup(p, f"data{i}/World1")
            src = os.path.join(BACKUP, f"data{i}/World1", tile + ".OZJ")
            raw = open(src, "rb").read()
            img = Image.open(_io.BytesIO(raw[24:])).convert("RGB")
            arr = np.asarray(img).astype(float) * np.array(tint)
            with open(p, "wb") as f:
                f.write(ozj_bytes(np.clip(arr, 0, 255).astype(np.uint8)))
        print(base, "objetos", len(recs), "->", len(recs2), "cambios", changed)
    # config cliente: Enhanced (Classic ignora el mood nocturno)
    cfg = os.path.expanduser("~/workspace/openmu-test/MuMain/out/build/linux-x64-mueditor/src/Release/config.ini")
    if os.path.exists(cfg):
        backup(cfg, "config")
        txt = open(cfg, encoding="utf-8", errors="ignore").read()
        for k, v in [("Look", "Enhanced"), ("EnhancedLighting", "1"),
                     ("DynamicLights", "1"), ("LightMood", "1"),
                     ("PostProcessing", "1"), ("Bloom", "1"), ("Sunlight", "0")]:
            import re
            txt = re.sub(rf"^{k}=.*$", f"{k}={v}", txt, flags=re.M)
        open(cfg, "w", encoding="utf-8").write(txt)
        print("config Enhanced OK")
    print("OK plaza nocturna (datos)")

if __name__ == "__main__":
    main()
