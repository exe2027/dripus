#!/usr/bin/env python3
"""DRIPUS - primer pack de audio propio, 100% sintesis local por codigo.
Sin samples, sin musica con derechos, sin assets de Webzen/MU.
Genera WAV temporales y los codifica a MP3 con ffmpeg.
"""
import os, subprocess, math
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, lfilter

SR = 44100
rng = np.random.default_rng(20261218)
BASE = os.path.expanduser("~/workspace/openmu-test/audio")
TMP = os.path.join(BASE, "_tmp")
os.makedirs(TMP, exist_ok=True)
os.makedirs(os.path.join(BASE, "musica"), exist_ok=True)
os.makedirs(os.path.join(BASE, "sfx"), exist_ok=True)

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

def t_axis(dur): return np.arange(int(dur * SR)) / SR

def env_adsr(n, a=0.01, d=0.1, s=0.8, r=0.2):
    e = np.ones(n) * s
    na, nd, nr = int(a*SR), int(d*SR), int(r*SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nd and na+nd < n: e[na:na+nd] = np.linspace(1, s, nd)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def lowpass(x, cutoff, order=2):
    if cutoff >= SR/2 - 100: return x
    sos = butter(order, cutoff, btype="low", fs=SR, output="sos")
    return sosfilt(sos, x)

def highpass(x, cutoff, order=2):
    sos = butter(order, cutoff, btype="high", fs=SR, output="sos")
    return sosfilt(sos, x)

def bandpass(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return sosfilt(sos, x)

# ---------- instrumentos ----------
def string_note(m, dur, vel=1.0):
    """Cuerda sintetizada: osciladores desafinados + armonicos + vibrato."""
    t = t_axis(dur); f = midi(m)
    vib = 1 + 0.004 * np.sin(2*np.pi*5.2*t) * np.minimum(1, t/0.8)
    x = np.zeros_like(t)
    for det in (-4, 0, 4):  # cents
        ph = 2*np.pi*f*(2**(det/1200))*np.cumsum(vib)/SR
        for h in range(1, 9):
            x += np.sin(h*ph + rng.uniform(0, 6.28)) / (h**1.4)
    x = lowpass(x, 2600)
    return x * env_adsr(len(t), 0.35, 0.4, 0.85, 0.5) * vel * 0.16

def choir_note(m, dur, vel=1.0):
    """Coro sintetizado: armonicos con formantes tipo vocal 'ah'."""
    t = t_axis(dur); f = midi(m)
    vib = 1 + 0.006 * np.sin(2*np.pi*4.6*t + rng.uniform(0, 6)) * np.minimum(1, t/1.0)
    x = np.zeros_like(t)
    formants = [(730, 1.0), (1090, 0.6), (2440, 0.25)]
    for det in (-6, 0, 6):
        ph = 2*np.pi*f*(2**(det/1200))*np.cumsum(vib)/SR
        for h in range(1, 16):
            amp = 0.12 / h
            for fc, fa in formants:
                amp += fa * np.exp(-((h*f - fc)**2) / (2*260**2)) / h
            x += amp * np.sin(h*ph)
    x = lowpass(x, 3400)
    return x * env_adsr(len(t), 0.6, 0.5, 0.8, 0.7) * vel * 0.10

def horn_note(m, dur, vel=1.0):
    t = t_axis(dur); f = midi(m)
    vib = 1 + 0.003 * np.sin(2*np.pi*5.0*t) * np.minimum(1, t/0.5)
    ph = 2*np.pi*f*np.cumsum(vib)/SR
    x = sum(np.sin(h*ph)/(h**1.15) for h in range(1, 10))
    x = lowpass(x, 1800)
    return x * env_adsr(len(t), 0.12, 0.2, 0.85, 0.3) * vel * 0.20

def pluck(m, dur=1.6, bright=0.5, vel=1.0):
    """Arpa/laud: Karplus-Strong."""
    f = midi(m); n = int(dur*SR); period = max(2, int(SR/f))
    burst = rng.uniform(-1, 1, period)
    burst = lowpass(np.tile(burst, 4), 4000 + bright*6000)[:period]
    damp = 0.996 - (1-bright)*0.004
    exc = np.zeros(n); exc[:period] = burst
    a = np.zeros(period + 2); a[0] = 1.0
    a[period] = -damp * 0.5; a[period+1] = -damp * 0.5
    out = lfilter([1.0], a, exc)
    out *= np.exp(-t_axis(dur)*0.7)
    return highpass(out, 90) * vel * 0.5

def flute_note(m, dur, vel=1.0):
    t = t_axis(dur); f = midi(m)
    vib = 1 + 0.008 * np.sin(2*np.pi*5.5*t) * np.minimum(1, np.maximum(0, t-0.15)/0.4)
    ph = 2*np.pi*f*np.cumsum(vib)/SR
    x = np.sin(ph) + 0.25*np.sin(2*ph) + 0.06*np.sin(3*ph)
    breath = bandpass(rng.normal(0, 1, len(t)), f*0.8, f*2.2) * 0.05
    return (x + breath) * env_adsr(len(t), 0.07, 0.1, 0.9, 0.18) * vel * 0.28

def bell(m, dur=3.0, vel=1.0):
    t = t_axis(dur); f = midi(m)
    partials = [(1, 1.0, 1.0), (2.0, 0.55, 1.6), (2.74, 0.35, 2.6), (3.76, 0.22, 3.6), (5.4, 0.10, 5.5)]
    x = sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*d) for r, a, d in partials)
    return x * vel * 0.30

