#!/usr/bin/env python3
"""DRIPUS - reemplazo total de audio del cliente.
Genera audio NUEVO propio (sintesis local, sin samples ni assets de Webzen/MU)
para CADA archivo referenciado por MuMain:
  - Data/Audio/SoundFiles.json        (efectos por ID)
  - Data/Monsters/Sounds.json         (sonidos de monstruo)
  - Data/Maps/ObjectSounds.json       (sonidos de objetos de mapa)
  - constantes MUSIC_* en _enum.h     (musica por mapa/pantalla/evento)
  - literales de audio en el codigo
Salida: overlay listo para copiar sobre la carpeta del juego:
  audio/overlay-dripus/Data/Sound/...  (WAV mono 22050 Hz, como espera miniaudio)
  audio/overlay-dripus/Data/music/...  (MP3/OGG estereo, loop del cliente)
Manifiesto: audio/manifiesto-reemplazo.json
"""
import hashlib, json, math, os, re, shutil, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, lfilter

SR = 22050            # efectos
SRM = 44100           # musica
ROOT = os.environ.get("DRIPUS_ROOT",".")
AUDIO = os.path.join(ROOT, "audio")
OVERLAY = os.path.join(AUDIO, "overlay-dripus")
BIN = os.path.join(ROOT, "MuMain/src/bin")
SRC = os.path.join(ROOT, "MuMain/src/source")

# ---------------------------------------------------------------- inventario
def inventario():
    refs = {}   # ruta lower -> [ruta, set(fuentes), id o '']
    def add(src, files, ids=None):
        for i, f in enumerate(files):
            k = f.lower()
            e = refs.setdefault(k, [f, set(), ""])
            e[1].add(src)
            if ids and ids[i]:
                e[2] = ids[i]
    sf = json.load(open(os.path.join(BIN, "Data/Audio/SoundFiles.json")))["sounds"]
    add("SoundFiles.json", [x["file"] for x in sf], [x["id"] for x in sf])
    for p, name in [("Data/Monsters/Sounds.json", "Monsters/Sounds.json"),
                    ("Data/Maps/ObjectSounds.json", "Maps/ObjectSounds.json")]:
        add(name, re.findall(r'Data/Sound/[^"]+\.wav', open(os.path.join(BIN, p)).read()))
    code = []
    for root, _, fs in os.walk(SRC):
        for fn in fs:
            if fn.endswith((".cpp", ".h")):
                t = open(os.path.join(root, fn), errors="ignore").read()
                code += re.findall(r'[Dd]ata[\\/]+[Ss]ound[\\/]+[^"\\]+(?:[\\/]+[^"\\]+)?\.wav', t)
    add("codigo", [c.replace("\\\\", "/").replace("\\", "/") for c in code])
    # musica: constantes MUSIC_*
    t = open(os.path.join(SRC, "Core/Globals/_enum.h")).read()
    music = {}
    for name, path in re.findall(r'(MUSIC_\w+)\s*=\s*"([^"]+)"', t):
        p = path.replace("\\\\", "/")          # data/music/X.mp3
        p = "Data/music/" + p.rsplit("/", 1)[1]
        music.setdefault(p, []).append(name)
    wav = {v[0]: (sorted(v[1]), v[2]) for v in refs.values()}
    return wav, music

# ---------------------------------------------------------------- utilidades
def rng_for(key):
    return np.random.default_rng(int(hashlib.md5(key.encode()).hexdigest()[:8], 16))

def filt(x, kind, lo, hi=None, sr=SR):
    if kind == "low":
        sos = butter(2, min(lo, sr/2-100), btype="low", fs=sr, output="sos")
    elif kind == "high":
        sos = butter(2, lo, btype="high", fs=sr, output="sos")
    else:
        sos = butter(2, [lo, min(hi, sr/2-100)], btype="band", fs=sr, output="sos")
    return sosfilt(sos, x)

def env(n, a=0.01, d=None, sr=SR):
    e = np.ones(n)
    na = max(1, int(a*sr))
    e[:na] = np.linspace(0, 1, na)
    nd = int((d if d is not None else n/sr*0.6)*sr)
    if nd > 0:
        e[-nd:] *= np.linspace(1, 0, nd) ** 1.5
    return e

def tone(rng, dur, f0, f1=None, harm=(1, .5, .25), sr=SR, vib=0.0):
    t = np.arange(int(dur*sr))/sr
    f = np.linspace(f0, f1 if f1 else f0, len(t))
    if vib:
        f = f * (1 + vib*np.sin(2*np.pi*5.5*t))
    ph = 2*np.pi*np.cumsum(f)/sr
    x = sum(a*np.sin((i+1)*ph + rng.uniform(0, 6.28)) for i, a in enumerate(harm))
    return x / (sum(harm) or 1)

def noise(rng, dur, sr=SR):
    return rng.normal(0, 1, int(dur*sr))

def loop_wrap(x, sr=SR, tail=0.8):
    n = int(tail*sr)
    if len(x) <= 2*n:
        return x
    w = np.linspace(0, 1, n)
    x = x.copy()
    x[:n] = x[:n]*w + x[-n:]*(1-w)
    return x[:-n]

def mix(a, b):
    n = max(len(a), len(b))
    x = np.zeros(n); x[:len(a)] += a; x[:len(b)] += b
    return x

def finish(x, peak=0.7):
    x = np.asarray(x, dtype=float)
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak

