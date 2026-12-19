#!/usr/bin/env python3
"""DRIPUS — Oleada 4: Replicación HQ V4 (2048x2048 MUX\\x02) para las 6 clases restantes.

Usa los atlas UV reales de cada plantilla (100% calce de rostro, ojos, pelo, manos,
pantalón y botas), respalda los originales en tools/backup_hq_skins/ y aplica una
pasada HQ V4 anti-aliased (sin ruido de 1px / cero pixel art) con identidad de
color propia DRIPUS por clase y oscurecimiento controlado en botas/ropa oscura.

Mapeo exacto verificado en BMDs de MuMain/Data/Player:
  - Dark Sage     (01): skin_hq_class01.OZJ
  - Shadow Knight (02): skin_hq_class02.OZJ  (YA HECHO en piloto-sk-v4, no se toca)
  - Elf Huntress  (03): skin_hq_class03.OZJ
  - Ice Knight    (04): skin_hq_class04.OZJ
  - Viking        (05): skin_hq_class05.OZJ
  - Witch         (06): Skinclass106.OZJ
  - Orc Brute     (07): LevelClass107.OZJ
"""
import io
from pathlib import Path
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
PLAYER_DIR = ROOT / "MuMain" / "Data" / "Player"
BAK_DIR = ROOT / "tools" / "backup_hq_skins"
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
BAK_DIR.mkdir(parents=True, exist_ok=True)

S = 2048


def backup_once(p: Path):
    dst = BAK_DIR / p.name
    if not dst.exists():
        shutil.copy2(p, dst)
    return dst


def decode_ozj(p: Path) -> Image.Image:
    raw = p.read_bytes()
    return Image.open(io.BytesIO(raw[24:])).convert("RGB")


def write_ozj_mux2(im: Image.Image, dst: Path):
    bio = io.BytesIO()
    im.convert("RGB").save(bio, format="JPEG", quality=93, subsampling=0)
    jpg = bio.getvalue()
    hdr = b"MUX\x02" + jpg[4:24]
    dst.write_bytes(hdr + jpg)


