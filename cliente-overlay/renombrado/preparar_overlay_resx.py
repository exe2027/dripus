#!/usr/bin/env python3
"""Prepara overlay de localización DRIPUS (Game/Dialog en+es).
Los .resx se compilan en el binario: aplicar exige reconfigurar con
MU_LOCALIZATION_OVERLAY_DIR=<esta carpeta> y recompilar (ver RENOMBRADO.md).
Solo se tocan los <value>, nunca los name= (claves que busca el código)."""
import os, re, shutil

SRC = os.path.expanduser('~/workspace/openmu-test/MuMain/src/Localization')
DST = os.path.expanduser('~/workspace/openmu-test/renombrado/localizacion-overlay')
os.makedirs(DST, exist_ok=True)

REPL = [
 ('http://muonline.webzen.com', 'DRIPUS'), ('http://muonline.webzen.net', 'DRIPUS'),
 ('muonline.webzen.com', 'DRIPUS'), ('WEBZEN.COM', 'DRIPUS'), ('Webzen.com', 'DRIPUS'),
 ('WEBZEN', 'DRIPUS'), ('Webzen', 'DRIPUS'), ('webzen', 'DRIPUS'),
 ('MU Online', 'DRIPUS'), ('Muonline', 'DRIPUS'), ('MuOnline', 'DRIPUS'),
 ('continente de MU', 'continente de DRIPUS'), ('continente MU', 'continente DRIPUS'),
 ('MU continent', 'DRIPUS continent'), ('Bienvenido a MU', 'Bienvenido a DRIPUS'),
 ('Welcome to MU', 'Welcome to DRIPUS'), ('emperador de MU', 'emperador de DRIPUS'),
 ('Dark Knight', 'Caballero Oscuro'), ('Blade Knight', 'Caballero Oscuro Evolucionado'),
 ('Blade Master', 'Caballero Oscuro Épico'),
 ('Dark Wizard', 'Mago Oscuro'), ('Soul Master', 'Mago Oscuro Evolucionado'),
 ('Grand Master', 'Mago Oscuro Épico'),
 ('Fairy Elf', 'Elfa'), ('Muse Elf', 'Elfa Evolucionada'), ('High Elf', 'Elfa Épica'),
 ('Magic Gladiator', 'Caballero de Hielo'), ('Duel Master', 'Caballero de Hielo Épico'),
 ('Dark Lord', 'Vikingo'), ('Lord Emperor', 'Vikingo Épico'),
 ('Summoner', 'Bruja'), ('Bloody Summoner', 'Bruja Evolucionada'),
 ('Dimension Master', 'Bruja Épica'),
 ('Rage Fighter', 'Orco'), ('Fist Master', 'Orco Épico'),
 ('Lorencia', 'Valle de las Quests'), ('Noria', 'Capital del Valle'),
 ('Devias', 'Cumbres Heladas'), ('Atlans', 'Ciudad Sumergida'),
 ('Tarkan', 'Desierto de Ceniza'), ('Icarus', 'Islas del Cielo'),
 ('Kanturu', 'Volcán Infernal'), ('Aida', 'Selva Oscura'),
 ('Elveland', 'Bosque Élfico'), ('Blood Castle', 'Castillo Carmesí'),
 ('Chaos Castle', 'Castillo del Abismo'), ('Devil Square', 'Plaza del Juicio'),
 ('Kundun', 'Señor del Inframundo'), ('Balgass', 'General de Ceniza'),
 ('Welcome to %s', 'Bienvenido a %s'), ('Welcome to', 'Bienvenido a'),
]
REPL.sort(key=lambda kv: -len(kv[0]))

total = 0
for fn in ['Game.en.resx', 'Game.es.resx', 'Dialog.en.resx', 'Dialog.es.resx']:
    text = open(os.path.join(SRC, fn), encoding='utf-8').read()
    n = [0]
    def fix(m):
        v = m.group(1)
        for old, new in REPL:
            v2 = re.sub(r'(?<!\w)' + re.escape(old) + r'(?!\w)', new, v)
            if v2 != v: n[0] += v.count(old); v = v2
        return '<value>' + v + '</value>'
    text = re.sub(r'<value>(.*?)</value>', fix, text, flags=re.S)
    open(os.path.join(DST, fn), 'w', encoding='utf-8').write(text)
    print(fn, 'reemplazos:', n[0]); total += n[0]
print('TOTAL:', total)
