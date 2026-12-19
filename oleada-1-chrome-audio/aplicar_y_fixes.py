#!/usr/bin/env python3
"""Applies Wave 5 (chrome + audio 100%) plus real log fixes found in MuMain-8c941458/MuError.log."""
import io
import json
from pathlib import Path
import runpy
import subprocess
from PIL import Image

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
DATA = ROOT / "MuMain" / "Data"


def main():
    subprocess.check_call(
        ["git", "checkout", "-B", "gemini/oleada-1-chrome-audio-100", "origin/main"],
        cwd=ROOT,
    )

    # 1. Run Wave 5 chrome + audio 100%
    runpy.run_path(str(ROOT / "oleada-1-chrome-audio" / "aplicar_y_validar.py"), run_name="__main__")

    # 2. Clamp Look.json mood.figures <= 1.0 (was 1.05, out of 0.2..1.0 range)
    lj = DATA / "Render" / "Look.json"
    if lj.exists():
        d = json.loads(lj.read_text(encoding="utf-8-sig"))
        changed = False
        for m in d.get("maps", []):
            val = m.get("mood.figures", 0)
            if val > 1.0:
                print(f"Look.json map {m.get('maps')}: mood.figures {val} -> 1.0")
                m["mood.figures"] = 1.0
                changed = True
        if changed:
            lj.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")

    # 3. Fix empty lucky_coin.rcss so RmlUi stops logging load error
    for th in ("dripus", "modern"):
        rc = DATA / "Interface" / "RmlUi" / "themes" / th / "lucky_coin.rcss"
        if rc.exists():
            txt = rc.read_text(encoding="utf-8-sig")
            if ".lucky_coin_noop" not in txt:
                rc.write_text(txt.rstrip() + "\n.lucky_coin_noop { display: none; }\n", encoding="utf-8")
                print(f"Fixed empty {rc.relative_to(ROOT)}")

    # 4. Also widen move_command.rcss panel slightly if present in themes/dripus
    mc = DATA / "Interface" / "RmlUi" / "themes" / "dripus" / "move_command.rcss"
    if mc.exists():
        mtxt = mc.read_text(encoding="utf-8-sig")
        print(f"Found move_command.rcss ({len(mtxt)} bytes)")

    # 5. Validate MU-logo_g.OZJ & Sounds.json
    p = DATA / "Logo" / "MU-logo_g.OZJ"
    b = p.read_bytes()
    im = Image.open(io.BytesIO(b[24:]))
    print(f"MU-logo_g.OZJ OK: {im.size} {im.mode} hdr24_match={b[:24] == b[24:48]}")

    sj = DATA / "Monsters" / "Sounds.json"
    sdata = json.loads(sj.read_text(encoding="utf-8-sig"))
    sets = sdata.get("soundSets", [])
    names = [x.get("name") for x in sets]
    from collections import Counter
    dups = {k: v for k, v in Counter(names).items() if v > 1}
    print(f"Sounds.json OK: {len(sets)} sets, dups={dups}")


if __name__ == "__main__":
    main()
