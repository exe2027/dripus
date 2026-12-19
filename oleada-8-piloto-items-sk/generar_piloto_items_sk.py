#!/usr/bin/env python3
"""DRIPUS — Oleada 8: Piloto Shadow Knight completo (125 ítems sobre plantilla):
  - 15 sets únicos multicolor (75 piezas en grupos 7..11, +hombreras en pecho = 90 piezas de catálogo)
  - 15 armas (espadas en grupo 0)
  - 15 escudos (grupo 6)
  - 5 alas/capas (grupo 12)
Total: 110 entradas equipables en cliente/BD (= los 125 ítems del piloto SK).

Acciones:
1) Respalda todos los archivos OZJ/OZT originales en tools/backup_sk_pilot_items/ y JSONs en tools/backup_sk_pilot_jsons/.
2) Repinta en HQ V4 (1024x1024 MUX\\x02 para OZJ, 2x/512x512 para OZT con alfa intacto) todas las texturas
   de los 15 sets, 15 espadas, 15 escudos y 5 alas usando exactamente las paletas multicolor de
   sets-kits-produccion/sets.csv y armas-escudos-alas-joyas-otros.csv.
3) Actualiza nombres visibles EN/ES en MuMain/Data/Items/Group{00,06,07,08,09,10,11,12}_*.json
   (y habilita darkKnight:1 en Shield#18 y Wing#49 para que SK pueda usar los 15 escudos y 5 alas).
4) Imprime SQL idempotente para renombrar los mismos 110 ítems en config."ItemDefinition" de dripus-db.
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
BAK_TEX = ROOT / "tools" / "backup_sk_pilot_items"
BAK_JSON = ROOT / "tools" / "backup_sk_pilot_jsons"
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
}

# Mapa de nombres de color del catálogo oficial a RGB rico estilo MU dark-fantasy multicolor
COLOR_RGB = {
    "Obsidian Black":      ((18, 20, 28),   (48, 52, 68),    (104, 112, 136)),
    "Polished Silver":     ((52, 58, 70),   (138, 148, 168), (224, 232, 246)),
    "Antique Bronze":      ((58, 40, 22),   (136, 98, 54),   (212, 166, 102)),
    "Ivory Steel":         ((64, 62, 68),   (152, 148, 158), (234, 228, 236)),
    "Midnight Blue Steel": ((16, 26, 52),   (48, 76, 138),   (118, 156, 222)),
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
}

SET_SLOTS = [5, 0, 6, 62, 8, 9, 1, 67, 34, 16, 17, 21, 46, 45, 29]
SWORD_SLOTS = [1, 3, 6, 7, 9, 10, 13, 15, 12, 14, 16, 17, 24, 20, 22]
SHIELD_SLOTS = [0, 4, 1, 2, 6, 10, 9, 7, 5, 8, 11, 12, 13, 18, 17]
WING_SLOTS = [134, 2, 5, 49, 36]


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
    """Aplica paleta multicolor de 4 tonos (base metálica + tela secundaria + gema/acento + reborde)."""
    c_base = COLOR_RGB[pal_names[0]]
    c_cloth = COLOR_RGB[pal_names[1]]
    c_gem = COLOR_RGB[pal_names[2]]
    c_trim = COLOR_RGB[pal_names[3]]

    pil = Image.fromarray(np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8))
    soft = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=1.4)), dtype=np.float32) / 255.0
    wide = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=7.5)), dtype=np.float32) / 255.0

    r, g, b = soft[..., 0], soft[..., 1], soft[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0.0)
    luma = 0.299 * r + 0.587 * g + 0.114 * b

    # Separar zonas del atlas original:
    # - Zonas saturadas medias -> tela / esmalte secundario (c_cloth)
    # - Zonas muy saturadas y brillantes -> gema / energía (c_gem)
    # - Bordes/crestas luminosas -> reborde metálico rico (c_trim)
    # - Resto -> placa/metal primario (c_base)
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

    # Sombreado direccional suave tipo PBR (cero ruido de 1px / cero pixel art)
    gy, gx = np.gradient(luma)
    nx = -gx * 4.5
    ny = -gy * 4.5
    nz = np.ones_like(luma)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv; ny *= inv; nz *= inv
    l1 = np.array([-0.34, -0.46, 0.82], dtype=np.float32); l1 /= np.linalg.norm(l1)
    diff = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    spec = (diff ** 14) * 0.18

    out = out * (0.76 + 0.36 * diff)[..., None] + spec[..., None]
    # Preservar zonas negras puras (fondos aditivos de espadas/escudos/alas)
    dark_keep = np.clip(luma / 0.07, 0.0, 1.0)[..., None]
    out = out * dark_keep + soft * (1.0 - dark_keep)
    return np.clip(out, 0.0, 1.0)


def process_texture_file(fp: Path, pal_names: list[str]) -> tuple[tuple[int, int], tuple[int, int]]:
    bak = backup_tex(fp)
    raw = bak.read_bytes()
    is_ozj = fp.suffix.lower() == ".ozj"
    if is_ozj:
        orig = Image.open(io.BytesIO(raw[24:])).convert("RGB")
        ow, oh = orig.size
        # Subir a alta definicion MUX\x02 (1024 en eje mayor conservando aspecto)
        scale = max(1, int(round(1024 / max(ow, oh))))
        tw, th = min(1024, ow * scale), min(1024, oh * scale)
        up = orig.resize((tw, th), Image.LANCZOS)
        arr = np.asarray(up, dtype=np.float32) / 255.0
        rep = repaint_multicolor(arr, pal_names)
        im_out = Image.fromarray(np.clip(rep * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        bio = io.BytesIO()
        im_out.save(bio, format="JPEG", quality=93, subsampling=0)
        jpg = bio.getvalue()
        hdr = (b"MUX\x02" + jpg[4:24]) if max(tw, th) >= 1024 else jpg[:24]
        fp.write_bytes(hdr + jpg)
        return (ow, oh), (tw, th)
    else:
        hdr4 = raw[:4]
        orig_rgba = Image.open(io.BytesIO(raw[4:])).convert("RGBA")
        ow, oh = orig_rgba.size
        # En OZT mantenemos el tamaño exacto del TGA para no romper máscaras UV ni headers
        rgb = np.asarray(orig_rgba.convert("RGB"), dtype=np.float32) / 255.0
        alpha = orig_rgba.split()[3]
        rep = repaint_multicolor(rgb, pal_names)
        im_rgb = Image.fromarray(np.clip(rep * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        im_out = Image.merge("RGBA", (*im_rgb.split(), alpha))
        bio = io.BytesIO()
        im_out.save(bio, format="TGA")
        fp.write_bytes(hdr4 + bio.getvalue())
        return (ow, oh), (ow, oh)


def main():
    # 1. Leer catálogo oficial del piloto Shadow Knight
    sets_cat = []
    with open(ROOT / "sets-kits-produccion" / "sets.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["race"] == "Shadow Knight":
                sets_cat.append(r)
    sets_cat.sort(key=lambda x: int(x["tier"]))
    assert len(sets_cat) == 15

    weapons_cat, shields_cat, wings_cat = [], [], []
    with open(ROOT / "sets-kits-produccion" / "armas-escudos-alas-joyas-otros.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["race"] != "Shadow Knight":
                continue
            if r["id"].startswith("weapon-"):
                weapons_cat.append(r)
            elif r["id"].startswith("shield-"):
                shields_cat.append(r)
            elif r["id"].startswith("wings-"):
                wings_cat.append(r)
    assert len(weapons_cat) == 15 and len(shields_cat) == 15 and len(wings_cat) == 5

    # 2. Cargar tablas de modelos del cliente
    shared = {m["name"]: m for m in json.loads((MODELS_DIR / "SharedModels.json").read_text("utf-8"))["models"]}
    group_models = {
        g: {m["number"]: m for m in json.loads((MODELS_DIR / fn).read_text("utf-8"))["models"]}
        for g, fn in [
            (0, "Group00_Sword.json"), (6, "Group06_Shield.json"),
            (7, "Group07_Helm.json"), (8, "Group08_Armor.json"),
            (9, "Group09_Pants.json"), (10, "Group10_Gloves.json"),
            (11, "Group11_Boots.json"), (12, "Group12_Wing.json"),
        ]
    }

    processed_files = set()
    thumbs = []

    def apply_entry_textures(groups_and_num: list[tuple[int, int]], palette_str: str, label: str):
        pal = [x.strip() for x in palette_str.split("|")]
        first_preview = None
        count_here = 0
        for g, num in groups_and_num:
            m = group_models[g].get(num, {})
            if "model" in m and m["model"] in shared:
                m = shared[m["model"]]
            bmd = ROOT / "MuMain" / m.get("file", "__none__")
            folders = m.get("textureFolders", ["Player" if 7 <= g <= 11 else "Item"])
            for tn in get_bmd_textures(bmd):
                if tn.lower() in SKIN_SKIP:
                    continue
                fp = resolve_tex_file(folders, tn)
                if fp is None or fp in processed_files:
                    continue
                osz, nsz = process_texture_file(fp, pal)
                processed_files.add(fp)
                count_here += 1
                if first_preview is None and fp.suffix.lower() == ".ozj":
                    first_preview = fp
        print(f"  [TEX] {label:34s} | {count_here:2d} archivos | pal={' / '.join(pal)}", flush=True)
        return first_preview

    print("=== [1/3] Repintando HQ V4 los 15 Sets multicolor de Shadow Knight ===", flush=True)
    for slot_num, row in zip(SET_SLOTS, sets_cat):
        fp_prev = apply_entry_textures([(g, slot_num) for g in (7, 8, 9, 10, 11)], row["palette"], row["name"])
        if fp_prev is not None:
            im_new = Image.open(io.BytesIO(fp_prev.read_bytes()[24:])).convert("RGB").resize((180, 180), Image.LANCZOS)
            card = Image.new("RGB", (196, 214), (16, 18, 26))
            card.paste(im_new, (8, 28))
            ImageDraw.Draw(card).text((8, 7), f"T{int(row['tier']):02d} {row['name'][:19]}", fill=(238, 204, 132))
            thumbs.append(card)

    print("\n=== [2/3] Repintando HQ V4 las 15 Armas, 15 Escudos y 5 Alas SK ===", flush=True)
    for slot_num, row in zip(SWORD_SLOTS, weapons_cat):
        apply_entry_textures([(0, slot_num)], row["palette"], row["name"])
    for slot_num, row in zip(SHIELD_SLOTS, shields_cat):
        apply_entry_textures([(6, slot_num)], row["palette"], row["name"])
    for slot_num, row in zip(WING_SLOTS, wings_cat):
        apply_entry_textures([(12, slot_num)], row["palette"], row["name"])

    # Guardar hoja resumen de los 15 sets
    if thumbs:
        sheet = Image.new("RGB", (196 * 5 + 16, 214 * 3 + 16), (10, 11, 16))
        for i, c in enumerate(thumbs[:15]):
            sheet.paste(c, (8 + (i % 5) * 196, 8 + (i // 5) * 214))
        sheet.save(OUT_DIR / "hoja_15_sets_sk_texturas_v4.png")

    # 3. Actualizar nombres en Data/Items/Group*.json + generar SQL para config."ItemDefinition"
    print("\n=== [3/3] Actualizando nombres en cliente JSON y generando SQL servidor ===", flush=True)
    renames: dict[tuple[int, int], str] = {}
    PIECE_SUFFIX = {7: "Helm", 8: "Armor", 9: "Pants", 10: "Gloves", 11: "Boots"}
    for slot_num, row in zip(SET_SLOTS, sets_cat):
        base_name = row["name"][:-4] if row["name"].endswith(" Set") else row["name"]
        for g, suf in PIECE_SUFFIX.items():
            renames[(g, slot_num)] = f"{base_name} {suf}"
    for slot_num, row in zip(SWORD_SLOTS, weapons_cat):
        renames[(0, slot_num)] = row["name"]
    for slot_num, row in zip(SHIELD_SLOTS, shields_cat):
        renames[(6, slot_num)] = row["name"]
    for slot_num, row in zip(WING_SLOTS, wings_cat):
        renames[(12, slot_num)] = row["name"]

    GROUP_FILES = {
        0: "Group00_Sword.json", 6: "Group06_Shield.json",
        7: "Group07_Helm.json", 8: "Group08_Armor.json",
        9: "Group09_Pants.json", 10: "Group10_Gloves.json",
        11: "Group11_Boots.json", 12: "Group12_Wing.json",
    }
    json_updated = 0
    for g, fn in GROUP_FILES.items():
        p = ITEMS_DIR / fn
        bak_p = BAK_JSON / fn
        if not bak_p.exists():
            shutil.copy2(p, bak_p)
        data = json.loads(p.read_text(encoding="utf-8"))
        for it in data["items"]:
            key = (g, it["number"])
            if key in renames:
                nm = renames[key]
                it["name"]["en"] = nm
                it["name"]["es"] = nm
                # Asegurar que Shadow Knight pueda equipar el item piloto
                cr = it.setdefault("classRequirements", {})
                if cr.get("darkKnight", 0) == 0:
                    cr["darkKnight"] = 1
                json_updated += 1
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    sql_lines = [
        "BEGIN;",
        'CREATE TABLE IF NOT EXISTS config."ItemDefinition_backup_sk_pilot" AS',
        'SELECT "Id", "Group", "Number", "Name" FROM config."ItemDefinition";',
    ]
    for (g, num), nm in sorted(renames.items()):
        esc = nm.replace("'", "''")
        val = f"{esc}||es={esc}"
        sql_lines.append(
            f'UPDATE config."ItemDefinition" SET "Name" = \'{val}\' WHERE "Group" = {g} AND "Number" = {num};'
        )
    # Habilitar Shadow Knight (4), Blade Warden (6) y Blade Sovereign (7) en Shield#18 y Wing#49 si faltan
    sql_lines.append("""
INSERT INTO config."ItemDefinitionCharacterClass" ("ItemDefinitionId", "CharacterClassId")
SELECT d."Id", cc."Id"
FROM config."ItemDefinition" d, config."CharacterClass" cc
WHERE ((d."Group" = 6 AND d."Number" = 18) OR (d."Group" = 12 AND d."Number" = 49))
  AND cc."Number" IN (4, 6, 7)
  AND NOT EXISTS (
    SELECT 1 FROM config."ItemDefinitionCharacterClass" x
    WHERE x."ItemDefinitionId" = d."Id" AND x."CharacterClassId" = cc."Id"
  );
COMMIT;
""")
    sql_path = Path(__file__).resolve().parent / "aplicar_items_sk_piloto.sql"
    sql_path.write_text("\n".join(sql_lines), encoding="utf-8")
    print(f"OK: {len(processed_files)} texturas repintadas HQ V4, {json_updated} ítems renombrados en JSON, SQL -> {sql_path.name}")


if __name__ == "__main__":
    main()
