#!/usr/bin/env python3
"""DRIPUS — Oleada 10: Replicación HQ V4 de sets, armas, escudos y alas para las 6 clases restantes.

Respeta intactos los 15 sets, 15 espadas, 15 escudos y 5 alas del piloto Shadow Knight (Oleada 8).
Respalda originales en tools/backup_6clases_items/ y tools/backup_6clases_jsons/.
"""
import csv
import io
import json
from pathlib import Path
import shutil
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
DATA = ROOT / "MuMain" / "Data"
ITEMS_DIR = DATA / "Items"
MODELS_DIR = ITEMS_DIR / "Models"
BAK_TEX = ROOT / "tools" / "backup_6clases_items"
BAK_JSON = ROOT / "tools" / "backup_6clases_jsons"
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
BAK_TEX.mkdir(parents=True, exist_ok=True)
BAK_JSON.mkdir(parents=True, exist_ok=True)

XOR_KEY = bytes([0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
                 0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2])

SKIN_SKIP = {
    "hide.jpg", "hide_m.jpg", "skin_barbarian_01.jpg", "level_man01.jpg",
    "skinclass301.jpg", "darknight_face.jpg", "guard_hair.tga",
    "flarered.jpg", "thunder01.jpg", "firehik02.jpg", "lightningblast.jpg",
    "skin_wizard_01.jpg", "skin_archer_01.jpg", "skin_ff.jpg", "skin_e1.jpg",
    "skin_special_01.jpg", "skinclass106.jpg", "levelclass107.jpg",
}

