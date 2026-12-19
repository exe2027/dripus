#!/usr/bin/env python3
"""Reconstruye los mockups Dripus desde los .b64 y verifica SHA256."""
import base64, hashlib, json, pathlib, sys
base = pathlib.Path(__file__).resolve().parent
man = json.loads((base / "MANIFIESTO-MOCKUPS.json").read_text(encoding="utf-8"))
ok = 0
for a in man["archivos"]:
    if "ruta_b64_partes" in a:
        raw = b"".join((base.parent / p).read_bytes() for p in a["ruta_b64_partes"])
    else:
        raw = (base.parent / a["ruta_b64"]).read_bytes()
    data = base64.b64decode(raw)
    sha = hashlib.sha256(data).hexdigest()
    if sha != a["sha256"] or len(data) != a["bytes"]:
        print("FALLA", a["ruta_original"], sha); sys.exit(1)
    dest = base.parent / a["ruta_original"]
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data); ok += 1
print(f"OK {ok}/{len(man['archivos'])} mockups reconstruidos y verificados SHA256")
