#!/usr/bin/env python3
"""Validador independiente del catalogo Dripus sets/kits. Lee JSON+CSV de esta carpeta,
comprueba conteos, duplicados, multicolor por raza, universalidad de kits, Solar Awakening,
regla +9 y ausencia de nombres de terceros. Escribe VALIDACION.md y sale !=0 si algo falla."""
import csv, json, os, sys
from collections import Counter, defaultdict

OUT = os.path.dirname(os.path.abspath(__file__))
cat = json.load(open(os.path.join(OUT, "catalogo-produccion.json"), encoding="utf-8"))
sets, pieces, kits = cat["sets"], cat["set_pieces"], cat["universal_kits"]
weapons, shields, wings = cat["weapons"], cat["shields"], cat["wings"]
jewelry, pets, general = cat["lineage_jewelry"], cat["pets"], cat["general_items"]
checks, fails = [], []
def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    if not ok: fails.append(name)

check("sets = 105", len(sets) == 105, str(len(sets)))
check("piezas de set = 630", len(pieces) == 630, str(len(pieces)))
check("kits universales = 21", len(kits) == 21, str(len(kits)))
check("armas = 105", len(weapons) == 105, str(len(weapons)))
check("escudos = 45", len(shields) == 45, str(len(shields)))
check("alas/capa = 35", len(wings) == 35, str(len(wings)))
check("joyeria estirpe = 14", len(jewelry) == 14, str(len(jewelry)))
check("mascotas = 2", len(pets) == 2, str(len(pets)))
check("generales = 50", len(general) == 50, str(len(general)))
total = len(pieces)+len(weapons)+len(shields)+len(wings)+len(jewelry)+len(pets)+len(general)
check("catalogo base = 881", total == 881, str(total))

by_race = Counter(s["race"] for s in sets)
check("15 sets por personaje (7 razas)", len(by_race) == 7 and set(by_race.values()) == {15}, str(dict(by_race)))
slots = defaultdict(list)
for p in pieces: slots[p["set_id"]].append(p["slot"])
check("6 piezas separadas por set (slots exactos)",
      all(sorted(v) == ["boots","chest","gloves","helm","pants","pauldrons"] for v in slots.values())
      and len(slots) == 105)

all_items = pieces+weapons+shields+wings+jewelry+pets+general
ids = [s["id"] for s in sets]+[i["id"] for i in all_items]+[k["id"] for k in kits]
check("sin ids duplicados", len(ids) == len(set(ids)), f"{len(ids)} ids")
names = [s["name"] for s in sets]
check("sin nombres de set duplicados", len(names) == len(set(names)))
item_names = [i["name"] for i in all_items]
check("sin nombres de item duplicados (base)", len(item_names) == len(set(item_names)),
      str([n for n, c in Counter(item_names).items() if c > 1]))
kit_names = [k["name"] for k in kits]
check("sin nombres de kit duplicados", len(kit_names) == len(set(kit_names)))
features = [s["unique_feature"] for s in sets]
check("rasgo unico distinto en los 105 sets", len(set(features)) == 105)

LEVELS = [1,20,40,60,80,100,120,150,180,220,260,300,340,380,400]
check("niveles 1..400 por raza", all([s["level_required"] for s in sets if s["race"] == r] == LEVELS for r in by_race))
check("stats y requisitos presentes en sets",
      all(s["stats"]["total_defense"] > 0 and s["requirements"]["level"] == s["level_required"]
          and s["lore"] and s["gem"] and len(s["materials"]) >= 2 for s in sets))
check("defensa crece con el tier en cada raza",
      all([s["stats"]["total_defense"] for s in sets if s["race"] == r] ==
          sorted(s["stats"]["total_defense"] for s in sets if s["race"] == r) for r in by_race))

# Multicolor: 3-5 colores distintos por set/kit; ninguna raza monocromo en datos
def colors(x): return [p["color"] for p in x["palette"]]
check("cada set con 3-5 colores distintos",
      all(3 <= len(set(colors(s))) <= 5 for s in sets))
check("cada kit con 3-5 colores distintos",
      all(3 <= len(set(colors(k))) <= 5 for k in kits))
race_colors, race_palettes = {}, {}
for r in by_race:
    race_colors[r] = set(c for s in sets if s["race"] == r for c in colors(s))
    race_palettes[r] = [tuple(sorted(colors(s))) for s in sets if s["race"] == r]
