#!/usr/bin/env python3
"""Hoja de contacto de capturas-frente3/*.png (grilla etiquetada)."""
import glob
import os

from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(AQUI, "capturas-frente3")
files = sorted(glob.glob(os.path.join(CAP, "*.png")))
cols, tw, th, label = 4, 640, 360, 22
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + label)), (20, 20, 20))
draw = ImageDraw.Draw(sheet)
for i, path in enumerate(files):
    img = Image.open(path).convert("RGB").resize((tw, th))
    x, y = (i % cols) * tw, (i // cols) * (th + label)
    sheet.paste(img, (x, y + label))
    draw.text((x + 6, y + 5), os.path.basename(path), fill=(255, 255, 120))
out = os.path.join(CAP, "hoja-frente3.jpg")
sheet.save(out, quality=82)
print(out, len(files), "capturas")
