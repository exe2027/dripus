#!/usr/bin/env python3
"""
DRIPUS — Transforma MuMain/Data/World1 (Lorencia verde) en Valle de las Quests (Capital nocturna):
  1. Respalda los tiles originales y TerrainLight.OZJ / lorencia.OZT en tools/backup_world1/.
  2. Reemplaza todos los Tile*.OZJ / Tile*.OZT de World1 con texturas seamless de adoquines
     pizarra nocturna, losas góticas, musgo oscuro sombrío, madera carbonizada y agua obsidiana
     inspiradas en mockups/referencias/ciudad-plaza-ui.jpg.
  3. Regrada TerrainLight.OZJ a iluminación nocturna azul-acero con focos cálidos de antorchas
     en la plaza central (para que el Shadow Knight destaque con alto contraste).
  4. Reemplaza lorencia.OZT (Data/Local/Spn/ImgsMapName/ y Data/Interface/) por el cartel
     dorado "Valle de las Quests" (166x90 RGBA TGA, encabezado exacto de 4 bytes).
  5. Mueve test0Dk en dripus-db a la plaza exterior abierta (134, 127) (5 tiles al oeste de
     la fuente central, fuera de la taberna y con 0 ítems equipados en slots 0..11).
"""

import io
import math
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
WORLD1 = REPO / "MuMain" / "Data" / "World1"
BACKUP = REPO / "tools" / "backup_world1"
OZT_TARGETS = [
    REPO / "MuMain" / "Data" / "Local" / "Spn" / "ImgsMapName" / "lorencia.OZT",
    REPO / "MuMain" / "Data" / "Interface" / "lorencia.OZT",
]


def backup_world1():
    if BACKUP.exists() and (BACKUP / "TerrainLight.OZJ").exists():
        print("[BACKUP] World1 ya respaldado en tools/backup_world1/.", flush=True)
        return
    (BACKUP / "World1").mkdir(parents=True, exist_ok=True)
    for f in WORLD1.iterdir():
        if f.is_file() and (f.name.startswith("Tile") or f.name == "TerrainLight.OZJ"):
            shutil.copy2(f, BACKUP / "World1" / f.name)
    for i, t in enumerate(OZT_TARGETS):
        if t.exists():
            shutil.copy2(t, BACKUP / f"lorencia_{i}.OZT")
    shutil.copy2(WORLD1 / "TerrainLight.OZJ", BACKUP / "TerrainLight.OZJ")
    print("[BACKUP] Respaldados tiles y TerrainLight.OZJ de World1.", flush=True)


def write_ozj(im: Image.Image, dst: Path, quality: int = 90):
    bio = io.BytesIO()
    im.convert("RGB").save(bio, format="JPEG", quality=quality, optimize=True)
    jpg = bio.getvalue()
    dst.write_bytes(jpg[:24] + jpg)
    # Verificar desde offset 24
    chk = Image.open(io.BytesIO(dst.read_bytes()[24:]))
    assert chk.size == im.size, f"OZJ mismatch {dst}"


def write_ozt(im: Image.Image, dst: Path):
    bio = io.BytesIO()
    im.convert("RGBA").save(bio, format="TGA", compression=None)
    tga = bio.getvalue()
    dst.write_bytes(tga[:4] + tga)
    chk = Image.open(io.BytesIO(dst.read_bytes()[4:]))
    assert chk.size == im.size, f"OZT mismatch {dst}"


def _tileable_noise(h: int, w: int, seed: int, freq: int = 8) -> np.ndarray:
    rng = np.random.default_rng(seed)
    base = rng.random((freq, freq), dtype=np.float32)
    # Upsample suave periódico (FFT/tile)
    big = np.tile(base, (3, 3))
    im = Image.fromarray((big * 255).astype(np.uint8)).resize((w * 3, h * 3), Image.BICUBIC)
    arr = np.asarray(im, dtype=np.float32)[h:2 * h, w:2 * w] / 255.0
    return arr