def rgb_to_hsv_np(rgb: np.ndarray):
    """rgb float32 [0..1] -> h [0..360), s [0..1], v [0..1]."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    diff = mx - mn
    h = np.zeros_like(mx)
    nz = diff > 1e-6
    rm = nz & (mx == r)
    gm = nz & (mx == g)
    bm = nz & (mx == b)
    h[rm] = (60.0 * ((g[rm] - b[rm]) / diff[rm])) % 360.0
    h[gm] = 60.0 * ((b[gm] - r[gm]) / diff[gm] + 2.0)
    h[bm] = 60.0 * ((r[bm] - g[bm]) / diff[bm] + 4.0)
    s = np.where(mx > 1e-6, diff / np.maximum(mx, 1e-6), 0.0)
    return h, s, mx


def is_skin_mask(rgb: np.ndarray) -> np.ndarray:
    """Detecta piel humana cálida para preservar rostro, cuello y manos legibles."""
    h, s, v = rgb_to_hsv_np(rgb)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (
        ((h <= 46.0) | (h >= 342.0))
        & (s >= 0.14) & (s <= 0.72)
        & (v >= 0.30)
        & (r > g * 1.03) & (g > b * 0.96)
    )
    # Suavizar bordes de la máscara de piel para transiciones naturales
    m = Image.fromarray((skin.astype(np.uint8) * 255), mode="L").filter(ImageFilter.GaussianBlur(radius=4.0))
    return np.asarray(m, dtype=np.float32) / 255.0


def smooth_detail_pbr(rgb01: np.ndarray, skin_m: np.ndarray, normal_strength: float = 4.2) -> np.ndarray:
    """Upscale anti-aliased sin pixel art: suaviza micro-ruido y realza biseles suaves."""
    # Reducir bloque JPEG/aliasing del original escalado manteniendo contornos
    pil = Image.fromarray(np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8))
    soft = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=1.8)), dtype=np.float32) / 255.0
    wide = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=9.0)), dtype=np.float32) / 255.0

    # Extraer relieve suave de frecuencias medias (cero ruido 1px)
    rel = np.clip((soft - wide) * 1.45, -0.35, 0.35)
    luma = 0.299 * soft[..., 0] + 0.587 * soft[..., 1] + 0.114 * soft[..., 2]

    # Sombreado direccional suave tipo PBR sobre luma suavizada
    gy, gx = np.gradient(luma)
    nx = -gx * normal_strength
    ny = -gy * normal_strength
    nz = np.ones_like(luma)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv; ny *= inv; nz *= inv

    l1 = np.array([-0.32, -0.48, 0.82], dtype=np.float32); l1 /= np.linalg.norm(l1)
    diff = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    light = 0.78 + 0.34 * diff

    # Menos contraste artificial en piel para que el rostro se vea cálido y suave
    factor = light * (1.0 - 0.60 * skin_m) + (0.94 + 0.12 * diff) * (0.60 * skin_m)
    out = soft + rel * 0.22 * (1.0 - 0.65 * skin_m[..., None])
    out = out * factor[..., None]
    return np.clip(out, 0.0, 1.0)


def tint_ramp(luma: np.ndarray, c_dk, c_md, c_hi) -> np.ndarray:
    """Mapea luminancia [0..1] a una rampa de 3 colores propia DRIPUS."""
    dk = np.array(c_dk, dtype=np.float32) / 255.0
    md = np.array(c_md, dtype=np.float32) / 255.0
    hi = np.array(c_hi, dtype=np.float32) / 255.0
    t = np.clip(luma, 0.0, 1.0)
    lo_part = np.clip(t * 2.0, 0.0, 1.0)[..., None]
    hi_part = np.clip((t - 0.5) * 2.0, 0.0, 1.0)[..., None]
    a = dk * (1.0 - lo_part) + md * lo_part
    b = md * (1.0 - hi_part) + hi * hi_part
    return np.where(t[..., None] < 0.5, a, b)


def apply_dripus_palette(rgb01: np.ndarray, cfg: dict) -> np.ndarray:
    """Re-colorea el atuendo/armadura con identidad DRIPUS manteniendo la piel."""
    h, s, v = rgb_to_hsv_np(rgb01)
    luma = 0.299 * rgb01[..., 0] + 0.587 * rgb01[..., 1] + 0.114 * rgb01[..., 2]
    skin_m = is_skin_mask(rgb01)

    # Remapear piel si la clase es Orc Brute (piel verde oliva orco)
    if cfg.get("orc_skin"):
        orc_rgb = tint_ramp(
            np.clip(luma * 1.06, 0.0, 1.0),
            (36, 56, 26),
            (88, 122, 54),
            (152, 186, 98),
        )
        skin_base = orc_rgb * 0.88 + rgb01 * 0.12
    else:
        # Piel humana cálida ligeramente más limpia y legible
        warm = np.array(cfg.get("skin_tint", [1.04, 1.01, 0.96]), dtype=np.float32)
        skin_base = np.clip(rgb01 * warm, 0.0, 1.0)

    # Ropa/armadura: rampa primaria + acento secundario en zonas muy claras/doradas
    prim = tint_ramp(np.clip(luma * cfg.get("luma_gain", 1.0), 0.0, 1.0),
                     cfg["c_dk"], cfg["c_md"], cfg["c_hi"])
    trim = tint_ramp(np.clip(luma * 1.05, 0.0, 1.0),
                     cfg["t_dk"], cfg["t_md"], cfg["t_hi"])

    # Zonas metálicas/claras/saturadas altas reciben el acento (oro/plata/bronce)
    trim_mask = np.clip((luma - 0.58) * 3.2, 0.0, 1.0) * (1.0 - skin_m)
    gear = prim * (1.0 - trim_mask[..., None]) + trim * trim_mask[..., None]

    # Preservar un 16% de variación original para mantener detalles pintados (ojos/correas)
    gear = np.clip(gear * 0.84 + rgb01 * 0.16 * cfg.get("orig_mix", 1.0), 0.0, 1.0)

    # Clamp suave de luces en zonas oscuras para evitar botas/pantalones quemados blancos
    max_gear = cfg.get("gear_max_luma", 0.78)
    g_luma = 0.299 * gear[..., 0] + 0.587 * gear[..., 1] + 0.114 * gear[..., 2]
    scale = np.where(g_luma > max_gear, max_gear / np.maximum(g_luma, 1e-5), 1.0)
    gear = np.clip(gear * scale[..., None], 0.0, 1.0)

    combined = gear * (1.0 - skin_m[..., None]) + skin_base * skin_m[..., None]
    out = smooth_detail_pbr(combined, skin_m, normal_strength=cfg.get("normal_strength", 4.2))
    return out


CLASSES = [
    {
        "name": "Dark Sage",
        "file": "skin_hq_class01.OZJ",
        "c_dk": (18, 16, 30),
        "c_md": (62, 46, 108),
        "c_hi": (146, 118, 206),
        "t_dk": (92, 66, 30),
        "t_md": (188, 148, 78),
        "t_hi": (236, 206, 134),
        "gear_max_luma": 0.76,
    },
    {
        "name": "Elf Huntress",
        "file": "skin_hq_class03.OZJ",
        "c_dk": (16, 38, 26),
        "c_md": (42, 104, 68),
        "c_hi": (124, 186, 128),
        "t_dk": (98, 66, 34),
        "t_md": (196, 152, 84),
        "t_hi": (242, 212, 142),
        "gear_max_luma": 0.78,
    },
    {
        "name": "Ice Knight",
        "file": "skin_hq_class04.OZJ",
        "c_dk": (16, 28, 46),
        "c_md": (56, 112, 168),
        "c_hi": (148, 208, 240),
        "t_dk": (72, 82, 98),
        "t_md": (164, 182, 206),
        "t_hi": (222, 236, 248),
        "gear_max_luma": 0.80,
    },
    {
        "name": "Viking",
        "file": "skin_hq_class05.OZJ",
        "c_dk": (26, 22, 20),
        "c_md": (96, 62, 42),
        "c_hi": (176, 122, 76),
        "t_dk": (84, 54, 28),
        "t_md": (186, 132, 68),
        "t_hi": (232, 192, 120),
        "gear_max_luma": 0.76,
    },
    {
        "name": "Witch",
        "file": "Skinclass106.OZJ",
        "c_dk": (22, 14, 24),
        "c_md": (94, 28, 56),
        "c_hi": (184, 68, 108),
        "t_dk": (78, 72, 86),
        "t_md": (172, 162, 186),
        "t_hi": (226, 218, 234),
        "gear_max_luma": 0.76,
    },
    {
        "name": "Orc Brute",
        "file": "LevelClass107.OZJ",
        "orc_skin": True,
        "c_dk": (28, 20, 18),
        "c_md": (106, 46, 36),
        "c_hi": (182, 84, 56),
        "t_dk": (78, 58, 34),
        "t_md": (168, 124, 68),
        "t_hi": (220, 182, 114),
        "gear_max_luma": 0.75,
    },
]


def main():
    thumbs = []
    for cfg in CLASSES:
        dst = PLAYER_DIR / cfg["file"]
        if not dst.exists():
            print(f"[SKIP] No existe {dst}")
            continue
        bak = backup_once(dst)
        orig = decode_ozj(bak)
        orig_sz = orig.size
        up = orig.resize((S, S), Image.LANCZOS)
        arr = np.asarray(up, dtype=np.float32) / 255.0
        out_arr = apply_dripus_palette(arr, cfg)
        out_im = Image.fromarray(np.clip(out_arr * 255.0, 0, 255).astype(np.uint8), mode="RGB")

        write_ozj_mux2(out_im, dst)
        # Verify round-trip
        chk = decode_ozj(dst)
        assert chk.size == (S, S), f"size mismatch {cfg['file']}: {chk.size}"

        png_out = OUT_DIR / f"v4_{cfg['name'].lower().replace(' ', '_')}_2048.png"
        out_im.save(png_out)
        kb = dst.stat().st_size // 1024
        print(f"[OK] {cfg['name']:13s} -> {cfg['file']:20s} ({orig_sz[0]}x{orig_sz[1]} -> {S}x{S} MUX\\x02, {kb} KB)")

        t = Image.new("RGB", (512, 286), (14, 15, 22))
        t.paste(orig.resize((240, 240), Image.LANCZOS), (8, 38))
        t.paste(out_im.resize((240, 240), Image.LANCZOS), (262, 38))
        d = ImageDraw.Draw(t)
        d.text((12, 10), f"{cfg['name']} — ORIGINAL vs DRIPUS V4 (2048x2048)", fill=(238, 204, 132))
        thumbs.append(t)

    # Hoja comparativa 2x3
    sheet = Image.new("RGB", (512 * 2 + 24, 286 * 3 + 32), (10, 11, 16))
    for i, t in enumerate(thumbs):
        x = 8 + (i % 2) * 520
        y = 8 + (i // 2) * 294
        sheet.paste(t, (x, y))
    sheet_path = OUT_DIR / "hoja_6_clases_v4.png"
    sheet.save(sheet_path)
    print(f"\nHoja comparativa guardada -> {sheet_path}")


if __name__ == "__main__":
    main()