def timpani(m=38, dur=1.4, vel=1.0):
    t = t_axis(dur); f = midi(m)
    freq = f * (1 + 0.35*np.exp(-t*18))
    ph = 2*np.pi*np.cumsum(freq)/SR
    x = np.sin(ph)*np.exp(-t*3.2) + 0.4*np.sin(2*ph)*np.exp(-t*5)
    x += lowpass(rng.normal(0, 1, len(t)), 500) * np.exp(-t*22) * 0.5
    return x * vel * 0.7

def hand_drum(dur=0.35, vel=1.0, tone=150):
    t = t_axis(dur)
    x = np.sin(2*np.pi*tone*(1+0.5*np.exp(-t*30))*t) * np.exp(-t*14)
    x += bandpass(rng.normal(0, 1, len(t)), 900, 3500) * np.exp(-t*45) * 0.35
    return x * vel * 0.5

# ---------- mezcla / reverb ----------
def make_ir(dur=2.8, decay=2.6):
    n = int(dur*SR); t = t_axis(dur)
    irs = []
    for _ in range(2):
        noise = rng.normal(0, 1, n) * np.exp(-t*decay)
        noise = lowpass(noise, 5200); noise = highpass(noise, 160)
        irs.append(noise)
    return np.array(irs)

IR = make_ir()
def reverb(stereo, wet=0.32):
    out = stereo.copy()
    for ch in range(2):
        conv = fftconvolve(stereo[ch], IR[ch])[:stereo.shape[1]]
        conv /= (np.max(np.abs(conv)) + 1e-9)
        out[ch] = stereo[ch]*(1-wet) + conv*wet*np.max(np.abs(stereo[ch]))
    return out

def place(buf, sig, start, pan=0.0, gain=1.0):
    i = int(start*SR); n = min(len(sig), buf.shape[1]-i)
    if n <= 0: return
    l = math.cos((pan+1)*math.pi/4); r = math.sin((pan+1)*math.pi/4)
    buf[0, i:i+n] += sig[:n]*gain*l
    buf[1, i:i+n] += sig[:n]*gain*r

def master(stereo, peak_db=-1.0):
    x = np.tanh(stereo*1.15)  # saturacion suave, sin clipping duro
    peak = np.max(np.abs(x)) + 1e-9
    return x * (10**(peak_db/20) / peak)

def loop_wrap(stereo, tail=2.0):
    """Pliega la cola (reverb) sobre el inicio para loop sin corte."""
    n = int(tail*SR)
    out = stereo[:, :-n].copy()
    fade = np.linspace(0, 1, n)
    out[:, :n] = out[:, :n]*fade + stereo[:, -n:]*(1-fade)*0.0 + stereo[:, -n:]
    # la cola se suma tal cual al inicio: al repetir, continua natural
    return out

