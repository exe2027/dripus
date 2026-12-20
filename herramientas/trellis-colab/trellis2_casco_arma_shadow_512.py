#!/usr/bin/env python3
"""TRELLIS.2 piloto casco+arma Shadow a 512^3. SOLO Colab GPU>=24GB.
Compuerta dura: si la GPU es <24GB (T4=16, GTX980M=8) aborta ANTES de
instalar/descargar, para no quemar unidades. Entradas: solo PNG propios
(input_casco_shadow.png, input_arma_shadow.png). Nunca MuMain/Data."""
import subprocess, sys, os
def gpu_gb():
    try:
        out=subprocess.check_output(["nvidia-smi","--query-gpu=name,memory.total",
            "--format=csv,noheader,nounits"],text=True).strip().splitlines()[0]
        name,mb=out.rsplit(",",1); return name.strip(), int(mb)/1024
    except Exception as e:
        print(f"ABORTA: sin nvidia-smi/GPU ({e}). No se gasto nada."); sys.exit(2)
name,gb=gpu_gb(); print(f"GPU: {name} {gb:.1f} GB")
if gb<23.5:
    print("ABORTA: TRELLIS.2 exige >=24GB (A100/H100/L4). Deten el runtime ya."); sys.exit(2)
for f in ("input_casco_shadow.png","input_arma_shadow.png"):
    if not os.path.exists(f): print(f"ABORTA: falta {f} (subelo, es propio)"); sys.exit(2)
# Instalacion oficial microsoft/TRELLIS.2 (MIT), CUDA 12.4
subprocess.check_call("git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive",shell=True)
os.chdir("TRELLIS.2")
subprocess.check_call(". ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm",shell=True)
os.chdir("..")
code='''
from PIL import Image
from trellis2.pipelines import Trellis2ImageTo3DPipeline
import o_voxel
pipe=Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B"); pipe.cuda()
for name in ("casco","arma"):
    img=Image.open(f"input_{name}_shadow.png")
    mesh=pipe.run(img, resolution=512)[0]   # 512 primero, no 1024/1536
    glb=o_voxel.postprocess.to_glb(vertices=mesh.vertices, faces=mesh.faces,
        attr_volume=mesh.attrs, coords=mesh.coords, attr_layout=mesh.layout,
        voxel_size=mesh.voxel_size, aabb=[[-0.5,-0.5,-0.5],[0.5,0.5,0.5]],
        decimation_target=20000, texture_size=1024)
    glb.export(f"trellis2_{name}_shadow_512.glb"); print("OK",name)
'''
open("correr_trellis2.py","w").write(code)
subprocess.check_call(["conda","run","-n","trellis2","python","correr_trellis2.py"])
print("Descarga trellis2_casco_shadow_512.glb y trellis2_arma_shadow_512.glb y DETEN el runtime.")
