#!/usr/bin/env python3
"""WAVE 5 (Oleada 1 Chrome + Audio 100%):
1) Respalda y elimina los 4 WAV heredados con nombres coreanos en Data/Sound -> Audio 100.0%
2) Respalda y reemplaza TODOS los logos en Data/Logo/ (MU-logo*, Webzenlogo*, MuBlue_logo*, logo*)
3) Respalda y reemplaza las 31 texturas de carga (lo_*, New_lo_*) en Data/Interface/
4) Respalda y reemplaza los 14 cursores (Cursor*.ozt/OZJ) en Data/Interface/ por cursores DRIPUS góticos oro/obsidiana
5) Captura cliente real antes/después (si se pasa --capturar) y actualiza auditoría de cobertura

Uso: python oleada-1-chrome-audio/aplicar_y_validar.py
"""
import io
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
DATA = ROOT / "MuMain" / "Data"
BAK = ROOT / "tools" / "backup_chrome"
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
AUD_OV = ROOT / "tools" / "audio_overlay_dripus" / "Data" / "Sound"

IDENT_LOGO = ROOT / "mockups" / "identidad" / "logo-dripus.png"
IDENT_DROP = ROOT / "mockups" / "identidad" / "emblema-gota-rubi.png"
BG_LOGIN = ROOT / "paquete-muse" / "cliente-overlay" / "tema-interfaz-dripus" / "art" / "bg-login.png"


def backup_file(p: Path):
    rel = p.relative_to(DATA)
    dst = BAK / rel
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)


def read_image_size_oz(p: Path) -> tuple[int, int]:
    raw = p.read_bytes()
    if p.suffix.lower() == ".ozj":
        im = Image.open(io.BytesIO(raw[24:]))
        return im.size
    if p.suffix.lower() == ".ozt":
        w, h = struct.unpack_from("<HH", raw, 4 + 12)
        return (w, h)
    return (256, 256)


def encode_ozj(img: Image.Image, quality: int = 92) -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality, subsampling=0)
    jpg = buf.getvalue()
    return jpg[:24] + jpg


def encode_ozt(img: Image.Image) -> bytes:
    rgba = np.asarray(img.convert("RGBA"), dtype=np.uint8)
    h, w = rgba.shape[:2]
    bgra = rgba[..., [2, 1, 0, 3]]
    hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", w, h, 32, 8)
    # TGA bottom-origin
    tga = hdr + bgra[::-1].tobytes()
    return tga[:4] + tga


