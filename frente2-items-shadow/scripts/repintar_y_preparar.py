#!/usr/bin/env python3
"""Frente 2 Dripus: piloto Shadow Knight, set Ruby Sovereign (mockup #14).

Reemplazar sobre plantilla: se hereda geometria/rig/animacion/calce de la
plantilla local (BMD del cliente, NO se copia ni se sube) y se repintan solo
las texturas con paleta propia multicolor del mockup
multicolor-con-cascos #14: marfil/blanco + carmesi + dorado + gema turquesa.
Ningun set pobre: placa clara rica, tela carmesi, filigrana dorada.

Salida (local, no subir texturas derivadas):
  cliente/            carpeta de corrida del cliente (symlinks a Release +
                      Data enlazada salvo Player/Item/Items pisados)
  cliente/Data/...    texturas repintadas OZJ/OZT + JSON de modelos con
                      glow Dripus: brillo de armadura desde +9 (mapeo de
                      niveles +7/+8 -> 6), color dorado, shine azul.
Uso: repintar_y_preparar.py <dir Release del cliente> <dir salida>
"""
import colorsys
import io
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageFilter

# Paleta Ruby Sovereign (mockup #14): rampas por luminancia.
RAMP_ARMOR = [  # (lum, rgb) placa marfil / carmesi / dorado
    (0.00, (30, 12, 18)), (0.14, (96, 22, 34)), (0.26, (158, 40, 48)),
    (0.38, (196, 168, 148)), (0.50, (228, 212, 184)), (0.64, (240, 232, 208)),
    (0.84, (246, 240, 224)), (1.00, (255, 252, 240)),
]
RAMP_WING = [  # membrana carmesi -> dorado -> marfil
    (0.00, (24, 8, 14)), (0.25, (96, 18, 32)), (0.48, (168, 36, 48)),
    (0.68, (214, 120, 70)), (0.86, (238, 196, 120)), (1.00, (252, 240, 210)),
]
RAMP_STEEL = [  # hoja: acero marfil-azulado, guarda dorada por saturacion
    (0.00, (20, 18, 28)), (0.30, (92, 96, 118)), (0.55, (168, 176, 198)),
    (0.80, (226, 232, 244)), (1.00, (255, 255, 255)),
]
GOLD = np.array([212, 160, 52], float)
TEAL = np.array([24, 196, 178], float)
RUBY = np.array([224, 32, 64], float)


