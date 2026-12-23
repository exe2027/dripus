import base64, pathlib
base = pathlib.Path(__file__).parent
for b64 in sorted(base.glob("*/*.webp.b64")):
    out = base / "imagenes" / b64.parent.name / b64.name[:-4]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(base64.b64decode(b64.read_bytes()))
print("listo:", len(list((base/'imagenes').rglob('*.webp'))), "webp")