def save_wav_mono(x, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    wavfile.write(path, SR, (finish(x)*32767).astype(np.int16))

# ---------------------------------------------------------------- recetas SFX
def r_ambiente(rng, kind):
    dur = 8.0
    x = noise(rng, dur)
    if kind == "viento":
        x = filt(x, "band", 300, 1400)
        t = np.arange(len(x))/SR
        x *= 0.6 + 0.4*np.sin(2*np.pi*0.13*t + rng.uniform(0, 6)) * np.sin(2*np.pi*0.047*t)
    elif kind == "lluvia":
        x = filt(x, "high", 1200)*0.7 + filt(noise(rng, dur), "band", 400, 1200)*0.4
    elif kind == "agua":
        x = filt(x, "band", 500, 3800)
        t = np.arange(len(x))/SR
        x *= 0.75 + 0.25*np.sin(2*np.pi*0.7*t)
        for _ in range(26):  # gotas
            i = rng.integers(0, len(x)-4000)
            d = tone(rng, 0.09, rng.uniform(900, 1800), rng.uniform(500, 800), (1, .3))
            x[i:i+len(d)] += d*0.25*env(len(d), 0.005)
    elif kind == "fuego":
        x = filt(x, "low", 700)
        for _ in range(90):  # crepitacion
            i = rng.integers(0, len(x)-2000)
            c = filt(noise(rng, rng.uniform(0.01, 0.05)), "band", 1200, 5000)
            x[i:i+len(c)] += c*rng.uniform(0.2, 0.7)
    elif kind == "bosque":
        x = filt(x, "band", 400, 1600)*0.35
        for _ in range(14):  # pajaros lejanos
            i = rng.integers(0, len(x)-8000)
            f0 = rng.uniform(2200, 3600)
            b = tone(rng, rng.uniform(0.12, 0.3), f0, f0*rng.uniform(0.7, 1.3), (1, .2))
            x[i:i+len(b)] += b*0.16*env(len(b), 0.03)
    elif kind == "mazmorra":
        x = filt(x, "low", 320)*0.8
        for _ in range(10):  # goteo con eco
            i = rng.integers(0, len(x)-16000)
            d = tone(rng, 0.35, rng.uniform(700, 1100), 420, (1, .4, .15))
            d = d*env(len(d), 0.004)
            x[i:i+len(d)] += d*0.3
            j = i + int(0.28*SR)
            x[j:j+len(d)] += d*0.14
    elif kind == "desierto":
        x = filt(x, "band", 500, 2200)
        t = np.arange(len(x))/SR
        x *= 0.55 + 0.45*np.sin(2*np.pi*0.09*t)**2
    elif kind == "electrico":
        x = filt(x, "band", 900, 6000)*0.5
        for _ in range(16):
            i = rng.integers(0, len(x)-6000)
            z = filt(noise(rng, rng.uniform(0.04, 0.16)), "high", 2500)
            z *= (rng.random(len(z)) > 0.45)
            x[i:i+len(z)] += z*0.5
    elif kind == "mecanico":
        x = filt(x, "low", 500)*0.6
        for k in range(8):  # engranaje ritmico
            i = int(k*SR) + rng.integers(0, 2000)
            c = mix(filt(noise(rng, 0.07), "band", 300, 1800), tone(rng, 0.12, 140, 90, (1, .6)))
            x[i:i+len(c)] += c*0.5*env(len(c), 0.003)
    else:  # generico
        x = filt(x, "band", 350, 1800)
    return loop_wrap(x)

def r_paso(rng, superficie):
    dur = 0.6
    x = np.zeros(int(dur*SR))
    for k, start in enumerate((0.02, 0.23)):
        if superficie == "nieve":
            s = filt(noise(rng, 0.16), "band", 500, 2600)
            s *= np.linspace(0.2, 1, len(s)) * np.linspace(1, 0, len(s))
        elif superficie == "agua":
            s = mix(filt(noise(rng, 0.2), "band", 600, 3400)*env(int(0.2*SR), 0.02),
                    tone(rng, 0.14, 700, 380, (1, .3))*0.3)
        elif superficie == "hierba":
            s = filt(noise(rng, 0.15), "band", 900, 4200)*env(int(0.15*SR), 0.015)
        elif superficie == "piedra":
            s = mix(filt(noise(rng, 0.09), "band", 700, 3800), tone(rng, 0.1, 180, 90, (1, .5))*0.8)
            s = s*env(len(s), 0.003)
        else:  # tierra
            s = mix(filt(noise(rng, 0.13), "low", 900), tone(rng, 0.12, 120, 70, (1, .6))*0.7)
            s = s*env(len(s), 0.005)
        i = int(start*SR)
        n = min(len(s), len(x)-i); x[i:i+n] += s[:n]*(0.9 if k == 0 else 0.75)
    return x

def r_ui(rng, kind):
    if kind == "error":
        x = tone(rng, 0.32, 220, 165, (1, .4, .2)) + tone(rng, 0.32, 233, 175, (1, .3))*0.7
        return x*env(len(x), 0.008)
    if kind == "ventana":
        x = filt(noise(rng, 0.45), "band", 500, 2400)*env(int(0.45*SR), 0.06)
        x += tone(rng, 0.45, 523, 523, (1, .3))*0.25*env(len(x), 0.02)
        return x
    if kind == "alerta":
        x = np.zeros(int(0.7*SR))
        for st, f in ((0.0, 880), (0.22, 1174)):
            b = tone(rng, 0.4, f, f, (1, .45, .2, .1))*env(int(0.4*SR), 0.004)
            i = int(st*SR); x[i:i+len(b)] += b
        return x
    if kind == "susurro":
        x = np.zeros(int(0.8*SR))
        for st, f in ((0.0, 1046), (0.18, 1318), (0.36, 1568)):
            b = tone(rng, 0.35, f, f, (1, .35, .12))*env(int(0.35*SR), 0.004)
            i = int(st*SR); x[i:i+len(b)] += b*0.8
        return x
    # clic / menu
    x = mix(tone(rng, 0.11, rng.uniform(1400, 1900), 900, (1, .35)), filt(noise(rng, 0.05), "high", 3000)*0.5)
    return x*env(len(x), 0.002)

def r_metal(rng, kind):
    if kind == "moneda":
        x = np.zeros(int(0.9*SR))
        for st in (0.0, 0.09, 0.2):
            f = rng.uniform(2600, 3400)
            b = sum(np.sin(2*np.pi*f*r*np.arange(int(0.5*SR))/SR)*a
                    for r, a in ((1, 1), (1.51, .5), (2.09, .3), (2.94, .15)))
            b *= np.exp(-np.arange(len(b))/SR*14)
            i = int(st*SR); x[i:i+len(b)] += b*0.6
        return x
    if kind == "item":
        x = filt(noise(rng, 0.3), "band", 800, 4000)*env(int(0.3*SR), 0.01)
        x += tone(rng, 0.3, 660, 990, (1, .3))*0.4*env(len(x), 0.01)
        return x
    if kind == "reparar":
        x = np.zeros(int(1.1*SR))
        for st in (0.0, 0.28, 0.56):
            f = rng.uniform(1500, 2100)
            b = sum(np.sin(2*np.pi*f*r*np.arange(int(0.4*SR))/SR)*a
                    for r, a in ((1, 1), (2.76, .6), (5.4, .3), (8.9, .12)))
            b *= np.exp(-np.arange(len(b))/SR*18)
            b[:int(0.03*SR)] += filt(noise(rng, 0.03), "high", 2000)
            i = int(st*SR); x[i:i+len(b)] += b*0.7
        return x
    if kind == "escudo":
        x = mix(filt(noise(rng, 0.5), "band", 400, 3200), tone(rng, 0.5, 320, 210, (1, .7, .4, .2)))
        return x*env(len(x), 0.003)
    # choque de armas / romper
    x = filt(noise(rng, 0.45), "band", 900, 6500)
    f = rng.uniform(1900, 2800)
    x += sum(np.sin(2*np.pi*f*r*np.arange(len(x))/SR)*a*np.exp(-np.arange(len(x))/SR*16)
             for r, a in ((1, .8), (2.4, .4), (3.9, .2)))
    return x*env(len(x), 0.002)

def r_golpe(rng, kind):
    if kind == "flecha":
        x = filt(noise(rng, 0.5), "band", 1200, 5200)
        t = np.arange(len(x))/SR
        x *= np.sin(np.pi*np.minimum(1, t/0.5))**2
        g0 = tone(rng, 0.06, 300, 140, (1, .5)); x[:len(g0)] += g0
        return x
    if kind == "cuerda":  # arco/ballesta al disparar
        x = mix(tone(rng, 0.35, rng.uniform(160, 220), 90, (1, .6, .3)), filt(noise(rng, 0.12), "band", 1000, 4500))
        return x*env(len(x), 0.003)
    if kind == "impacto":
        x = mix(tone(rng, 0.4, rng.uniform(150, 210), 60, (1, .7, .35)), filt(noise(rng, 0.18), "band", 500, 3600))
        return x*env(len(x), 0.003)
    # barrido de arma
    dur = rng.uniform(0.32, 0.5)
    x = filt(noise(rng, dur), "band", 700, 5200)
    t = np.arange(len(x))/SR
    x *= np.sin(np.pi*t/dur)**1.6
    x += tone(rng, dur, rng.uniform(900, 1400), 2400, (1, .2))*0.12*np.sin(np.pi*t/dur)
    return x

def r_magia(rng, kind):
    if kind == "fuego":
        x = filt(noise(rng, 1.2), "band", 300, 2600)
        t = np.arange(len(x))/SR
        x *= np.sin(np.pi*np.minimum(1, t/1.2))**1.2
        x += tone(rng, 1.2, 180, 90, (1, .6, .3))*0.5*env(len(x), 0.05)
        return x
    if kind == "hielo":
        x = np.zeros(int(1.2*SR))
        for _ in range(22):
            i = rng.integers(0, len(x)-6000)
            f = rng.uniform(2400, 5200)
            b = np.sin(2*np.pi*f*np.arange(int(0.25*SR))/SR)*np.exp(-np.arange(int(0.25*SR))/SR*22)
            x[i:i+len(b)] += b*rng.uniform(0.15, 0.45)
        x += filt(noise(rng, 1.2), "high", 3800)*0.25*env(len(x), 0.08)
        return x
    if kind == "rayo":
        x = filt(noise(rng, 0.9), "high", 1600)
        x *= (rng.random(len(x)) > 0.35) * np.exp(-np.arange(len(x))/SR*3.2)
        x += tone(rng, 0.9, 90, 45, (1, .8))*0.8*env(len(x), 0.004)
        return x
    if kind == "veneno":
        x = filt(noise(rng, 1.3), "band", 400, 1800)
        t = np.arange(len(x))/SR
        x *= 0.6 + 0.4*np.sin(2*np.pi*7*t)
        for _ in range(16):
            i = rng.integers(0, len(x)-4000)
            b = tone(rng, 0.12, rng.uniform(300, 700), 180, (1, .4))
            x[i:i+len(b)] += b*0.3*env(len(b), 0.01)
        return x*env(len(x), 0.06)
    if kind == "curar":
        x = np.zeros(int(1.5*SR))
        for st, f in ((0, 659), (0.16, 880), (0.32, 1108), (0.5, 1318)):
            b = tone(rng, 0.9, f, f, (1, .4, .15), vib=0.004)*env(int(0.9*SR), 0.03)
            i = int(st*SR); x[i:i+len(b)] += b*0.55
        return x
    if kind == "teletransporte":
        x = tone(rng, 1.0, 300, 2400, (1, .5, .25)) + filt(noise(rng, 1.0), "band", 800, 5000)*0.4
        return x*env(len(x), 0.05)
    if kind == "explosion":
        x = filt(noise(rng, 1.6), "low", 900) + tone(rng, 1.6, 110, 38, (1, .8, .4))
        return x*np.exp(-np.arange(len(x))/SR*2.6)*env(len(x), 0.004)
    if kind == "oscuro":
        x = tone(rng, 1.4, rng.uniform(130, 180), 65, (1, .8, .5, .3), vib=0.01)
        x += filt(noise(rng, 1.4), "band", 250, 1200)*0.5
        return x*env(len(x), 0.12)
    # generico brillante
    x = np.zeros(int(1.1*SR))
    base = rng.uniform(700, 1100)
    for st, r in ((0, 1), (0.12, 1.25), (0.24, 1.5)):
        b = tone(rng, 0.8, base*r, base*r, (1, .4, .18), vib=0.005)*env(int(0.8*SR), 0.02)
        i = int(st*SR); x[i:i+len(b)] += b*0.5
    x += filt(noise(rng, 1.1), "band", 1500, 6000)*0.18*env(len(x), 0.05)
    return x

def r_voz(rng, kind, grave=1.0):
    if kind == "grito":
        dur = rng.uniform(0.7, 1.0)
        f0 = rng.uniform(520, 760)/grave
        x = tone(rng, dur, f0, f0*0.55, (1, .75, .55, .35, .2), vib=0.02)
        x += filt(noise(rng, dur), "band", 900, 3800)*0.35
        t = np.arange(len(x))/SR
        return x*np.sin(np.pi*np.minimum(1, t/dur))**0.8
    if kind == "muerte":
        dur = rng.uniform(1.0, 1.5)
        f0 = rng.uniform(300, 430)/grave
        x = tone(rng, dur, f0, f0*0.4, (1, .8, .5, .3), vib=0.015)
        x += filt(noise(rng, dur), "band", 500, 2600)*0.4
        return x*env(len(x), 0.04)
    # gruñido de monstruo
    dur = rng.uniform(0.8, 1.4)
    f0 = rng.uniform(75, 150)/grave
    t = np.arange(int(dur*SR))/SR
    x = tone(rng, dur, f0, f0*rng.uniform(0.75, 1.25), (1, .9, .7, .5, .35, .2))
    x *= 0.65 + 0.35*np.sin(2*np.pi*rng.uniform(18, 30)*t)   # rugosidad
    x = filt(x, "band", 120, 1600)
    x += filt(noise(rng, dur), "band", 300, 1800)*0.3
    return x*np.sin(np.pi*np.minimum(1, t/dur))**0.7

def r_animal(rng, kind):
    if kind == "caballo":
        x = np.zeros(int(1.6*SR))
        for st in (0.0, 0.22, 0.44, 0.72, 0.94, 1.16):
            s = mix(tone(rng, 0.12, 170, 80, (1, .6)), filt(noise(rng, 0.07), "band", 600, 3000))
            s = s*env(len(s), 0.003)
            i = int(st*SR); x[i:i+len(s)] += s*0.8
        return x
    if kind == "lobo":
        dur = 1.6
        x = tone(rng, dur, 420, 640, (1, .5, .25), vib=0.008)
        t = np.arange(len(x))/SR
        return x*np.sin(np.pi*np.minimum(1, t/dur))**1.2
    if kind == "pajaro":
        x = np.zeros(int(0.9*SR))
        for st in (0.0, 0.28, 0.5):
            f0 = rng.uniform(2600, 3800)
            b = tone(rng, 0.16, f0, f0*rng.uniform(0.65, 1.35), (1, .25))*env(int(0.16*SR), 0.02)
            i = int(st*SR); x[i:i+len(b)] += b*0.7
        return x
    if kind == "murcielago":
        x = np.zeros(int(0.8*SR))
        for st in (0.0, 0.16, 0.34):
            b = tone(rng, 0.1, rng.uniform(5200, 6800), 3800, (1, .2))*env(int(0.1*SR), 0.01)
            i = int(st*SR); x[i:i+len(b)] += b*0.6
        return x
    # rata / bicho chico
    x = np.zeros(int(0.7*SR))
    for st in (0.0, 0.14, 0.3, 0.44):
        b = tone(rng, 0.07, rng.uniform(3200, 4400), 2600, (1, .2))*env(int(0.07*SR), 0.008)
        i = int(st*SR); x[i:i+len(b)] += b*0.55
    return x

def r_evento(rng, kind):
    if kind == "fanfarria":
        x = np.zeros(int(2.6*SR))
        for st, f in ((0, 392), (0.22, 523), (0.44, 659), (0.7, 784)):
            b = tone(rng, 1.8, f, f, (1, .6, .35, .18), vib=0.004)*env(int(1.8*SR), 0.03)
            i = int(st*SR); x[i:i+len(b)] += b*0.55
        x += tone(rng, 2.6, 98, 98, (1, .7))*0.5*env(len(x), 0.01)
        return x
    if kind == "campana":
        x = np.zeros(int(2.4*SR))
        for st, f in ((0, 523), (0.55, 392)):
            b = sum(np.sin(2*np.pi*f*r*np.arange(int(1.8*SR))/SR)*a
                    for r, a in ((1, 1), (2.02, .6), (2.74, .4), (3.76, .22), (5.4, .1)))
            b *= np.exp(-np.arange(len(b))/SR*2.2)
            i = int(st*SR); x[i:i+len(b)] += b*0.6
        return x
    if kind == "puerta":
        x = tone(rng, 1.2, 140, 95, (1, .7, .4), vib=0.01)*0.7
        x += filt(noise(rng, 1.2), "band", 250, 1400)*0.5
        golpe = mix(tone(rng, 0.2, 90, 55, (1, .8)), filt(noise(rng, 0.15), "band", 400, 2400))
        x[int(1.0*SR):int(1.0*SR)+len(golpe)] += golpe*env(len(golpe), 0.004)
        return x*env(len(x), 0.05)
    if kind == "trueno":
        x = mix(filt(noise(rng, 2.6), "low", 700), filt(noise(rng, 0.5), "band", 900, 5000))
        return x*np.exp(-np.arange(len(x))/SR*1.5)*env(len(x), 0.01)
    if kind == "beber":
        x = np.zeros(int(1.3*SR))
        for st in (0.05, 0.4, 0.75):
            b = tone(rng, 0.28, rng.uniform(380, 520), 240, (1, .45))*env(int(0.28*SR), 0.02)
            i = int(st*SR); x[i:i+len(b)] += b*0.7
        x += filt(noise(rng, 1.3), "band", 700, 3000)*0.15
        return x
    if kind == "comer":
        x = np.zeros(int(1.0*SR))
        for st in (0.0, 0.3, 0.58):
            b = filt(noise(rng, 0.16), "band", 500, 2600)*env(int(0.16*SR), 0.01)
            i = int(st*SR); x[i:i+len(b)] += b*0.8
        return x
    if kind == "corazon":
        x = np.zeros(int(1.6*SR))
        for st in (0.0, 0.28, 0.85, 1.13):
            b = tone(rng, 0.16, 62, 48, (1, .7))*env(int(0.16*SR), 0.008)
            i = int(st*SR); x[i:i+len(b)] += b
        return x
    # generico de evento: golpe + brillo
    x = mix(tone(rng, 1.2, rng.uniform(220, 330), 160, (1, .6, .3)),
            filt(noise(rng, 1.2), "band", 600, 3600)*0.35)
    return x*env(len(x), 0.02)

# ---------------------------------------------------------------- clasificador
def clasificar(path, sid):
    n = os.path.basename(path).lower()
    s = (sid + " " + n).lower()
    def has(*words): return any(w in s for w in words)
    # ambientes (loops largos)
    if has("awind", "wind", "viento"): return ("ambiente-viento", lambda r: r_ambiente(r, "viento"))
    if has("arain", "rain"): return ("ambiente-lluvia", lambda r: r_ambiente(r, "lluvia"))
    if has("aforest", "forest"): return ("ambiente-bosque", lambda r: r_ambiente(r, "bosque"))
    if has("adungeon", "dungeon") and "music" not in s: return ("ambiente-mazmorra", lambda r: r_ambiente(r, "mazmorra"))
    if has("atower", "tower") and n.startswith("a"): return ("ambiente-viento", lambda r: r_ambiente(r, "viento"))
    if has("awater", "waterfall", "water"): return ("ambiente-agua", lambda r: r_ambiente(r, "agua"))
    if has("desert"): return ("ambiente-desierto", lambda r: r_ambiente(r, "desierto"))
    if has("aheaven", "heaven"): return ("ambiente-bosque", lambda r: r_ambiente(r, "bosque"))
    if has("elec", "electric"): return ("ambiente-electrico", lambda r: r_ambiente(r, "electrico"))
    if has("gear", "wheel", "plant", "global", "ruin", "relic"): return ("ambiente-mecanico", lambda r: r_ambiente(r, "mecanico"))
    if has("fire", "flame", "lava") and n.startswith("a"): return ("ambiente-fuego", lambda r: r_ambiente(r, "fuego"))
    if has("ambi", "se_obj", "akalima", "aw31"): return ("ambiente-generico", lambda r: r_ambiente(r, "generico"))
    if has("athunder", "thunder"): return ("trueno", lambda r: r_evento(r, "trueno"))
    if has("abird", "bird"): return ("pajaro", lambda r: r_animal(r, "pajaro"))
    if has("abat"): return ("murcielago", lambda r: r_animal(r, "murcielago"))
    if has("amouse"): return ("rata", lambda r: r_animal(r, "rata"))
    if has("adoor", "castledoor", "door", "gate", "grate"): return ("puerta", lambda r: r_evento(r, "puerta"))
    # pasos
    if has("walk(snow)", "snow"): return ("pasos-nieve", lambda r: r_paso(r, "nieve"))
    if has("walk(grass)", "grass"): return ("pasos-hierba", lambda r: r_paso(r, "hierba"))
    if has("swim"): return ("pasos-agua", lambda r: r_paso(r, "agua"))
    if has("walk", "run") and has("horse", "darkhorse"): return ("caballo", lambda r: r_animal(r, "caballo"))
    if has("fenrir") and has("run", "walk"): return ("caballo", lambda r: r_animal(r, "caballo"))
    if has("walk", "footstep"): return ("pasos-tierra", lambda r: r_paso(r, "tierra"))
    # interfaz
    if has("ibuttonclick", "click"): return ("ui-clic", lambda r: r_ui(r, "clic"))
    if has("ibuttonerror", "error"): return ("ui-error", lambda r: r_ui(r, "error"))
    if has("ibuttonmove", "menu", "icreatewindow", "window", "interface"): return ("ui-ventana", lambda r: r_ui(r, "ventana"))
    if has("iwhisper", "whisper"): return ("ui-susurro", lambda r: r_ui(r, "susurro"))
    if has("alert", "fmsg", "fmail", "flogin"): return ("ui-alerta", lambda r: r_ui(r, "alerta"))
    if has("irepair", "repair", "blacksmith", "smith"): return ("reparar", lambda r: r_metal(r, "reparar"))
    if has("ititle", "title"): return ("campana", lambda r: r_evento(r, "campana"))
    # jugador
    if has("pdropmoney", "money", "gold", "zen"): return ("moneda", lambda r: r_metal(r, "moneda"))
    if has("pgetitem", "getitem", "pdropitem", "dropitem"): return ("item", lambda r: r_metal(r, "item"))
    if has("pdrink", "drink", "potion"): return ("beber", lambda r: r_evento(r, "beber"))
    if has("peatapple", "eatapple"): return ("comer", lambda r: r_evento(r, "comer"))
    if has("pheart", "heart"): return ("corazon", lambda r: r_evento(r, "corazon"))
    if has("levelup", "level_up", "changeup", "change_up"): return ("fanfarria", lambda r: r_evento(r, "fanfarria"))
    if has("scream"): return ("grito", lambda r: r_voz(r, "grito", 1.25 if "female" in s else 1.0))
    if has("shieldclash", "shield"): return ("escudo", lambda r: r_metal(r, "escudo"))
    # armas y combate
    if has("swing", "brandish"): return ("barrido-arma", lambda r: r_golpe(r, "barrido"))
    if has("bow", "crossbow") and not has("hit", "death", "attack"): return ("arco", lambda r: r_golpe(r, "cuerda"))
    if has("missile", "arrow"): return ("flecha", lambda r: r_golpe(r, "flecha"))
    if has("hit", "melee"): return ("impacto", lambda r: r_golpe(r, "impacto"))
    if has("explosion", "explotion", "meteor", "nuke", "nova"): return ("explosion", lambda r: r_magia(r, "explosion"))
    if has("ebreak", "break"): return ("romper", lambda r: r_metal(r, "romper"))
    if has("_death", "death", "_die", "pain", "damage") and not n.startswith("e"):
        return ("muerte", lambda r: r_voz(r, "muerte"))
    if has("_attack", "_atk", "_idle", "_move", "_stand", "_walk", "_run", "_shout", "_rush"):
        return ("monstruo-grunido", lambda r: r_voz(r, "grunido"))
    # magia por elemento
    if has("ice", "frost", "freeze", "blizzard"): return ("magia-hielo", lambda r: r_magia(r, "hielo"))
    if has("lightning", "thunder", "electric", "storm") and not n.startswith("a"): return ("magia-rayo", lambda r: r_magia(r, "rayo"))
    if has("poison", "decay", "toxic"): return ("magia-veneno", lambda r: r_magia(r, "veneno"))
    if has("heal", "cure", "energy", "blessing", "soulbarrier", "barrier", "swell", "buff"): return ("magia-curar", lambda r: r_magia(r, "curar"))
    if has("teleport", "telekinesis", "warp"): return ("magia-teletransporte", lambda r: r_magia(r, "teletransporte"))
    if has("fire", "flame", "phoenix", "inferno", "burn"): return ("magia-fuego", lambda r: r_magia(r, "fuego"))
    if has("dark", "curse", "death", "summon", "chaos", "evil", "hell"): return ("magia-oscura", lambda r: r_magia(r, "oscuro"))
    if has("skill", "magic", "spell", "rage", "aura"): return ("magia-generica", lambda r: r_magia(r, "generica"))
    # monstruos / NPC
    if has("death", "dead", "die", "pain", "damage", "hurt"): return ("muerte", lambda r: r_voz(r, "muerte"))
    if has("attack", "atk"): return ("monstruo-ataque", lambda r: r_voz(r, "grunido", 0.85))
    if n.startswith("m") or "monster" in s or has("idle", "stand", "cry", "roar", "growl"):
        return ("monstruo-grunido", lambda r: r_voz(r, "grunido"))
    if n.startswith("n"): return ("npc", lambda r: r_evento(r, "generico"))
    if has("jewel", "gem", "medal", "kundunitem"): return ("item", lambda r: r_metal(r, "item"))
    if n.startswith("s"): return ("magia-generica", lambda r: r_magia(r, "generica"))
    if n.startswith("e"): return ("efecto-generico", lambda r: r_magia(r, "generica"))
    if n.startswith("i"): return ("ui-clic", lambda r: r_ui(r, "clic"))
    if n.startswith("p"): return ("jugador-generico", lambda r: r_golpe(r, "impacto"))
    if n.startswith("a"): return ("ambiente-generico", lambda r: r_ambiente(r, "generico"))
    return ("generico", lambda r: r_evento(r, "generico"))

# ---------------------------------------------------------------- musica
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

def nota(rng, m, dur, kind, sr=SRM):
    t = np.arange(int(dur*sr))/sr
    f = midi(m)
    if kind == "cuerda":
        vib = 1 + 0.004*np.sin(2*np.pi*5.2*t)*np.minimum(1, t/0.8)
        x = np.zeros_like(t)
        for det in (-4, 0, 4):
            ph = 2*np.pi*f*(2**(det/1200))*np.cumsum(vib)/sr
            for h in range(1, 7):
                x += np.sin(h*ph + rng.uniform(0, 6.28))/(h**1.4)
        x = filt(x, "low", 2600, sr=sr)*0.14
        e = env(len(t), 0.35, 0.5, sr=sr)
    elif kind == "coro":
        vib = 1 + 0.006*np.sin(2*np.pi*4.6*t)*np.minimum(1, t)
        ph = 2*np.pi*f*np.cumsum(vib)/sr
        x = sum(np.sin(h*ph)*a for h, a in ((1, 1), (2, .55), (3, .3), (4, .16), (5, .08)))
        x = filt(x, "band", 300, 2400, sr=sr)*0.3
        e = env(len(t), 0.5, 0.6, sr=sr)
    elif kind == "flauta":
        vib = 1 + 0.005*np.sin(2*np.pi*5.8*t)*np.minimum(1, t/0.4)
        ph = 2*np.pi*f*np.cumsum(vib)/sr
        x = np.sin(ph) + 0.22*np.sin(2*ph) + 0.06*np.sin(3*ph)
        x = x*0.32
        e = env(len(t), 0.09, 0.25, sr=sr)
    elif kind == "corno":
        x = sum(np.sin(2*np.pi*f*h*t)*a for h, a in ((1, 1), (2, .5), (3, .28), (4, .14)))
        x = filt(x, "low", 1800, sr=sr)*0.3
        e = env(len(t), 0.12, 0.3, sr=sr)
    elif kind == "campana":
        x = sum(np.sin(2*np.pi*f*r*t)*a for r, a in ((1, 1), (2.02, .55), (2.74, .35), (3.76, .18)))
        x = x*np.exp(-t*1.8)*0.35
        e = np.ones(len(t))
    else:  # laud/arpa pulsada
        n = len(t)
        period = max(2, int(sr/f))
        damp = 0.996 if kind == "arpa" else 0.994
        exc = np.zeros(n); exc[:period] = rng.normal(0, 1, period)
        a = np.zeros(period+2); a[0] = 1.0; a[period] = -damp*0.5; a[period+1] = -damp*0.5
        x = lfilter([1.0], a, exc)
        x = filt(x, "low", 4200, sr=sr)*0.5
        e = np.ones(n)
    return x*e

def tema(rng, raiz, modo, bpm, caracter, dur=42.0):
    """Tema medieval loopable: progresion de acordes + arpegio + melodia."""
    escala = [0, 2, 3, 5, 7, 8, 10] if modo == "menor" else [0, 2, 4, 5, 7, 9, 11]
    grados = [0, 5, 2, 6] if modo == "menor" else [0, 3, 4, 5]
    if caracter == "batalla":
        grados = [0, 0, 5, 6]
    compas = 4*60.0/bpm
    ncomp = max(8, int(dur/compas))
    total = ncomp*compas
    buf = np.zeros((2, int(total*SRM)))
    def place(sig, start, pan=0.0, gain=1.0):
        i = int(start*SRM); n = min(len(sig), buf.shape[1]-i)
        if n <= 0: return
        buf[0, i:i+n] += sig[:n]*gain*math.cos((pan+1)*math.pi/4)
        buf[1, i:i+n] += sig[:n]*gain*math.sin((pan+1)*math.pi/4)
    melodia = []
    grado_mel = rng.integers(0, 7)
    _cache = {}
    def nota_c(m, dur_n, kind):
        k = (m, round(dur_n, 3), kind)
        if k not in _cache:
            _cache[k] = nota(rng, m, dur_n, kind)
        return _cache[k]
    for c in range(ncomp):
        g = grados[c % len(grados)]
        acorde = [raiz + escala[(g+k) % 7] + 12*((g+k)//7) for k in (0, 2, 4)]
        t0 = c*compas
        # pad de cuerdas / coro
        kind = "coro" if caracter in ("oscuro", "agua", "cielo") and c % 2 else "cuerda"
        for j, m in enumerate(acorde):
            place(nota_c(m, compas*1.05, kind), t0, pan=-0.3+0.3*j, gain=0.75)
        # bajo
        place(nota_c(acorde[0]-12, compas*0.95, "cuerda"), t0, gain=0.8)
        # arpegio de laud/arpa
        pasos = 8 if caracter != "oscuro" else 4
        for k in range(pasos):
            m = acorde[k % 3] + 12
            place(nota_c(m, compas/pasos*2.2, "arpa" if caracter in ("agua", "cielo", "hielo") else "laud"),
                  t0 + k*compas/pasos, pan=0.35 if k % 2 else -0.35, gain=0.5)
        # melodia (flauta o corno)
        for k in range(2):
            grado_mel = int(np.clip(grado_mel + rng.integers(-2, 3), 0, 13))
            m = raiz + 12 + escala[grado_mel % 7] + 12*(grado_mel//7)
            kind_m = "corno" if caracter in ("batalla", "oscuro", "volcan") else "flauta"
            if rng.random() < 0.85:
                place(nota_c(m, compas/2*0.95, kind_m), t0 + k*compas/2, gain=0.8)
        # percusion
        if caracter in ("batalla", "selva", "volcan", "desierto"):
            for k in range(4):
                st = t0 + k*compas/4
                if k % 2 == 0 or caracter == "batalla":
                    d = tone(rng, 0.35, 75, 48, (1, .8), sr=SRM)*env(int(0.35*SRM), 0.005, sr=SRM)
                    place(d, st, gain=0.85)
                if caracter == "selva":
                    d = filt(noise(rng, 0.09, sr=SRM), "band", 1800, 5200, sr=SRM)
                    place(d*env(len(d), 0.01, sr=SRM), st + compas/8, pan=0.4, gain=0.3)
        if caracter in ("hielo", "cielo", "agua") and c % 2 == 0:
            place(nota_c(acorde[2]+24, 2.5, "campana"), t0, pan=0.45, gain=0.5)
    # reverb simple: ecos decrecientes + loop wrap
    for delay, g in ((0.19, 0.22), (0.37, 0.13), (0.61, 0.07)):
        i = int(delay*SRM)
        buf[:, i:] += buf[:, :-i]*g
    tail = int(2.0*SRM)
    w = np.linspace(0, 1, tail)
    buf[:, :tail] = buf[:, :tail]*w + buf[:, -tail:]*(1-w)
    buf = buf[:, :-tail]
    peak = np.max(np.abs(buf)) or 1
    return buf/peak*0.72

# mapa archivo de musica -> (raiz midi, modo, bpm, caracter, descripcion Dripus)
MUSICA = {
    "login_theme.mp3": ("APROBADO_INGRESO",),
    "Mutheme.mp3": ("APROBADO_INGRESO",),
    "main_theme.mp3": ("APROBADO_PLAZA",),
    "Pub.mp3": (55, "mayor", 104, "calido", "Taberna de la Capital"),
    "Church.mp3": (53, "mayor", 66, "cielo", "Templo de la Capital"),
    "Devias.mp3": (50, "menor", 72, "hielo", "Cumbres Heladas"),
    "Noria.mp3": (57, "mayor", 92, "selva", "Bosque del Valle de las Quests"),
    "Dungeon.mp3": (45, "menor", 60, "oscuro", "Mazmorra del Inframundo"),
    "atlans.mp3": (52, "menor", 76, "agua", "Ciudad Sumergida"),
    "icarus.mp3": (59, "mayor", 88, "cielo", "Islas del Cielo"),
    "tarkan.mp3": (50, "menor", 84, "desierto", "Desierto de Ceniza"),
    "Aida.mp3": (48, "menor", 96, "selva", "Selva Oscura"),
    "lost_tower_a.mp3": (47, "menor", 68, "oscuro", "Torre de la Mazmorra"),
    "lost_tower_b.mp3": (46, "menor", 74, "oscuro", "Torre profunda"),
    "kalima.mp3": (49, "menor", 70, "oscuro", "Templo sellado"),
    "castle.mp3": (53, "mayor", 80, "calido", "Castillo en paz"),
    "charge.mp3": (50, "menor", 132, "batalla", "Asalto al castillo"),
    "lastend.mp3": (48, "menor", 138, "batalla", "Batalla final del castillo"),
    "huntingground.mp3": (55, "menor", 100, "batalla", "Coto de caza"),
    "crywolf1st.mp3": (47, "menor", 82, "oscuro", "Fortaleza del lobo"),
    "crywolf_ready-02.ogg": (48, "menor", 96, "batalla", "Fortaleza lista"),
    "crywolf_before-01.ogg": (46, "menor", 66, "oscuro", "Antes del asalto"),
    "crywolf_back-03.ogg": (45, "menor", 72, "oscuro", "Retirada"),
    "kanturu_1st.mp3": (48, "menor", 90, "volcan", "Volcan Infernal, ruinas"),
    "kanturu_2nd.mp3": (47, "menor", 98, "volcan", "Volcan Infernal, nucleo"),
    "KanturuMayaBattle.mp3": (50, "menor", 140, "batalla", "Jefe del volcan"),
    "KanturuNightmareBattle.mp3": (46, "menor", 144, "batalla", "Pesadilla del volcan"),
    "KanturuTower.mp3": (49, "menor", 78, "oscuro", "Torre del volcan"),
    "BalgasBarrack.mp3": (47, "menor", 104, "batalla", "Cuartel de Balgass"),
    "BalgasRefuge.mp3": (45, "menor", 76, "oscuro", "Refugio de Balgass"),
    "cursedtemplewait.mp3": (48, "menor", 64, "oscuro", "Templo maldito, espera"),
    "cursedtempleplay.mp3": (50, "menor", 126, "batalla", "Templo maldito, juego"),
    "elbeland.mp3": (57, "mayor", 94, "calido", "Pradera elfica"),
    "SwampOfCalmness.mp3": (52, "menor", 68, "agua", "Pantano de la Selva Oscura"),
    "Raklion.mp3": (49, "menor", 80, "hielo", "Guarida helada"),
    "Raklion_Hatchery.mp3": (47, "menor", 128, "batalla", "Jefe helado"),
    "Santa_Village.mp3": (60, "mayor", 112, "calido", "Aldea festiva"),
    "DuelArena.mp3": (52, "menor", 124, "batalla", "Arena de duelos"),
    "PK_Field.mp3": (50, "menor", 118, "batalla", "Campo de batalla"),
    "ImperialGuardianFort.mp3": (53, "menor", 108, "batalla", "Fortaleza imperial"),
    "iDoppelganger.mp3": (46, "menor", 116, "oscuro", "Evento del doble"),
    "Karutan_A.mp3": (51, "menor", 86, "desierto", "Ruinas del desierto A"),
    "Karutan_B.mp3": (49, "menor", 92, "desierto", "Ruinas del desierto B"),
}

def save_music(stereo, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp.wav"
    wavfile.write(tmp, SRM, (np.clip(stereo.T, -1, 1)*32767).astype(np.int16))
    codec = ["-c:a", "libvorbis", "-q:a", "5"] if path.lower().endswith(".ogg") else ["-c:a", "libmp3lame", "-b:a", "160k"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, *codec, path], check=True)
    os.remove(tmp)

# ---------------------------------------------------------------- main
def main():
    wav_refs, music_refs = inventario()
    print(f"inventario: {len(wav_refs)} wav referenciados, {len(music_refs)} archivos de musica")
    manifiesto = {"efectos": {}, "musica": {}, "categorias": {}}
    for path, (fuentes, sid) in sorted(wav_refs.items()):
        cat, receta = clasificar(path, sid)
        rng = rng_for(path.lower())
        x = receta(rng)
        dest = os.path.join(OVERLAY, path)
        save_wav_mono(x, dest)
        manifiesto["efectos"][path] = {"id": sid, "fuentes": fuentes, "categoria": cat,
                                       "duracion_s": round(len(x)/SR, 2)}
        manifiesto["categorias"][cat] = manifiesto["categorias"].get(cat, 0) + 1
    print("efectos generados:", len(manifiesto["efectos"]))
    for path, constantes in sorted(music_refs.items()):
        fname = os.path.basename(path)
        spec = MUSICA.get(fname)
        dest = os.path.join(OVERLAY, path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if spec and spec[0] == "APROBADO_INGRESO":
            shutil.copyfile(os.path.join(AUDIO, "musica/tema-ingreso.mp3"), dest)
            desc = "Tema de ingreso aprobado por el usuario (18-dic)"
        elif spec and spec[0] == "APROBADO_PLAZA":
            shutil.copyfile(os.path.join(AUDIO, "musica/tema-plaza.mp3"), dest)
            desc = "Tema de plaza aprobado por el usuario (18-dic)"
        else:
            raiz, modo, bpm, caracter, desc = spec if spec else (50, "menor", 84, "oscuro", "Tema generico")
            if not (os.path.isfile(dest) and os.path.getsize(dest) > 100000):
                rng = rng_for(path.lower())
                save_music(tema(rng, raiz, modo, bpm, caracter), dest)
        manifiesto["musica"][path] = {"constantes": constantes, "descripcion": desc}
        print("musica:", path, "-", desc)
    with open(os.path.join(AUDIO, "manifiesto-reemplazo.json"), "w") as f:
        json.dump(manifiesto, f, indent=1, ensure_ascii=False)
    print("categorias:", json.dumps(manifiesto["categorias"], ensure_ascii=False))

if __name__ == "__main__":
    main()
