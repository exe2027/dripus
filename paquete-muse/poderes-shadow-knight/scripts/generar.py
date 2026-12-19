#!/usr/bin/env python3
"""Dripus — piloto Shadow Knight, frente A: manifiesto + iconos + efectos + sonidos.
Todo procedural propio (PIL + numpy), sin copiar arte/sonido de MU.
Salida: ../manifiesto.json, ../iconos/*.png, ../efectos/*.png, ../sonidos/*.wav,
../hoja-contacto.png. Determinista (semillas fijas)."""
import json, math, pathlib, struct, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = 4                      # supersampling
W = 256 * S
GOLD = (212, 175, 55); GOLD_L = (255, 224, 130); GOLD_D = (122, 92, 28)
RED = (200, 30, 40); RED_L = (255, 90, 80); RED_D = (110, 10, 18)
STEEL = (225, 232, 240); STEEL_D = (120, 132, 148); INK = (12, 8, 12)

POWERS = [
 # n, name, stage, type, family, lore(EN desc), atlas, col, row
 (23, "Crimson Slash", "Base (Shadow Knight)", "Direct damage", "slash_arc",
  "The cut of the oath. A single crimson stroke that reminds the oath-breaker what the guard swore the first night.", "skill1", 6, 2),
 (19, "Falling Oath", "Base (Shadow Knight)", "Damage / falling strike", "falling_blade",
  "Punishment from above. The blade drops like a sentence read aloud, and the ground answers.", "skill1", 2, 2),
 (22, "Cyclone Guard", "Base (Shadow Knight)", "Short area", "cyclone_ring",
  "None shall cross his circle. The guard turns, and the doorway he swore to hold turns with him.", "skill1", 5, 2),
 (48, "Swell of the Drop", "Base (Shadow Knight)", "Life buff", "buff_pulse",
  "The Drop lends him its pulse. For a while his heart beats with borrowed ruby light.", "skill1", 7, 5),
 (41, "Blood Storm", "Blade Warden (quest 150)", "Area", "blood_vortex",
  "The border whirlwind. Where the Warden stands, the frontier itself begins to bleed.", "skill1", 0, 5),
 (43, "Death Mark", "Blade Warden (quest 150)", "Thrust / mark", "mark_sigil",
  "He marks the one who broke the oath. The mark is a promise: the guard always collects.", "skill1", 2, 5),
 (42, "Rageful Blow", "Blade Warden (quest 150)", "Heavy area", "ground_crack",
  "Contained wrath, released. Years of silence split the earth in a single blow.", "skill1", 1, 5),
 (232, "Sovereign Fall", "Blade Sovereign (380/400)", "Area / minor ultimate", "falling_blade",
  "A blade falls as a verdict. The Sovereign does not ask permission of heaven or earth.", "skill2", 7, 2),
 (44, "Crescent Eclipse", "Blade Sovereign (380/400)", "Moon area", "crescent_wave",
  "A red eclipse over the field. For one heartbeat, the moon itself keeps his oath.", "skill1", 3, 5),
 (344, "Ruby Judgment", "Ultimate (Blade Sovereign, master)", "Ultimate", "ruby_burst",
  "The Drop judges through his sword. What was guarded in silence is finally spoken in fire.", "master", 19, 1),
]
TEMPLATE = {23:"Azote",19:"Azote descendente",22:"Ciclón",48:"Aumentar Vida",41:"Azote Tornado",
 43:"Puñalada de la Muerte",42:"Golpe Furioso",232:"Ataque de Destrucción",44:"Azote de Medialuna",
 344:"Blood Storm (master, magicIcon 44)"}

