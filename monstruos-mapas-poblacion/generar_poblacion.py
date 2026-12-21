#!/usr/bin/env python3
"""Genera la poblacion v2 de los 8 mapas de Dripus (OFFLINE, no toca la BD).

Lee el estado de diseno ya integrado (../mapas-8/spawns.json +
caminabilidad.png por mapa) y produce poblacion.json + PLAN-POBLACION.md +
catalogo-55-tipos.csv en esta carpeta.

Reglas (plan aprobado 2026-12-18 + PLAN-55-TIPOS-Y-POBLACION.md):
- 55 tipos usados, ni uno mas: las zonas nuevas reutilizan tipos del mismo
  mapa y nivel parecido (los stats de MonsterDefinition son del tipo, no de
  la zona; mezclar niveles romperia el balance).
- No se mueve ningun centro ya validado en cliente (conectividad 106/106);
  solo se suma cantidad (+20%, radio +15%) y 2 zonas nuevas por mapa en
  tiles caminables lejos de zonas/NPC/portales/llegada.
- NPC: se completan herrero/mercader/sacerdotisa/guardia en cada aldea.
- Identidad propia medieval dark fantasy; el nombre de plantilla OpenMU
  queda solo como clave interna de slot (monstruo_openmu).
"""
import csv
import json
import math
import os


ROOT = os.path.dirname(os.path.abspath(__file__))
MAPAS = os.path.join(ROOT, "..", "mapas-8")
spawns = json.load(open(os.path.join(MAPAS, "spawns.json"), encoding="utf-8"))

# slug -> (numero de mapa servidor, nivel min, nivel max, llegada segura, lore)
MAP_INFO = {
    "01-valle-quests-capital": (0, 1, 40, (128, 130),
        "El valle que alimenta a la Capital: praderas domadas a medias, "
        "ruinas de la primera guerra y una cueva que nadie sella."),
    "02-cumbres-heladas": (2, 40, 120, (128, 228),
        "Cordillera donde el invierno no negocia: la aldea del sur vive "
        "de espaldas a una grieta que respira frio."),
    "03-ciudad-sumergida": (7, 80, 160, (128, 238),
        "Una ciudad que se ahogo con las campanas puestas; sus calles "
        "siguen patrulladas por lo que la hundio."),
    "04-selva-oscura": (33, 120, 200, (48, 128),
        "Selva que crece sobre un templo mas viejo que el reino; la "
        "aldea del oeste corta la maleza cada amanecer y pierde."),
    "05-desierto-ceniza": (8, 150, 250, (60, 215),
        "Desierto de ceniza de una guerra de fuego: oasis disputado, "
        "canon rojo y ruinas que aun humean."),
    "06-islas-del-cielo": (10, 180, 280, (128, 218),
        "Islas rotas sobre el vacio, premio de quien gano alas; las "
        "valquirias cobran peaje en sangre."),
    "07-volcan-infernal": (38, 200, 320, (215, 235),
        "Llanura de ceniza al pie de un volcan despierto; la fortaleza "
        "mira a una arena donde se decide quien manda en el fuego."),
    "08-mazmorra-inframundo": (1, 250, 400, (128, 238),
        "La mazmorra bajo el mundo: criptas de reyes sin nombre y, al "
        "fondo, el pozo donde termina la progresion y empieza el reset."),
}