def save_mp3(stereo, path, bitrate="192k"):
    wav = os.path.join(TMP, os.path.basename(path) + ".wav")
    data = np.clip(stereo.T, -1, 1)
    wavfile.write(wav, SR, (data*32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav,
                    "-codec:a", "libmp3lame", "-b:a", bitrate, path], check=True)

def save_wav(stereo, path):
    data = np.clip(stereo.T, -1, 1)
    wavfile.write(path, SR, (data*32767).astype(np.int16))

def mono_to_stereo(x, pan=0.0):
    buf = np.zeros((2, len(x)))
    place(buf, x, 0, pan)
    return buf

# ---------- TEMA INGRESO ----------
def tema_ingreso():
    bpm = 72; beat = 60/bpm; bar = beat*4
    # Dm  Bb  F  A | Dm  Gm  Bb  A  (x2)  -> 16 compases
    chords = [(50, [50,53,57]), (46, [46,50,53]), (41, [53,57,60]), (45, [45,49,52]),
              (50, [50,53,57]), (43, [43,46,50]), (46, [46,50,53]), (45, [45,49,52])] * 2
    total = bar*16 + 3.0
    buf = np.zeros((2, int(total*SR)))
    for i, (root, notes) in enumerate(chords):
        t0 = i*bar
        dyn = 0.75 + 0.45*(i/15)
        place(buf, string_note(root-12, bar+0.6, dyn), t0, -0.15, 0.9)      # contrabajos
        for j, n in enumerate(notes):
            place(buf, string_note(n+12, bar+0.6, dyn), t0, -0.5+0.5*j, 0.75)
            place(buf, choir_note(n+12, bar+0.8, dyn), t0, 0.5-0.5*j, 0.8)
        # arpegio de arpa
        arp = [notes[0]+24, notes[1]+24, notes[2]+24, notes[1]+24]
        for k in range(8):
            place(buf, pluck(arp[k % 4], 1.8, 0.65, 0.5*dyn), t0 + k*beat/2, 0.35 if k % 2 else -0.35, 0.55)
        # timbal en 1 y 3 (desde compas 4)
        if i >= 3:
            place(buf, timpani(root-12, 1.4, dyn), t0, 0, 0.8)
            place(buf, timpani(root-12, 1.2, dyn*0.7), t0+2*beat, 0, 0.7)
    # melodia de corno (motivo principal, compases 5-12)
    melody = [(5, 74, 2), (5.5, 72, 1), (6, 70, 3), (7, 69, 4),
              (9, 74, 2), (9.5, 77, 1), (10, 76, 3), (11, 74, 4),
              (13, 70, 2), (13.5, 72, 1), (14, 74, 5)]
    for b, n, d in melody:
        place(buf, horn_note(n, d*beat*0.95, 0.95), b*bar, 0, 0.85)
    # campanas en inicios de frase
    for b, n in [(0, 62), (4, 65), (8, 62), (12, 69), (15.5, 62)]:
        place(buf, bell(n, 3.2, 0.8), b*bar, -0.2, 0.7)
    buf = reverb(buf, 0.34)
    buf = loop_wrap(buf, 3.0)
    return master(buf, -6.0)

