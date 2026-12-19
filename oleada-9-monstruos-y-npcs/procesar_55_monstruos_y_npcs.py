#!/usr/bin/env python3
"""DRIPUS — Oleada 9: 55 tipos de monstruos + 10 modelos NPC de los 8 mapas.

Acciones:
1) Respalda texturas originales en tools/backup_monstruos_npcs/ y Monsters.json en tools/backup_monstruos_npcs_json/.
2) Repinta en HQ V4 (1024x1024 MUX\\x02 para OZJ; OZT manteniendo tamaño exacto y alfa intacto)
   las 117 texturas únicas de los 55 monstruos (por bioma DRIPUS) y las texturas de los 10 NPCs
   (preservando piel humana natural y aplicando paletas DRIPUS obsidiana/oro/carmesí/bronce a ropa/armadura).
3) Actualiza los nombres visibles EN/ES en MuMain/Data/Monsters/Monsters.json con los 55 nombres
   oficiales de monstruos-mapas-poblacion/catalogo-55-tipos.csv y los 10 nombres DRIPUS de NPCs
   (eliminando 'Lorence', 'Hanzo', 'Amy', 'Sebina', 'Charon', 'Elfa Lala').
4) Genera hoja comparativa BEFORE vs AFTER (out/hoja_bosses_y_npcs_v4.png).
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
MD = DATA / "Monsters"
BAK_TEX = ROOT / "tools" / "backup_monstruos_npcs"
BAK_JSON = ROOT / "tools" / "backup_monstruos_npcs_json"
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
BAK_TEX.mkdir(parents=True, exist_ok=True)
BAK_JSON.mkdir(parents=True, exist_ok=True)

XOR_KEY = bytes([0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
                 0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2])

# Paletas HQ V4 por bioma DRIPUS: (base_dk, base_md, base_hi), (accent_dk, accent_md, accent_hi)
BIOME_PALETTES = {
    "valle":     (((24, 28, 22), (76, 86, 56), (154, 162, 114)),   ((68, 28, 20), (146, 68, 38), (218, 134, 72))),
    "heladas":   (((18, 28, 44), (62, 108, 152), (178, 218, 244)), ((48, 62, 92), (124, 158, 206), (222, 238, 252))),
    "sumergida": (((10, 26, 36), (26, 94, 112), (94, 194, 198)),   ((58, 38, 26), (148, 92, 54), (222, 164, 106))),
    "selva":     (((16, 26, 18), (44, 88, 52), (126, 178, 98)),    ((52, 32, 22), (122, 74, 46), (192, 134, 82))),
    "desierto":  (((32, 22, 18), (112, 68, 42), (198, 142, 86)),   ((72, 24, 16), (174, 58, 28), (238, 128, 58))),
    "cielo":     (((22, 26, 48), (74, 86, 154), (186, 198, 236)),  ((78, 58, 24), (178, 138, 64), (242, 208, 124))),
    "volcan":    (((22, 16, 18), (78, 28, 26), (188, 64, 34)),     ((86, 42, 12), (204, 104, 24), (252, 196, 78))),
    "mazmorra":  (((18, 14, 28), (64, 36, 102), (156, 118, 206)),  ((78, 14, 28), (178, 34, 56), (238, 96, 112))),
    "npc":       (((20, 20, 26), (62, 52, 58), (138, 118, 112)),   ((84, 58, 24), (184, 142, 68), (238, 206, 126))),
}

# Mapeo exacto numero_openmu -> (slot_openmu, nombre_dripus, bioma)
MONSTER_MAP = {
    # Map 0 - Valle de las Quests
    12:  ("Larva", "Larva de la Pradera Baja", "valle"),
    3:   ("Spider", "Araña del Bosque Viejo", "valle"),
    1:   ("Hound", "Sabueso de las Colinas", "valle"),
    2:   ("BudgeDragon", "Dragón Joven de la Ribera", "valle"),
    14:  ("SkeletonWarrior", "Guerrero Esqueleto de las Ruinas", "mazmorra"),
    13:  ("HellSpider", "Araña de la Cueva Honda", "valle"),
    8:   ("PoisonBull", "Toro del Lago Podrido", "valle"),
    18:  ("Gorgon", "Sibila de Piedra del Valle", "valle"),
    # Map 2 - Cumbres Heladas
    19:  ("Yeti", "Yeti del Valle Blanco", "heladas"),
    20:  ("EliteYeti", "Yeti de la Guardia de Pinos", "heladas"),
    22:  ("IceMonster", "Gólem de Hielo del Lago", "heladas"),
    21:  ("Assassin", "Asesino del Paso Blanco", "heladas"),
    23:  ("Hommerd", "Bruto de la Ladera", "heladas"),
    25:  ("IceQueen", "Reina del Velo Blanco", "heladas"),
    # Map 7 - Ciudad Sumergida
    46:  ("Vepar", "Cantor del Arrecife Hundido", "sumergida"),
    290: ("LizardWarrior", "Guerrero Lagarto de las Ruinas", "sumergida"),
    48:  ("LizardKing", "Rey Lagarto de la Plaza Ahogada", "sumergida"),
    49:  ("Hydra", "Hidra del Canal Norte", "sumergida"),
    58:  ("Tantallos", "Centinela del Templo Sumergido", "sumergida"),
    59:  ("Zaikan", "Devorador de la Trinchera", "sumergida"),
    45:  ("Bahamut", "Leviatán de la Ciudad Ahogada", "sumergida"),
    # Map 33 - Selva Oscura
    30:  ("ForestMonster", "Bestia de la Canopia", "selva"),
    29:  ("Hunter", "Cazador de la Ribera Oscura", "selva"),
    307: ("ForestOrc", "Orco de la Selva Negra", "selva"),
    308: ("DeathTree", "Árbol de los Ahorcados", "selva"),
    313: ("Werewolf", "Hombre Lobo de las Ruinas del Río", "selva"),
    421: ("Werewolf", "Hombre Lobo de las Ruinas del Río", "selva"),
    345: ("DeathSpirit", "Espíritu del Templo Verde", "selva"),
    295: ("Erohim", "Padre de la Canopia Negra", "selva"),
    # Map 8 - Desierto de Ceniza
    27:  ("ChainScorpion", "Escorpión de Cadenas de Ceniza", "desierto"),
    28:  ("BeetleMonster", "Escarabajo de Guerra del Oasis", "desierto"),
    33:  ("EliteGoblin", "Goblin Veterano de las Dunas", "desierto"),
    41:  ("DeathCow", "Toro Muerto de las Dunas", "desierto"),
    17:  ("Cyclops", "Cíclope del Cañón Rojo", "desierto"),
    35:  ("DeathGorgon", "Sibila Muerta de las Ruinas", "desierto"),
    38:  ("Balrog", "Señor Ígneo de las Ruinas de Ceniza", "desierto"),
    # Map 10 - Islas del Cielo
    69:  ("Alquamos", "Vigía Alado de la Isla Baja", "cielo"),
    47:  ("Valkyrie", "Valquiria de la Isla Oeste", "cielo"),
    52:  ("SilverValkyrie", "Valquiria de Plata", "cielo"),
    61:  ("BeamKnight", "Caballero del Rayo Celeste", "cielo"),
    63:  ("DeathBeamKnight", "Caballero del Rayo Muerto", "cielo"),
    77:  ("DarkPhoenix", "Fénix de la Noche Alta", "cielo"),
    # Map 38 - Volcán Infernal
    291: ("FireGolem", "Gólem de Fuego de la Llanura", "volcan"),
    489: ("BurningLavaGiant", "Gigante de Lava Viva", "volcan"),
    5:   ("HellHound", "Sabueso del Río de Lava", "volcan"),
    316: ("Balram", "Bruto de la Ladera Ígnea", "volcan"),
    344: ("Balram", "Bruto de la Ladera Ígnea", "volcan"),
    317: ("Soram", "Duelista de la Arena Ígnea", "volcan"),
    341: ("Soram", "Duelista de la Arena Ígnea", "volcan"),
    358: ("Persona", "Máscara del Cráter", "volcan"),
    438: ("Persona", "Máscara del Cráter", "volcan"),
    349: ("Balgass", "Tirano de la Arena Ígnea", "volcan"),
    # Map 1 - Mazmorra del Inframundo
    15:  ("SkeletonArcher", "Arquero Esqueleto de las Salas Bajas", "mazmorra"),
    11:  ("Ghost", "Fantasma de la Cripta", "mazmorra"),
    34:  ("CursedWizard", "Mago Maldito de la Cripta Este", "mazmorra"),
    16:  ("EliteSkeleton", "Esqueleto de la Guardia Élite", "mazmorra"),
    40:  ("DeathKnight", "Caballero de la Muerte", "mazmorra"),
    36:  ("Shadow", "Sombra de la Antesala", "mazmorra"),
    275: ("Kundun", "Soberano del Pozo Final", "mazmorra"),
    532: ("Larva", "Larva de la Pradera Baja", "valle"),
}

NPC_NAMES = {
    226: "Runa la Adiestradora",
    229: "Marlon el Errante",
    235: "Sevina de las Pruebas",
    237: "Caron el Mercader",
    240: "Baz el del Baúl",
    241: "Maestro Corvin",
    242: "Lala la Guía",
    247: "Capitán Aldric",
    251: "Bram el Herrero",
    253: "Sella la Mercader",
}

SKIP_EFFECT_TEX = {"blast_r.ozj", "fireeffect.ozj", "fire_02.ozj", "fire_03.ozj", "hide.ozj"}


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


def rgb_to_hsv_np(rgb: np.ndarray):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    diff = mx - mn
    h = np.zeros_like(mx)
    nz = diff > 1e-6
    rm, gm, bm = nz & (mx == r), nz & (mx == g), nz & (mx == b)
    h[rm] = (60.0 * ((g[rm] - b[rm]) / diff[rm])) % 360.0
    h[gm] = 60.0 * ((b[gm] - r[gm]) / diff[gm] + 2.0)
    h[bm] = 60.0 * ((r[bm] - g[bm]) / diff[bm] + 4.0)
    s = np.where(mx > 1e-6, diff / np.maximum(mx, 1e-6), 0.0)
    return h, s, mx


def is_skin_mask(rgb: np.ndarray) -> np.ndarray:
    h, s, v = rgb_to_hsv_np(rgb)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (
        ((h <= 44.0) | (h >= 344.0))
        & (s >= 0.14) & (s <= 0.70)
        & (v >= 0.30)
        & (r > g * 1.04) & (g > b * 0.96)
    )
    m = Image.fromarray((skin.astype(np.uint8) * 255), mode="L").filter(ImageFilter.GaussianBlur(radius=3.5))
    return np.asarray(m, dtype=np.float32) / 255.0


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


def repaint_entity(rgb01: np.ndarray, biome: str, preserve_skin: bool) -> np.ndarray:
    base_pal, acc_pal = BIOME_PALETTES[biome]
    pil = Image.fromarray(np.clip(rgb01 * 255.0, 0, 255).astype(np.uint8))
    soft = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=1.5)), dtype=np.float32) / 255.0
    wide = np.asarray(pil.filter(ImageFilter.GaussianBlur(radius=8.0)), dtype=np.float32) / 255.0

    r, g, b = soft[..., 0], soft[..., 1], soft[..., 2]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0.0)

    c1 = ramp3(luma, base_pal)
    c2 = ramp3(np.clip(luma * 1.08, 0.0, 1.0), acc_pal)
    acc_w = np.clip((sat - 0.30) * 2.4 + (luma - 0.62) * 2.2, 0.0, 1.0)
    styled = c1 * (1.0 - acc_w[..., None]) + c2 * acc_w[..., None]
    # Conservar 28% del matiz original para no perder ojos/runas/variedad entre especies
    styled = styled * 0.72 + soft * 0.28

    if preserve_skin:
        sm = is_skin_mask(soft)
        skin_rgb = np.clip(soft * np.array([1.03, 1.00, 0.96], dtype=np.float32), 0.0, 1.0)
        styled = styled * (1.0 - sm[..., None]) + skin_rgb * sm[..., None]

    # Sombreado suave direccional tipo PBR (cero ruido de 1px / pixel art)
    gy, gx = np.gradient(luma)
    nx, ny, nz = -gx * 4.2, -gy * 4.2, np.ones_like(luma)
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv; ny *= inv; nz *= inv
    l1 = np.array([-0.32, -0.48, 0.82], dtype=np.float32); l1 /= np.linalg.norm(l1)
    diff = np.clip(nx * l1[0] + ny * l1[1] + nz * l1[2], 0.0, 1.0)
    ridge = np.clip((soft.mean(axis=-1) - wide.mean(axis=-1)) * 2.0, -0.18, 0.22)
    out = styled * (0.78 + 0.34 * diff)[..., None] + ridge[..., None] * 0.14

    dark_keep = np.clip(luma / 0.06, 0.0, 1.0)[..., None]
    out = out * dark_keep + soft * (1.0 - dark_keep)
    return np.clip(out, 0.0, 1.0)


def process_tex(fp: Path, biome: str, preserve_skin: bool) -> Image.Image | None:
    bak = backup_tex(fp)
    raw = bak.read_bytes()
    if fp.suffix.lower() == ".ozj":
        orig = Image.open(io.BytesIO(raw[24:])).convert("RGB")
        ow, oh = orig.size
        scale = max(1, int(round(1024 / max(ow, oh))))
        tw, th = min(1024, ow * scale), min(1024, oh * scale)
        up = orig.resize((tw, th), Image.LANCZOS)
        rep = repaint_entity(np.asarray(up, dtype=np.float32) / 255.0, biome, preserve_skin)
        out_im = Image.fromarray(np.clip(rep * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        bio = io.BytesIO()
        out_im.save(bio, format="JPEG", quality=92, subsampling=0)
        jpg = bio.getvalue()
        hdr = (b"MUX\x02" + jpg[4:24]) if max(tw, th) >= 1024 else jpg[:24]
        fp.write_bytes(hdr + jpg)
        return orig, out_im
    else:
        hdr4 = raw[:4]
        orig_rgba = Image.open(io.BytesIO(raw[4:])).convert("RGBA")
        rgb = np.asarray(orig_rgba.convert("RGB"), dtype=np.float32) / 255.0
        alpha = orig_rgba.split()[3]
        rep = repaint_entity(rgb, biome, preserve_skin)
        im_rgb = Image.fromarray(np.clip(rep * 255.0, 0, 255).astype(np.uint8), mode="RGB")
        im_out = Image.merge("RGBA", (*im_rgb.split(), alpha))
        bio = io.BytesIO()
        im_out.save(bio, format="TGA")
        fp.write_bytes(hdr4 + bio.getvalue())
        return None


def main():
    mons_path = MD / "Monsters.json"
    bak_m = BAK_JSON / "Monsters.json"
    if not bak_m.exists():
        shutil.copy2(mons_path, bak_m)
    mons_data = json.loads(bak_m.read_text(encoding="utf-8"))
    models_db = {m["slot"]: m for m in json.loads((MD / "Models.json").read_text("utf-8"))["models"]}

    by_num = {}
    for m in mons_data["monsters"]:
        for e in m.get("numbers", []):
            by_num[e["number"]] = m

    processed = set()
    cards = []
    SHOWCASE_BOSSES_NPCS = {
        18: "Gorgon (Valle)", 25: "IceQueen (Heladas)", 49: "Hydra (Sumergida)",
        295: "Erohim (Selva)", 38: "Balrog (Desierto)", 77: "DarkPhoenix (Cielo)",
        349: "Balgass (Volcan)", 275: "Kundun (Mazmorra)",
        235: "NPC Sevina", 241: "NPC Corvin", 251: "NPC Bram Herrero", 240: "NPC Baz Baul",
    }

    renamed_m = 0
    tex_m = 0
    for num, (_, dname, biome) in sorted(MONSTER_MAP.items()):
        m = by_num.get(num)
        if not m:
            continue
        m["name"]["en"] = dname
        m["name"]["es"] = dname
        renamed_m += 1
        slot = m.get("model")
        if slot == "player":
            continue
        md = models_db.get(slot, {})
        bmd = ROOT / "MuMain" / md.get("file", "__none__")
        folders = md.get("textureFolders", ["Monster"])
        card_done = False
        for tn in get_bmd_textures(bmd):
            if tn.lower() in SKIP_EFFECT_TEX:
                continue
            fp = resolve_tex_file(folders, tn)
            if fp is None or fp in processed:
                continue
            res = process_tex(fp, biome, preserve_skin=False)
            processed.add(fp)
            tex_m += 1
            if num in SHOWCASE_BOSSES_NPCS and not card_done and res is not None:
                oim, nim = res
                c = Image.new("RGB", (340, 196), (14, 15, 22))
                c.paste(oim.resize((156, 156), Image.LANCZOS), (8, 32))
                c.paste(nim.resize((156, 156), Image.LANCZOS), (176, 32))
                ImageDraw.Draw(c).text((10, 8), f"{SHOWCASE_BOSSES_NPCS[num]} (orig vs V4)", fill=(238, 204, 132))
                cards.append(c)
                card_done = True

    renamed_n = 0
    tex_n = 0
    for num, dname in sorted(NPC_NAMES.items()):
        m = by_num.get(num)
        if not m:
            continue
        m["name"]["en"] = dname
        m["name"]["es"] = dname
        renamed_n += 1
        slot = m.get("model")
        if slot == "player":
            continue
        md = models_db.get(slot, {})
        bmd_list = [ROOT / "MuMain" / md.get("file", "__none__")]
        if num == 253:
            bmd_list.extend([DATA / "NPC" / x for x in ("GirlHead01.bmd", "GirlUpper01.bmd", "GirlLower01.bmd")])
        folders = md.get("textureFolders", ["NPC"])
        card_done = False
        for bmd in bmd_list:
            for tn in get_bmd_textures(bmd):
                if tn.lower() in SKIP_EFFECT_TEX:
                    continue
                fp = resolve_tex_file(folders, tn)
                if fp is None or fp in processed:
                    continue
                res = process_tex(fp, "npc", preserve_skin=True)
                processed.add(fp)
                tex_n += 1
                if num in SHOWCASE_BOSSES_NPCS and not card_done and res is not None:
                    oim, nim = res
                    c = Image.new("RGB", (340, 196), (14, 15, 22))
                    c.paste(oim.resize((156, 156), Image.LANCZOS), (8, 32))
                    c.paste(nim.resize((156, 156), Image.LANCZOS), (176, 32))
                    ImageDraw.Draw(c).text((10, 8), f"{SHOWCASE_BOSSES_NPCS[num]} (orig vs V4)", fill=(238, 204, 132))
                    cards.append(c)
                    card_done = True

    mons_path.write_text(json.dumps(mons_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Hoja comparativa
    if cards:
        cols = 3
        rows = (len(cards) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 348 + 8, rows * 204 + 8), (10, 11, 16))
        for i, c in enumerate(cards):
            sheet.paste(c, (8 + (i % cols) * 348, 8 + (i // cols) * 204))
        sheet.save(OUT_DIR / "hoja_bosses_y_npcs_v4.png")

    print(f"OK: {renamed_m} monstruos + {renamed_n} NPCs renombrados en Monsters.json")
    print(f"OK: {tex_m} texturas monstruos + {tex_n} texturas NPCs repintadas HQ V4 (total {len(processed)})")
    print(f"OK: Hoja comparativa -> {OUT_DIR / 'hoja_bosses_y_npcs_v4.png'}")


if __name__ == "__main__":
    main()