# slot plantilla -> (nombre Dripus, arquetipo hibrido, rol, lore)
CATALOGO = {
    "Larva": ("Larva de la Pradera Baja", "slime (variante)", "comun",
              "Gusano palido de las praderas del sur; primer bocado del valle."),
    "Spider": ("Araña del Bosque Viejo", "arana_gigante", "comun",
               "Teje entre los pinos del noroeste y cobra en veneno."),
    "Hound": ("Sabueso de las Colinas", "hombre_lobo (cuadrupedo)", "comun",
              "Perro de guerra asilvestrado de las colinas del noreste."),
    "BudgeDragon": ("Dragón Joven de la Ribera", "dragon_joven", "comun",
                    "Cria de dragon que caza en la ribera; aun no vuela lejos."),
    "SkeletonWarrior": ("Guerrero Esqueleto de las Ruinas", "caballero_esqueleto", "comun",
                        "Soldado de la primera guerra que no acepto el descanso."),
    "HellSpider": ("Araña de la Cueva Honda", "arana_gigante (variante oscura)", "comun",
                   "La cueva del oeste es su despensa; entra quien quiere."),
    "PoisonBull": ("Toro del Lago Podrido", "minotauro (cuadrupedo)", "comun",
                   "Bebe del lago sureste y su aliento pudre la hierba."),
    "Gorgon": ("Sibila de Piedra del Valle", "propia (boss)", "boss",
               "Su mirada dejo estatuas en la esquina sureste; la Capital paga por su cabeza."),
    "Yeti": ("Yeti del Valle Blanco", "trol (variante peluda)", "comun",
             "Dueno del valle de entrada; baja cuando huele fogatas."),
    "EliteYeti": ("Yeti de la Guardia de Pinos", "trol (variante elite)", "elite",
                  "Veterano de la manada, con cicatrices de hacha y de invierno."),
    "IceMonster": ("Gólem de Hielo del Lago", "golem_piedra (variante hielo)", "comun",
                   "Bloque del lago congelado que aprendio a caminar."),
    "Assassin": ("Asesino del Paso Blanco", "vampiro (humanoide encapuchado)", "comun",
                 "Cobra peaje en el paso central y no acepta monedas."),
    "Hommerd": ("Bruto de la Ladera", "ogro (variante)", "comun",
                "Masa de musculo y piel de foca que defiende la ladera este."),
    "IceQueen": ("Reina del Velo Blanco", "propia (boss)", "boss",
                 "Soberana de la grieta y la cima; su corte es de hielo y hueso."),
    "Vepar": ("Cantor del Arrecife Hundido", "vampiro (variante acuatica)", "comun",
              "Su canto guia barcos... hacia el arrecife."),
    "LizardWarrior": ("Guerrero Lagarto de las Ruinas", "orco_guerrero (variante escamosa)", "comun",
                      "Infanteria de la ciudad ahogada, aun en formacion."),
    "LizardKing": ("Rey Lagarto de la Plaza Ahogada", "minotauro (variante escamosa)", "elite",
                   "Se sienta en la plaza sumergida como si la ciudad siguiera viva."),
    "Hydra": ("Hidra del Canal Norte", "propia", "elite",
              "Cada cabeza cortada deja dos deudas en el canal."),
    "Tantallos": ("Centinela del Templo Sumergido", "caballero_esqueleto (variante coral)", "comun",
                  "Guardia de coral y bronce del templo del este."),
    "Zaikan": ("Devorador de la Trinchera", "propia", "elite",
               "Lo que vive en la trinchera profunda no sube: espera."),
    "Bahamut": ("Leviatán de la Ciudad Ahogada", "propia (boss)", "boss",
                "La bestia que hundio la ciudad duerme en su plaza norte."),
    "ForestMonster": ("Bestia de la Canopia", "trol (variante musgosa)", "comun",
                      "La selva con patas: musgo, garra y paciencia."),
    "Hunter": ("Cazador de la Ribera Oscura", "orco_guerrero (variante cazador)", "comun",
               "Pone trampas en la ribera y caza a quien las esquiva."),
    "ForestOrc": ("Orco de la Selva Negra", "orco_guerrero", "comun",
                  "Clan de la canopia central; tambores antes que flechas."),
    "DeathTree": ("Arbol de los Ahorcados", "propia", "elite",
                  "En el pantano, las ramas bajan solas a buscar cuellos."),
    "Werewolf": ("Hombre Lobo de las Ruinas del Rio", "hombre_lobo", "comun",
                 "La luna de la selva lo llama por su nombre viejo."),
    "DeathSpirit": ("Espíritu del Templo Verde", "vampiro (variante espectral)", "comun",
                    "Sacerdote del templo norte, muerto y todavia de guardia."),
    "Erohim": ("Padre de la Canopia Negra", "propia (boss)", "boss",
               "El templo de la colina es su cuerpo; la selva, su sotana."),
    "ChainScorpion": ("Escorpión de Cadenas de Ceniza", "escorpion_gigante", "comun",
                      "Arrastra cadenas de los caravaneros que no llegaron."),
    "BeetleMonster": ("Escarabajo de Guerra del Oasis", "propia", "comun",
                      "Caparazon como escudo de asedio alrededor del oasis."),
    "EliteGoblin": ("Goblin Veterano de las Dunas", "goblin (variante elite)", "elite",
                    "Saqueador de dunas con botin de tres caravanas encima."),
    "DeathCow": ("Toro Muerto de las Dunas", "minotauro (variante no-muerta)", "comun",
                 "Reseco y furioso: la duna central es su corral."),
    "Cyclops": ("Cíclope del Canon Rojo", "ogro (variante ciclope)", "elite",
                "Un ojo, un garrote y el canon entero de peaje."),
    "DeathGorgon": ("Sibila Muerta de las Ruinas", "vampiro (variante serpiente)", "elite",
                    "Hermana muerta de la del valle; su mirada ya no petrifica, pudre."),
    "Balrog": ("Señor Ígneo de las Ruinas de Ceniza", "propia (boss)", "boss",
               "Demonio de fuego que tomo las ruinas del norte como trono."),
    "Alquamos": ("Vigia Alado de la Isla Baja", "murcielago_gigante (variante)", "comun",
                 "Primer saludo de las islas: garras antes que palabras."),
    "Valkyrie": ("Valquiria de la Isla Oeste", "humanoide alado (variante sacerdote)", "comun",
                 "Cobra el peaje del cielo en la isla del oeste."),
    "SilverValkyrie": ("Valquiria de Plata", "humanoide alado (variante elite)", "elite",
                       "Armadura de plata viva; la isla este es su ducado."),
    "BeamKnight": ("Caballero del Rayo Celeste", "caballero_esqueleto (variante luminosa)", "comun",
                   "Armadura que bebe luz de tormenta en la isla central."),
    "DeathBeamKnight": ("Caballero del Rayo Muerto", "caballero_esqueleto (variante oscura)", "elite",
                        "El mismo juramento, podrido: isla noroeste."),
    "DarkPhoenix": ("Fénix de la Noche Alta", "propia (boss)", "boss",
                    "Arde en negro sobre el santuario norte; sus crias guardan la isla noreste."),
    "FireGolem": ("Gólem de Fuego de la Llanura", "golem_lava", "comun",
                  "Piedra y brasa caminando la llanura de ceniza."),
    "BurningLavaGiant": ("Gigante de Lava Viva", "golem_lava (escala mayor)", "elite",
                         "Se levanta del rio de lava cuando el suelo tiembla."),
    "HellHound": ("Sabueso del Rio de Lava", "hombre_lobo (variante ignea)", "comun",
                  "Manada de la ladera oeste, con el pelaje en brasas."),
    "Balram": ("Bruto de la Ladera Ígnea", "ogro (variante ignea)", "comun",
               "Defiende la ladera este a garrotazos de basalto."),
    "Soram": ("Duelista de la Arena Ígnea", "caballero_esqueleto (variante duelista)", "comun",
              "Campeon menor de la arena; busca quien lo jubile."),
    "Persona": ("Máscara del Cráter", "propia", "elite",
                "Una mascara sin rostro al borde del crater; mira sin ojos."),
    "Balgass": ("Tirano de la Arena Ígnea", "propia (boss)", "boss",
                "El dueno de la arena y de la ladera: todo el volcan le paga tributo."),
    "SkeletonArcher": ("Arquero Esqueleto de las Salas Bajas", "arquero_esqueleto", "comun",
                       "Dispara desde la oscuridad de las salas bajas."),
    "Ghost": ("Fantasma de la Cripta", "vampiro (variante espectral)", "comun",
              "No recuerda su nombre; recuerda el tuyo si te quedas."),
    "CursedWizard": ("Mago Maldito de la Cripta Este", "sacerdote (variante oscura)", "comun",
                     "Estudio la muerte hasta que la muerte lo aprobo."),
    "EliteSkeleton": ("Esqueleto de la Guardia Elite", "caballero_esqueleto (variante elite)", "elite",
                      "La guardia personal de los reyes sin nombre."),
    "DeathKnight": ("Caballero de la Muerte de la Cámara Sellada", "caballero_esqueleto (variante mayor)", "elite",
                    "Juramento roto, camara sellada, espada despierta."),
    "Shadow": ("Sombra de la Antesala", "vampiro (variante sombra)", "elite",
               "La antesala del pozo se oscurece cuando ella respira."),
    "Kundun": ("Soberano del Pozo Final", "propia (boss final)", "boss",
               "El fin de la progresion: tras el, el reset y otra vuelta mas fuerte."),
}