# ---------- TEMA PLAZA ----------
def tema_plaza():
    bpm = 96; beat = 60/bpm; bar = beat*4
    # Sol mayor calido: G  C  G  D | Em C  G D  (x2) + G C Em D G... 20 compases
    chords = [(43, [55,59,62]), (48, [55,60,64]), (43, [55,59,62]), (50, [54,57,62]),
              (40, [52,55,59]), (48, [52,55,60]), (43, [55,59,62]), (50, [54,57,62]),
              (43, [55,59,62]), (48, [55,60,64])] * 2
    total = bar*20 + 3.0
    buf = np.zeros((2, int(total*SR)))
    for i, (root, notes) in enumerate(chords):
        t0 = i*bar
        place(buf, string_note(root, bar+0.5, 0.55), t0, -0.2, 0.55)
        for j, n in enumerate(notes):
            place(buf, string_note(n, bar+0.5, 0.45), t0, -0.45+0.45*j, 0.5)
        # laud: patron arpegiado
        pat = [notes[0]+12, notes[1]+12, notes[2]+12, notes[1]+12,
               notes[0]+12, notes[2]+12, notes[1]+12, notes[2]+12]
        for k in range(8):
            place(buf, pluck(pat[k], 1.1, 0.45, 0.55), t0 + k*beat/2, -0.3 if k % 2 else 0.3, 0.6)
        # tambor de mano suave
        for k, v in [(0, 0.5), (2, 0.35), (3.5, 0.25)]:
            place(buf, hand_drum(0.3, v, 140 if k == 0 else 190), t0 + k*beat, 0.15, 0.5)
    # melodia de flauta (frases con respiros)
    flute = [(1, 79, 1.5), (1.5, 76, 0.5), (2, 74, 2), (3, 71, 2),
             (5, 76, 1.5), (5.5, 79, 0.5), (6, 81, 2), (7, 79, 2),
             (9, 79, 1.5), (9.5, 76, 0.5), (10, 74, 2), (11, 72, 2),
             (13, 74, 1.5), (13.5, 76, 0.5), (14, 79, 3), (15, 76, 2),
             (17, 81, 1.5), (17.5, 79, 0.5), (18, 76, 2), (19, 74, 3)]
    for b, n, d in flute:
        place(buf, flute_note(n, d*beat*0.92, 0.9), b*bar, 0.1, 0.8)
    for b, n in [(0, 67), (8, 71), (16, 67)]:
        place(buf, bell(n, 2.6, 0.45), b*bar, 0.3, 0.5)
    buf = reverb(buf, 0.26)
    buf = loop_wrap(buf, 3.0)
    return master(buf, -6.0)

# ---------- SFX ----------
def noise(dur): return rng.normal(0, 1, int(dur*SR))

def sfx_click():
    t = t_axis(0.12)
    x = np.sin(2*np.pi*1900*t)*np.exp(-t*90) + bandpass(noise(0.12), 2500, 7000)*np.exp(-t*120)*0.6
    return mono_to_stereo(x*0.7)

def sfx_confirmar():
    buf = np.zeros((2, int(1.4*SR)))
    place(buf, bell(74, 1.3, 0.8), 0, -0.15)
    place(buf, bell(81, 1.3, 0.7), 0.09, 0.15)
    place(buf, pluck(86, 1.0, 0.8, 0.5), 0.09, 0.2)
    return master(reverb(buf, 0.22), -3)

def sfx_seleccionar():
    buf = np.zeros((2, int(1.8*SR)))
    for i, n in enumerate([62, 69, 74, 81]):
        place(buf, pluck(n+12, 1.4, 0.75, 0.6), i*0.09, -0.4+0.27*i)
    place(buf, bell(86, 1.6, 0.5), 0.36, 0)
    return master(reverb(buf, 0.25), -3)

def sfx_pasos():
    buf = np.zeros((2, int(2.4*SR)))
    for i in range(6):
        t = t_axis(0.22)
        step = lowpass(noise(0.22), 700)*np.exp(-t*28) + np.sin(2*np.pi*95*t)*np.exp(-t*30)*0.8
        step += bandpass(noise(0.22), 1800, 4500)*np.exp(-t*60)*0.25  # roce piedra
        place(buf, step, i*0.38, -0.25 if i % 2 else 0.25, 0.75)
    return master(buf, -3)

def loop_noise(dur, lo, hi, mod_hz=0.4, mod_depth=0.25):
    x = bandpass(noise(dur+0.5), lo, hi)
    t = t_axis(len(x)/SR)
    x *= 1 - mod_depth/2 + mod_depth/2*np.sin(2*np.pi*mod_hz*t)
    # crossfade extremos para loop
    n = int(0.5*SR); fade = np.linspace(0, 1, n)
    out = x[:-n].copy(); out[:n] = out[:n]*fade + x[-n:]*(1-fade)
    return out

def sfx_fuente():
    l = loop_noise(4.0, 500, 6500, 0.35, 0.3)
    r = loop_noise(4.0, 500, 6500, 0.43, 0.3)
    buf = np.array([l, r])
    # gotas
    for _ in range(26):
        t0 = rng.uniform(0, 3.8); f = rng.uniform(1200, 2600)
        t = t_axis(0.14)
        drop = np.sin(2*np.pi*f*(1+t*2.2)*t)*np.exp(-t*38)*0.16
        place(buf, drop, t0, rng.uniform(-0.7, 0.7))
    return master(buf, -6)

