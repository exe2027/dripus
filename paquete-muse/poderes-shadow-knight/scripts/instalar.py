#!/usr/bin/env python3
"""Dripus piloto Shadow Knight — instalador (frente A) sobre una COPIA de Data.

Aplica: nombres EN en Skills.json (+icon explícito), tooltip maestro 344,
iconos pegados en celdas de atlas OZJ (JPEG) lit+grey, texturas de efecto en
Effect/ (PNG + OZJ negro aditivo), sonidos en Sound/ + entradas SoundFiles.json.
Idempotente: sello Skills/dripus-shadow-knight.json con hash del manifiesto;
re-ejecutar con el mismo manifiesto no cambia nada. Respaldo: cada archivo
modificado se copia antes a <data>/_respaldo-dripus-sk/<timestamp>/ (solo la
primera vez por archivo y corrida; en re-ejecución sin cambios no hay respaldo).

Uso:
  instalar.py --data /ruta/copia/Data            # dry-run (defecto)
  instalar.py --data /ruta/copia/Data --apply    # aplica sobre esa copia
NUNCA apunta por defecto a la Data real; --data es obligatorio.
Limitación honesta: el enganche casteo->efecto/sonido por poder es C++
(ZzzCharacter.cpp usa SOUND_SKILL_SWORD1..4 compartidos y CreateEffect fijo);
este instalador deja datos+archivos listos y registra IDs SOUND_DRIPUS_SK_<n>
para que el frente cliente los conecte. No inventa campos que el loader no lea:
la descripción lore queda en el manifiesto y en el tooltip maestro 344.
"""
import argparse, hashlib, json, pathlib, shutil, sys, datetime
from PIL import Image, ImageOps, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True  # los OZJ de plantilla vienen sin EOI limpio

ROOT = pathlib.Path(__file__).resolve().parent.parent
ATLASES = {  # atlas -> (lit, grey) relativos a Data/Interface
    "skill1": ("newui_skill.OZJ", "newui_non_skill.OZJ"),
    "skill2": ("newui_skill2.OZJ", "newui_non_skill2.OZJ"),
    "master": ("new_Master_Icon.OZJ", "new_Master_non_Icon.OZJ"),
}