def make_cobblestone_tile(size: tuple[int, int], seed: int, base_rgb, mortar_rgb, rows=8, cols=8) -> Image.Image:
    w, h = size
    n1 = _tileable_noise(h, w, seed, 6)
    n2 = _tileable_noise(h, w, seed + 17, 16)
    n3 = _tileable_noise(h, w, seed + 31, 32)
    noise = 0.50 * n1 + 0.30 * n2 + 0.20 * n3

    yy, xx = np.meshgrid(np.linspace(0, rows, h, endpoint=False), np.linspace(0, cols, w, endpoint=False), indexing="ij")
    row_i = np.floor(yy).astype(np.int32)
    fx = (xx + (row_i % 2) * 0.5) % 1.0
    fy = yy % 1.0

    # Distancias a borde de adoquín (junta con pequeña variación orgánica)
    wob = (n2 - 0.5) * 0.08
    dx_edge = np.minimum(fx, 1.0 - fx) + wob
    dy_edge = np.minimum(fy, 1.0 - fy) + wob * 0.8
    edge = np.minimum(dx_edge, dy_edge)
    stone_mask = np.clip((edge - 0.038) / 0.055, 0.0, 1.0)

    # Variación de tono por piedra individual
    rng = np.random.default_rng(seed + 101)
    stone_lut = rng.uniform(0.76, 1.24, (rows + 2, cols + 2)).astype(np.float32)
    col_i = np.floor((xx + (row_i % 2) * 0.5) % cols).astype(np.int32)
    stone_var = stone_lut[row_i % rows, col_i % cols]

    # Bisel suave en la parte superior de cada losa
    bevel = 0.88 + 0.16 * (1.0 - fy) * stone_mask

    base = np.array(base_rgb, dtype=np.float32)[None, None, :]
    mortar = np.array(mortar_rgb, dtype=np.float32)[None, None, :]
    stone_col = base * (stone_var * (0.82 + 0.36 * noise) * bevel)[:, :, None]
    mortar_col = mortar * (0.75 + 0.40 * noise)[:, :, None]
    rgb = mortar_col * (1.0 - stone_mask[:, :, None]) + stone_col * stone_mask[:, :, None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def make_organic_ground(size: tuple[int, int], seed: int, col_dark, col_mid, col_hi) -> Image.Image:
    w, h = size
    n1 = _tileable_noise(h, w, seed, 6)
    n2 = _tileable_noise(h, w, seed + 13, 14)
    n3 = _tileable_noise(h, w, seed + 29, 28)
    n = np.clip(0.45 * n1 + 0.35 * n2 + 0.20 * n3, 0.0, 1.0)

    c0 = np.array(col_dark, dtype=np.float32)
    c1 = np.array(col_mid, dtype=np.float32)
    c2 = np.array(col_hi, dtype=np.float32)
    rgb = np.where(
        n[:, :, None] < 0.5,
        c0 + (c1 - c0) * (n[:, :, None] * 2.0),
        c1 + (c2 - c1) * ((n[:, :, None] - 0.5) * 2.0),
    )
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def regrade_ozt_dark(src_ozt: Path, dst_ozt: Path, tint_rgb=(0.45, 0.48, 0.52), mult=0.52):
    im = Image.open(io.BytesIO(src_ozt.read_bytes()[4:])).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32)
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])[:, :, None]
    t = np.array(tint_rgb, dtype=np.float32)[None, None, :]
    # Desaturar el verde brillante de Lorencia y llevarlo a musgo oscuro / ceniza nocturna
    arr[:, :, :3] = np.clip((arr[:, :, :3] * 0.32 + lum * 0.68) * t * (mult * 2.0), 0, 255)
    write_ozt(Image.fromarray(arr.astype(np.uint8), mode="RGBA"), dst_ozt)


