#!/usr/bin/env python3
"""Arte propio del tema DRIPUS, compuesto desde las anclas del video concepto
(creadas para Dripus, sin assets Webzen). Salida: .OZT (contenedor que lee el
cliente; en RCSS se referencia como .tga) + PNG de revisión junto a cada uno.
Requiere PIL + numpy y tools/MapNameFont/ozt.py del repo MuMain."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

HERE = Path(__file__).resolve().parent
THEME = HERE.parent
# themes/dripus/art -> MuMain/
MUMAIN = THEME.parents[6]
sys.path.insert(0, str(MUMAIN / "tools" / "MapNameFont"))
from ozt import write_ozt  # noqa: E402

ANCHORS = Path.home() / "workspace/video-projects/f67955aa-9cee-523c-809f-35d1fff82af0/anchors"
GOLD = (201, 162, 75)
GOLD_L = (240, 208, 128)
GOLD_D = (110, 82, 34)
RUBY = (190, 24, 36)


def save(name, img):
    img = img.convert("RGBA")
    write_ozt(HERE / f"{name}.OZT", np.asarray(img))
    img.save(HERE / f"{name}.png")
    print(name, img.size)


def vignette(img, strength=0.55):
    w, h = img.size
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt(((x - w / 2) / (w * 0.72)) ** 2 + ((y - h / 2) / (h * 0.72)) ** 2)
    f = np.clip(1 - strength * np.clip(d - 0.55, 0, 1) ** 1.5, 0.25, 1)
    a = np.asarray(img).astype(np.float32)
    a[..., :3] *= f[..., None]
    return Image.fromarray(a.astype(np.uint8))


def bg_login():
    """Castillo nocturno del ancla; el centro (logo/panel horneados) se
    desenfoca y oscurece para que el logo y panel reales vivan encima."""
    im = Image.open(ANCHORS / "login.webp").convert("RGB").resize((1024, 576))
    blur = im.filter(ImageFilter.GaussianBlur(60))
    blur = ImageEnhance.Brightness(blur).enhance(0.16)
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([300, 26, 724, 525], 90, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(70))
    out = Image.composite(blur, im, mask)
    out = ImageEnhance.Color(out).enhance(1.06)
    return vignette(out.convert("RGBA"), 0.5)


def bg_seleccion():
    """Salón gótico del ancla de selección, solo la arquitectura superior;
    abajo cae a piedra oscura donde se paran los personajes reales."""
    im = Image.open(ANCHORS / "seleccion.webp").convert("RGB")
    w, h = im.size
    top = im.crop((0, 0, w, int(h * 0.335))).resize((1024, 397))
    floor = im.crop((0, int(h * 0.86), w, h)).resize((1024, 179))
    floor = ImageEnhance.Brightness(floor).enhance(0.8)
    out = Image.new("RGB", (1024, 576))
    out.paste(top, (0, 0))
    out.paste(floor, (0, 397))
    seam = Image.new("L", (1024, 576), 0)
    ImageDraw.Draw(seam).rectangle([0, 358, 1024, 448], fill=255)
    seam = seam.filter(ImageFilter.GaussianBlur(45))
    out = Image.composite(out.filter(ImageFilter.GaussianBlur(18)), out, seam)
    return vignette(out.convert("RGBA"), 0.45)


def logo():
    """Logo DRIPUS dorado recortado del ancla, fondo oscuro vuelto alfa."""
    im = Image.open(ANCHORS / "login.webp").convert("RGB")
    w, h = im.size
    crop = im.crop((int(w * 0.335), int(h * 0.085), int(w * 0.665), int(h * 0.415)))
    a = np.asarray(crop).astype(np.float32)
    lum = a.max(axis=2)
    alpha = np.clip((lum - 52) / 55, 0, 1) ** 0.9
    # el castillo detrás también brilla: quedarse con tonos dorados/rubí
    warm = np.clip((a[..., 0] - a[..., 2] * 0.8 - 26) / 45, 0, 1)
    alpha = np.clip(alpha * warm, 0, 1)
    out = np.dstack([a, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(out).resize((760, 340), Image.LANCZOS)
    return img


def gem(d, cx, cy, r):
    d.polygon([(cx, cy - r), (cx + r * 0.72, cy), (cx, cy + r), (cx - r * 0.72, cy)],
              fill=RUBY + (255,), outline=GOLD_L + (255,), width=2)
    d.polygon([(cx, cy - r), (cx + r * 0.72, cy), (cx, cy)], fill=(235, 80, 90, 255))


def corner(d, x, y, sx, sy, s=54):
    for i, (ln, col) in enumerate([(s, GOLD), (s * 0.68, GOLD_L), (s * 0.4, GOLD_D)]):
        d.line([(x, y + sy * ln), (x, y), (x + sx * ln, y)], fill=col + (255,), width=3 - (i == 2))
    d.ellipse([x + sx * s * 0.82 - 4, y - 4, x + sx * s * 0.82 + 4, y + 4], fill=GOLD_L + (255,))
    d.ellipse([x - 4, y + sy * s * 0.82 - 4, x + 4, y + sy * s * 0.82 + 4], fill=GOLD_L + (255,))


def panel():
    """Panel piedra oscura con marco dorado ornamentado (ninepatch)."""
    S = 512
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 7, (S, S, 1))
    base = np.zeros((S, S, 4), np.float32)
    base[..., 0], base[..., 1], base[..., 2], base[..., 3] = 24, 27, 31, 246
    base[..., :3] += noise
    # juntas de piedra
    for yy in range(64, S, 64):
        base[yy:yy + 2, :, :3] *= 0.78
    for row in range(8):
        off = 64 if row % 2 else 0
        for xx in range(off, S, 128):
            base[row * 64:(row + 1) * 64, xx:xx + 2, :3] *= 0.78
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    d = ImageDraw.Draw(img)
    d.rectangle([3, 3, S - 4, S - 4], outline=GOLD_D + (255,), width=5)
    d.rectangle([10, 10, S - 11, S - 11], outline=GOLD + (255,), width=3)
    d.rectangle([17, 17, S - 18, S - 18], outline=(70, 58, 32, 255), width=2)
    corner(d, 14, 14, 1, 1); corner(d, S - 15, 14, -1, 1)
    corner(d, 14, S - 15, 1, -1); corner(d, S - 15, S - 15, -1, -1)
    gem(d, S // 2, 14, 15)
    gem(d, S // 2, S - 15, 11)
    return img


def boton():
    """Botón dorado ENTRAR (ninepatch), el texto lo pone la etiqueta."""
    W, H = 384, 96
    y = np.linspace(0, 1, H)[:, None, None]
    top = np.array([232, 190, 96], np.float32)
    mid = np.array([196, 148, 58], np.float32)
    bot = np.array([128, 92, 30], np.float32)
    col = np.where(y < 0.5, top + (mid - top) * y * 2, mid + (bot - mid) * (y - 0.5) * 2)
    a = np.repeat(col, W, axis=1)
    rng = np.random.default_rng(3)
    a += rng.normal(0, 5, (H, W, 1))
    img = Image.fromarray(np.dstack([np.clip(a, 0, 255), np.full((H, W), 255)]).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, W - 3, H - 3], outline=(74, 52, 16, 255), width=4)
    d.rectangle([8, 8, W - 9, H - 9], outline=(250, 226, 160, 255), width=2)
    corner(d, 12, 12, 1, 1, 30); corner(d, W - 13, 12, -1, 1, 30)
    corner(d, 12, H - 13, 1, -1, 30); corner(d, W - 13, H - 13, -1, -1, 30)
    gem(d, W // 2, 10, 9)
    return img


def orb_frame():
    """Anillo dorado ornamentado transparente para los orbes del HUD."""
    S = 256
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = S // 2
    for r, col, wd in [(118, GOLD_D, 13), (112, GOLD, 9), (106, GOLD_L, 3), (100, (60, 46, 20), 4)]:
        d.ellipse([c - r, c - r, c + r, c + r], outline=col + (255,), width=wd)
    for ang in range(0, 360, 30):
        x = c + 112 * np.cos(np.radians(ang)); yy = c + 112 * np.sin(np.radians(ang))
        d.ellipse([x - 5, yy - 5, x + 5, yy + 5], fill=GOLD_L + (255,), outline=GOLD_D + (255,))
    gem(d, c, 14, 17)
    gem(d, c, S - 15, 12)
    return img


if __name__ == "__main__":
    save("bg-login", bg_login())
    save("bg-seleccion", bg_seleccion())
    save("logo-dripus", logo())
    save("panel-frame", panel())
    save("btn-entrar", boton())
    save("orb-frame", orb_frame())


def marco_seleccion():
    """Marco de salón para selección: arte arriba/abajo/lados, centro
    transparente para que los personajes 3D reales se vean dentro."""
    img = bg_seleccion()
    mask = Image.new("L", img.size, 255)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([58, 96, 966, 506], 60, fill=0)
    mask = mask.filter(ImageFilter.GaussianBlur(55))
    a = np.asarray(img).copy()
    a[..., 3] = np.asarray(mask)
    return Image.fromarray(a)