COLOR_RGB = {
    "Obsidian Black":      ((18, 20, 28),   (48, 52, 68),    (104, 112, 136)),
    "Polished Silver":     ((52, 58, 70),   (138, 148, 168), (224, 232, 246)),
    "Antique Bronze":      ((58, 40, 22),   (136, 98, 54),   (212, 166, 102)),
    "Ivory Steel":         ((64, 62, 68),   (152, 148, 158), (234, 228, 236)),
    "Midnight Blue Steel": ((16, 26, 52),   (48, 76, 138),   (118, 156, 222)),
    "Violet Black Cloth":  ((22, 14, 34),   (58, 36, 92),    (124, 84, 178)),
    "Silver Grey Cloth":   ((58, 62, 72),   (128, 134, 148), (198, 206, 220)),
    "Deep Teal Cloth":     ((12, 46, 56),   (28, 112, 132),  (74, 182, 202)),
    "Burgundy Cloth":      ((64, 14, 28),   (142, 30, 56),   (212, 74, 104)),
    "Indigo Cloth":        ((24, 22, 68),   (56, 54, 146),   (122, 118, 218)),
    "Forest Green Cloth":  ((14, 46, 24),   (36, 108, 58),   (88, 178, 112)),
    "Moss Cloth":          ((32, 46, 22),   (78, 108, 52),   (146, 182, 102)),
    "Bark Brown Leather":  ((44, 28, 18),   (104, 68, 42),   (174, 122, 82)),
    "Autumn Russet":       ((68, 32, 16),   (154, 78, 38),   (224, 138, 78)),
    "Frost Blue Steel":    ((24, 52, 84),   (66, 134, 198),  (154, 212, 248)),
    "Glacier White":       ((76, 88, 102),  (168, 188, 212), (236, 244, 254)),
    "Charcoal Iron":       ((28, 30, 36),   (74, 80, 92),    (142, 150, 168)),
    "Wolf Fur":            ((42, 36, 30),   (104, 92, 78),   (176, 162, 142)),
    "Nordic Bronze":       ((62, 44, 24),   (146, 106, 56),  (218, 172, 104)),
    "Volcanic Iron":       ((32, 22, 22),   (88, 48, 42),    (168, 96, 82)),
    "Tanned Hide":         ((56, 36, 22),   (134, 86, 52),   (204, 148, 96)),
    "Crimson Cloth":       ((68, 12, 20),   (156, 28, 42),   (228, 64, 78)),
    "Emerald Cloth":       ((12, 54, 34),   (28, 128, 78),   (76, 198, 132)),
    "Teal Cloth":          ((12, 52, 62),   (26, 122, 142),  (78, 196, 214)),
    "Royal Blue Cloth":    ((16, 32, 82),   (38, 78, 176),   (96, 148, 238)),
    "Violet Cloth":        ((46, 18, 68),   (108, 44, 154),  (178, 98, 226)),
    "Sapphire Blue":       ((18, 44, 102),  (44, 106, 204),  (116, 182, 250)),
    "Topaz Amber":         ((92, 52, 12),   (198, 126, 28),  (248, 198, 86)),
    "Emerald Green":       ((14, 68, 36),   (34, 156, 84),   (96, 228, 142)),
    "Ruby Red":            ((82, 10, 22),   (186, 24, 46),   (246, 74, 92)),
    "Amethyst Violet":     ((58, 20, 88),   (134, 52, 192),  (206, 124, 248)),
    "Copper Trim":         ((76, 38, 20),   (168, 92, 52),   (234, 156, 104)),
    "Pearl White":         ((88, 92, 102),  (176, 182, 196), (244, 246, 252)),
    "Burnished Gold":      ((88, 62, 20),   (188, 142, 56),  (246, 212, 118)),
    "Scarlet Enamel":      ((86, 16, 18),   (192, 38, 36),   (248, 96, 82)),
    "Turquoise Enamel":    ((14, 68, 74),   (36, 158, 168),  (102, 232, 238)),
    "Moonstone White":     ((84, 92, 108),  (172, 184, 208), (242, 246, 254)),
    "Obsidian Trim":       ((20, 22, 30),   (54, 58, 76),    (112, 120, 146)),
    "Copper Thread":       ((76, 42, 22),   (168, 96, 54),   (234, 158, 106)),
    "Bone White Lining":   ((86, 80, 72),   (174, 164, 148), (238, 230, 214)),
    "Silver Runes":        ((64, 72, 86),   (154, 168, 190), (228, 238, 252)),
    "Gold Script":         ((92, 66, 22),   (194, 146, 58),  (248, 216, 124)),
    "Cyan Glow":           ((18, 72, 86),   (44, 174, 204),  (124, 238, 254)),
    "Magenta Glow":        ((76, 18, 68),   (178, 44, 158),  (244, 118, 226)),
    "Ice Blue Trim":       ((32, 68, 104),  (86, 164, 224),  (178, 232, 254)),
    "Crimson Thread":      ((74, 16, 26),   (166, 36, 52),   (234, 86, 98)),
    "Sun Gold":            ((96, 68, 18),   (204, 154, 48),  (252, 222, 116)),
    "Amber Glow":          ((92, 54, 14),   (202, 126, 32),  (250, 196, 92)),
    "Leaf Gold":           ((76, 64, 22),   (168, 144, 54),  (234, 210, 112)),
    "Runic Steel":         ((46, 58, 76),   (118, 142, 176), (198, 218, 242)),
    "Ember Orange":        ((88, 32, 12),   (198, 84, 26),   (250, 154, 68)),
    "Bone Ivory":          ((82, 76, 66),   (168, 158, 138), (236, 226, 204)),
    "Blood Enamel":        ((78, 12, 18),   (174, 26, 38),   (238, 76, 86)),
    "Silver Trim":         ((62, 68, 80),   (150, 160, 182), (226, 234, 248)),
    "Dark Iron":           ((24, 26, 32),   (64, 70, 84),    (128, 138, 158)),
}
FALLBACK_PAL = ((32, 34, 46), (92, 98, 124), (176, 184, 212))

# Slots reales exclusivos en Data/Items/ por clase (sin tocar SK)
CLASS_SLOTS = {
    "Dark Sage": {
        "sets":    [2, 3, 4, 7, 18, 22, 30, 35, 52, 64, 69],
        "weapons": [(5, n) for n in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 31, 33]],
        "shields": [(6, 14), (6, 15)],
        "wings":   [133, 1, 4, 37],
    },
    "Elf Huntress": {
        "sets":    [10, 11, 12, 13, 14, 19, 24, 31, 36, 49, 50, 63, 68],
        "weapons": [(4, n) for n in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24]],
        "shields": [(6, 3), (6, 16)],
        "wings":   [132, 0, 3, 38],
    },
    "Ice Knight": {
        "sets":    [15, 20, 23, 32, 37, 47, 48, 71],
        "weapons": [(0, n) for n in [18, 21, 23, 25, 28, 30, 31]],
        "shields": [(6, 19), (6, 20)],
        "wings":   [39],
    },
    "Viking": {
        "sets":    [25, 26, 27, 28, 33, 38, 51, 66],
        "weapons": [(2, n) for n in [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]] + [(1, n) for n in [0, 1, 2, 3, 4, 5, 6, 7, 8]],
        "shields": [(6, 21)],
        "wings":   [130, 40],
    },
    "Witch": {
        "sets":    [39, 40, 41, 42, 43, 44, 65, 70],
        "weapons": [(5, n) for n in [14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 34, 36]],
        "shields": [],
        "wings":   [131, 41, 42, 43],
    },
    "Orc Brute": {
        "sets":    [59, 60, 61, 72, 73],
        "weapons": [(0, n) for n in [32, 33, 34, 35]],
        "shields": [],
        "wings":   [135, 50],
    },
}