def patch_terrain_light():
    src = BACKUP / "TerrainLight.OZJ"
    im = Image.open(io.BytesIO(src.read_bytes()[24:])).convert("RGB")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    h, w, _ = arr.shape
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Tinte nocturno azul-pizarra con contraste legible para la silueta del Shadow Knight
    cool = np.stack([lum * 0.66 + 0.08, lum * 0.72 + 0.09, lum * 0.88 + 0.13], axis=-1)

    # Halo cálido de antorchas en la plaza central (x=120..154, y=114..142) estilo ciudad-plaza-ui.jpg
    yy, xx = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")
    torch_spots = [
        (134, 127, 18.0, 0.55),  # Spawn plaza del personaje (bien iluminado!)
        (140, 127, 15.0, 0.42),  # Fuente central
        (126, 120, 13.0, 0.32),  # Entrada norte
        (146, 120, 12.0, 0.30),  # Esquina noreste
        (146, 134, 12.0, 0.30),  # Esquina sureste
        (130, 134, 13.0, 0.30),  # Esquina suroeste
    ]
    warm = np.zeros_like(cool)
    for tx, ty, rad, strength in torch_spots:
        g = np.exp(-(((xx - tx) ** 2 + (yy - ty) ** 2) / (2.0 * rad * rad)))
        warm[:, :, 0] += g * strength * 1.00
        warm[:, :, 1] += g * strength * 0.72
        warm[:, :, 2] += g * strength * 0.40

    out = np.clip(cool + warm * 0.72, 0.10, 1.0)
    write_ozj(Image.fromarray((out * 255).astype(np.uint8), mode="RGB"), WORLD1 / "TerrainLight.OZJ", quality=92)
    print("[LIGHT] TerrainLight.OZJ regradado a noche azul-acero + antorchas cálidas en la plaza.", flush=True)


