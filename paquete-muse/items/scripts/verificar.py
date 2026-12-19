#!/usr/bin/env python3
"""Verifica pack de items DRIPUS: conteos, parseo glb, archivos del manifest."""
import json, os, struct, sys
BASE = os.path.expanduser("~/workspace/openmu-test/items")
man = json.load(open(os.path.join(BASE, "manifest.json")))
errores = []
iconos = [f for f in os.listdir(os.path.join(BASE, "iconos")) if f.endswith(".png")]
modelos = [f for f in os.listdir(os.path.join(BASE, "modelos")) if f.endswith(".glb")]
previews = [f for f in os.listdir(os.path.join(BASE, "previews")) if f.endswith(".png")]
print(f"items manifest: {man['total_items']} | iconos disco: {len(iconos)} | glb disco: {len(modelos)} | previews: {len(previews)}")
for it in man["items"]:
    for campo in ("icono", "modelo"):
        if it.get(campo) and not os.path.exists(os.path.join(BASE, it[campo])):
            errores.append(f"falta {it[campo]} ({it['id']})")
for f in modelos:
    ruta = os.path.join(BASE, "modelos", f)
    with open(ruta, "rb") as fh:
        magic, version, largo = struct.unpack("<III", fh.read(12))
        clen, ctype = struct.unpack("<II", fh.read(8))
        gltf = json.loads(fh.read(clen))
    if magic != 0x46546C67 or version != 2: errores.append(f"{f}: cabecera glb invalida")
    if largo != os.path.getsize(ruta): errores.append(f"{f}: largo declarado != archivo")
    meshes = len(gltf.get("meshes", [])); mats = len(gltf.get("materials", []))
    print(f"  {f}: meshes={meshes} materiales={mats} bytes={largo}")
    if meshes == 0: errores.append(f"{f}: sin meshes")
for hoja in ("hoja-contacto-iconos.png", "hoja-contacto-armas-3d.png", "CATALOGO-ITEMS.md"):
    if not os.path.exists(os.path.join(BASE, hoja)): errores.append(f"falta {hoja}")
print("ERRORES:", errores if errores else "ninguno")
sys.exit(1 if errores else 0)