GROUP_FILES = {
    0: "Group00_Sword.json", 1: "Group01_Axe.json", 2: "Group02_Mace.json",
    4: "Group04_Bow.json", 5: "Group05_Staff.json", 6: "Group06_Shield.json",
    7: "Group07_Helm.json", 8: "Group08_Armor.json", 9: "Group09_Pants.json",
    10: "Group10_Gloves.json", 11: "Group11_Boots.json", 12: "Group12_Wing.json",
}


def xor_dec(data: bytes) -> bytes:
    out = bytearray(len(data))
    key = 0x5E
    for i, b in enumerate(data):
        out[i] = (b ^ XOR_KEY[i & 15]) - key & 0xFF
        key = (b + 0x3D) & 0xFF
    return bytes(out)


def get_bmd_textures(p: Path) -> list[str]:
    if not p.exists():
        return []
    raw = p.read_bytes()
    if raw[:3] != b"BMD":
        return []
    body = xor_dec(raw[8:8 + struct.unpack_from("<I", raw, 4)[0]]) if raw[3] == 12 else raw[4:]
    off = 32
    nmesh, _, _ = struct.unpack_from("<HHH", body, off)
    off += 6
    texs = []
    for _ in range(nmesh):
        nv, nn, nt, ntri, _ = struct.unpack_from("<HHHHH", body, off)
        off += 10 + nv * 16 + nn * 20 + nt * 8 + ntri * 64
        texs.append(body[off:off + 32].split(b"\x00", 1)[0].decode("latin1", "replace"))
        off += 32
    return sorted(set(texs))


def resolve_tex_file(folders: list[str], tname: str) -> Path | None:
    stem = Path(tname).stem.lower()
    ext = Path(tname).suffix.lower()
    want_ozj = ext in (".jpg", ".jpeg", ".ozj")
    for f in folders:
        d = DATA / f
        if not d.exists():
            continue
        for fp in d.iterdir():
            if fp.is_file() and fp.stem.lower() == stem:
                fext = fp.suffix.lower()
                if (want_ozj and fext == ".ozj") or (not want_ozj and fext == ".ozt"):
                    return fp
    return None


def backup_tex(p: Path) -> Path:
    rel = p.relative_to(DATA)
    dst = BAK_TEX / rel
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)
    return dst


def pal_lookup(name: str):
    return COLOR_RGB.get(name.strip(), FALLBACK_PAL)


def ramp3(t: np.ndarray, c_triplet) -> np.ndarray:
    dk = np.array(c_triplet[0], dtype=np.float32) / 255.0
    md = np.array(c_triplet[1], dtype=np.float32) / 255.0
    hi = np.array(c_triplet[2], dtype=np.float32) / 255.0
    t = np.clip(t, 0.0, 1.0)
    lo = np.clip(t * 2.0, 0.0, 1.0)[..., None]
    up = np.clip((t - 0.5) * 2.0, 0.0, 1.0)[..., None]
    a = dk * (1.0 - lo) + md * lo
    b = md * (1.0 - up) + hi * up
    return np.where(t[..., None] < 0.5, a, b)