def sfx_fragua():
    l = loop_noise(4.0, 90, 900, 0.22, 0.45)
    r = loop_noise(4.0, 90, 900, 0.27, 0.45)
    buf = np.array([l, r]) * 1.4
    for _ in range(40):  # chispas/crepitacion
        t0 = rng.uniform(0, 3.9)
        t = t_axis(0.05)
        crack = bandpass(noise(0.05), 2500, 8000)*np.exp(-t*90)*rng.uniform(0.1, 0.4)
        place(buf, crack, t0, rng.uniform(-0.8, 0.8))
    for t0 in (0.7, 2.3):  # martillo lejano
        t = t_axis(0.5)
        hit = sum(np.sin(2*np.pi*620*r*t)*np.exp(-t*d) for r, d in [(1, 14), (2.7, 22), (4.1, 30)])*0.22
        place(buf, hit, t0, -0.3)
    return master(buf, -6)

def sfx_aleteo():
    buf = np.zeros((2, int(1.6*SR)))
    for i in range(3):
        t = t_axis(0.42)
        sweep = bandpass(noise(0.42), 300, 2400)
        # barrido de amplitud tipo ala
        am = np.sin(np.pi*np.minimum(1, t/0.42))**1.5
        place(buf, sweep*am, i*0.45, -0.3+0.3*i, 0.85)
    return master(buf, -3)

def sfx_espada():
    buf = np.zeros((2, int(1.2*SR)))
    t = t_axis(0.55)  # desenvainar: roce metalico ascendente
    scrape = bandpass(noise(0.55), 3200, 9000) * np.linspace(0.15, 1, len(t)) * np.exp(-t*2.2)
    place(buf, scrape, 0, -0.2, 0.55)
    t2 = t_axis(0.8)  # brillo final
    ring = sum(np.sin(2*np.pi*2350*r*t2)*np.exp(-t2*d) for r, d in [(1, 7), (1.5, 10), (2.3, 14)])*0.16
    place(buf, ring, 0.42, 0.15)
    return master(reverb(buf, 0.18), -3)

def sfx_pocion():
    buf = np.zeros((2, int(1.6*SR)))
    for i in range(5):  # tragos/burbujas
        t0 = 0.1 + i*0.19; f = 320 + i*90
        t = t_axis(0.16)
        gulp = np.sin(2*np.pi*f*(1-t*1.4)*t)*np.exp(-t*16)*0.5
        gulp += bandpass(noise(0.16), 700, 2600)*np.exp(-t*24)*0.2
        place(buf, gulp, t0, rng.uniform(-0.2, 0.2))
    place(buf, bell(88, 0.9, 0.35), 1.12, 0)  # brillo curacion
    place(buf, pluck(93, 0.8, 0.85, 0.35), 1.2, 0.2)
    return master(reverb(buf, 0.2), -3)

def sfx_nivel():
    buf = np.zeros((2, int(3.2*SR)))
    for i, n in enumerate([62, 66, 69, 74, 78, 81, 86]):
        place(buf, horn_note(n, 1.6, 0.8), i*0.13, -0.3+0.1*i, 0.6)
        place(buf, bell(n+12, 2.2, 0.55), i*0.13, 0.3-0.1*i, 0.55)
    place(buf, choir_note(74, 2.4, 0.9), 0.78, -0.25, 0.8)
    place(buf, choir_note(81, 2.4, 0.9), 0.78, 0.25, 0.8)
    place(buf, timpani(38, 1.6, 1.0), 0.78, 0, 0.9)
    t = t_axis(1.8)  # destello
    shimmer = highpass(noise(1.8), 6500)*np.exp(-t*2.4)*0.12
    place(buf, shimmer, 0.7, 0)
    return master(reverb(buf, 0.32), -2)