# NPC nuevos: slug -> [(rol, nombre propio, ancla (x,y) de la aldea)]
NPC_NUEVOS = {
    "02-cumbres-heladas": [("Sacerdotisa de la aldea", "Miren la Sacerdotisa", (129, 224))],
    "03-ciudad-sumergida": [("Herrero del arrecife", "Coral el Herrero", (128, 210)),
                            ("Guardia del arrecife", "Vigía de la Corriente", (128, 210))],
    "04-selva-oscura": [("Guardia de la aldea", "Tomás el Vigía", (48, 128))],
    "05-desierto-ceniza": [("Sacerdotisa del campamento", "Alba la Sacerdotisa", (64, 215)),
                           ("Guardia del campamento", "Risco el Guardia", (64, 215))],
    "06-islas-del-cielo": [("Herrero de la isla baja", "Forja del Viento", (129, 217)),
                           ("Guardia de la isla baja", "Centinela del Borde", (129, 217))],
    "07-volcan-infernal": [("Sacerdotisa de la fortaleza", "Ceniza la Sacerdotisa", (215, 235))],
    "08-mazmorra-inframundo": [("Herrero de la entrada", "Yunque el Herrero", (129, 238)),
                               ("Guardia de la entrada", "Portero del Pozo", (129, 238))],
}
# nombres propios para los NPC ya colocados (rol de diseno -> nombre)
NPC_NOMBRES = {
    "Herrero": "Bram el Herrero", "Mercader": "Sella la Mercader",
    "Sacerdotisa (quests de evolución)": "Sevina de las Pruebas",
    "Guardia de la plaza": "Capitán Aldric", "Entrenador de mascotas": "Runa la Adiestrador",
    "Banquero / baúl": "Baz el del Baúl", "Maestro de gremios": "Maestro Corvin",
    "Marlon (quest 2ª clase)": "Marlon el Errante",
    "Herrero de la aldea": "Pico el Herrero", "Guardia del paso": "Vigía del Paso",
    "Marlon": "Marlon el Errante", "Mercader submarino": "Perla la Mercader",
    "Sacerdotisa del templo": "Ondina la Sacerdotisa",
    "Mercader de la aldea": "Selva la Mercader", "Sacerdotisa": "Hoja la Sacerdotisa",
    "Mercader del campamento": "Duna la Mercader", "Guía del desierto": "Lala la Guía",
    "Sacerdotisa del cielo": "Aire la Sacerdotisa", "Mercader alado": "Pluma el Mercader",
    "Herrero de la fortaleza": "Brasa el Herrero", "Guardia": "Muro el Guardia",
    "Sacerdotisa (entrada)": "Umbral la Sacerdotisa", "Mercader oscuro": "Caron el Mercader",
}
# duplicados de rol entre mapas con nombre propio distinto
NPC_NOMBRES_POR_MAPA = {
    ("04-selva-oscura", "Herrero"): "Raíz el Herrero",
    ("05-desierto-ceniza", "Herrero"): "Arena el Herrero",
    ("02-cumbres-heladas", "Mercader"): "Nieve la Mercader",
    ("07-volcan-infernal", "Mercader"): "Ascua la Mercader",
}

