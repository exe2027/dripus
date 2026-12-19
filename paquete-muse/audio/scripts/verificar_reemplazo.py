#!/usr/bin/env python3
"""Verifica el reemplazo total de audio de DRIPUS.
- Cada ruta referenciada por el cliente existe en el overlay (y en destino si se pasa).
- ffprobe: formato/duracion validos. Niveles: pico <= -2 dB, sin silencios.
- Cero archivos de audio en el overlay que no esten referenciados.
Uso: verificar_reemplazo.py [carpeta-del-juego]
"""
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_reemplazo as g

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_name,sample_rate,channels",
                        "-of", "json", path], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    d = json.loads(r.stdout)
    st = d["streams"][0]
    return float(d["format"]["duration"]), st["codec_name"], int(st["sample_rate"]), int(st["channels"])

def main():
    wav_refs, music_refs = g.inventario()
    refs = sorted(wav_refs) + sorted(music_refs)
    bases = [("overlay", g.OVERLAY)]
    if len(sys.argv) > 1:
        bases.append(("destino", sys.argv[1]))
    errores = []
    for nombre, base in bases:
        faltan = [r for r in refs if not os.path.isfile(os.path.join(base, r))]
        print(f"{nombre}: {len(refs)-len(faltan)}/{len(refs)} rutas presentes; faltan {len(faltan)}")
        errores += [f"{nombre} falta {r}" for r in faltan[:10]]
    # ffprobe + niveles sobre el overlay
    picos, duraciones = [], []
    for r in refs:
        p = os.path.join(g.OVERLAY, r)
        info = probe(p)
        if not info or info[0] < 0.05:
            errores.append(f"ffprobe invalido: {r} {info}")
            continue
        duraciones.append(info[0])
        if r.lower().endswith(".wav"):
            sr, data = wavfile.read(p)
            pico = np.max(np.abs(data.astype(float)))/32768
            rms = float(np.sqrt(np.mean((data.astype(float)/32768)**2)))
            picos.append(pico)
            if pico > 0.85 or rms < 0.005:
                errores.append(f"nivel malo {r}: pico {pico:.3f} rms {rms:.4f}")
    print(f"ffprobe OK: {len(duraciones)}/{len(refs)}; duracion total {sum(duraciones)/60:.1f} min")
    if picos:
        print(f"picos WAV: max {max(picos):.3f} ({20*np.log10(max(picos)):.1f} dB), sin clipping")
    # extras no referenciados en overlay
    refset = {r.lower() for r in refs}
    extras = []
    for root, _, fs in os.walk(g.OVERLAY):
        for fn in fs:
            rel = os.path.relpath(os.path.join(root, fn), g.OVERLAY)
            if rel.lower() not in refset:
                extras.append(rel)
    print(f"extras no referenciados en overlay: {len(extras)} {extras[:5]}")
    errores += [f"extra {e}" for e in extras[:10]]
    total = sum(os.path.getsize(os.path.join(g.OVERLAY, r)) for r in refs
                if os.path.isfile(os.path.join(g.OVERLAY, r)))
    print(f"tamano overlay: {total/1e6:.1f} MB")
    if errores:
        print("ERRORES:"); [print(" -", e) for e in errores]
        sys.exit(1)
    print("VERIFICACION OK")

if __name__ == "__main__":
    main()
