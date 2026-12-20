#!/usr/bin/env python3
"""Inspeccion BMD plantilla SOLO local: estadisticas, sin copiar assets.
Reusa el parser propio del proyecto (fase2-gltf/scripts/bmd.py)."""
import sys, json, os
sys.path.insert(0, os.path.expanduser("~/workspace/openmu-test/fase2-gltf/scripts"))
from bmd import parse_bmd
out=[]
for p in sys.argv[1:]:
    m=parse_bmd(p)
    out.append({"archivo":os.path.basename(p),"bytes":os.path.getsize(p),
      "meshes":len(m["meshes"]),"vertices":sum(x["nv"] for x in m["meshes"]),
      "triangulos":sum(x["ntr"] for x in m["meshes"]),
      "huesos":len(m["bones"]),"huesos_reales":sum(1 for b in m["bones"] if not b["dummy"]),
      "acciones":len(m["actions"]),"keys_por_accion":[a["keys"] for a in m["actions"]],
      "texturas_por_mesh":[x["texname"] for x in m["meshes"]]})
print(json.dumps(out,indent=1,ensure_ascii=False))