# Correcciones de avisos (frente 3, 20-dic-2026), aplicadas sobre las zonas
# de diseno antes de ubicar zonas nuevas/NPC. Clave: (slug, zona).
# - Entradas pegadas a la llegada (Sumergida/Islas/Mazmorra): centro y
#   rectangulo fuera de la safezone, centro >=26 tiles de la llegada y
#   borde del rect >=6 tiles; sin tiles safezone dentro del rect.
# - Rectangulos parciales (frac caminable <0.65: Ladera este, Pantano,
#   crater y 6 salas de Mazmorra): rectangulo recentrado sobre el nucleo
#   caminable real de la sala/ladera, frac >=0.84, densidad <=2.42.
# Valores buscados sobre el .att servidor final (alcanzable desde llegada,
# separacion entre centros >=34) y verificados por validar_poblacion.py.
CORRECCIONES = {
    # Rect de pradera pegado al portal sur (128,246): recortar borde sur.
    ("01-valle-quests-capital", "Pradera sur (inicio)"):
        {"x": 128, "y": 225, "rect_spawn": [109, 206, 147, 242]},
    ("02-cumbres-heladas", "Ladera este"):
        {"x": 168, "y": 167, "rect_spawn": [148, 147, 188, 187]},
    ("03-ciudad-sumergida", "Arrecife sur"):
        {"x": 173, "y": 226, "rect_spawn": [153, 206, 193, 246]},
    ("04-selva-oscura", "Pantano sureste"):
        {"x": 197, "y": 177, "rect_spawn": [173, 161, 221, 193]},
    # Ojo: (128,246) es el portal a la Capital; el rect va al lobulo
    # suroeste de la isla, sin tocar el portal ni la safezone.
    ("06-islas-del-cielo", "Isla de llegada"):
        {"x": 106, "y": 246, "rect_spawn": [88, 238, 124, 254]},
    ("07-volcan-infernal", "Borde del cráter"):
        {"x": 131, "y": 42, "rect_spawn": [111, 22, 151, 62]},
    # Entrada Mazmorra: sala norte de la entrada, fuera de safezone.
    # Cantidad 19 -> 12 (la sala caminable es chica; 19 = amontonado) y
    # +1 en las otras 7 zonas no-boss de Mazmorra: total mapa intacto.
    ("08-mazmorra-inframundo", "Entrada sur"):
        {"x": 121, "y": 210, "rect_spawn": [106, 202, 136, 217], "cantidad": 12,
         "definicion_clon": "Skeleton Warrior Veterano",
         "nombre_dripus": "Guerrero Esqueleto Veterano del Inframundo"},
    ("08-mazmorra-inframundo", "Salas bajas"):
        {"x": 72, "y": 169, "rect_spawn": [54, 157, 90, 181], "cantidad": 20},
    ("08-mazmorra-inframundo", "Cripta oeste"):
        {"x": 26, "y": 134, "rect_spawn": [8, 124, 44, 144], "cantidad": 18},
    ("08-mazmorra-inframundo", "Cripta este"):
        {"x": 228, "y": 131, "rect_spawn": [212, 119, 244, 143], "cantidad": 18},
    ("08-mazmorra-inframundo", "Salas de élite"):
        {"x": 133, "y": 126, "rect_spawn": [117, 112, 149, 140], "cantidad": 20},
    ("08-mazmorra-inframundo", "Cámara de los Death Knight"):
        {"x": 73, "y": 81, "rect_spawn": [59, 69, 87, 93], "cantidad": 15},
    ("08-mazmorra-inframundo", "Antesala del boss"):
        {"x": 170, "y": 81, "rect_spawn": [156, 69, 184, 93], "cantidad": 15},
    # Entradas con rect solapando safezone (detectado por el validador v3):
    ("02-cumbres-heladas", "Valle de entrada"):
        {"x": 128, "y": 183, "rect_spawn": [109, 164, 147, 202]},
    ("04-selva-oscura", "Claro de la aldea"):
        {"x": 88, "y": 162, "rect_spawn": [69, 143, 107, 181]},
    ("05-desierto-ceniza", "Campamento sur"):
        {"x": 104, "y": 198, "rect_spawn": [86, 180, 122, 216]},
    ("07-volcan-infernal", "Arena de Balgass"):
        {"x": 200, "y": 192, "rect_spawn": [181, 173, 219, 211]},
}
# +1 compensatorio en la zona nueva de Fantasma (Mazmorra), ver arriba.
COMPENSA_NUEVA = {("08-mazmorra-inframundo", "Ghost"): 1}