def ramp(lum, stops):
    xs = np.array([s[0] for s in stops])
    out = np.zeros(lum.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(lum, xs, [s[1][c] for s in stops])
    return out


def repaint(img, kind):
    a = np.asarray(img.convert("RGB")).astype(float) / 255.0
    lum = a @ np.array([0.299, 0.587, 0.114])
    mx, mn = a.max(2), a.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    # gamma: la plantilla es oscura; el mockup #14 es claro y rico
    lum_g = np.clip(lum ** 0.48, 0, 1)
    base = ramp(lum_g, {"armor": RAMP_ARMOR, "wing": RAMP_WING,
                        "steel": RAMP_STEEL}[kind])
    # detalle local (paneles/remaches) conservado como variacion fina
    detail = (lum - np.asarray(
        Image.fromarray((lum * 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(2))).astype(float) / 255.0)
    base *= (1.0 + np.clip(detail, -0.25, 0.25)[..., None] * 0.55)
    # acentos por saturacion original: calido -> dorado, frio -> turquesa,
    # rojo muy saturado -> rubi. Asi la gema/filigrana no se pierde.
    warm = (a[..., 0] > a[..., 1] + 0.04) & (a[..., 1] > a[..., 2]) & (sat > 0.35) & (lum > 0.22)
    cool = (a[..., 2] >= a[..., 0] + 0.05) & (sat > 0.45)
    ruby = (a[..., 0] > 0.55) & (sat > 0.80) & (a[..., 1] < 0.25)
    w = np.clip((sat - 0.30) * 1.8, 0, 0.85)[..., None]
    shade = (0.35 + 0.85 * lum_g)[..., None]
    base = np.where(warm[..., None], base * (1 - w) + GOLD * shade * w, base)
    base = np.where(cool[..., None], base * (1 - w) + TEAL * shade * w, base)
    base = np.where(ruby[..., None], base * 0.25 + RUBY * shade * 0.75, base)
    out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    # 2x + enfoque: textura mas rica que la plantilla 64/128px
    out = out.resize((out.width * 2, out.height * 2), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(2, 90, 2))


TEXTURES = [  # (ruta en Data, tipo)
    ("Player/blackdrager_head.OZJ", "armor"),     # casco
    ("Player/blackdrager_upper.OZJ", "armor"),    # pecho+hombreras plantilla
    ("Player/blackdrager_lower.OZJ", "armor"),    # pantalon
    ("Player/blackdrager_gloves.OZJ", "armor"),   # guantes
    ("Player/blackdrager_boots.OZJ", "armor"),    # botas
    ("Item/bksword.OZJ", "steel"),                # arma
    ("Item/shield10.OZJ", "armor"),               # escudo
    ("Item/shield102.OZJ", "armor"),              # escudo, malla gema
    ("Item/wing3chaking.OZJ", "wing"),            # alas
    ("Item/wing3chaking.OZT", "wing"),            # alas, malla alfa
    ("Item/wing3chaking2.OZJ", "wing"),
    ("Item/wing3chaking_R.OZJ", "wing"),
]

# Glow Dripus: +0..+6 sin brillo propio, +7/+8 destello leve (mapeados a 6,
# sin chrome), desde +9 la armadura misma brillante (chrome/metal de la
# plantilla), +13 maximo. Dorado con shine azul, sin aura pegada.
GLOW = {"level": [0, 1, 2, 3, 4, 5, 6, 6, 6, 9, 10, 11, 12, 13, 14, 15],
        "color": "gold", "shineColor": "azure", "excellent": True}
GLOW_TARGETS = {  # archivo JSON de modelos -> numeros del set
    "Group07_Helm.json": [29], "Group08_Armor.json": [29],
    "Group09_Pants.json": [29], "Group10_Gloves.json": [29],
    "Group11_Boots.json": [29], "Group00_Sword.json": [19, 22],
    "Group06_Shield.json": [13], "Group12_Wing.json": [2, 36],
}


def main():
    release, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    data = os.path.abspath(os.environ.get("DRIPUS_DATA_SRC", os.path.join(release, "Data")))
    # carpeta de corrida: symlinks a Release; Data real con subdirs enlazados
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(os.path.join(out, "Data"))
    for name in os.listdir(release):
        if name == "Data":
            continue
        if name == "Main":  # copia: Content se resuelve desde el exe real
            shutil.copy2(os.path.join(release, name), os.path.join(out, name))
        elif name == "config.ini":  # tema legacy: la Data prístina no trae dripus
            cfg = open(os.path.join(release, "config.ini.template")).read()
            open(os.path.join(out, name), "w").write(cfg)
        else:
            os.symlink(os.path.join(release, name), os.path.join(out, name))
    for name in os.listdir(data):
        src = os.path.join(data, name)
        dst = os.path.join(out, "Data", name)
        if name in ("Player", "Item", "Items") and os.path.isdir(src):
            os.makedirs(dst)
            for f in os.listdir(src):
                os.symlink(os.path.join(src, f), os.path.join(dst, f))
        else:
            os.symlink(src, dst)
    # texturas repintadas (pisan el symlink)
    for rel, kind in TEXTURES:
        src = os.path.join(data, rel)
        if not os.path.exists(src):
            print("FALTA", rel)
            continue
        raw = open(src, "rb").read()
        if rel.endswith(".OZJ"):  # cabecera 24B + JPEG
            img = Image.open(io.BytesIO(raw[24:]))
            new = repaint(img, kind)
            buf = io.BytesIO()
            new.save(buf, "JPEG", quality=92)
            payload = raw[:24] + buf.getvalue()
        else:  # OZT = 4 bytes + TGA con alfa
            img = Image.open(io.BytesIO(raw[4:])).convert("RGBA")
            rgb = repaint(img.convert("RGB"), kind)
            alpha = img.split()[3].resize(rgb.size, Image.LANCZOS)
            buf = io.BytesIO()
            rgba = rgb.convert("RGBA")
            rgba.putalpha(alpha)
            rgba.save(buf, "TGA")
            payload = raw[:4] + buf.getvalue()
        dst = os.path.join(out, "Data", rel)
        if os.path.islink(dst):
            os.unlink(dst)
        open(dst, "wb").write(payload)
        print("repintada", rel, kind, len(payload))
    # JSON de modelos con glow Dripus (copia local, no subir)
    models_dir = os.path.join(out, "Data", "Items", "Models")
    if os.path.islink(models_dir):
        os.unlink(models_dir)
        shutil.copytree(os.path.join(data, "Items", "Models"), models_dir)
    for fname, numbers in GLOW_TARGETS.items():
        path = os.path.join(models_dir, fname)
        doc = json.load(open(path))
        for m in doc["models"]:
            if m["number"] in numbers:
                m["glow"] = dict(GLOW)
                print("glow", fname, m["number"])
        json.dump(doc, open(path, "w"), indent=1)
    print("cliente listo en", out)


if __name__ == "__main__":
    main()
