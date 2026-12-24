import base64, pathlib
for p in pathlib.Path("fotos").glob("*.jpg.b64"):
    out = p.with_suffix("")  # quita .b64, deja .jpg
    out.write_bytes(base64.b64decode(p.read_text()))
    print(out)