def sfx_moneda():
    buf = np.zeros((2, int(1.0*SR)))
    for i, f in enumerate([2637, 3136, 3520]):
        t = t_axis(0.7)
        coin = sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*d) for r, d in [(1, 16), (1.34, 22), (2.0, 30)])*0.30
        place(buf, coin, i*0.07, -0.25+0.25*i)
    return master(buf, -4)

def sfx_ventana():
    buf = np.zeros((2, int(0.9*SR)))
    t = t_axis(0.4)  # pergamino/madera
    rustle = bandpass(noise(0.4), 900, 5200)*np.sin(np.pi*t/0.4)*0.5
    place(buf, rustle, 0, -0.1)
    place(buf, pluck(79, 0.7, 0.6, 0.4), 0.28, 0.15)
    place(buf, pluck(84, 0.7, 0.6, 0.35), 0.36, 0.25)
    return master(reverb(buf, 0.15), -4)

SFX = {
    "clic-interfaz": sfx_click, "entrar-confirmar": sfx_confirmar,
    "seleccionar-personaje": sfx_seleccionar, "pasos-piedra": sfx_pasos,
    "fuente-loop": sfx_fuente, "fragua-loop": sfx_fragua,
    "aleteo-alas": sfx_aleteo, "desenvainar-espada": sfx_espada,
    "beber-pocion": sfx_pocion, "subir-nivel-evolucion": sfx_nivel,
    "moneda-oro": sfx_moneda, "abrir-ventana-inventario": sfx_ventana,
}

def add(buf, sig, start, gain=1.0):
    i = int(start*SR); n = min(sig.shape[1], buf.shape[1]-i)
    if n > 0: buf[:, i:i+n] += sig[:, :n]*gain

def fade(buf, t_in=0.0, t_out=0.0):
    if t_in:
        n = int(t_in*SR); buf[:, :n] *= np.linspace(0, 1, n)
    if t_out:
        n = int(t_out*SR); buf[:, -n:] *= np.linspace(1, 0, n)
    return buf

if __name__ == "__main__":
    print("Generando tema ingreso...")
    ingreso = tema_ingreso()
    save_mp3(ingreso, os.path.join(BASE, "musica/tema-ingreso.mp3"))
    print("Generando tema plaza...")
    plaza = tema_plaza()
    save_mp3(plaza, os.path.join(BASE, "musica/tema-plaza.mp3"))

    sfx_audio = {}
    for name, fn in SFX.items():
        audio = fn(); sfx_audio[name] = audio
        save_wav(audio, os.path.join(BASE, f"sfx/{name}.wav"))
        print("sfx", name, round(audio.shape[1]/SR, 2), "s")

    # ---- demo ingreso -> plaza (~30 s) ----
    demo = np.zeros((2, int(30*SR)))
    ing = ingreso[:, :int(14*SR)].copy(); fade(ing, 0.4, 2.5)
    add(demo, ing, 0, 0.95)
    add(demo, sfx_audio["clic-interfaz"], 5.8, 0.9)          # clic ENTRAR
    add(demo, sfx_audio["entrar-confirmar"], 6.0, 0.8)
    add(demo, sfx_audio["seleccionar-personaje"], 8.6, 0.9)  # elige caballero oscuro
    add(demo, sfx_audio["aleteo-alas"], 10.2, 0.55)
    add(demo, sfx_audio["clic-interfaz"], 11.8, 0.9)        # entra al mundo
    pla = plaza[:, :int(17*SR)].copy(); fade(pla, 2.0, 2.5)
    add(demo, pla, 12.6, 0.95)
    for start, gain in [(13.0, 0.5), (17.0, 0.5), (21.0, 0.45), (25.0, 0.4)]:
        add(demo, sfx_audio["fuente-loop"], start, gain)
    for start, gain in [(15.5, 0.38), (19.5, 0.38), (23.5, 0.33)]:
        add(demo, sfx_audio["fragua-loop"], start, gain)
    for start in (14.2, 16.6, 19.0, 21.4, 23.8):
        add(demo, sfx_audio["pasos-piedra"], start, 0.55)
    add(demo, sfx_audio["moneda-oro"], 26.4, 0.6)
    demo = master(demo, -5.0)
    save_mp3(demo, os.path.join(BASE, "demo-ingreso-a-plaza.mp3"))
    print("demo lista")