def make_map_banner(out_ozt: Path):
    w, h = 166, 90
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # Fondo sutil oscuro translúcido tipo placa heráldica Dripus
    dr.rounded_rectangle([6, 10, w - 6, h - 10], radius=10, fill=(14, 12, 18, 210), outline=(196, 158, 92, 220), width=2)
    dr.rounded_rectangle([10, 14, w - 10, h - 14], radius=7, outline=(120, 92, 52, 160), width=1)

    font_big = None
    font_sm = None
    for fpath in ("C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/palab.ttf", "C:/Windows/Fonts/timesbd.ttf"):
        if os.path.exists(fpath):
            font_big = ImageFont.truetype(fpath, 16)
            font_sm = ImageFont.truetype(fpath, 10)
            break
    if font_big is None:
        font_big = ImageFont.load_default()
        font_sm = font_big

    t1 = "VALLE DE LAS QUESTS"
    t2 = "CAPITAL DRIPUS"
    b1 = dr.textbbox((0, 0), t1, font=font_big)
    tw1 = b1[2] - b1[0]
    if tw1 > w - 18:
        for fpath in ("C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"):
            if os.path.exists(fpath):
                font_big = ImageFont.truetype(fpath, 13)
                break
        b1 = dr.textbbox((0, 0), t1, font=font_big)
        tw1 = b1[2] - b1[0]
    dr.text(((w - tw1) // 2 + 1, 29), t1, font=font_big, fill=(0, 0, 0, 220))
    dr.text(((w - tw1) // 2, 28), t1, font=font_big, fill=(238, 206, 132, 255))

    b2 = dr.textbbox((0, 0), t2, font=font_sm)
    tw2 = b2[2] - b2[0]
    dr.line([28, 52, w - 28, 52], fill=(196, 158, 92, 190), width=1)
    dr.text(((w - tw2) // 2, 57), t2, font=font_sm, fill=(205, 190, 162, 240))

    write_ozt(im, out_ozt)
    print(f"[BANNER] {out_ozt} (166x90 RGBA, 4B hdr verified)", flush=True)


def move_test0dk_to_plaza():
    sql = """
UPDATE data."Character"
SET "PositionX" = 134, "PositionY" = 127
WHERE "Name" = 'test0Dk';
SELECT "Name", "PositionX", "PositionY" FROM data."Character" WHERE "Name" = 'test0Dk';
"""
    out = subprocess.check_output(
        ["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu"],
        input=sql.encode("utf-8"),
    ).decode("utf-8", errors="replace")
    print("[DB] test0Dk reposicionado en plaza exterior abierta (134, 127):\n" + out.strip(), flush=True)


def main():
    backup_world1()

    # 1. Césped/musgo oscuro sombrío (elimina el verde brillante de Lorencia)
    write_ozj(make_organic_ground((256, 256), 11, (20, 24, 24), (36, 41, 37), (52, 57, 48)), WORLD1 / "TileGrass01.OZJ")
    write_ozj(make_organic_ground((128, 128), 22, (22, 25, 27), (38, 43, 40), (58, 60, 52)), WORLD1 / "TileGrass02.OZJ")
    write_ozj(make_organic_ground((128, 128), 33, (26, 28, 32), (42, 46, 44), (62, 62, 56)), WORLD1 / "TileMgrass.OZJ")

    # 2. Adoquines y losas oscuras de la capital (estilo ciudad-plaza-ui.jpg)
    write_ozj(make_cobblestone_tile((256, 256), 44, (78, 76, 80), (24, 22, 26), 8, 8), WORLD1 / "TileGround01.OZJ")
    write_ozj(make_cobblestone_tile((128, 128), 55, (70, 68, 74), (22, 20, 25), 6, 6), WORLD1 / "TileGround01x.OZJ")
    write_ozj(make_cobblestone_tile((128, 128), 66, (62, 58, 60), (20, 18, 22), 5, 5), WORLD1 / "TileGround02.OZJ")
    write_ozj(make_organic_ground((128, 128), 77, (28, 25, 27), (46, 41, 42), (66, 58, 56)), WORLD1 / "TileGround03.OZJ")

    # 3. Cantería gótica y piedras de plaza
    write_ozj(make_cobblestone_tile((256, 256), 88, (88, 84, 86), (26, 24, 28), 6, 6), WORLD1 / "TileRock01.OZJ")
    write_ozj(make_cobblestone_tile((128, 128), 99, (76, 73, 78), (24, 22, 26), 4, 4), WORLD1 / "TileRock02.OZJ")
    write_ozj(make_cobblestone_tile((256, 256), 110, (82, 77, 74), (24, 21, 24), 8, 4), WORLD1 / "TileRock03.OZJ")
    write_ozj(make_cobblestone_tile((256, 256), 121, (72, 70, 76), (20, 19, 24), 10, 6), WORLD1 / "TileRock04.OZJ")
    write_ozj(make_cobblestone_tile((256, 256), 132, (68, 65, 70), (19, 18, 22), 6, 6), WORLD1 / "TileRock05.OZJ")
    write_ozj(make_cobblestone_tile((128, 128), 143, (74, 70, 74), (22, 20, 24), 4, 4), WORLD1 / "TileRock06.OZJ")
    write_ozj(make_cobblestone_tile((256, 256), 154, (84, 79, 75), (25, 22, 24), 7, 7), WORLD1 / "TileRock07.OZJ")
    write_ozj(make_cobblestone_tile((128, 128), 165, (80, 76, 82), (24, 22, 26), 6, 6), WORLD1 / "TileMstone.OZJ")

    # 4. Agua nocturna obsidiana y madera oscura carbonizada
    write_ozj(make_organic_ground((256, 256), 176, (12, 20, 34), (20, 36, 56), (34, 56, 78)), WORLD1 / "TileWater01.OZJ")
    write_ozj(make_cobblestone_tile((128, 128), 187, (58, 40, 30), (18, 12, 10), 10, 2), WORLD1 / "TileWood01.OZJ")

    # 5. Regradar OZT de bordes de pasto/piedra (conservando alpha original)
    for fn in ("TileGrass01.OZT", "TileGrass02.OZT", "TileGrass03.OZT", "TileGround01.OZT"):
        src = BACKUP / "World1" / fn
        if src.exists():
            regrade_ozt_dark(src, WORLD1 / fn, tint_rgb=(0.48, 0.50, 0.46), mult=0.50)

    # 6. Iluminación nocturna azul-acero + antorchas cálidas en plaza
    patch_terrain_light()

    # 7. Banner "Valle de las Quests"
    for target in OZT_TARGETS:
        if target.parent.exists():
            make_map_banner(target)

    # 8. Reposicionar test0Dk en la plaza exterior abierta
    move_test0dk_to_plaza()
    print("[DONE] World1 transformado a Valle de las Quests.", flush=True)


if __name__ == "__main__":
    main()