_SAFE = {}


def caminabilidad(slug):
    """Terreno servidor final (.att integrado, con pasos tallados): es la
    caminabilidad jugable real. La caminabilidad.png de diseno esta
    desconectada en 4 mapas y no sirve para ubicar zonas nuevas."""
    num = MAP_INFO[slug][0]
    raw = open(os.path.join(MAPAS, "integracion", f"terrain_map{num}_server.att"), "rb").read()
    assert len(raw) == 65539, (slug, len(raw))
    att = raw[3:]
    _SAFE[slug] = att
    return [[att[y * 256 + x] in (0, 1) for x in range(256)] for y in range(256)]


def alcanzables(walk, llegada):
    from collections import deque
    seen = [[False] * 256 for _ in range(256)]
    sx, sy = llegada
    dq = deque([(sx, sy)])
    seen[sy][sx] = True
    while dq:
        x, y = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < 256 and 0 <= ny < 256 and walk[ny][nx] and not seen[ny][nx]:
                seen[ny][nx] = True
                dq.append((nx, ny))
    return seen


_INTEGRAL = {}


def frac_caminable(walk, x1, y1, x2, y2):
    key = id(walk)
    if key not in _INTEGRAL:
        ii = [[0] * 257 for _ in range(257)]
        for y in range(256):
            fila = 0
            for x in range(256):
                fila += walk[y][x]
                ii[y + 1][x + 1] = ii[y][x + 1] + fila
        _INTEGRAL[key] = ii
    ii = _INTEGRAL[key]
    x1, y1 = max(x1, 0), max(y1, 0)
    x2, y2 = min(x2, 255), min(y2, 255)
    ok = ii[y2 + 1][x2 + 1] - ii[y1][x2 + 1] - ii[y2 + 1][x1] + ii[y1][x1]
    return ok / ((x2 - x1 + 1) * (y2 - y1 + 1))


def rect(z):
    half = 3 if z["cantidad"] == 1 else max(5, int(z["radio_tiles"] * 0.65))
    return (max(z["x"] - half, 1), max(z["y"] - half, 1),
            min(z["x"] + half, 254), min(z["y"] + half, 254))


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def buscar_zona_nueva(walk, seen, zonas, npc, portales, llegada, slug=None):
    """Centro caminable Y alcanzable desde la llegada, lejos de todo lo
    existente; relaja de a poco. Score con techo para no irse a esquinas."""
    for min_zona, min_npc, min_frac in [(48, 32, 0.80), (42, 28, 0.75),
                                        (38, 26, 0.68), (34, 24, 0.60)]:
        mejor = None
        for y in range(20, 237, 2):
            for x in range(20, 237, 2):
                if not walk[y][x] or not seen[y][x]:
                    continue
                dz = min(dist((x, y), (z["x"], z["y"])) for z in zonas)
                if dz < min_zona:
                    continue
                dn = min([dist((x, y), (n["x"], n["y"])) for n in npc] +
                         [dist((x, y), (p["x"], p["y"])) for p in portales] +
                         [dist((x, y), llegada)])
                if dn < min_npc:
                    continue
                f = frac_caminable(walk, x - 16, y - 16, x + 16, y + 16)
                if f < min_frac:
                    continue
                att = _SAFE.get(slug)
                if att is not None and any(
                        att[yy * 256 + xx] == 1
                        for yy in range(y - 16, y + 17)
                        for xx in range(x - 16, x + 17)):
                    continue  # rect sin tiles safezone
                score = min(dz, 65) + min(dn, 55) + f * 20 - 0.15 * dist((x, y), (128, 128))
                if mejor is None or score > mejor[0]:
                    mejor = (score, x, y, dz, dn, f)
        if mejor:
            return mejor
    raise RuntimeError("sin sitio para zona nueva")


