#!/usr/bin/env python3
"""Aplica identidad v2 al tema dripus (ambas copias Data). Logo/emblema/fondos -> OZT+PNG."""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image
HOME=Path.home(); IDENT=HOME/"workspace/openmu-test/identidad"
MUMAIN=HOME/"workspace/openmu-test/MuMain"
sys.path.insert(0,str(MUMAIN/"tools"/"MapNameFont"))
from ozt import write_ozt
THEMES=[MUMAIN/"src/bin/Data/Interface/RmlUi/themes/dripus",
        MUMAIN/"out/build/linux-x64-mueditor/src/Release/Data/Interface/RmlUi/themes/dripus"]
def save(theme,name,img):
    art=theme/"art"; art.mkdir(parents=True,exist_ok=True)
    img=img.convert("RGBA"); write_ozt(art/f"{name}.OZT",np.asarray(img)); img.save(art/f"{name}.png")
    print(theme.parent.parent.parent.parent.name,name,img.size)
logo=Image.open(IDENT/"logo-dripus.png")
emblema=Image.open(IDENT/"emblema-gota-rubi.png")
bg_login=Image.open(IDENT/"fondo-ingreso.jpg").convert("RGB").resize((1024,576))
bg_sel=Image.open(IDENT/"fondo-seleccion.jpg").convert("RGB").resize((1024,576))
for t in THEMES:
    if not t.exists(): print("no existe",t); continue
    save(t,"logo-dripus",logo); save(t,"emblema-gota-rubi",emblema)
    save(t,"bg-login-identidad",bg_login); save(t,"bg-seleccion-identidad",bg_sel)  # variantes, no pisan bg-login anti-fantasma
print("OK")