def repaint_multicolor(rgb01: np.ndarray, pal_names: list[str]) -> np.ndarray:
    c_base = pal_lookup(pal_names[0])
    c_cloth = pal_lookup(pal_names[1 % len(pal_names)])
    c_gem = pal_lookup(pal_names[2 % len(pal_names)])
    c_trim = pal_lookup(pal_names[3 % len(pal_names)])

    pil = Image.fromarray(np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8))
    soft = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=1.4)), dtype=np.float32) / 255.0
    wide = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=7.5)), dtype=np.float32) / 255.0

    r, g, b = soft[..., 0], soft[..., 1], soft[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0.0)
    luma = 0.299 * r + 0.587 * g + 0.114 * b

    base_col = ramp3(luma, c_base)
    cloth_col = ramp3(np.clip(luma * 1.06, 0.0, 1.0), c_cloth)
    gem_col = ramp3(np.clip(luma * 1.15, 0.0, 1.0), c_gem)
    trim_col = ramp3(np.clip(luma * 1.08, 0.0, 1.0), c_trim)

    ridge = np.clip((soft.mean(axis=-1) - wide.mean(axis=-1)) * 4.2, 0.0, 1.0)
    cloth_w = np.clip((sat - 0.18) * 2.6, 0.0, 1.0) * np.clip(1.2 - luma, 0.2, 1.0)
    trim_w = np.clip((luma - 0.54) * 2.8 + ridge * 0.65, 0.0, 1.0)
    gem_w = np.clip((sat - 0.42) * 3.2, 0.0, 1.0) * np.clip((luma - 0.35) * 2.4, 0.0, 1.0)

    out = base_col * (1.0 - cloth_w[..., None]) + cloth_col * cloth_w[..., None]
    out = out * (1.0 - trim_w[..., None]) + trim_col * trim_w[..., None]
    out = out * (1.0 - gem_w[..., None]) + gem_col * gem_w[..., None]

    gy, gx = np.gradient(luma)
    nx, ny, nz = -gx * 4.5, -gy * 4.5, np.ones_like(luma)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv; ny *= inv; nz *= inv
    l1 = np.array([-0.34, -0.46, 0.82], dtype=np.float32); l1 /= np.linalg.norm(l1)
    diff = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    out = out * (0.76 + 0.36 * diff)[..., None] + ((diff ** 14) * 0.18)[..., None]
    dark_keep = np.clip(luma / 0.07, 0.0, 1.0)[..., None]
    return np.clip(out * dark_keep + soft * (1.0 - dark_keep), 0.0, 1.0)