def pt(x, y): return (x * S, y * S)
def glow_layer(draw_fn, blur=10, alpha=170):
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    draw_fn(d)
    lay = lay.filter(ImageFilter.GaussianBlur(blur * S // 2))
    a = lay.split()[3].point(lambda v: v * alpha // 255); lay.putalpha(a)
    return lay

def bg(ultimate=False):
    y, x = np.mgrid[0:W, 0:W].astype(np.float32)
    r = np.sqrt(((x - W/2) / (W/2))**2 + ((y - W/2) / (W/2))**2)
    top = np.array([46, 14, 20] if ultimate else [34, 16, 24], np.float32)
    bot = np.array([8, 4, 8], np.float32)
    img = (bot + (top - bot) * np.clip(1 - r, 0, 1)[..., None]).astype(np.uint8)
    im = Image.fromarray(img, "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    # faint stone rays
    for i in range(12):
        a = i * math.pi / 6
        d.line([pt(128, 128), pt(128 + 150*math.cos(a), 128 + 150*math.sin(a))],
               fill=(255, 60, 60, 14), width=6*S)
    return im

def frame(im, ultimate=False):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6*S, 6*S, 250*S, 250*S], radius=18*S, outline=GOLD_D+(255,), width=5*S)
    d.rounded_rectangle([13*S, 13*S, 243*S, 243*S], radius=13*S,
                        outline=(GOLD_L if ultimate else GOLD)+(255,), width=3*S)
    for cx, cy in [(22,22),(234,22),(22,234),(234,234)]:   # rivets / ruby studs
        d.ellipse([pt(cx-7,cy-7), pt(cx+7,cy+7)], fill=RED_D+(255,), outline=GOLD_L+(255,), width=2*S)
        d.ellipse([pt(cx-3,cy-3), pt(cx+1,cy+1)], fill=RED_L+(255,))
    if ultimate:  # crown ticks on top frame
        for cx in (96, 128, 160):
            d.polygon([pt(cx-11,16), pt(cx,2), pt(cx+11,16)], fill=GOLD+(255,), outline=GOLD_D+(255,))

def sword(d, cx, cy, length, angle_deg, wdt=13, gem=True):
    """Stylised own sword pointing along angle (0=up)."""
    a = math.radians(angle_deg); ux, uy = math.sin(a), -math.cos(a); px, py = math.cos(a), math.sin(a)
    tip = (cx + ux*length, cy + uy*length); base = (cx - ux*length*0.28, cy - uy*length*0.28)
    blade = [pt(tip[0], tip[1]),
             pt(base[0]+px*wdt/2, base[1]+py*wdt/2), pt(base[0]-px*wdt/2, base[1]-py*wdt/2)]
    d.polygon(blade, fill=STEEL+(255,), outline=STEEL_D+(255,))
    mid = (cx + ux*length*0.72, cy + uy*length*0.72)
    d.line([pt(mid[0],mid[1]), pt(base[0],base[1])], fill=RED+(255,), width=3*S)  # ruby fuller
    g = base; gw = wdt*2.6
    d.line([pt(g[0]-px*gw/2, g[1]-py*gw/2), pt(g[0]+px*gw/2, g[1]+py*gw/2)],
           fill=GOLD+(255,), width=8*S)
    pom = (cx - ux*length*0.52, cy - uy*length*0.52)
    d.line([pt(g[0],g[1]), pt(pom[0],pom[1])], fill=(60,34,20,255), width=9*S)
    d.ellipse([pt(pom[0]-9,pom[1]-9), pt(pom[0]+9,pom[1]+9)],
              fill=RED+(255,) if gem else GOLD+(255,), outline=GOLD_L+(255,), width=2*S)

def arc_band(d, cx, cy, r, a0, a1, width, color):
    d.arc([pt(cx-r,cy-r), pt(cx+r,cy+r)], a0, a1, fill=color+(255,), width=int(width*S))

def drops(d, pts, r=7):
    for (x, y) in pts:
        d.polygon([pt(x, y-r*1.7), pt(x+r*0.8, y+r*0.4), pt(x, y+r), pt(x-r*0.8, y+r*0.4)],
                  fill=RED+(255,), outline=RED_L+(255,))

def motif(n, im):
    d = ImageDraw.Draw(im)
    if n == 23:    # diagonal crimson slash + sword
        im.alpha_composite(glow_layer(lambda g: arc_band(g,128,128,86,205,25,26,RED)))
        d = ImageDraw.Draw(im); arc_band(d,128,128,86,205,25,15,RED); arc_band(d,128,128,86,215,15,5,RED_L)
        sword(d, 118, 138, 92, 42)
        drops(d, [(196,70),(70,196)], 8)
    elif n == 19:  # falling sword + chevrons
        for i,yy in enumerate((58,84,110)):
            d.line([pt(88,yy),pt(128,yy+22),pt(168,yy)], fill=RED_L+(255,), width=7*S)
        sword(d, 128, 150, 78, 180)
        d.ellipse([pt(58,196),pt(198,228)], outline=GOLD+(255,), width=6*S)
        d.ellipse([pt(84,204),pt(172,222)], outline=RED+(255,), width=5*S)
    elif n == 22:  # cyclone spiral ring + centre sword up
        for k in range(3):
            im.alpha_composite(glow_layer(lambda g,k=k: arc_band(g,128,128,84-k*20,k*120,k*120+210,13,RED),8,140))
        d = ImageDraw.Draw(im)
        for k in range(3):
            arc_band(d,128,128,84-k*20,k*120,k*120+210,9,RED if k%2==0 else GOLD)
        sword(d, 128, 146, 80, 0, wdt=17)
    elif n == 48:  # ruby drop heart + pulse rings
        for r in (92, 72):
            d.ellipse([pt(128-r,128-r),pt(128+r,128+r)], outline=GOLD+(200,), width=5*S)
        d.polygon([pt(128,58),pt(168,128),pt(128,196),pt(88,128)], fill=RED+(255,), outline=GOLD_L+(255,))
        d.polygon([pt(128,58),pt(150,128),pt(128,196),pt(112,128)], fill=RED_L+(255,))
        d.line([pt(72,128),pt(104,128),pt(118,104),pt(136,152),pt(148,128),pt(184,128)],
               fill=(255,240,220,255), width=6*S, joint="curve")
    elif n == 41:  # blood vortex: ring of blades + drops
        im.alpha_composite(glow_layer(lambda g: arc_band(g,128,128,88,0,360,20,RED_D),12,180))
        d = ImageDraw.Draw(im)
        for k in range(6):
            a = math.radians(k*60+18); x,y = 128+72*math.cos(a), 128+72*math.sin(a)
            sword(d, x, y, 44, math.degrees(a)+90+90, wdt=9, gem=False)
        arc_band(d,128,128,88,10,170,8,RED); arc_band(d,128,128,88,190,350,8,RED_L)
        drops(d, [(128,128),(96,150),(160,150),(128,96)], 10)
    elif n == 43:  # dagger thrust + death mark diamond/X
        d.polygon([pt(128,44),pt(196,128),pt(128,212),pt(60,128)], outline=GOLD+(255,), width=6*S)
        d.line([pt(88,88),pt(168,168)], fill=RED+(255,), width=10*S)
        d.line([pt(168,88),pt(88,168)], fill=RED+(255,), width=10*S)
        sword(d, 128, 128, 84, 135, wdt=11)
        drops(d, [(128,224)], 9)
    elif n == 42:  # rage explosion + cracked ground
        pts=[]
        for k in range(16):
            a=k*math.pi/8; r=92 if k%2==0 else 44
            pts.append(pt(128+r*math.cos(a), 112+r*math.sin(a)*0.92))
        d.polygon(pts, fill=RED_D+(255,), outline=GOLD+(255,))
        pts2=[]
        for k in range(16):
            a=k*math.pi/8+0.2; r=58 if k%2==0 else 28
            pts2.append(pt(128+r*math.cos(a), 112+r*math.sin(a)*0.92))
        d.polygon(pts2, fill=RED+(255,), outline=RED_L+(255,))
        sword(d, 128, 122, 74, 180, wdt=15)
        for x0 in (52, 96, 150, 196):  # cracks
            d.line([pt(x0,214),pt(x0+14,228),pt(x0+4,240)], fill=GOLD_L+(255,), width=4*S)
    elif n == 232: # giant sovereign blade + shockwave
        for r,wd,col in ((96,7,GOLD),(74,6,RED),(52,5,RED_L)):
            d.ellipse([pt(128-r,196-r*0.24),pt(128+r,196+r*0.24)], outline=col+(255,), width=wd*S)
        sword(d, 128, 108, 96, 180, wdt=17)
        for x in (64, 96, 160, 192):
            d.line([pt(x,52),pt(x,86)], fill=GOLD_L+(255,), width=5*S)
    elif n == 44:  # crescent eclipse
        im.alpha_composite(glow_layer(lambda g: g.ellipse([pt(48,48),pt(208,208)], fill=RED+(255,)),14,150))
        d = ImageDraw.Draw(im)
        d.ellipse([pt(48,48),pt(208,208)], fill=RED+(255,), outline=GOLD+(255,))
        mask = Image.new("L",(W,W),0); md = ImageDraw.Draw(mask); md.ellipse([pt(92,34),pt(238,196)], fill=255)
        base = bg(False); im = Image.composite(base, im, mask); d = ImageDraw.Draw(im)
        arc_band(d,128,128,80,95,265,7,GOLD_L)
        sword(d, 104, 150, 62, 32, wdt=10)
        drops(d, [(196,196),(70,66)], 7)
    elif n == 344: # ruby judgment: crowned gem + rays + crossed light
        for k in range(12):
            a=k*math.pi/6
            d.line([pt(128+62*math.cos(a),140+62*math.sin(a)),pt(128+98*math.cos(a),140+98*math.sin(a))],
                   fill=GOLD_L+(255,), width=6*S)
        d.polygon([pt(78,86),pt(96,52),pt(116,80),pt(128,44),pt(140,80),pt(160,52),pt(178,86)],
                  fill=GOLD+(255,), outline=GOLD_D+(255,))
        d.polygon([pt(128,92),pt(176,140),pt(128,216),pt(80,140)], fill=RED+(255,), outline=GOLD_L+(255,))
        d.polygon([pt(128,92),pt(152,140),pt(128,216),pt(108,140)], fill=RED_L+(255,))
        d.line([pt(80,140),pt(176,140)], fill=(255,240,220,255), width=5*S)
        sword(d, 128, 150, 46, 180, wdt=8)
    return im

def make_icons():
    out = {}
    for (n, name, *_rest) in POWERS:
        im = motif(n, bg(n == 344)); frame(im, n == 344)
        im = im.resize((256, 256), Image.LANCZOS)
        slug = name.lower().replace(" ", "-")
        p = ROOT / "iconos" / f"{n:03d}-{slug}.png"; im.save(p); out[n] = p.name
    # contact sheet: 5x2 at 256 + labels + tiny 20x28 legibility row
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    except Exception: font = ImageFont.load_default()
    sheet = Image.new("RGB", (5*266+10, 2*300+70), (18, 14, 18)); d = ImageDraw.Draw(sheet)
    for i, (n, name, stage, *_r) in enumerate(POWERS):
        ic = Image.open(ROOT/"iconos"/out[n]); x, y = 10+(i%5)*266, 10+(i//5)*300
        sheet.paste(ic, (x, y), ic)
        d.text((x+4, y+260), f"{n} {name}", font=font, fill=(255,224,130))
        d.text((x+4, y+280), stage.split(" (")[0], font=font, fill=(200,200,200))
        tiny = ic.resize((20, 28), Image.LANCZOS).resize((60, 84), Image.NEAREST)
        sheet.paste(tiny, (x+196, y+168))
    d.text((10, 2*300+18), "Shadow Knight pilot - own procedural icons (red/black/gold). Inset = HUD cell 20x28, nearest x3.",
           font=font, fill=(255,255,255))
    sheet.save(ROOT/"hoja-contacto.png")
    return out

# ---------- effect sprites (own, transparent, additive-friendly) ----------
def sprite_base(): return Image.new("RGBA", (W, W), (0,0,0,0))
def finish(im, name):
    im = im.resize((256,256), Image.LANCZOS); im.save(ROOT/"efectos"/name); return name

def make_effects():
    names = {}
    # slash_arc: tapered crescent swoosh
    im = sprite_base(); d = ImageDraw.Draw(im)
    for i in range(28):  # tapered swoosh
        a0 = 200 + i*6.8; taper = math.sin(math.pi*i/27)
        arc_band(d,128,128,96,a0,a0+9,4+30*taper,RED_D)
        arc_band(d,128,128,96,a0,a0+9,3+19*taper,RED)
        arc_band(d,128,128,96,a0,a0+9,2+8*taper,RED_L)
    im = im.filter(ImageFilter.GaussianBlur(2*S)); names["slash_arc"] = finish(im,"slash_arc.png")
    # falling_blade: vertical light blade + impact ring
    im = sprite_base(); d = ImageDraw.Draw(im)
    d.polygon([pt(128,10),pt(146,150),pt(128,196),pt(110,150)], fill=RED_L+(230,))
    d.polygon([pt(128,10),pt(136,150),pt(128,196),pt(121,150)], fill=(255,244,230,255))
    for r,wd in [(96,10),(66,8),(38,6)]:
        d.ellipse([pt(128-r,208-r*0.22),pt(128+r,208+r*0.22)], outline=GOLD_L+(255,), width=wd*S)
    im = im.filter(ImageFilter.GaussianBlur(1*S)); names["falling_blade"] = finish(im,"falling_blade.png")
    # cyclone_ring: spiral arcs
    im = sprite_base(); d = ImageDraw.Draw(im)
    for k in range(4):
        arc_band(d,128,128,92-k*16,k*90,k*90+230,12,RED if k%2==0 else GOLD)
    im = im.filter(ImageFilter.GaussianBlur(2*S)); names["cyclone_ring"] = finish(im,"cyclone_ring.png")
    # buff_pulse: soft ruby drop + rings
    im = sprite_base(); d = ImageDraw.Draw(im)
    for r in (100,76,52): d.ellipse([pt(128-r,128-r),pt(128+r,128+r)], outline=GOLD_L+(220,), width=7*S)
    d.polygon([pt(128,64),pt(162,130),pt(128,192),pt(94,130)], fill=RED+(235,))
    d.polygon([pt(128,64),pt(146,130),pt(128,192),pt(114,130)], fill=RED_L+(235,))
    im = im.filter(ImageFilter.GaussianBlur(1*S)); names["buff_pulse"] = finish(im,"buff_pulse.png")
    # blood_vortex: droplet spiral
    im = sprite_base(); d = ImageDraw.Draw(im); rng = np.random.default_rng(41)
    for k in range(34):
        a = k*0.55; r = 12+k*1.9; x,y = 128+r*math.cos(a), 128+r*math.sin(a)
        drops(d, [(x,y)], int(3+rng.integers(0,6)))
    arc_band(d,128,128,98,0,360,9,RED)
    im = im.filter(ImageFilter.GaussianBlur(1*S)); names["blood_vortex"] = finish(im,"blood_vortex.png")
    # mark_sigil: diamond + X
    im = sprite_base(); d = ImageDraw.Draw(im)
    d.polygon([pt(128,26),pt(220,128),pt(128,230),pt(36,128)], outline=GOLD_L+(255,), width=9*S)
    d.line([pt(84,84),pt(172,172)], fill=RED_L+(255,), width=13*S)
    d.line([pt(172,84),pt(84,172)], fill=RED_L+(255,), width=13*S)
    d.ellipse([pt(112,112),pt(144,144)], fill=RED+(255,), outline=(255,240,220,255), width=4*S)
    names["mark_sigil"] = finish(im,"mark_sigil.png")
    # ground_crack: radial cracks + core
    im = sprite_base(); d = ImageDraw.Draw(im); rng = np.random.default_rng(42)
    for k in range(10):
        a = k*math.pi/5; x,y = 128.0,128.0
        for seg in range(4):
            nx, ny = x+26*math.cos(a+rng.normal(0,.18)), y+26*math.sin(a+rng.normal(0,.18))
            d.line([pt(x,y),pt(nx,ny)], fill=GOLD_L+(255,), width=(9-seg*2)*S); x,y = nx,ny
    d.ellipse([pt(88,88),pt(168,168)], fill=RED+(240,)); d.ellipse([pt(108,108),pt(148,148)], fill=RED_L+(255,))
    im = im.filter(ImageFilter.GaussianBlur(1*S)); names["ground_crack"] = finish(im,"ground_crack.png")
    # crescent_wave: red moon wave
    im = sprite_base(); d = ImageDraw.Draw(im)
    d.ellipse([pt(38,38),pt(218,218)], fill=RED+(235,))
    d.ellipse([pt(96,22),pt(252,198)], fill=(0,0,0,0))
    # punch bite via mask
    mask = Image.new("L",(W,W),0); md = ImageDraw.Draw(mask); md.ellipse([pt(96,22),pt(252,198)], fill=255)
    im.putalpha(Image.composite(Image.new("L",(W,W),0), im.split()[3], mask))
    d = ImageDraw.Draw(im); arc_band(d,128,128,90,95,265,7,GOLD_L)
    im = im.filter(ImageFilter.GaussianBlur(1*S)); names["crescent_wave"] = finish(im,"crescent_wave.png")
    # ruby_burst: rays + gem core
    im = sprite_base(); d = ImageDraw.Draw(im)
    for k in range(16):
        a=k*math.pi/8; r1=34; r2=112 if k%2==0 else 78
        d.line([pt(128+r1*math.cos(a),128+r1*math.sin(a)),pt(128+r2*math.cos(a),128+r2*math.sin(a))],
               fill=GOLD_L+(255,), width=7*S)
    d.polygon([pt(128,58),pt(176,128),pt(128,198),pt(80,128)], fill=RED+(245,), outline=GOLD_L+(255,))
    d.polygon([pt(128,58),pt(150,128),pt(128,198),pt(110,128)], fill=RED_L+(245,))
    im = im.filter(ImageFilter.GaussianBlur(1*S)); names["ruby_burst"] = finish(im,"ruby_burst.png")
    # effect contact sheet on black
    fams = list(names)
    sheet = Image.new("RGB",(5*266+10,2*300+10),(0,0,0)); d=ImageDraw.Draw(sheet)
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",18)
    except Exception: font = ImageFont.load_default()
    for i,f in enumerate(fams):
        ic = Image.open(ROOT/"efectos"/names[f]); x,y = 10+(i%5)*266, 10+(i//5)*300
        sheet.paste(ic,(x,y),ic); d.text((x+4,y+262),f,font=font,fill=(255,224,130))
    sheet.save(ROOT/"hoja-efectos.png")
    return names

# ---------- sounds (local synthesis) ----------
SR = 44100
def env(t, a=0.01, dcy=3.0): return np.minimum(1, t/a) * np.exp(-dcy*t)
def noise(n, seed): return np.random.default_rng(seed).standard_normal(n)
def lowpass(x, k):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += k*(v-acc); y[i] = acc
    return y
def whoosh(dur, seed, sweep=0.02):
    n = int(dur*SR); t = np.arange(n)/SR; x = noise(n, seed)
    # time-varying one-pole: brightness follows a hump
    y = np.empty(n); acc = 0.0
    for i in range(n):
        k = 0.02 + sweep*math.sin(math.pi*i/n)**2; acc += k*(x[i]-acc); y[i] = x[i]-acc
    return y * np.sin(np.pi*t/dur)**1.5
def ring(freq, dur, seed=0):
    n = int(dur*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for m, amp in [(1,1),(2.76,.5),(5.4,.28),(8.9,.14)]:
        y += amp*np.sin(2*np.pi*freq*m*t + seed)*np.exp(-(3+2*m)*t)
    return y
def thud(dur, f0=110, f1=42):
    n = int(dur*SR); t = np.arange(n)/SR
    f = f1 + (f0-f1)*np.exp(-9*t); ph = np.cumsum(f)/SR
    return np.sin(2*np.pi*ph)*np.exp(-5*t) + 0.5*lowpass(noise(n,7),0.08)*np.exp(-14*t)
def chime(freqs, dur):
    n = int(dur*SR); t = np.arange(n)/SR; y = np.zeros(n)
    for i,f in enumerate(freqs):
        s = int(i*0.11*SR); seg = np.sin(2*np.pi*f*t[:n-s])*np.exp(-3.2*t[:n-s])
        y[s:] += seg
    return y
def save_wav(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    pcm = (x*32767).astype("<i2")
    with wave.open(str(ROOT/"sonidos"/name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return name, round(len(x)/SR, 2)

def mix(*parts):
    """parts: (delay_seconds, array, gain) -> summed, zero-padded."""
    n = max(int(d*SR)+len(x) for d,x,g in parts); y = np.zeros(n)
    for d,x,g in parts: y[int(d*SR):int(d*SR)+len(x)] += g*np.asarray(x,float)
    return y

def make_sounds():
    t = lambda dur: np.arange(int(dur*SR))/SR
    spec = {
      23: ("crimson-slash", mix((0,whoosh(0.45,23,0.30),0.55),(0.08,ring(1560,0.45),0.35))),
      19: ("falling-oath", mix((0,whoosh(0.5,19,0.18),0.7),(0.42,thud(0.55,130,46),1.0))),
      22: ("cyclone-guard", whoosh(0.9,22,0.10)*(0.7+0.3*np.sin(2*np.pi*3.2*t(0.9)))),
      48: ("swell-of-the-drop", mix((0,chime([392,523.25,659.25,783.99],1.1),0.8),(0,ring(196,1.1),0.25))),
      41: ("blood-storm", mix((0,whoosh(1.1,41,0.22)*(0.65+0.35*np.sin(2*np.pi*5*t(1.1))),0.8),(0.35,thud(0.7,90,40),0.5))),
      43: ("death-mark", mix((0,whoosh(0.3,43,0.35),0.6),(0.16,ring(2093,0.8),0.7),(0.16,thud(0.4,150,60),0.8))),
      42: ("rageful-blow", mix((0,thud(0.9,120,36),1.0),(0,lowpass(noise(int(.9*SR),42),0.05)*np.exp(-4*t(0.9)),0.6))),
      232:("sovereign-fall", mix((0,whoosh(0.65,232,0.14),0.7),(0.58,thud(1.0,100,32),1.0),(0.58,ring(880,1.0),0.4))),
      44: ("crescent-eclipse", mix((0,whoosh(0.8,44,0.16),0.8),(0,chime([659.25,493.88],0.8),0.35))),
      344:("ruby-judgment", mix((0,chime([261.63,392,523.25,659.25],1.6),0.8),(0.45,thud(1.4,90,30),1.0),(0.45,ring(1046,1.2),0.3))),
    }
    out = {}
    for n,(slug,x) in spec.items():
        out[n] = save_wav(f"{n:03d}-{slug}.wav", np.asarray(x,dtype=np.float64))
    return out

def main():
    icons = make_icons(); effects = make_effects(); sounds = make_sounds()
    man = {"class":"Shadow Knight -> Blade Warden -> Blade Sovereign","pilot":"Dripus poderes, frente A (datos/iconos/efectos/sonido)",
      "source":"ARQUITECTURA-LORE-Y-PODERES.md §4.1 + PLAN-PODERES.md; template numbers verified in MuMain/src/bin/Data/Skills/Skills.json",
      "powers":[]}
    for (n,name,stage,typ,fam,desc,atlas,col,row) in POWERS:
        man["powers"].append({
          "number":n,"name_en":name,"description_en":desc,"type":typ,"stage":stage,
          "template_name_now":TEMPLATE[n],"effect_family":fam,
          "icon":{"file":f"iconos/{icons[n]}","size":"256x256","atlas":atlas,"column":col,"row":row,
                  "cell_px":"20x28","note":"cell = current HUD rule (SkillIconAtlas.cpp); 344 via MasterSkills magicIcon 44"},
          "effect_texture":{"file":f"efectos/{effects[fam]}","size":"256x256 RGBA"},
          "sound":{"file":f"sonidos/{sounds[n][0]}","seconds":sounds[n][1],
                   "proposed_id":f"SOUND_DRIPUS_SK_{n}","format":"WAV 44.1kHz 16-bit mono, local synthesis"}})
    (ROOT/"manifiesto.json").write_text(json.dumps(man,indent=2,ensure_ascii=False)+"\n")
    print("OK", len(man["powers"]), "powers;", len(effects), "effect families")

if __name__ == "__main__":
    main()
