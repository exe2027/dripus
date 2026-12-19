#!/usr/bin/env python3
"""Iconos de inventario dark fantasy dibujados con Pillow (supersampling x4)."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos_items import CLASES, TIERS, NIVELES_TIER, PIEZAS, GRUPO_ARMA, EXTRAS
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/openmu-test/items")
ICON = os.path.join(BASE, "iconos"); os.makedirs(ICON, exist_ok=True)
S, SS = 256, 4; W = S * SS
def P(x, y): return (x * SS, y * SS)
def lerp(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)

def lienzo(tier=0, acento=(200, 170, 90)):
    img = Image.new("RGB", (W, W), (16, 14, 22)); d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, W, 4):
        d.rectangle([0, y, W, y + 4], fill=lerp((34, 30, 46), (10, 9, 16), y / W))
    if tier == 2:  # resplandor epico
        glow = Image.new("RGBA", (W, W), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.ellipse([W*0.08, W*0.08, W*0.92, W*0.92], fill=acento + (90,))
        img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(60*SS//2))).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
    oro = [(150, 120, 70), (190, 155, 85), (240, 200, 110)][tier]
    d.rectangle([6*SS, 6*SS, W-6*SS, W-6*SS], outline=oro, width=5*SS)
    d.rectangle([14*SS, 14*SS, W-14*SS, W-14*SS], outline=shade(oro, .55), width=2*SS)
    for cx, cy in [(6,6),(250,6),(6,250),(250,250)]:
        d.ellipse([P(cx-7, cy-7), P(cx+7, cy+7)], fill=oro)
    return img, d

def hoja_espada(d, color, acento, metal, tier, dentada=False, hielo=False):
    # espada diagonal de abajo-izquierda a arriba-derecha
    tip, base = (205, 45), (85, 165)
    ang = math.atan2(base[1]-tip[1], base[0]-tip[0]); perp = ang + math.pi/2
    wdt = 13 + tier*2
    def pt(c, t, o): return P(c[0]+math.cos(ang)*t+math.cos(perp)*o, c[1]+math.sin(ang)*t+math.sin(perp)*o)
    blade = [P(*tip), pt(tip, 55, wdt), pt(base, 0, wdt), pt(base, 0, -wdt), pt(tip, 55, -wdt)]
    if dentada:
        blade = [P(*tip)]
        for i in range(7):
            t = 18 + i*17; blade.append(pt(tip, t, wdt + (9 if i % 2 else 0)))
        blade += [pt(base, 0, -wdt), pt(tip, 55, -wdt)]
    d.polygon(blade, fill=shade(metal, .82), outline=shade(metal, .4))
    d.line([P(tip[0]-6, tip[1]+8), P(base[0]+4, base[1]-4)], fill=acento if tier == 2 else shade(metal, .6), width=(5 if tier == 2 else 3)*SS)
    if hielo:
        for t in (40, 75, 110):
            c = pt(tip, t, 0); d.line([c, pt(tip, t+16, wdt+8)], fill=acento, width=3*SS)
            d.line([c, pt(tip, t+16, -wdt-8)], fill=acento, width=3*SS)
    # guarda, empunadura, pomo
    g1, g2 = pt(base, 4, 34+tier*5), pt(base, 4, -34-tier*5)
    d.line([g1, g2], fill=(200, 170, 90), width=9*SS)
    for g in (g1, g2): d.ellipse([g[0]-8*SS, g[1]-8*SS, g[0]+8*SS, g[1]+8*SS], fill=acento if tier else (200,170,90))
    grip_end = pt(base, 48, 0)
    d.line([P(*base), grip_end], fill=shade(color, .8), width=11*SS)
    d.ellipse([grip_end[0]-11*SS, grip_end[1]-11*SS, grip_end[0]+11*SS, grip_end[1]+11*SS],
              fill=acento, outline=(240, 210, 130), width=3*SS)

def baston(d, color, acento, metal, tier, bruja=False):
    d.line([P(95, 225), P(160, 85)], fill=shade(color, 1.4), width=10*SS)
    d.line([P(95, 225), P(160, 85)], fill=(200, 170, 90) if tier else shade(color, 2), width=3*SS)
    cx, cy, r = 168, 62, 26 + tier*5
    # garras que sujetan el cristal
    for a in (-2.4, -1.7, -0.9, -0.2):
        d.line([P(cx+math.cos(a)*(r+16), cy+math.sin(a)*(r+16)), P(cx+math.cos(a)*r*.55, cy+math.sin(a)*r*.55)],
               fill=(200, 170, 90), width=6*SS)
    d.polygon([P(cx, cy-r), P(cx+r*.75, cy), P(cx, cy+r), P(cx-r*.75, cy)], fill=acento, outline=(255,255,255))
    d.polygon([P(cx, cy-r), P(cx+r*.75, cy), P(cx, cy)], fill=lerp(acento, (255,255,255), .55))
    if bruja:  # cadena con colgante
        for i in range(5):
            x, y = 150-i*3, 95+i*15
            d.ellipse([P(x-5, y-5), P(x+5, y+5)], outline=(200,170,90), width=3*SS)
        d.polygon([P(132, 172), P(144, 190), P(132, 208), P(120, 190)], fill=acento, outline=(255,255,255))
    if tier == 2:
        for a in range(8):
            x, y = cx+math.cos(a*.785)*(r+22), cy+math.sin(a*.785)*(r+22)
            d.ellipse([P(x-4, y-4), P(x+4, y+4)], fill=(255, 240, 200))

def arco(d, color, acento, metal, tier):
    pts = []
    for i in range(41):
        t = i/40; ang = math.radians(-115 + 230*t)
        r = 88 + 26*math.sin(math.pi*t)
        pts.append(P(118 + r*math.cos(ang)*.72, 128 + r*math.sin(ang)))
    d.line(pts, fill=shade(color, 1.5) if tier < 2 else (200, 170, 90), width=(9+tier*2)*SS)
    d.line([pts[0], pts[-1]], fill=(235, 230, 215), width=2*SS)
    # flecha
    d.line([P(70, 128), P(215, 128)], fill=(190, 160, 110), width=5*SS)
    d.polygon([P(215, 128), P(192, 116), P(192, 140)], fill=metal, outline=shade(metal, .5))
    d.polygon([P(70, 128), P(92, 112), P(92, 128)], fill=acento)
    d.polygon([P(70, 128), P(92, 144), P(92, 128)], fill=shade(acento, .7))
    if tier == 2:
        d.ellipse([P(104, 112), P(136, 144)], fill=acento, outline=(255,255,255), width=3*SS)

def hacha(d, color, acento, metal, tier):
    d.line([P(80, 228), P(168, 70)], fill=(120, 85, 55), width=12*SS)
    d.line([P(80, 228), P(168, 70)], fill=(170, 125, 80), width=4*SS)
    # cabeza doble
    for sgn in (1, -1):
        blade = [P(168, 62), P(168+sgn*(40+tier*6), 40), P(168+sgn*(66+tier*8), 58),
                 P(168+sgn*(72+tier*8), 96), P(168+sgn*(54+tier*6), 132), P(168, 110)]
        d.polygon(blade, fill=shade(metal, .82), outline=shade(metal, .4))
        d.line([P(168+sgn*(58+tier*8), 42), P(168+sgn*(70+tier*8), 92)], fill=acento if tier == 2 else (240,245,250), width=4*SS)
    d.ellipse([P(152, 70), P(184, 102)], fill=acento, outline=(200,170,90), width=3*SS)
    d.polygon([P(168, 30), P(180, 58), P(156, 58)], fill=metal, outline=shade(metal, .5))

def escudo(d, color, acento, metal, tier):
    forma = [P(128, 38), P(196, 58), P(196, 128), P(128, 222), P(60, 128), P(60, 58)]
    d.polygon(forma, fill=color, outline=(200, 170, 90), width=6*SS)
    inner = [P(128, 56), P(180, 72), P(180, 126), P(128, 202), P(76, 126), P(76, 72)]
    d.polygon(inner, outline=shade(metal, .8), width=3*SS)
    d.line([P(128, 56), P(128, 202)], fill=shade(metal, .7), width=4*SS)
    d.ellipse([P(102, 102), P(154, 154)], fill=acento, outline=(240, 210, 130), width=4*SS)
    d.polygon([P(128, 112), P(140, 128), P(128, 144), P(116, 128)], fill=(255,255,255))
    if tier == 2:
        for x, y in [(76, 72), (180, 72), (128, 202)]:
            d.ellipse([P(x-7, y-7), P(x+7, y+7)], fill=acento)

def alas(d, color, acento, metal, tier, clase_id):
    span = [70, 96, 114][tier]; alto = [92, 118, 138][tier]
    for sgn in (1, -1):
        for i in range(5):
            t = i/4
            x0, y0 = 128, 150 - i*10
            x1 = 128 + sgn*(span - i*12); y1 = 150 - alto + i*30
            x2 = 128 + sgn*(span*.42 - i*4); y2 = y0 + 20
            tono = lerp(color, acento, t*.45) if clase_id not in ("elfa",) else lerp((235,238,240), (170,190,175), t)
            if clase_id == "caballero_hielo": tono = lerp((190,215,235), acento, t*.5)
            d.polygon([P(x0, y0), P(x1, y1), P(x2, y2)], fill=tono, outline=shade(tono, .5))
        d.line([P(128, 158), P(128+sgn*span, 150-alto)], fill=shade(metal, .9), width=5*SS)
    d.ellipse([P(112, 128), P(144, 176)], fill=color, outline=(200,170,90), width=4*SS)
    d.polygon([P(128, 138), P(138, 152), P(128, 166), P(118, 152)], fill=acento)

def pieza(d, tipo, color, acento, metal, tier):
    if tipo == "casco":
        d.pieslice([P(62, 52), P(194, 196)], 180, 360, fill=color, outline=metal, width=5*SS)
        d.rectangle([P(62, 122), P(194, 196)], fill=color, outline=metal, width=5*SS)
        d.rectangle([P(82, 128), P(174, 146)], fill=(12, 10, 16))
        d.line([P(128, 52), P(128, 122)], fill=acento, width=6*SS)
        if tier == 2:
            for sgn in (1, -1):
                d.polygon([P(128+sgn*60, 84), P(128+sgn*96, 44), P(128+sgn*72, 116)], fill=metal, outline=shade(metal, .5))
    elif tipo == "pecho":
        d.polygon([P(70, 58), P(186, 58), P(200, 110), P(176, 208), P(80, 208), P(56, 110)], fill=color, outline=metal, width=5*SS)
        d.line([P(128, 62), P(128, 204)], fill=shade(metal, .7), width=4*SS)
        d.ellipse([P(108, 96), P(148, 136)], fill=acento, outline=(240,210,130), width=4*SS)
        for sgn in (1, -1):
            d.ellipse([P(128+sgn*66-26, 40), P(128+sgn*66+26, 92)], fill=shade(color, 1.25), outline=metal, width=4*SS)
    elif tipo == "pantalon":
        for sgn in (1, -1):
            d.polygon([P(128+sgn*6, 56), P(128+sgn*58, 56), P(128+sgn*50, 212), P(128+sgn*10, 212)],
                      fill=color, outline=metal, width=5*SS)
            d.ellipse([P(128+sgn*30-17, 128), P(128+sgn*30+17, 162)], fill=shade(color, 1.3), outline=acento, width=3*SS)
        d.rectangle([P(68, 48), P(188, 72)], fill=shade(color, .7), outline=(200,170,90), width=4*SS)
    elif tipo == "guantes":
        for sgn in (1, -1):
            cx = 128 + sgn*44
            d.rounded_rectangle([P(cx-30, 78), P(cx+30, 188)], radius=18*SS, fill=color, outline=metal, width=5*SS)
            for i in range(4):
                fx = cx - 22 + i*15
                d.line([P(fx, 84), P(fx, 52)], fill=color, width=11*SS)
                d.ellipse([P(fx-6, 44), P(fx+6, 56)], fill=metal)
            d.rectangle([P(cx-32, 178), P(cx+32, 204)], fill=shade(color, .7), outline=acento, width=3*SS)
    elif tipo == "botas":
        for sgn in (1, -1):
            cx = 128 + sgn*42
            d.polygon([P(cx-26, 52), P(cx+26, 52), P(cx+26, 168), P(cx+52, 196), P(cx+52, 214),
                       P(cx-26, 214)], fill=color, outline=metal, width=5*SS)
            d.rectangle([P(cx-28, 46), P(cx+28, 70)], fill=shade(color, .7), outline=acento, width=3*SS)
            if tier == 2:
                d.polygon([P(cx+26, 150), P(cx+58, 132), P(cx+30, 176)], fill=metal)

def pocion(d, color, acento, tier=1):
    d.rounded_rectangle([P(112, 52), P(144, 92)], radius=6*SS, fill=(150, 110, 70), outline=(90,65,40), width=3*SS)
    d.ellipse([P(58, 92), P(198, 232)], fill=shade(color, .55), outline=(220,228,238), width=5*SS)
    d.chord([P(58, 92), P(198, 232)], 25, 155, fill=color)
    d.ellipse([P(84, 116), P(112, 162)], fill=(255,255,255,120))
    for x, y, r in [(128, 180, 9), (152, 196, 6), (108, 200, 5)]:
        d.ellipse([P(x-r, y-r), P(x+r, y+r)], fill=acento)

def joya(d, color, acento, tier=1):
    d.polygon([P(128, 44), P(190, 108), P(128, 216), P(66, 108)], fill=color, outline=(255,255,255), width=4*SS)
    d.polygon([P(128, 44), P(190, 108), P(128, 108)], fill=lerp(color, (255,255,255), .45))
    d.polygon([P(128, 44), P(66, 108), P(128, 108)], fill=lerp(color, (255,255,255), .2))
    d.line([P(66, 108), P(190, 108)], fill=(255,255,255), width=3*SS)
    d.line([P(128, 108), P(128, 216)], fill=shade(color, .6), width=3*SS)
    for x, y in [(84, 70), (178, 66), (196, 150)]:
        d.line([P(x-9, y), P(x+9, y)], fill=(255,240,200), width=3*SS)
        d.line([P(x, y-9), P(x, y+9)], fill=(255,240,200), width=3*SS)

def anillo(d, color, acento, tier=1):
    d.ellipse([P(66, 92), P(190, 216)], outline=(220, 180, 90), width=16*SS)
    d.polygon([P(128, 34), P(162, 78), P(128, 116), P(94, 78)], fill=color, outline=(255,255,255), width=4*SS)
    d.polygon([P(128, 34), P(162, 78), P(128, 78)], fill=lerp(color, (255,255,255), .5))

def amuleto(d, color, acento, tier=1):
    pts = [P(58+ i*4, 44 + int(46*math.sin(math.pi*i/35))) for i in range(36)]
    d.line(pts, fill=(220, 180, 90), width=5*SS)
    d.ellipse([P(88, 104), P(168, 196)], fill=shade(color, .7), outline=(220,180,90), width=6*SS)
    d.polygon([P(128, 118), P(148, 150), P(128, 182), P(108, 150)], fill=color, outline=(255,255,255), width=3*SS)

def moneda(d, color, acento, tier=1):
    d.ellipse([P(52, 52), P(204, 204)], fill=color, outline=(160,120,40), width=7*SS)
    d.ellipse([P(72, 72), P(184, 184)], outline=(160,120,40), width=4*SS)
    d.polygon([P(128, 88), P(142, 118), P(174, 120), P(148, 140), P(158, 172), P(128, 152),
               P(98, 172), P(108, 140), P(82, 120), P(114, 118)], fill=(170,128,45))

def pergamino(d, color, acento, tier=1):
    d.rounded_rectangle([P(64, 62), P(192, 196)], radius=10*SS, fill=color, outline=(150,120,80), width=4*SS)
    for i in range(5):
        d.line([P(84, 92+i*18), P(172-(i%2)*26, 92+i*18)], fill=(120,95,65), width=4*SS)
    d.ellipse([P(108, 168), P(148, 208)], fill=acento, outline=shade(acento, .6), width=3*SS)
    d.polygon([P(128, 178), P(136, 188), P(128, 198), P(120, 188)], fill=(255,235,200))

def flechas(d, color, acento, tier=1):
    for dx in (-34, 0, 34):
        d.line([P(128+dx, 216), P(128+dx, 66)], fill=color, width=6*SS)
        d.polygon([P(128+dx, 40), P(116+dx, 72), P(140+dx, 72)], fill=acento, outline=shade(acento, .5))
        d.polygon([P(128+dx, 216), P(108+dx, 186), P(128+dx, 196)], fill=(200,60,60))
        d.polygon([P(128+dx, 216), P(148+dx, 186), P(128+dx, 196)], fill=(160,45,45))

def mascota(d, tipo, color, acento, tier=1):
    if tipo == "mascota_lobo":
        d.ellipse([P(48, 118), P(196, 196)], fill=color)                       # cuerpo
        d.polygon([P(176, 92), P(226, 128), P(182, 152)], fill=color)          # hocico
        d.ellipse([P(140, 78), P(206, 150)], fill=shade(color, 1.15))          # cabeza
        for x in (152, 182):
            d.polygon([P(x, 88), P(x+10, 52), P(x+24, 86)], fill=shade(color, .8))  # orejas
        d.ellipse([P(182, 106), P(194, 118)], fill=(255, 190, 60))             # ojo
        for x in (72, 160): d.rectangle([P(x, 182), P(x+16, 226)], fill=shade(color, .8))
        d.polygon([P(52, 128), P(22, 92), P(64, 104)], fill=shade(color, .85))  # cola
    elif tipo == "mascota_cuervo":
        d.ellipse([P(78, 96), P(178, 204)], fill=color)
        d.ellipse([P(140, 58), P(204, 122)], fill=shade(color, 1.3))
        d.polygon([P(196, 84), P(238, 98), P(194, 108)], fill=(60, 55, 70))
        d.ellipse([P(176, 80), P(188, 92)], fill=acento)
        d.polygon([P(96, 118), P(40, 76), P(84, 168)], fill=shade(color, 1.5))  # ala
        d.polygon([P(96, 196), P(58, 238), P(122, 216)], fill=shade(color, .8)) # cola
    else:  # caballo
        d.ellipse([P(42, 116), P(190, 192)], fill=color)
        d.polygon([P(158, 130), P(196, 62), P(228, 74), P(196, 146)], fill=shade(color, 1.1))  # cuello/cabeza
        d.polygon([P(196, 62), P(188, 38), P(208, 54)], fill=shade(color, .8))
        d.polygon([P(162, 128), P(196, 62), P(178, 60), P(146, 122)], fill=(45, 32, 24))        # crin
        d.ellipse([P(204, 76), P(214, 86)], fill=(20, 14, 10))
        for x in (64, 158): d.rectangle([P(x, 180), P(x+15, 230)], fill=shade(color, .85))
        d.polygon([P(46, 124), P(20, 196), P(58, 168)], fill=(45, 32, 24))
        d.rectangle([P(96, 112), P(150, 142)], fill=(150, 40, 45), outline=(220,180,90), width=3*SS)  # montura

DIBUJOS_EXTRA = {"pocion": pocion, "joya": joya, "anillo": anillo, "amuleto": amuleto,
                 "moneda": moneda, "pergamino": pergamino, "flechas": flechas}

def guardar(img, nombre):
    img.resize((S, S), Image.LANCZOS).save(os.path.join(ICON, nombre))
    return f"iconos/{nombre}"

def main():
    items = []
    for c in CLASES:
        for tier in range(3):
            # arma
            img, d = lienzo(tier, c["acento"])
            if c["arma"] in ("espada", "espada_hielo", "espada_dentada"):
                hoja_espada(d, c["color"], c["acento"], c["metal"], tier,
                            dentada=c["arma"] == "espada_dentada", hielo=c["arma"] == "espada_hielo")
            elif c["arma"] == "arco": arco(d, c["color"], c["acento"], c["metal"], tier)
            elif c["arma"] == "hacha": hacha(d, c["color"], c["acento"], c["metal"], tier)
            else: baston(d, c["color"], c["acento"], c["metal"], tier, bruja=c["arma"] == "baston_bruja")
            items.append(dict(id=f"{c['id']}_arma_t{tier+1}", nombre=c["armas"][tier], clase=c["nombre"],
                              clase_openmu=c["openmu"], tier=TIERS[tier], niveles=NIVELES_TIER[tier], tipo="arma",
                              mapeo_openmu=f"ItemGroups.{GRUPO_ARMA[c['arma']]} (Weapons.cs)",
                              icono=guardar(img, f"{c['id']}_arma_t{tier+1}.png"), modelo=None))
            # alas
            img, d = lienzo(tier, c["acento"]); alas(d, c["color"], c["acento"], c["metal"], tier, c["id"])
            items.append(dict(id=f"{c['id']}_alas_t{tier+1}", nombre=c["alas"][tier], clase=c["nombre"],
                              clase_openmu=c["openmu"], tier=TIERS[tier], niveles=NIVELES_TIER[tier], tipo="alas",
                              mapeo_openmu=f"Wings.cs: {c['ala_openmu'][tier]} (Misc1=13)",
                              icono=guardar(img, f"{c['id']}_alas_t{tier+1}.png"), modelo=None))
            # set 5 piezas
            for pid, pnombre, grupo in PIEZAS:
                img, d = lienzo(tier, c["acento"]); pieza(d, pid, c["color"], c["acento"], c["metal"], tier)
                items.append(dict(id=f"{c['id']}_{pid}_t{tier+1}",
                                  nombre=f"{pnombre} — {c['sets'][tier]}", clase=c["nombre"],
                                  clase_openmu=c["openmu"], tier=TIERS[tier], niveles=NIVELES_TIER[tier],
                                  tipo=f"armadura_{pid}", mapeo_openmu=f"ItemGroups.{grupo} (Armors.cs)",
                                  icono=guardar(img, f"{c['id']}_{pid}_t{tier+1}.png"), modelo=None))
            if c["escudo"]:
                img, d = lienzo(tier, c["acento"]); escudo(d, c["color"], c["acento"], c["metal"], tier)
                items.append(dict(id=f"{c['id']}_escudo_t{tier+1}",
                                  nombre=f"Escudo — {c['sets'][tier]}", clase=c["nombre"],
                                  clase_openmu=c["openmu"], tier=TIERS[tier], niveles=NIVELES_TIER[tier],
                                  tipo="escudo", mapeo_openmu="ItemGroups.Shields=6 (Weapons.cs/Armors.cs)",
                                  icono=guardar(img, f"{c['id']}_escudo_t{tier+1}.png"), modelo=None))
    for eid, nombre, tipo, grupo, dibujo, color, acento in EXTRAS:
        tier = 2 if tipo in ("joya_mejora", "mascota") else 1
        img, d = lienzo(tier, acento)
        if dibujo.startswith("mascota"): mascota(d, dibujo, color, acento)
        elif dibujo == "escudo": escudo(d, color, acento, (190,195,205), 1)
        else: DIBUJOS_EXTRA[dibujo](d, color, acento)
        items.append(dict(id=eid, nombre=nombre, clase="Todas", clase_openmu="—", tier="—", niveles="—",
                          tipo=tipo, mapeo_openmu=grupo, icono=guardar(img, f"{eid}.png"), modelo=None))
    with open(os.path.join(BASE, "scripts", "items_base.json"), "w") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    print("iconos/items:", len(items))

    # hoja de contacto: armas+alas por clase (7x6) + extras
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 21)
    font_s = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    celda, lab = 150, 34
    cols = 6; filas = 7
    extra_filas = math.ceil(len(EXTRAS) / cols)
    hoja = Image.new("RGB", (cols*celda, 56 + filas*(celda+lab) + 44 + extra_filas*(celda+lab)), (18, 16, 24))
    hd = ImageDraw.Draw(hoja)
    hd.text((16, 14), "DRIPUS — ARMAS Y ALAS POR CLASE — tier Base / Evolución I / Épico", font=font, fill=(240, 215, 160))
    y = 56
    for c in CLASES:
        hd.text((16, y+2), c["nombre"], font=font_s, fill=(220, 220, 230))
        for j, iid in enumerate([f"{c['id']}_arma_t{t}" for t in (1,2,3)] + [f"{c['id']}_alas_t{t}" for t in (1,2,3)]):
            ic = Image.open(os.path.join(ICON, iid + ".png")).resize((celda-14, celda-14), Image.LANCZOS)
            hoja.paste(ic, (j*celda+7, y+lab-8))
        y += celda + lab
    hd.text((16, y+8), "CONSUMIBLES · JOYAS · JOYERÍA · MASCOTAS · QUEST", font=font, fill=(240, 215, 160)); y += 44
    for i, e in enumerate(EXTRAS):
        cx, cy = (i % cols)*celda, y + (i//cols)*(celda+lab)
        ic = Image.open(os.path.join(ICON, e[0] + ".png")).resize((celda-14, celda-14), Image.LANCZOS)
        hoja.paste(ic, (cx+7, cy))
        hd.text((cx+8, cy+celda-12), e[1][:19], font=font_s, fill=(215, 215, 225))
    hoja.save(os.path.join(BASE, "hoja-contacto-iconos.png"))
    print("hoja:", hoja.size)

if __name__ == "__main__":
    main()
