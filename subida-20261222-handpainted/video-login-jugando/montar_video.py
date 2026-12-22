#!/usr/bin/env python3
"""Video Dripus: entrada -> login animado -> seleccion -> carga -> plaza.
Fuentes reales de cliente + login animado aprobado (mockup). Sin zoom/paneo
sobre imagenes fijas: todo segmento es video con movimiento real."""
import subprocess, os
BASE = os.path.expanduser("~/workspace/openmu-test")
OUT = os.path.join(BASE, "video-login-jugando")
SEG = os.path.join(OUT, "segmentos"); os.makedirs(SEG, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
ENTRAR = f"{BASE}/corrida-serial-20261220/video-entrar-seleccionar-caminar.mp4"
LOGIN = f"{BASE}/login-rediseno/login-animado.mp4"
PLAZA = f"{BASE}/cliente-real-20261222/video-caminando-plaza.mp4"

# nombre, fuente, inicio, duracion, caption, interpolar
segs = [
    ("a-entrada", ENTRAR, 15.0, 4.0, "1 - Entrada al cliente", False),
    ("b-login", LOGIN, 0.0, 6.0, "2 - Login animado", True),
    ("c-seleccion", LOGIN, 6.0, 4.8, "3 - Seleccion de heroe", True),
    ("d-seleccion-cliente", ENTRAR, 31.5, 5.0, "3 - Seleccion en cliente", False),
    ("e-carga", ENTRAR, 36.5, 5.0, "4 - Carga del mundo", False),
    ("f-plaza", PLAZA, 0.0, 5.0, "5 - Plaza Capital - jugando", False),
]
paths, durs = [], []
for name, src, ss, dur, cap, interp in segs:
    p = os.path.join(SEG, name + ".mp4")
    vf = []
    if interp:
        vf.append("minterpolate=fps=30:mi_mode=blend")
    vf += ["scale=1280:720:flags=lanczos", "fps=30", "format=yuv420p",
           f"drawtext=fontfile={FONT}:text='{cap}':fontsize=30:fontcolor=0xf3d27a:"
           "borderw=2:bordercolor=black@0.85:box=1:boxcolor=black@0.45:boxborderw=10:x=28:y=h-64",
           "fade=t=in:st=0:d=0.35", f"fade=t=out:st={dur-0.35}:d=0.35"]
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", src, "-t", str(dur),
           "-an", "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "medium",
           "-crf", "19", "-r", "30", p]
    print("segmento", name, flush=True)
    subprocess.run(cmd, check=True)
    paths.append(p); durs.append(dur)

# concat con xfade 0.4 entre segmentos
inputs = []
for p in paths: inputs += ["-i", p]
inputs += ["-i", f"{BASE}/audio/musica/tema-ingreso.mp3"]
fc, prev, offset = [], "[0:v]", 0.0
for i in range(1, len(paths)):
    offset += durs[i-1] - 0.4
    out = f"[v{i}]" if i < len(paths)-1 else "[vout]"
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration=0.4:offset={offset:.2f}{out}")
    prev = out
total = sum(durs) - 0.4*(len(durs)-1)
fc.append(f"[{len(paths)}:a]atrim=0:{total:.2f},volume=0.55,"
          f"afade=t=in:st=0:d=1,afade=t=out:st={total-2:.2f}:d=2[aout]")
final = os.path.join(OUT, "dripus-login-hasta-jugando.mp4")
cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc),
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
       "-crf", "19", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", final]
print("montaje final", total, "s", flush=True)
subprocess.run(cmd, check=True)
print(final)