check("ninguna raza monocromo (agregado >= 12 colores)",
      all(len(v) >= 12 for v in race_colors.values()),
      "; ".join(f"{r}={len(v)}" for r, v in sorted(race_colors.items())))
check("paleta no repetida dentro de cada raza (15 distintas)",
      all(len(set(v)) == 15 for v in race_palettes.values()))
check("ningun set pobre (quality_floor)", all(s["quality_floor"] == "rich_heroic_never_poor" for s in sets)
      and all(k["quality_floor"] == "rich_heroic_never_poor" for k in kits))
check("items separados, nunca pegados",
      all(i["separated_item"] and not i["attached_to_body"] for i in all_items))

RACES7 = {"Shadow Knight","Dark Sage","Elf Huntress","Ice Knight","Viking","Orc Brute","Witch"}
check("kits usables por cualquier personaje (7 razas)",
      all(set(k["usable_by"]) == RACES7 and k["universal"] for k in kits))
armor_kits = [k for k in kits if k["kind"] == "universal_armor_kit"]
check("20 kits de armadura x 6 piezas = 120", len(armor_kits) == 20
      and sum(len(k["pieces"]) for k in armor_kits) == 120)
solar = [k for k in kits if k["name"] == "Solar Awakening"]
check("Solar Awakening presente una vez", len(solar) == 1)
if solar:
    s0 = solar[0]
    check("Solar = alas invisibles + aura + circulo, sin armadura",
          s0["invisible_wings"] and not s0["visible_wing_mesh"] and s0["armor_pieces"] == 0
          and s0["single_item"] and s0["slot"] == "wings" and "aura" in s0["aura"]
          and "circle" in s0["ground_circle"])
    check("Solar variantes de color con stats identicos",
          len(s0["color_variants"]) == 4 and all(v["stats_identical"] for v in s0["color_variants"]))

up = cat["upgrade_system"]["levels"]
check("mejora +0..+13 completa", [u["plus"] for u in up] == list(range(14)))
check("brillo de armadura desde +9 (no antes)",
      all(u["glow_from_plus9"] == (u["plus"] >= 9) for u in up)
      and "bright and animated" in up[9]["armor_glow"])
check("excelente 1-6 opciones", cat["upgrade_system"]["excellent"]["options_count"] == "1-6")
check("opciones adicionales con pasos", cat["upgrade_system"]["additional_options"]["steps"] == [4,8,12,16])

blob = json.dumps(cat, ensure_ascii=False).lower()
banned = ["dragon ball","saiyan","goku","vegeta","mu online","webzen","blood castle","devil square",
          "chaos castle","kanturu","lorencia","noria","devias","jewel of bless","jewel of soul"]
found = [b for b in banned if b in blob]
check("sin nombres de terceros (MU/Dragon Ball)", not found, ", ".join(found))

for fname, expected in [("sets.csv",105),("piezas-set.csv",630),
                        ("armas-escudos-alas-joyas-otros.csv",251),("kits-universales.csv",21)]:
    rows = list(csv.DictReader(open(os.path.join(OUT, fname), encoding="utf-8")))
    check(f"CSV {fname} = {expected} filas", len(rows) == expected, str(len(rows)))

lines = ["# Validación del catálogo sets/kits Dripus", "",
         f"Resultado: **{'OK — todos los chequeos pasan' if not fails else 'FALLO: ' + ', '.join(fails)}**",
         f"Chequeos: {len(checks)-len(fails)}/{len(checks)} en verde.", "",
         "| Chequeo | Resultado | Detalle |", "|---|---|---|"]
for name, ok, detail in checks:
    lines.append(f"| {name} | {'OK' if ok else 'FALLO'} | {detail} |")
lines += ["", "Conteos clave: 105 sets · 630 piezas · 21 kits universales (20 armadura + Solar Awakening) · "
          "105 armas · 45 escudos · 35 alas/capa · 14 joyas de estirpe · 2 mascotas · 50 generales · 881 catálogo base.", ""]
open(os.path.join(OUT, "VALIDACION.md"), "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(f"{'OK  ' if ok else 'FAIL'} {name} {detail}" for name, ok, detail in checks))
print(f"\n{len(checks)-len(fails)}/{len(checks)} checks OK")
sys.exit(1 if fails else 0)
