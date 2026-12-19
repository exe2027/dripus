#!/usr/bin/env python3
"""
DRIPUS — Reemplaza los logos de MU/Webzen y pantallas de carga en MuMain/Data
por identidad propia DRIPUS (sin tocar el repo git ni claves internas JSON).
Formatos verificados en MuMain:
  - .OZT = 4 bytes de cabecera + TGA 32-bit RGBA
  - .OZJ = 24 bytes de cabecera + JPEG RGB (o JPEG directo si la cabecera original es JFIF)
"""
import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOGO_DIR = ROOT / "MuMain" / "Data" / "Logo"
LOCAL_DIR = ROOT / "MuMain" / "Data" / "Local"
PLAZA_REF = ROOT / "tools" / "respaldo-unpacked" / "dripus-repo" / "assets" / "referencias" / "ciudad-plaza-ui.jpg"


def make_dripus_logo_rgba(w=512, h=256):
    official = ROOT / "mockups" / "identidad" / "logo-dripus.png"
    if official.exists():
        import numpy as np
        im = Image.open(official).convert("RGBA")
        # Recortar fondo negro y convertir negro puro -> transparente conservando el brillo dorado/rubí
        arr = np.asarray(im, dtype=np.float32)
        lum = arr[:, :, :3].max(axis=-1)
        alpha = np.clip((lum - 8.0) / 28.0, 0.0, 1.0) * 255.0
        arr[:, :, 3] = np.minimum(arr[:, :, 3], alpha)
        # Recortar bbox opaco con pequeño margen
        ys, xs = np.where(alpha > 20)
        if len(xs) > 100:
            im = Image.fromarray(arr.astype(np.uint8)).crop((max(0, xs.min()-8), max(0, ys.min()-8), min(im.width, xs.max()+8), min(im.height, ys.max()+8)))
        else:
            im = Image.fromarray(arr.astype(np.uint8))
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        im.thumbnail((w - 16, h - 16), Image.Resampling.LANCZOS)
        canvas.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im)
        return canvas

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Gota de Rubí oscura-épica detrás de DRIPUS
    cx, cy = w // 2, h // 2 - 12
    drop_pts = [
        (cx, cy - 88),
        (cx + 44, cy - 18),
        (cx + 54, cy + 28),
        (cx + 32, cy + 70),
        (cx, cy + 82),
        (cx - 32, cy + 70),
        (cx - 54, cy + 28),
        (cx - 44, cy - 18),
    ]
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.polygon(drop_pts, fill=(200, 20, 32, 220))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)
    draw.polygon(drop_pts, fill=(125, 14, 24, 240), outline=(228, 184, 80, 255))

    inner = [(cx, cy - 52), (cx + 22, cy + 8), (cx, cy + 48), (cx - 22, cy + 8)]
    draw.polygon(inner, fill=(224, 42, 56, 220))

    font = None
    for fpath in [
        r"C:\Windows\Fonts\georgiab.ttf",
        r"C:\Windows\Fonts\timesbd.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]:
        if Path(fpath).exists():
            font = ImageFont.truetype(fpath, 92)
            subfont = ImageFont.truetype(fpath, 20)
            break
    if font is None:
        font = ImageFont.load_default()
        subfont = font

    text = "DRIPUS"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx, ty = (w - tw) // 2, (h - th) // 2 - 22

    for dx in (-3, -2, 0, 2, 3):
        for dy in (-3, -2, 0, 2, 3):
            draw.text((tx + dx, ty + dy), text, font=font, fill=(12, 8, 6, 255))
    draw.text((tx, ty - 1), text, font=font, fill=(248, 220, 134, 255))
    draw.text((tx, ty + 1), text, font=font, fill=(214, 166, 66, 255))

    sub = "LA GOTA DE RUBÍ"
    sb = draw.textbbox((0, 0), sub, font=subfont)
    sw = sb[2] - sb[0]
    draw.text(((w - sw) // 2 + 1, ty + th + 14), sub, font=subfont, fill=(0, 0, 0, 255))
    draw.text(((w - sw) // 2, ty + th + 13), sub, font=subfont, fill=(226, 200, 142, 255))
    return img


def decode_ozj(data: bytes) -> tuple[bytes, Image.Image]:
    if len(data) > 24 and data[24:26] == b"\xff\xd8":
        return data[:24], Image.open(io.BytesIO(data[24:]))
    if data[:2] == b"\xff\xd8":
        return b"", Image.open(io.BytesIO(data))
    idx = data.find(b"\xff\xd8")
    if idx >= 0:
        return data[:idx], Image.open(io.BytesIO(data[idx:]))
    raise ValueError("No JPEG SOI marker found in OZJ")


def write_ozt(dst: Path, rgba_img: Image.Image):
    buf = io.BytesIO()
    rgba_img.convert("RGBA").save(buf, format="TGA", compression=None)
    tga_bytes = buf.getvalue()
    # MuMain siempre salta 4 bytes de cabecera antes del TGA
    out = tga_bytes[:4] + tga_bytes
    dst.write_bytes(out)
    # Verificación automática desde offset 4
    chk = Image.open(io.BytesIO(out[4:]))
    print(f"[OZT] OK {dst.relative_to(ROOT)} ({chk.size} {chk.mode}, hdr=4B)")


def write_ozj(dst: Path, rgb_img: Image.Image):
    buf = io.BytesIO()
    rgb_img.convert("RGB").save(buf, format="JPEG", quality=92)
    jpeg_bytes = buf.getvalue()
    # MuMain siempre salta 24 bytes de cabecera antes del JPEG (SOI \xff\xd8 en offset 24)
    out = jpeg_bytes[:24] + jpeg_bytes
    assert out[24:26] == b"\xff\xd8", f"SOI ausente en offset 24 para {dst}"
    dst.write_bytes(out)
    # Verificación automática desde offset 24
    chk = Image.open(io.BytesIO(out[24:]))
    print(f"[OZJ] OK {dst.relative_to(ROOT)} ({chk.size} {chk.mode}, hdr=24B)")


def main():
    logo_rgba = make_dripus_logo_rgba(512, 256)
    logo_glow_rgb = Image.new("RGB", (512, 256), (0, 0, 0))
    glow_layer = logo_rgba.filter(ImageFilter.GaussianBlur(8))
    logo_glow_rgb.paste(glow_layer, (0, 0), glow_layer)

    for fn in ("MU-logo.OZT", "MuBlue_logo.OZT"):
        p = LOGO_DIR / fn
        if p.exists():
            orig = p.read_bytes()
            orig_im = Image.open(io.BytesIO(orig[4:]))
            scaled = logo_rgba.resize(orig_im.size, Image.Resampling.LANCZOS)
            write_ozt(p, scaled)

    for fn in ("MU-logo_g.OZJ", "MuBlue_logo_g.OZJ"):
        p = LOGO_DIR / fn
        if p.exists():
            _, orig_im = decode_ozj(p.read_bytes())
            scaled = logo_glow_rgb.resize(orig_im.size, Image.Resampling.LANCZOS)
            write_ozj(p, scaled)

    for p in (LOGO_DIR / "Webzenlogo.OZJ", LOCAL_DIR / "webzenlogo.ozj"):
        if p.exists():
            _, orig_im = decode_ozj(p.read_bytes())
            bg = Image.new("RGB", orig_im.size, (10, 8, 12))
            scaled = logo_rgba.resize(orig_im.size, Image.Resampling.LANCZOS)
            bg.paste(scaled, (0, 0), scaled)
            write_ozj(p, bg)

    if PLAZA_REF.exists():
        plaza = Image.open(PLAZA_REF).convert("RGB")
        targets = [
            LOGO_DIR / "Loading01.OZJ",
            LOGO_DIR / "Loading02.OZJ",
            LOGO_DIR / "Loading03.OZJ",
            LOCAL_DIR / "loading01.ozj",
            LOCAL_DIR / "loading02.ozj",
            LOCAL_DIR / "loading03.ozj",
        ]
        for p in targets:
            if p.exists():
                _, orig_im = decode_ozj(p.read_bytes())
                w, h = orig_im.size
                bg = plaza.resize((w, h), Image.Resampling.LANCZOS)
                lw = min(w - 40, 512)
                lh = int(lw * 0.5)
                lg = logo_rgba.resize((lw, lh), Image.Resampling.LANCZOS)
                bg.paste(lg, ((w - lw) // 2, max(12, (h - lh) // 5)), lg)
                write_ozj(p, bg)

    print("[DONE] Logos MU/Webzen y pantallas de carga reemplazados por DRIPUS.")


if __name__ == "__main__":
    main()
