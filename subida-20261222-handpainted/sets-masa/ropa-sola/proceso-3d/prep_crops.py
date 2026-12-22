# Prepara crops npz desde imagenes ropa sola (bbox silueta vs gris esquina)
# Uso: python3 prep_crops.py <tipo> <id1> [...]
import sys, pathlib, numpy as np
from PIL import Image
ROOT=pathlib.Path.home()/"workspace/openmu-test/sets-masa/ropa-sola"
tipo,ids=sys.argv[1],sys.argv[2:]
out=ROOT/"proceso-3d/crops"; out.mkdir(parents=True,exist_ok=True)
for sid in ids:
    p=ROOT/tipo/"imagenes"/f"{sid}.png"; assert p.exists(),p
    a=np.asarray(Image.open(p).convert("RGB")).astype(int)
    bg=np.median(np.array([a[0,0],a[0,-1],a[-1,0],a[-1,-1]]),axis=0)
    mask=np.abs(a-bg).max(axis=2)>28; ys,xs=np.where(mask)
    crop=a[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.uint8)
    np.savez_compressed(out/f"{sid}-diseno.npz",crop=crop); print(sid,crop.shape)
