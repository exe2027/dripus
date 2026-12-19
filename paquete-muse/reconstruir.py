#!/usr/bin/env python3
"""Reconstruye binarios .b64 (y .b64.partNN) de paquete-muse en su sitio."""
import base64, pathlib, sys
root=pathlib.Path(__file__).parent
groups={}
for f in root.rglob("*.b64*"):
    name=f.name
    if ".b64.part" in name: base,idx=name.split(".b64.part"); groups.setdefault(f.parent/base,[]).append((int(idx),f))
    elif name.endswith(".b64"): groups.setdefault(f.parent/name[:-4],[]).append((0,f))
for out,parts in sorted(groups.items()):
    data=b"".join(p.read_bytes() for _,p in sorted(parts))
    out.write_bytes(base64.b64decode(data)); print(out.relative_to(root), out.stat().st_size)
print("OK",len(groups),"binarios")