def buscar_npc(walk, seen, ancla, npc, zonas):
    for rmin, rmax in [(7, 16), (6, 20), (5, 26)]:
        mejor = None
        for y in range(max(ancla[1] - rmax, 2), min(ancla[1] + rmax, 253)):
            for x in range(max(ancla[0] - rmax, 2), min(ancla[0] + rmax, 253)):
                if not walk[y][x] or not seen[y][x] or not (rmin <= dist((x, y), ancla) <= rmax):
                    continue
                if any(dist((x, y), (n["x"], n["y"])) < 6 for n in npc):
                    continue
                dz = min(dist((x, y), (z["x"], z["y"])) for z in zonas)
                if dz < 18:
                    continue
                score = dz - dist((x, y), ancla)
                if mejor is None or score > mejor[0]:
                    mejor = (score, x, y, dz)
        if mejor:
            return mejor
    raise RuntimeError(f"sin sitio NPC cerca de {ancla}")


def main():
    salida = {"version": "poblacion-v3-2026-12-20-avisos-corregidos", "mapas": {}}
    for slug, data in spawns.items():
        num, nvmin, nvmax, llegada, lore = MAP_INFO[slug]
        walk = caminabilidad(slug)
        seen = alcanzables(walk, llegada)
        zonas = []
        for z in data["zonas_spawn"]:
            boss = z["cantidad"] == 1
            nz = dict(z)
            nz["cantidad_antes"] = z["cantidad"]
            nz["cantidad"] = 1 if boss else round(z["cantidad"] * 1.2)
            nz["radio_tiles"] = z["radio_tiles"] if boss else min(34, round(z["radio_tiles"] * 1.15))
            nz["nueva"] = False
            nz["boss"] = boss
            correccion = CORRECCIONES.get((slug, z["zona"]))
            if correccion:
                nz.update(correccion)
                nz["correccion_avisos"] = True
            zonas.append(nz)
        npc = []
        for n in data["npc"]:
            nombre = NPC_NOMBRES_POR_MAPA.get((slug, n["npc"]), NPC_NOMBRES.get(n["npc"], n["npc"]))
            npc.append({**n, "nombre_dripus": nombre, "nuevo": False})
        # 2 zonas nuevas: tipos del mismo mapa, nivel medio-bajo y medio-alto
        no_boss = [z for z in zonas if not z["boss"]]
        candidatos = [no_boss[len(no_boss) // 3], no_boss[(2 * len(no_boss)) // 3]]
        for base in candidatos:
            _, x, y, dz, dn, f = buscar_zona_nueva(walk, seen, zonas, npc, data["portales"], llegada, slug)
            tipo = base["monstruo_openmu"]
            nombre_tipo = CATALOGO[tipo][0]
            prefijo = "Nido" if "Araña" in nombre_tipo or "Escorpión" in nombre_tipo else \
                      "Patrulla" if CATALOGO[tipo][2] == "elite" else "Manada errante"
            zonas.append({
                "zona": f"{prefijo} de {nombre_tipo} (zona nueva)",
                "x": x, "y": y, "radio_tiles": 26, "monstruo_openmu": tipo,
                "cantidad": 10 + COMPENSA_NUEVA.get((slug, tipo), 0),
                "cantidad_antes": 0,
                "nivel_sugerido": max(nvmin, min(nvmax, base["nivel_sugerido"])),
                "nueva": True, "boss": False,
                "dist_zona_mas_cercana": round(dz, 1),
                "dist_npc_portal_llegada": round(dn, 1),
                "frac_caminable_rect": round(f, 3),
            })
        zonas.sort(key=lambda z: (z["nivel_sugerido"], z["boss"]))
        for rol, nombre, ancla in NPC_NUEVOS.get(slug, []):
            _, x, y, dz = buscar_npc(walk, seen, ancla, npc, zonas)
            npc.append({"npc": rol, "nombre_dripus": nombre, "x": x, "y": y,
                        "nuevo": True, "dist_zona_mas_cercana": round(dz, 1)})
        for z in zonas:
            nombre, arq, rol, lore_tipo = CATALOGO[z["monstruo_openmu"]]
            z.setdefault("nombre_dripus", nombre)
            z["arquetipo"] = arq
            z["rol"] = rol
            z["lore"] = lore_tipo
            x1, y1, x2, y2 = z.get("rect_spawn") or rect(z)
            z["rect_spawn"] = [x1, y1, x2, y2]
            area = (x2 - x1 + 1) * (y2 - y1 + 1)
            z["densidad_por_100_tiles"] = round(z["cantidad"] / area * 100, 2)
            z["frac_caminable_rect"] = round(frac_caminable(walk, x1, y1, x2, y2), 3)
        salida["mapas"][slug] = {
            "nombre": data["nombre"], "numero_servidor": num,
            "tamano_tiles": [256, 256], "nivel_min": nvmin, "nivel_max": nvmax,
            "llegada_segura": list(llegada), "lore": lore,
            "tiles_caminables": sum(sum(fila) for fila in walk),
            "zonas_spawn": zonas, "npc": npc, "portales": data["portales"],
        }
    with open(os.path.join(ROOT, "poblacion.json"), "w", encoding="utf-8") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    escribir_catalogo(salida)
    escribir_plan(salida)
    total = sum(z["cantidad"] for m in salida["mapas"].values() for z in m["zonas_spawn"])
    tipos = {z["monstruo_openmu"] for m in salida["mapas"].values() for z in m["zonas_spawn"]}
    npc = sum(len(m["npc"]) for m in salida["mapas"].values())
    print(f"mapas=8 tipos={len(tipos)} spawns={total} npc={npc} "
          f"zonas={sum(len(m['zonas_spawn']) for m in salida['mapas'].values())}")


def escribir_catalogo(salida):
    por_tipo = {}
    for slug, m in salida["mapas"].items():
        for z in m["zonas_spawn"]:
            t = por_tipo.setdefault(z["monstruo_openmu"], {
                "slot_openmu": z["monstruo_openmu"], "nombre_dripus": z["nombre_dripus"],
                "arquetipo": z["arquetipo"], "rol": z["rol"], "lore": z["lore"],
                "mapas": set(), "niveles": [], "cantidad_total": 0, "zonas": 0})
            t["mapas"].add(m["nombre"])
            t["niveles"].append(z["nivel_sugerido"])
            t["cantidad_total"] += z["cantidad"]
            t["zonas"] += 1
    filas = sorted(por_tipo.values(), key=lambda t: min(t["niveles"]))
    with open(os.path.join(ROOT, "catalogo-55-tipos.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["slot_openmu", "nombre_dripus", "arquetipo_hibrido", "rol",
                    "mapas", "nivel_min", "nivel_max", "zonas", "cantidad_total", "lore"])
        for t in filas:
            w.writerow([t["slot_openmu"], t["nombre_dripus"], t["arquetipo"], t["rol"],
                        " + ".join(sorted(t["mapas"])), min(t["niveles"]), max(t["niveles"]),
                        t["zonas"], t["cantidad_total"], t["lore"]])


def escribir_plan(salida):
    mapas = salida["mapas"]
    total = sum(z["cantidad"] for m in mapas.values() for z in m["zonas_spawn"])
    antes = sum(z["cantidad_antes"] for m in mapas.values() for z in m["zonas_spawn"])
    npc_total = sum(len(m["npc"]) for m in mapas.values())
    npc_nuevos = sum(1 for m in mapas.values() for n in m["npc"] if n["nuevo"])
    L = []
    L.append("# Población de los 8 mapas — plan v3 (avisos corregidos, 20-dic-2026)\n")
    L.append("Plan aprobado 2026-12-18; v3 corrige los avisos conocidos antes de aplicar. "
             "La aplicación va con `aplicar.sh` (respaldo previo + confirmación explícita, "
             "incluye safezone Sumergida) y validación en cliente serial después; el "
             "resultado aplicado queda en `RESULTADO-FRENTE3.md`.\n")
    L.append("## Resumen\n")
    L.append(f"- 8 mapas 256×256, **55 tipos** usados (los mismos de hoy, con nombre/lore propio), "
             f"**{sum(len(m['zonas_spawn']) for m in mapas.values())} zonas** "
             f"(59 actuales + 16 nuevas, 2 por mapa), **{total} spawns** (antes {antes}), "
             f"**{npc_total} NPC colocados** (27 actuales + {npc_nuevos} nuevos que completan "
             f"herrero/mercader/sacerdotisa/guardia en cada aldea).")
    L.append("- Sin amontonar: cantidad +20% y radio +15% en zonas actuales; zonas nuevas en "
             "tiles caminables lejos de zonas/NPC/portales/llegada (distancias en `poblacion.json`); "
             "densidad máxima por zona en la tabla de cada mapa.")
    L.append("- No se mueve ningún centro ya validado en cliente (conectividad 106/106 de la "
             "integración); las zonas nuevas reutilizan tipos del mismo mapa y nivel parecido "
             "porque los stats son del tipo (`MonsterDefinition`), no de la zona.")
    L.append("- Boss por mapa: 1 por mapa, nivel = techo del mapa; el final (nv 400) cierra la "
             "progresión y habilita el reset (400 → 1, sin límite, ya probado en vivo).")
    L.append("\n## Progresión 1–400 y resets\n")
    L.append("| Mapa | Niveles | Warp desde | Boss (nv) | Spawns | NPC |")
    L.append("|---|---|---|---|---|---|")
    for m in mapas.values():
        boss = [z for z in m["zonas_spawn"] if z["boss"]][0]
        L.append(f"| {m['nombre']} | {m['nivel_min']}–{m['nivel_max']} | {m['nivel_min']} | "
                 f"{boss['nombre_dripus']} ({boss['nivel_sugerido']}) | "
                 f"{sum(z['cantidad'] for z in m['zonas_spawn'])} | {len(m['npc'])} |")
    L.append("\nLos rangos se solapan a propósito (rutas alternativas de leveo); la unión cubre "
             "1–400 sin huecos. Tras el reset (nv 400 → 1, stats a base + 1500 puntos × reset) "
             "la misma ruta se recorre más rápido: no hacen falta zonas post-reset aparte, "
             "el contenido de techo (Mazmorra 325–400 + boss final) es el farmeo de cada vuelta.")
    for slug, m in mapas.items():
        L.append(f"\n## {m['nombre']} · nv {m['nivel_min']}–{m['nivel_max']} · mapa servidor {m['numero_servidor']}\n")
        L.append(f"_{m['lore']}_ Tiles caminables: {m['tiles_caminables']} de 65536.\n")
        L.append("| Zona | Tipo Dripus (slot) | Nivel | Cant. (antes) | Centro | Radio | Dens./100 tiles | Lore |")
        L.append("|---|---|---|---|---|---|---|---|")
        for z in m["zonas_spawn"]:
            marca = " **NUEVA**" if z["nueva"] else (" **BOSS**" if z["boss"] else "")
            L.append(f"| {z['zona']}{marca} | {z['nombre_dripus']} (`{z['monstruo_openmu']}`) | "
                     f"{z['nivel_sugerido']} | {z['cantidad']} ({z['cantidad_antes']}) | "
                     f"({z['x']},{z['y']}) | {z['radio_tiles']} | {z['densidad_por_100_tiles']} | {z['lore']} |")
        L.append("\nNPC: " + "; ".join(
            f"{n['nombre_dripus']} — {n['npc']} ({n['x']},{n['y']})" + (" **NUEVO**" if n["nuevo"] else "")
            for n in m["npc"]) + ".")
    L.append("\n## Densidad y rendimiento estimado\n")
    L.append("Ver `VALIDACION.md` (salida de `validar_poblacion.py`): densidad por zona, "
             "spawns por 1000 tiles caminables por mapa y máximo estimado de monstruos "
             "dentro de un radio de visión de 18 tiles (simulación determinista). "
             "Es estimación offline: el FPS/RAM real se mide en cliente serial con la "
             "zona más densa en pantalla, antes/después; si cae, se baja la densidad de "
             "esa zona, no el número de tipos.")
    L.append("\n## Aplicación (cuando toque, con respaldo)\n")
    L.append("1. `python3 generar_sql.py` regenera `aplicar-poblacion.sql` y `revertir-poblacion.sql` desde `poblacion.json`.")
    L.append("2. `CONFIRMAR_APLICAR=SI ./aplicar.sh` — hace `pg_dump` de `config.\"MonsterSpawnArea\"` "
             "a un archivo con fecha, crea tabla respaldo `MonsterSpawnArea_backup_poblacion_20261218` "
             "dentro de la transacción, verifica que los 8 mapas y los 55 tipos + NPC resuelven, "
             "reemplaza solo los spawns de los 8 mapas y deja conteos de verificación.")
    L.append("3. Reiniciar servidor, validar en cliente serial por mapa (spawns, NPC nuevos, "
             "bosses, rendimiento, conectividad) y recién ahí darlo por poblado.")
    L.append("4. Reversión: `revertir-poblacion.sql` restaura los spawns de los 8 mapas desde la tabla respaldo.")
    L.append("\n## Avisos corregidos en v3 (20-dic-2026)\n")
    L.append("- `SkeletonWarrior` Capital (nv 22) / Mazmorra (nv 255): la zona de entrada de "
             "Mazmorra usa el clon `Skeleton Warrior Veterano` (mismo Number/modelo, stats "
             "escalados nv 75), creado por `aplicar-poblacion.sql`; Capital queda intacto.")
    L.append("- Entradas pegadas a la llegada (Sumergida, Islas, Mazmorra): centros y "
             "rectángulos reubicados fuera de safezone (centro ≥26 tiles de la llegada, "
             "borde del rect ≥6, sin tiles safezone dentro).")
    L.append("- Rectángulos parciales (<0,65 caminable: Ladera este, Pantano sureste, "
             "Borde del cráter y 6 salas de Mazmorra): recentrados sobre el núcleo "
             "caminable real, fracción ≥0,84 en todas las zonas.")
    L.append("- Ciudad Sumergida sin safezone: safezone nueva centro (128,214) r=25 "
             "(1.929 tiles) cubriendo llegada y NPC del arrecife, en cliente y servidor "
             "(`safezone_sumergida.py`).")
    L.append("\n## Pendientes conocidos\n")
    L.append("- Respawn de bosses: este plan no cambia temporizadores; verificar el mecanismo "
             "de respawn de la plantilla antes de prometer cadencia de boss.")
    L.append("- Nombres Dripus de tipos/NPC: este plan los define; escribirlos en BD/cliente "
             "(Designation y textos visibles) es frente de renombrado, no de población.")
    with open(os.path.join(ROOT, "PLAN-POBLACION.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