def process_tex(fp: Path, pal_names: list[str]):
    bak = backup_tex(fp)
    raw = bak.read_bytes()
    if fp.suffix.lower() == ".ozj":
        orig = Image.open(io.BytesIO(raw[24:])).convert("RGB")
        ow, oh = orig.size
        scale = max(1, int(round(1024 / max(ow, oh))))
        tw, th = min(1024, ow * scale), min(1024, oh * scale)
        up = orig.resize((tw, th), Image.LANCZOS)
        rep = repaint_multicolor(np.asarray(up, dtype=np.float32) / 255.0, pal_names)
        im_out = Image.fromarray(np.clip(rep * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        bio = io.BytesIO()
        im_out.save(bio, format="JPEG", quality=92, subsampling=0)
        jpg = bio.getvalue()
        hdr = (b"MUX\x02" + jpg[4:24]) if max(tw, th) >= 1024 else jpg[:24]
        fp.write_bytes(hdr + jpg)
        return im_out
    else:
        hdr4 = raw[:4]
        orig_rgba = Image.open(io.BytesIO(raw[4:])).convert("RGBA")
        rgb = np.asarray(orig_rgba.convert("RGB"), dtype=np.float32) / 255.0
        alpha = orig_rgba.split()[3]
        rep = repaint_multicolor(rgb, pal_names)
        im_rgb = Image.fromarray(np.clip(rep * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        im_out = Image.merge("RGBA", (*im_rgb.split(), alpha))
        bio = io.BytesIO()
        im_out.save(bio, format="TGA")
        fp.write_bytes(hdr4 + bio.getvalue())
        return None


def main():
    sets_by_race = {}
    with open(ROOT / "sets-kits-produccion" / "sets.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sets_by_race.setdefault(r["race"], []).append(r)
    for k in sets_by_race:
        sets_by_race[k].sort(key=lambda x: int(x["tier"]))

    extras_by_race = {}
    with open(ROOT / "sets-kits-produccion" / "armas-escudos-alas-joyas-otros.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            race = r["race"]
            cat = r["id"].split("-")[0]
            extras_by_race.setdefault((race, cat), []).append(r)

    shared = {m["name"]: m for m in json.loads((MODELS_DIR / "SharedModels.json").read_text("utf-8"))["models"]}
    group_models = {
        g: {m["number"]: m for m in json.loads((MODELS_DIR / fn).read_text("utf-8"))["models"]}
        for g, fn in GROUP_FILES.items()
    }

    processed = set()
    renames = {}
    PIECE_SUFFIX = {7: "Helm", 8: "Armor", 9: "Pants", 10: "Gloves", 11: "Boots"}
    thumbs = []

    def apply_textures(g_num_list, pal_str):
        pal = [x.strip() for x in pal_str.split("|")]
        prev = None
        cnt = 0
        for g, num in g_num_list:
            m = group_models[g].get(num, {})
            if "model" in m and m["model"] in shared:
                m = shared[m["model"]]
            bmd = ROOT / "MuMain" / m.get("file", "__none__")
            folders = m.get("textureFolders", ["Player" if 7 <= g <= 11 else "Item"])
            for tn in get_bmd_textures(bmd):
                if tn.lower() in SKIN_SKIP:
                    continue
                fp = resolve_tex_file(folders, tn)
                if fp is None or fp in processed:
                    continue
                # No tocar texturas ya procesadas del piloto SK
                if (ROOT / "tools" / "backup_sk_pilot_items" / fp.relative_to(DATA)).exists():
                    continue
                res = process_tex(fp, pal)
                processed.add(fp)
                cnt += 1
                if prev is None and res is not None:
                    prev = res
        return cnt, prev

    for race, spec in CLASS_SLOTS.items():
        print(f"=== {race} ===", flush=True)
        race_sets = sets_by_race[race]
        set_cnt = 0
        for idx, slot_num in enumerate(spec["sets"]):
            row = race_sets[idx % len(race_sets)]
            base_nm = row["name"][:-4] if row["name"].endswith(" Set") else row["name"]
            for g, suf in PIECE_SUFFIX.items():
                renames[(g, slot_num)] = f"{base_nm} {suf}"
            c, prev = apply_textures([(g, slot_num) for g in (7, 8, 9, 10, 11)], row["palette"])
            set_cnt += c
            if idx == len(spec["sets"]) - 1 and prev is not None:
                card = Image.new("RGB", (220, 238), (14, 15, 22))
                card.paste(prev.resize((204, 204), Image.LANCZOS), (8, 28))
                ImageDraw.Draw(card).text((8, 8), f"{race}: {base_nm[:20]}", fill=(238, 204, 132))
                thumbs.append(card)

        w_rows = extras_by_race.get((race, "weapon"), [])
        w_cnt = 0
        for idx, (g, num) in enumerate(spec["weapons"]):
            row = w_rows[idx % len(w_rows)]
            renames[(g, num)] = row["name"]
            c, _ = apply_textures([(g, num)], row["palette"])
            w_cnt += c

        s_rows = extras_by_race.get((race, "shield"), [])
        s_cnt = 0
        for idx, (g, num) in enumerate(spec["shields"]):
            if not s_rows:
                continue
            row = s_rows[-(idx + 1)]
            renames[(g, num)] = row["name"]
            c, _ = apply_textures([(g, num)], row["palette"])
            s_cnt += c

        wg_rows = extras_by_race.get((race, "wings"), [])
        wg_cnt = 0
        for idx, num in enumerate(spec["wings"]):
            row = wg_rows[idx % len(wg_rows)]
            renames[(12, num)] = row["name"]
            c, _ = apply_textures([(12, num)], row["palette"])
            wg_cnt += c

        print(f"  sets={set_cnt} tex | weapons={w_cnt} tex | shields={s_cnt} tex | wings={wg_cnt} tex", flush=True)

    if thumbs:
        sheet = Image.new("RGB", (228 * 3 + 8, 246 * 2 + 8), (10, 11, 16))
        for i, c in enumerate(thumbs[:6]):
            sheet.paste(c, (8 + (i % 3) * 228, 8 + (i // 3) * 246))
        sheet.save(OUT_DIR / "hoja_6_clases_sets_v4.png")

    # Actualizar JSONs del cliente y generar SQL
    json_updated = 0
    for g, fn in GROUP_FILES.items():
        p = ITEMS_DIR / fn
        bp = BAK_JSON / fn
        if not bp.exists():
            shutil.copy2(p, bp)
        data = json.loads(p.read_text(encoding="utf-8"))
        for it in data["items"]:
            key = (g, it["number"])
            if key in renames:
                nm = renames[key]
                it["name"]["en"] = nm
                it["name"]["es"] = nm
                json_updated += 1
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    sql = [
        "BEGIN;",
        'CREATE TABLE IF NOT EXISTS config."ItemDefinition_backup_6_clases" AS SELECT "Id", "Group", "Number", "Name" FROM config."ItemDefinition";',
    ]
    for (g, num), nm in sorted(renames.items()):
        esc = nm.replace("'", "''")
        sql.append(f'UPDATE config."ItemDefinition" SET "Name" = \'{esc}||es={esc}\' WHERE "Group" = {g} AND "Number" = {num};')
    sql.append("COMMIT;")
    (Path(__file__).resolve().parent / "aplicar_items_6_clases.sql").write_text("\n".join(sql), encoding="utf-8")

    print(f"\nOK: {len(processed)} texturas repintadas HQ V4, {json_updated} ítems renombrados en JSON")


if __name__ == "__main__":
    main()