def load(p): return json.loads(p.read_text(encoding="utf-8"))
def dump(p, obj): p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data", required=True)
    ap.add_argument("--apply", action="store_true", help="sin esto: dry-run")
    a = ap.parse_args(); data = pathlib.Path(a.data).expanduser().resolve()
    man = load(ROOT / "manifiesto.json")
    man_hash = hashlib.sha256((ROOT / "manifiesto.json").read_bytes()).hexdigest()[:16]
    stamp_path = data / "Skills" / "dripus-shadow-knight.json"
    if stamp_path.exists() and load(stamp_path).get("manifest_hash") == man_hash:
        print("IDEMPOTENTE: sello presente con el mismo manifiesto, nada que hacer."); return 0
    plan, writes = [], []          # writes: (path, bytes|callable)
    backup_dir = data / "_respaldo-dripus-sk" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backed = set()
    def backup(p):
        if p.exists() and p not in backed:
            backed.add(p)
            if a.apply:
                dst = backup_dir / p.relative_to(data); dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)
    def stage(p, content_bytes, what):
        plan.append(f"{what}: {p.relative_to(data)}")
        if a.apply:
            backup(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(content_bytes)

    # 1) Skills.json: nombres + icon
    sk_path = data / "Skills" / "Skills.json"; skills = load(sk_path)
    by_num = {r["number"]: r for r in skills["skills"]}
    for pw in man["powers"]:
        r = by_num.get(pw["number"])
        if r is None: print(f"ERROR: número {pw['number']} no existe en Skills.json"); return 1
        r["displayName"] = {"en": pw["name_en"], "es": pw["name_en"], "pt": pw["name_en"]}
        ic = pw["icon"]
        if ic["atlas"] != "master":   # 344 se resuelve por magicIcon, sin campo icon
            r["icon"] = {"atlas": ic["atlas"], "column": ic["column"], "row": ic["row"]}
    stage(sk_path, (json.dumps(skills, indent=2, ensure_ascii=False) + "\n").encode(), "nombres+iconos Skills.json")

    # 2) Tooltip maestro 344
    tt_path = data / "Skills" / "MasterSkillTooltips.json"
    if tt_path.exists():
        tt = load(tt_path)
        for r in tt.get("tooltips", []):
            if r.get("skill") == 344:
                r["effect"] = {"en": "Learn 'Ruby Judgment'.#The Drop judges through his sword.#Damages targets within 3 tiles. Cool Time-10 sec#(Must equip a sword)."}
        stage(tt_path, (json.dumps(tt, indent=2, ensure_ascii=False) + "\n").encode(), "tooltip 344 Ruby Judgment")

    # 3) Atlas: pegar iconos 20x28 en su celda (lit + grey desaturado)
    for atlas, (lit, grey) in ATLASES.items():
        cells = [pw for pw in man["powers"] if pw["icon"]["atlas"] == atlas]
        if not cells: continue
        for fname, is_grey in [(lit, False), (grey, True)]:
            p = data / "Interface" / fname
            if not p.exists():
                plan.append(f"OMITIDO (no existe): Interface/{fname}"); continue
            im = Image.open(p).convert("RGB")
            for pw in cells:
                icon = Image.open(ROOT / pw["icon"]["file"]).convert("RGB").resize((20, 28), Image.LANCZOS)
                if is_grey: icon = ImageOps.grayscale(icon).convert("RGB")
                im.paste(icon, (pw["icon"]["column"] * 20, pw["icon"]["row"] * 28))
            import io; buf = io.BytesIO(); im.save(buf, "JPEG", quality=95, subsampling=0)
            stage(p, buf.getvalue(), f"atlas {atlas} {'grey' if is_grey else 'lit'} ({len(cells)} celdas)")

    # 4) Efectos: PNG propio + OZJ (JPEG sobre negro, aditivo)
    fams = sorted({pw["effect_family"] for pw in man["powers"]})
    for fam in fams:
        src = ROOT / "efectos" / f"{fam}.png"
        stage(data / "Effect" / f"dripus_sk_{fam}.png", src.read_bytes(), f"efecto {fam} PNG")
        im = Image.open(src).convert("RGBA"); black = Image.new("RGB", im.size, (0, 0, 0))
        black.paste(im, mask=im.split()[3])
        import io; buf = io.BytesIO(); black.save(buf, "JPEG", quality=92)
        stage(data / "Effect" / f"dripus_sk_{fam}.OZJ", buf.getvalue(), f"efecto {fam} OZJ")

    # 5) Sonidos + SoundFiles.json
    sf_path = data / "Audio" / "SoundFiles.json"; sf = load(sf_path)
    ids = {s["id"] for s in sf["sounds"]}
    for pw in man["powers"]:
        src = ROOT / pw["sound"]["file"]; dst_name = f"dripus_sk_{pw['number']:03d}.wav"
        stage(data / "Sound" / dst_name, src.read_bytes(), f"sonido {pw['number']} {pw['name_en']}")
        sid = pw["sound"]["proposed_id"]
        if sid not in ids:
            sf["sounds"].append({"id": sid, "file": f"Data/Sound/{dst_name}", "channels": 2}); ids.add(sid)
    stage(sf_path, (json.dumps(sf, indent=2, ensure_ascii=False) + "\n").encode(), "SoundFiles.json (+10 IDs)")

    # 6) Sello
    stamp = {"manifest_hash": man_hash, "powers": [pw["number"] for pw in man["powers"]],
             "applied": datetime.datetime.now().isoformat(timespec="seconds")}
    stage(stamp_path, (json.dumps(stamp, indent=2) + "\n").encode(), "sello idempotencia")

    print(("APLICADO sobre " if a.apply else "DRY-RUN (nada escrito) sobre ") + str(data))
    for line in plan: print(" -", line)
    if a.apply: print("Respaldo en:", backup_dir)
    return 0

if __name__ == "__main__":
    sys.exit(main())