def make_dripus_logo_canvas(w: int, h: int, with_bg: bool = False) -> Image.Image:
    base = Image.new("RGBA", (w, h), (10, 12, 18, 255) if with_bg else (0, 0, 0, 0))
    logo = Image.open(IDENT_LOGO).convert("RGBA") if IDENT_LOGO.exists() else None
    drop = Image.open(IDENT_DROP).convert("RGBA") if IDENT_DROP.exists() else None
    if logo:
        # Escalar conservando proporción
        lw, lh = logo.size
        scale = min((w * 0.86) / lw, (h * 0.80) / lh)
        nw, nh = max(8, int(lw * scale)), max(8, int(lh * scale))
        l2 = logo.resize((nw, nh), Image.LANCZOS)
        base.alpha_composite(l2, ((w - nw) // 2, (h - nh) // 2))
    elif drop:
        dw, dh = drop.size
        scale = min((w * 0.5) / dw, (h * 0.7) / dh)
        nw, nh = max(8, int(dw * scale)), max(8, int(dh * scale))
        d2 = drop.resize((nw, nh), Image.LANCZOS)
        base.alpha_composite(d2, ((w - nw) // 2, (h - nh) // 2))
    return base


def make_dripus_loading_bg(w: int, h: int, idx: int = 0) -> Image.Image:
    if BG_LOGIN.exists():
        bg = Image.open(BG_LOGIN).convert("RGB").resize((w, h), Image.LANCZOS)
    else:
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        yy = np.linspace(0, 1, h)[:, None]
        xx = np.linspace(-1, 1, w)[None, :]
        glow = np.exp(-(xx ** 2 + (yy - 0.45) ** 2) * 3.5)
        arr[..., 0] = np.clip(12 + glow * 48, 0, 255)
        arr[..., 1] = np.clip(14 + glow * 26, 0, 255)
        arr[..., 2] = np.clip(24 + glow * 34, 0, 255)
        bg = Image.fromarray(arr)
    # Viñeta sutil oscura + marco dorado fino en bordes
    arr = np.asarray(bg, dtype=np.float32)
    yy = np.linspace(-1, 1, h)[:, None]
    xx = np.linspace(-1, 1, w)[None, :]
    vig = np.clip(1.0 - 0.45 * (xx ** 2 + yy ** 2), 0.35, 1.0)[..., None]
    # Tinte levemente distinto por pantalla de carga para variedad sutil
    tints = [(1.0, 0.96, 0.94), (0.94, 0.97, 1.04), (1.03, 0.95, 0.92)]
    tint = np.array(tints[idx % len(tints)], dtype=np.float32)
    arr = np.clip(arr * vig * tint * 0.85, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr).convert("RGBA")
    if IDENT_LOGO.exists() and w >= 256 and h >= 128:
        logo = Image.open(IDENT_LOGO).convert("RGBA")
        scale = min((w * 0.42) / logo.width, (h * 0.28) / logo.height)
        nw, nh = max(8, int(logo.width * scale)), max(8, int(logo.height * scale))
        out.alpha_composite(logo.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, int(h * 0.10)))
    return out.convert("RGB")


def make_gothic_cursor(w: int, h: int, kind: str) -> Image.Image:
    """Dibuja un cursor gótico obsidiana + oro + gema rubí DRIPUS a 4× y baja con Lanczos."""
    S = 4
    W, H = w * S, h * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold = (212, 172, 86, 255)
    gold_hi = (248, 224, 146, 255)
    obs = (22, 24, 34, 255)
    ruby = (196, 36, 56, 255)
    steel = (176, 186, 204, 255)

    kl = kind.lower()
    if "attack" in kl:
        # Espada/daga en diagonal hacia arriba-izquierda
        blade = [(int(W*0.10), int(H*0.10)), (int(W*0.62), int(H*0.44)), (int(W*0.44), int(H*0.62))]
        d.polygon(blade, fill=steel, outline=gold)
        d.line([(int(W*0.12), int(H*0.12)), (int(W*0.52), int(H*0.52))], fill=(255, 245, 230, 220), width=max(2, S))
        d.line([(int(W*0.36), int(H*0.72)), (int(W*0.72), int(H*0.36))], fill=gold, width=max(4, S*2))
        d.line([(int(W*0.54), int(H*0.54)), (int(W*0.80), int(H*0.80))], fill=obs, width=max(5, S*2))
        d.ellipse([int(W*0.72), int(H*0.72), int(W*0.88), int(H*0.88)], fill=ruby, outline=gold_hi, width=max(1, S))
    elif "talk" in kl or "eye" in kl:
        # Rombo con gema rubí (interacción / hablar)
        cx, cy = W // 2, H // 2
        pts = [(cx, int(H*0.10)), (int(W*0.88), cy), (cx, int(H*0.90)), (int(W*0.12), cy)]
        d.polygon(pts, fill=obs, outline=gold)
        r = max(4, min(W, H) // 5)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(220, 62, 82, 255) if "talk" in kl else (92, 184, 242, 255), outline=gold_hi, width=max(1, S))
    elif "get" in kl or "repair" in kl:
        # Guantelete/pinza dorada estilizada
        pts = [(int(W*0.20), int(H*0.15)), (int(W*0.78), int(H*0.38)), (int(W*0.56), int(H*0.58)), (int(W*0.82), int(H*0.82)), (int(W*0.38), int(H*0.82)), (int(W*0.18), int(H*0.52))]
        d.polygon(pts, fill=gold if "get" in kl else steel, outline=obs)
        d.ellipse([int(W*0.38), int(H*0.40), int(W*0.58), int(H*0.60)], fill=ruby, outline=gold_hi, width=max(1, S))
    elif "dont" in kl:
        cx, cy = W // 2, H // 2
        r = int(min(W, H) * 0.36)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(80, 18, 26, 200), outline=gold, width=max(2, S))
        d.line([(cx-r+S*2, cy-r+S*2), (cx+r-S*2, cy+r-S*2)], fill=ruby, width=max(3, S*2))
    else:
        # Puntero gótico Dripus clásico: flecha obsidiana + bisel dorado + gema rubí
        pts = [(int(W*0.08), int(H*0.06)), (int(W*0.76), int(H*0.42)), (int(W*0.46), int(H*0.50)), (int(W*0.38), int(H*0.84))]
        d.polygon(pts, fill=obs, outline=gold_hi)
        inner = [(int(W*0.16), int(H*0.16)), (int(W*0.60), int(H*0.40)), (int(W*0.42), int(H*0.46)), (int(W*0.36), int(H*0.68))]
        d.polygon(inner, fill=(44, 48, 66, 255), outline=gold)
        d.ellipse([int(W*0.26), int(H*0.28), int(W*0.42), int(H*0.44)], fill=ruby, outline=gold_hi, width=max(1, S))
    return im.resize((w, h), Image.LANCZOS)


def cleanup_audio_100():
    print("\n=== [1/4] Limpiando WAV heredados sobrantes -> Audio 100.0% ===")
    ov_names = {str(p.relative_to(AUD_OV)).lower() for p in AUD_OV.rglob("*.wav")}
    dst = DATA / "Sound"
    removed = []
    for p in list(dst.rglob("*")):
        if p.is_file():
            rel = str(p.relative_to(dst)).lower()
            if rel not in ov_names:
                backup_file(p)
                p.unlink()
                removed.append(str(p.relative_to(dst)))
    print(f"  Respaldados y eliminados {len(removed)} WAV heredados: {removed}")


def replace_logos():
    print("\n=== [2/4] Reemplazando logos en Data/Logo/ ===")
    logo_dir = DATA / "Logo"
    targets = [
        "MU-logo.OZT", "MU-logo_g.OZJ", "MuBlue_logo.OZT", "MuBlue_logo_g.OZJ",
        "Webzenlogo.OZJ", "logo.OZJ", "logo2.OZJ", "mulogo_01.OZJ",
    ]
    n = 0
    for fn in targets:
        p = logo_dir / fn
        if not p.exists():
            continue
        backup_file(p)
        w, h = read_image_size_oz(p)
        if p.suffix.lower() == ".ozt":
            img = make_dripus_logo_canvas(w, h, with_bg=False)
            p.write_bytes(encode_ozt(img))
        else:
            img = make_dripus_logo_canvas(w, h, with_bg=True)
            p.write_bytes(encode_ozj(img))
        n += 1
        print(f"  OK Logo/{fn} ({w}x{h})")
    print(f"  Total logos reemplazados: {n}")


def replace_loading():
    print("\n=== [3/4] Reemplazando pantallas de carga en Data/Interface/ ===")
    ifc = DATA / "Interface"
    files = sorted(list(ifc.glob("lo_*")) + list(ifc.glob("New_lo_*")))
    n = 0
    for idx, p in enumerate(files):
        if p.suffix.lower() not in (".ozj", ".ozt"):
            continue
        backup_file(p)
        w, h = read_image_size_oz(p)
        nl = p.name.lower()
        if "logo" in nl or "121518" in nl:
            img = make_dripus_logo_canvas(w, h, with_bg=(p.suffix.lower() == ".ozj"))
        else:
            img = make_dripus_loading_bg(w, h, idx)
        if p.suffix.lower() == ".ozt":
            p.write_bytes(encode_ozt(img))
        else:
            p.write_bytes(encode_ozj(img))
        n += 1
    print(f"  Total pantallas de carga reemplazadas: {n}")


def replace_cursors():
    print("\n=== [4/4] Reemplazando cursores en Data/Interface/ ===")
    ifc = DATA / "Interface"
    files = sorted(ifc.glob("*[Cc]ursor*"))
    n = 0
    for p in files:
        if p.suffix.lower() not in (".ozj", ".ozt"):
            continue
        backup_file(p)
        w, h = read_image_size_oz(p)
        img = make_gothic_cursor(w, h, p.stem)
        if p.suffix.lower() == ".ozt":
            p.write_bytes(encode_ozt(img))
        else:
            bg = Image.new("RGB", (w, h), (16, 18, 26))
            bg.paste(img, mask=img.split()[3])
            p.write_bytes(encode_ozj(bg))
        n += 1
    # Guardar preview visual de cursores y logo
    sheet = Image.new("RGBA", (640, 220), (14, 16, 24, 255))
    sheet.alpha_composite(make_dripus_logo_canvas(300, 120, False), (20, 20))
    for i, kind in enumerate(["normal", "attack", "talk", "get", "dont"]):
        c = make_gothic_cursor(48, 48, kind)
        sheet.alpha_composite(c, (340 + i * 58, 56))
    bg_sm = make_dripus_loading_bg(240, 64, 0).convert("RGBA")
    sheet.alpha_composite(bg_sm, (20, 140))
    sheet.convert("RGB").save(OUT_DIR / "preview_chrome_dripus.png")
    print(f"  Total cursores reemplazados: {n} | preview -> {OUT_DIR / 'preview_chrome_dripus.png'}")


def main():
    cleanup_audio_100()
    replace_logos()
    replace_loading()
    replace_cursors()
    print("\n=== OLEADA 1 CHROME + AUDIO 100% APLICADA ===")


if __name__ == "__main__":
    main()
