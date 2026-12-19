#!/usr/bin/env python3
"""Dripus — generador del catalogo de produccion sets/kits (offline, sin 3D).
Fuente: COORDINACION-PLAN-APROBADO.md, PLAN-SETS-UNICOS.md, PLAN-ITEMS-DRIPUS.md (2026-12-18).
Salida: JSON/CSV maquina + RESUMEN.md en esta misma carpeta.
Reglas: 105 sets unicos por raza (15/personaje, 6 piezas separadas), 21 kits universales
(20 de armadura + Solar Awakening = alas invisibles + aura + circulo), sin assets/nombres
de terceros, ninguno pobre, items separados nunca pegados, brillo de armadura desde +9.
Stats: formula provisional de balance (documentada en RESUMEN.md), no tasas finales.
"""
import csv, json, math, os, re

OUT = os.path.dirname(os.path.abspath(__file__))
LEVELS = [1,20,40,60,80,100,120,150,180,220,260,300,340,380,400]
ZONES = ["Capital","Capital","Highlands/Jungle","Jungle/Desert","Desert/Sunken City",
         "Sunken City","Sky Islands","Volcano","Volcano/Dungeon","Dungeon",
         "Dungeon","Events","Final Boss","Final Quest","Reset/Master"]
PIECES = [("helm","Helm",0.16),("chest","Chestplate",0.30),("pauldrons","Pauldrons",0.14),
          ("gloves","Gloves",0.12),("pants","Pants",0.18),("boots","Boots",0.10)]

# Paleta por roles: 4 pools de 5 colores disjuntos por raza; el indice mapea 15
# combinaciones distintas (p=i%5, s recupera i//5) => ninguna paleta se repite en la raza
# y el agregado usa hasta 20 colores. Identidad = silueta/material/motivo, no un tinte.
def palette(pools, i):
    p, q = i % 5, i // 5
    idx = [(p + q) % 5, (q + 2*p) % 5, (2*q + 3*p + 1) % 5, (3*q + 4*p + 2) % 5]
    roles = ["primary_metal_or_material","secondary_cloth_or_leather","gem_accent","luminous_trim"]
    return [{"role": roles[k], "color": pools[k][idx[k]]} for k in range(4)]

RACES = [
 dict(id="shadow_knight", name="Shadow Knight", stages=[("Shadow Knight",5),("Blade Warden",5),("Blade Sovereign",5)],
   weapon="Blade", shield=True, primary="STR", def_mult=1.15, mag_mult=0.90,
   silhouette="Heavy plate, V-shaped torso, short fauld skirt",
   materials=["blackened steel","red leather","dragon scale","gilded plate"],
   motif="Drop oath, curved dragon horns", gem_pool=["Ruby","Sapphire","Emerald","Amethyst","Topaz"],
   helm="Horned great helm with curved dragon horns", pauldrons="Layered scale pauldrons",
   lore_theme="the oath sworn to the falling Drop",
   wings=["Lesser Dragon Wings","Dragon Wings","Greater Dragon Wings","Sovereign Dragon Wings","Eternal Dragon Wings"],
   pools=[["Obsidian Black","Polished Silver","Antique Bronze","Ivory Steel","Midnight Blue Steel"],
          ["Crimson Cloth","Royal Blue Cloth","Emerald Cloth","Violet Cloth","Teal Cloth"],
          ["Ruby Red","Sapphire Blue","Emerald Green","Amethyst Violet","Topaz Amber"],
          ["Burnished Gold","Pearl White","Copper Trim","Turquoise Enamel","Scarlet Enamel"]],
   sets=[("Oathbound","sworn leather with an oath-drop clasp"),("Iron Vigil","plain watch-plate with riveted seams"),
         ("Crimson March","red march cloth over campaign plate"),("Frontier Warden","patched frontier plate, proudly mended"),
         ("Dragonhide Guard","overlapping dragon scales"),("Bloodsworn","ruby veins running through dark plate"),
         ("Night Bastion","tower-like bastion plate"),("Ruby Vanguard","one great central ruby"),
         ("Sovereign Herald","heraldic banner worked into the chest"),("Crownless King","a broken crown motif"),
         ("Throne of Ash","gilded ash inlaid in the plate"),("Eclipse Guard","half black, half gold split plate"),
         ("Dropfall Sovereign","a giant falling-drop gem"),("Ruby Sovereign","full ruby-and-gold regalia"),
         ("Eternal Oath","ruby aura fittings and maximal horns")]),
 dict(id="dark_sage", name="Dark Sage", stages=[("Dark Sage",5),("Soul Sage",5),("Archmage",5)],
   weapon="Staff", shield=False, primary="ENE", def_mult=0.85, mag_mult=1.20,
   silhouette="Slim, asymmetric, short side panel, pants and boots always visible",
   materials=["dark arcane cloth","obsidian","silver thread","void crystal"],
   motif="Written runes, black feather, watching eye", gem_pool=["Amethyst","Sapphire","Moonstone","Emerald","Ruby"],
   helm="Rigid hood or diadem, never a knight helm", pauldrons="One large, one small asymmetric pauldron",
   lore_theme="reading the Drop as the first sentence of the world",
   wings=["Lesser Black Feather Wings","Black Feather Wings","Greater Black Feather Wings","Sovereign Black Feather Wings","Eternal Black Feather Wings"],
   pools=[["Violet Black Cloth","Silver Grey Cloth","Deep Teal Cloth","Burgundy Cloth","Indigo Cloth"],
          ["Obsidian Trim","Bone White Lining","Copper Thread","Emerald Lining","Crimson Lining"],
          ["Amethyst Violet","Sapphire Blue","Moonstone White","Emerald Green","Ruby Red"],
          ["Silver Runes","Turquoise Glow","Gold Script","Magenta Glow","Cyan Glow"]],
   sets=[("Umbral Scholar","rich scholar cloth with silver clasps"),("Inkbound","ink-dark runes stitched in thread"),
         ("Violet Theorem","violet geometric theorem patterns"),("Soulscript","luminous soul-writing across the chest"),
         ("Gravemind","tomb obsidian and grave silver"),("Black Feather","layered black feathers"),
         ("Void Lexicon","floating page motifs on the chest"),("Soul Harvest","souls held inside the central gem"),
         ("Eighth Wound","eight wound-marks in a ring"),("Starless Sage","starless black with silver depth"),
         ("Archmage Regent","regal silver regalia"),("Eternal Script","eternal runes in continuous script"),
         ("Drop Reader","an eye-drop gem that seems to read"),("Void Archmage","violet void crystal fittings"),
         ("First Sentence","the complete first sentence worked into the armor")]),
 dict(id="elf_huntress", name="Elf Huntress", stages=[("Elf Huntress",5),("Elf Muse",5),("Elf Queen",5)],
   weapon="Bow", shield=False, primary="AGI", def_mult=0.92, mag_mult=1.05,
   silhouette="Light, organic curves, marked waist, no mantle covering the pants",
   materials=["living wood","pale leather","mithril","leaf enamel"],
   motif="Leaf, root, moon, white feather", gem_pool=["Emerald","Moonstone","Sapphire","Amber","Rose Quartz"],
   helm="Branch-and-leaf diadem, ears uncovered", pauldrons="Overlapping leaves, no plate",
   lore_theme="the jungle that prunes and heals in the same gesture",
   wings=["Lesser White Feather Wings","White Feather Wings","Greater White Feather Wings","Sovereign White Feather Wings","Eternal White Feather Wings"],
   pools=[["Forest Green Leather","Turquoise Leather","Autumn Orange Leather","Moon Silver Leather","Coral Leather"],
          ["Pale Bark Cloth","White Linen","Bronze Bark Cloth","Rose Cloth","Sky Blue Cloth"],
          ["Emerald Green","Moonstone White","Sapphire Blue","Amber Gold","Rose Pink"],
          ["Leaf Gold","Pearl White","Copper Leaf","Turquoise Enamel","Scarlet Blossom"]],
   sets=[("Whisperwood","forest leather with leaf tooling"),("Thornpath","thorn guards along arms and legs"),
         ("Moonleaf","moonlit silver-green leaves"),("Museleaf","golden song-leaves"),
         ("Silverroot","silver root filigree"),("Canopy Singer","canopy feathers and song bells"),
         ("White Feather","a great white feather motif"),("Forest Crown","a crown of living branches"),
         ("Elderbloom","ancient blossom enamel"),("Queen's Guard","mithril guard regalia"),
         ("Canopy Queen","canopy-queen leaf regalia"),("Starwood Regent","starwood with star inlay"),
         ("Root of Ages","millennial root carving"),("Moon Queen","full-moon silver regalia"),
         ("Eternal Canopy","the eternal tree worked in mithril and leaf")]),
 dict(id="ice_knight", name="Ice Knight", stages=[("Ice Knight",7),("Frost Duelist",8)],
   weapon="Blade", shield=True, primary="STR", def_mult=1.12, mag_mult=1.00,
   silhouette="Angular, crystalline, spikes rising upward",
   materials=["glacier crystal","pale steel","rime enamel","aurora glass"],
   motif="Glacier, aurora, frost", gem_pool=["Ice Sapphire","Moonstone","Amethyst","Emerald","Topaz"],
   helm="Stalactite crown helm", pauldrons="Asymmetric ice spikes",
   lore_theme="a frozen fragment of the Drop that never melted",
   wings=["Lesser Ice Wings","Ice Wings","Greater Ice Wings","Sovereign Ice Wings","Eternal Ice Wings"],
   pools=[["Glacier Cyan Crystal","Pale Silver Steel","Deep Blue Crystal","White Rime Enamel","Teal Ice Crystal"],
          ["Aurora Violet Cloth","Crimson Duel Cloth","Emerald Frost Cloth","Gold-trimmed Cloth","Black Frost Cloth"],
          ["Ice Sapphire Blue","Moonstone White","Amethyst Violet","Emerald Green","Topaz Amber"],
          ["Aurora Green Glow","Pearl White","Burnished Gold","Turquoise Glow","Scarlet Enamel"]],
   sets=[("Frostbound","frost-tooled rich leather and pale steel"),("Pale Iron","pale iron with frost etching"),
         ("Glacier Scout","light glacier crystal"),("Winter Oath","winter oath knotwork in crystal"),
         ("Rimeguard","thick rime crystal guards"),("Frozen Duel","duelist crystal with a split crest"),
         ("Aurora Knight","aurora light trapped in plate"),("Glacier Duelist","full glacier crystal regalia"),
         ("Absolute Rime","absolute rime, sharp and clear"),("Throne of Ice","throne-crystal facets"),
         ("Winter Sovereign","winter sovereign crystal and silver"),("Shattered Glacier","shattered glacier shards bound in gold"),
         ("Eternal Frost","eternal frost that never dulls"),("Crown of Rime","a rime crown over the helm"),
         ("Absolute Zero","pure crystal at absolute zero")]),
 dict(id="viking", name="Viking", stages=[("Viking",7),("Wolf Emperor",8)],
   weapon="Axe", shield=True, primary="STR", def_mult=1.10, mag_mult=0.88,
   silhouette="Tall and broad-shouldered, layered furs over clan iron",
   materials=["clan iron","rich fur","carved bone","bronze"],
   motif="Wolf, clan knots, war standard", gem_pool=["Amber","Turquoise","Ruby","Emerald","Sapphire"],
   helm="Clan helm with fur crest, beard uncovered, no cow horns", pauldrons="Fur over round riveted plate",
   lore_theme="the clans and the pack that answers one howl",
   wings=["Lesser Fur Cape","Fur Cape","Greater Fur Cape","Sovereign Fur Cape","Eternal Fur Cape"],
   pools=[["Clan Iron Grey","Blackened Iron","Polished Silver Iron","Bronze Iron","Blue Steel Iron"],
          ["Brown Bear Fur","White Wolf Fur","Red Dyed Fur","Green Dyed Fur","Black Fur"],
          ["Amber Gold","Turquoise Stone","Ruby Red","Emerald Green","Sapphire Blue"],
          ["Bronze Rivets","Copper Knots","Gold Clan Rings","Bone White Carving","Scarlet Standard Cloth"]],
   sets=[("Clan Iron","clan iron with knot engraving"),("Fur and Fang","rich fur and fang trophies"),
         ("Northroad","northroad traveler leathers and iron"),("Bloodraid","red raid cloth and scarred iron"),
         ("Iron Wolf","an iron wolf worked into the chest (motif only)"),("Storm Clan","storm-grey iron and lightning knots"),
         ("Night Pack","night-dark fur and pack marks"),("Wolf Emperor","wolf-emperor bronze and fur regalia"),
         ("Emperor's Guard","imperial guard iron and gold"),("Red Banner","a red standard worked into the back plate"),
         ("Throne of Fangs","fang trophies of the throne"),("Winter Wolf","white winter fur and pale iron"),
         ("Clan Sovereign","sovereign of all clans regalia"),("Pack Eternal","the eternal pack in bronze relief"),
         ("Wolf God-Emperor","god-emperor wolf regalia, maximal fur and gold")]),
 dict(id="orc_brute", name="Orc Brute", stages=[("Orc Brute",7),("Fist Tyrant",8)],
   weapon="Jagged Blade", shield=False, primary="STR", def_mult=1.08, mag_mult=0.85,
   silhouette="Brutal and uneven, one arm far more heavily armored",
   materials=["rough-forged iron","carved bone","broken chain","magma glass"],
   motif="Tusks, broken chain, crushing fist", gem_pool=["Magma Garnet","Turquoise","Amber","Emerald","Ruby"],
   helm="Half bone mask, tusks uncovered", pauldrons="One huge bone pauldron, straps on the other",
   lore_theme="the mine and the volcano, and the chain that had to break",
   wings=["Lesser Bone Wings","Bone Wings","Greater Bone Wings","Sovereign Bone Wings","Eternal Bone Wings"],
   pools=[["Rough Iron Grey","Black Iron","Bronze Iron","Green-patinated Iron","Blue Steel Iron"],
          ["Bone White Hide","Red Hide","Violet Hide","Turquoise Hide","Brown Hide"],
          ["Magma Orange Garnet","Turquoise Stone","Amber Gold","Emerald Green","Ruby Red"],
          ["Chain Steel","Copper Bands","Gold Trophy Rings","Scarlet War Paint","Cyan War Paint"]],
   sets=[("Broken Chain","a broken chain worn as a trophy"),("Bonehide","carved bone over rich hide"),
         ("Mine Riot","mine iron and riot trophies"),("Ashfist","ash-black fist plate"),
         ("Iron Tusk","iron tusk guards"),("Volcano Brute","magma glass set in rough iron"),
         ("Chainbreaker","shattered chain links as ornament"),("Fist Tyrant","tyrant fist regalia"),
         ("Bone Throne","throne-bone carving"),("Tyrant Guard","tyrant guard iron and gold"),
         ("Magma Sovereign","regal magma glass and bronze"),("Chain God","divine chain links in gold"),
         ("Eternal Riot","the eternal riot in war paint and iron"),("Crown of Tusks","a crown of great tusks"),
         ("Worldbreaker","worldbreaker plate, maximal bone and magma")]),
 dict(id="witch", name="Witch", stages=[("Witch",5),("Blood Witch",5),("Void Witch",5)],
   weapon="Staff", shield=False, primary="ENE", def_mult=0.87, mag_mult=1.18,
   silhouette="Dark elegance, corset waist, pants and boots always visible, no long robe",
   materials=["velvet","tooled leather","moon silver","onyx"],
   motif="Moon, raven, debt seal", gem_pool=["Onyx","Moonstone","Ruby","Amethyst","Emerald"],
   helm="Lunar hat or crescent diadem, hair uncovered", pauldrons="Fine feathers and slim horns, no plate",
   lore_theme="the debts of the dead, collected with interest",
   wings=["Lesser Raven Wings","Raven Wings","Greater Raven Wings","Sovereign Raven Wings","Eternal Raven Wings"],
   pools=[["Midnight Violet Velvet","Crimson Velvet","Black Velvet","Teal Velvet","Burgundy Velvet"],
          ["Moon Silver Leather","Gold-tooled Leather","White Leather","Turquoise Leather","Rose Leather"],
          ["Onyx Black","Moonstone White","Ruby Red","Amethyst Violet","Emerald Green"],
          ["Silver Crescents","Gold Seals","Pearl White","Turquoise Glow","Scarlet Ribbon"]],
   sets=[("Midnight Debt","midnight velvet with a debt seal"),("Ravenfeather","raven feather layers (motif only)"),
         ("Grave Price","grave silver and price seals"),("Blood Pact","blood-red pact ribbons"),
         ("Crimson Court","crimson court velvet"),("Debt Collector","collector seals and ledger clasps"),
         ("Moonless Witch","moonless black with silver depth"),("Blood Sovereign","blood sovereign velvet and gold"),
         ("Void Court","void court onyx and violet"),("Starless Queen","starless queen regalia"),
         ("Eternal Debt","eternal debt seals in gold"),("Raven Throne","raven throne feather regalia"),
         ("Void Regent","void regent onyx and moon silver"),("Mother of Debts","mother-of-debts seal regalia"),
         ("Final Price","the final price, maximal moon silver and onyx")]),
]

LORE_TEMPLATES = [
 "Forged for {stage} who serve {theme}; its {trait} is the mark every rival learns to read.",
 "Worn by {stage} bound to {theme}; the {trait} declares the wearer's rank before a word is spoken.",
 "Smiths of the Capital made it for {stage} of {theme}; the {trait} is worked by hand, never stamped.",
 "Earned, never bought, by {stage} walking the road of {theme}; its {trait} carries the story.",
 "Regalia of {stage} in the service of {theme}; the {trait} grows richer with every evolution quest.",
]

def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
def stage_of(race, idx):
    acc = 0
    for name, count in race["stages"]:
        if idx < acc + count: return name
        acc += count
    raise ValueError(idx)

def set_defense(level, tier, mult):
    return round((22 + level*1.9 + (tier**1.55)*6) * mult)
def weapon_damage(level, tier, primary):
    base = 8 + level*0.62 + (tier**1.5)*3.2
    if primary in ("ENE",): base *= 1.08
    return round(base*0.82), round(base*1.18)

sets, pieces, weapons, shields, wings = [], [], [], [], []
for race in RACES:
    for i, (sname, trait) in enumerate(race["sets"]):
        tier, level = i+1, LEVELS[i]
        stage = stage_of(race, i)
        pal = palette(race["pools"], i)
        gem = race["gem_pool"][i % 5]
        mats = [race["materials"][i % 4], race["materials"][(i+1) % 4],
                ["fine leather","worked metal","enamel inlay","gem setting","gold filigree"][i % 5]]
        total_def = set_defense(level, tier, race["def_mult"])
        total_mdef = set_defense(level, tier, race["mag_mult"]) // 2
        req_primary = round(20 + level*1.35 + tier*4)
        sid = f"set-{race['id']}-{tier:02d}-{slug(sname)}"
        s = dict(id=sid, name=f"{sname} Set", race=race["name"], race_id=race["id"], tier=tier,
                 level_required=level, stage_required=stage,
                 unique_feature=trait, silhouette=race["silhouette"], motif=race["motif"],
                 helm_style=race["helm"], pauldrons_style=race["pauldrons"],
                 palette=pal, materials=mats, gem=gem,
                 lore=LORE_TEMPLATES[i % 5].format(stage=stage, theme=race["lore_theme"], trait=trait),
                 stats=dict(total_defense=total_def, total_magic_defense=total_mdef,
                            hp_bonus=round(10 + level*0.55 + tier*3),
                            primary_stat_bonus=round(2 + tier*1.6)),
                 requirements=dict(level=level, **{race["primary"]: req_primary},
                                   **({"VIT": round(15+level*0.5)} if race["primary"]!="VIT" else {}),
                                   class_restriction=race["name"], stage=stage),
                 drop_zone=ZONES[i], pieces=[], separated_items=True,
                 quality_floor="rich_heroic_never_poor", recolor_of=None)
        for slot, label, share in PIECES:
            pid = f"{sid}-{slot}"
            s["pieces"].append(pid)
            pieces.append(dict(id=pid, set_id=sid, set_name=s["name"], race=race["name"],
                name=f"{sname} {label}", slot=slot, tier=tier, level_required=level,
                stage_required=stage, palette=pal, materials=mats, gem=gem,
                stats=dict(defense=max(1, round(total_def*share)),
                           magic_defense=max(1, round(total_mdef*share))),
                requirements=s["requirements"], separated_item=True, attached_to_body=False))
        sets.append(s)
        dmin, dmax = weapon_damage(level, tier, race["primary"])
        weapons.append(dict(id=f"weapon-{race['id']}-{tier:02d}-{slug(sname)}",
            name=f"{sname} {race['weapon']}", type=race["weapon"].lower().replace(" ","_"),
            race=race["name"], set_id=sid, tier=tier, level_required=level, stage_required=stage,
            palette=pal, materials=mats, gem=gem,
            stats=dict(damage_min=dmin, damage_max=dmax,
                       attack_speed=round(28 + tier*1.1) if race["primary"]!="ENE" else round(24 + tier),
                       magic_power=round((dmin+dmax)/2*1.15) if race["primary"]=="ENE" else 0),
            requirements=s["requirements"], lore=f"Coordinated weapon of the {sname} Set; same motif and gem, separate item.",
            separated_item=True, attached_to_body=False))
        if race["shield"]:
            shields.append(dict(id=f"shield-{race['id']}-{tier:02d}-{slug(sname)}",
                name=f"{sname} Shield", type="shield", race=race["name"], set_id=sid, tier=tier,
                level_required=level, stage_required=stage, palette=pal, materials=mats, gem=gem,
                stats=dict(defense=round(total_def*0.22), block_rate_percent=min(38, 8+tier*2)),
                requirements=s["requirements"],
                lore=f"Coordinated shield of the {sname} Set; separate item, never fused to the arm.",
                separated_item=True, attached_to_body=False))
    for w, wname in enumerate(race["wings"]):
        wlvl = [80,150,220,320,400][w]
        wings.append(dict(id=f"wings-{race['id']}-{w+1}-{slug(wname)}", name=wname, type="wings_or_cape",
            race=race["name"], tier=w+1, level_required=wlvl,
            stage_required=stage_of(race, min(14, [4,7,9,12,14][w])),
            palette=palette(race["pools"], [4,7,9,12,14][w]),
            materials=[race["materials"][w % 4], "gem setting"], gem=race["gem_pool"][w % 5],
            stats=dict(defense=round(12+wlvl*0.22), damage_increase_percent=6+w*5,
                       damage_absorption_percent=4+w*4),
            requirements=dict(level=wlvl, class_restriction=race["name"],
                              source="crafting/evolution quest"),
            lore="Equipable wings/cape item; never attached to the character by default.",
            separated_item=True, attached_to_body=False))

# Joyeria de estirpe: 2 por raza (anillo + colgante) = 14
jewelry = []
LINEAGE = {"shadow_knight":("Oath Ring","Drop Pendant"),"dark_sage":("First Sentence Ring","Watching Eye Pendant"),
 "elf_huntress":("Canopy Ring","Moonleaf Pendant"),"ice_knight":("Rime Ring","Glacier Pendant"),
 "viking":("Clan Knot Ring","Amber Wolf Pendant"),"orc_brute":("Broken Chain Ring","Tusk Pendant"),
 "witch":("Debt Seal Ring","Crescent Moon Pendant")}
for race in RACES:
    for k, jname in enumerate(LINEAGE[race["id"]]):
        lvl = 60 if k == 0 else 180
        jewelry.append(dict(id=f"jewelry-{race['id']}-{slug(jname)}", name=jname,
            type="ring" if k == 0 else "pendant", race=race["name"], level_required=lvl,
            palette=palette(race["pools"], 2+k*5), materials=["worked metal","gem setting"],
            gem=race["gem_pool"][k], stats=dict(primary_stat_bonus=8+k*10, hp_bonus=40+k*80,
                                                defense=round(4+lvl*0.05)),
            requirements=dict(level=lvl, class_restriction=race["name"]),
            lore=f"Lineage jewel of the {race['name']}; separate equipable item.",
            separated_item=True, attached_to_body=False))

pets = [dict(id="pet-viking-wolf-companion", name="Wolf Companion", type="pet", race="Viking",
             level_required=100, palette=palette(RACES[4]["pools"],7), materials=["fur","clan iron collar"],
             gem="Amber", stats=dict(attack_bonus_percent=5, defense_bonus_percent=5),
             requirements=dict(level=100, class_restriction="Viking"),
             lore="Exclusive Viking pet; separate entity, summoned only when equipped.",
             separated_item=True, attached_to_body=False),
        dict(id="pet-witch-raven-companion", name="Raven Companion", type="pet", race="Witch",
             level_required=100, palette=palette(RACES[6]["pools"],7), materials=["feather","moon silver band"],
             gem="Onyx", stats=dict(magic_bonus_percent=5, defense_bonus_percent=5),
             requirements=dict(level=100, class_restriction="Witch"),
             lore="Exclusive Witch pet; separate entity, summoned only when equipped.",
             separated_item=True, attached_to_body=False)]

# Generales 50: joyeria 8, consumibles 10, joyas mejora 6, materiales 10, quest 6, boss/moneda/municion 6, eventos 4
GENERAL = [
 ("general_jewelry",["Traveler Ring","Traveler Pendant","Guard Ring","Guard Pendant","Scout Ring","Scout Pendant","Merchant Ring","Merchant Pendant"]),
 ("consumable",["Small Healing Draught","Healing Draught","Great Healing Draught","Small Mana Draught","Mana Draught","Great Mana Draught","Antidote Draught","Stamina Draught","Return Scroll","Town Portal Scroll"]),
 ("upgrade_jewel",["Dawn Jewel","Ember Jewel","Eclipse Jewel","Prism Jewel","Radiance Jewel","Binding Jewel"]),
 ("crafting_material",["Drop Shard","Glacier Crystal","Living Wood","Clan Iron Ingot","Bone Carving","Void Ink","Moon Silver Ingot","Magma Glass","Dragon Scale","Raven Feather Bundle"]),
 ("quest_evolution",["Evolution Seal I","Evolution Seal II","Mastery Seal","Reset Token","Oath Tablet","Debt Ledger Page"]),
 ("boss_currency_ammo",["Boss Sigil","Arena Coin","Guild Coin","Arrow Bundle","Great Arrow Bundle","Throwing Knife Bundle"]),
 ("event",["Festival Lantern","Harvest Token","Winter Star","Anniversary Drop"]),
]
general = []
for cat, names in GENERAL:
    for n in names:
        general.append(dict(id=f"general-{slug(n)}", name=n, type=cat, race="Any",
            level_required=1, palette=[{"role":"primary_metal_or_material","color":"Worked Metal"},
              {"role":"secondary_cloth_or_leather","color":"Rich Cloth"},
              {"role":"gem_accent","color":"Drop Turquoise"},{"role":"luminous_trim","color":"Burnished Gold"}],
            materials=["worked material"], gem="Drop Turquoise", stats={},
            requirements=dict(level=1), lore="General catalog item of Dripus.",
            separated_item=True, attached_to_body=False))

# ---- Kits universales: 21 = 20 de armadura + Solar Awakening (alas invisibles) ----
# El plan lista 21 temas de armadura + Solar; la tarea manda 21 INCLUYENDO Solar,
# asi que Emerald Moon queda como tema de reserva fuera del conteo de produccion.
KIT_THEMES = [
 ("Eclipse of the Drop",["Navy Blue","Burnished Gold","Turquoise","Ruby Red"],"eclipsed plate and drop crystal","falling drop over an eclipse","Ruby",120,"season event"),
 ("Ashen Oath",["Polished Silver","Ash Grey","Crimson Red","Royal Blue"],"ash-inlaid silver plate","oath knot in ash","Sapphire",80,"long quest"),
 ("Drop Dragon",["Emerald Green","Antique Bronze","Ruby Red","Obsidian Black"],"dragon scale and bronze","coiled drop dragon","Ruby",180,"world boss"),
 ("Void Ink",["Violet","Turquoise","Polished Silver","Magenta"],"void crystal and inked cloth","ink swirl and watching eye","Amethyst",150,"dungeon boss"),
 ("Dead Library",["Obsidian Black","Parchment Cream","Burnished Gold","Emerald Green"],"tooled leather and gold clasps","closed book and key","Emerald",100,"long quest"),
 ("Eye of the First Sentence",["Royal Blue","Pearl White","Violet","Burnished Gold"],"silver script plate","open eye over a written line","Moonstone",220,"final quest chain"),
 ("Autumn Court",["Autumn Orange","Crimson Red","Forest Green","Antique Bronze"],"leaf enamel and bronze","autumn leaf crown","Amber",60,"season event"),
 ("Coral Moon",["Turquoise","Coral Pink","Polished Silver","Rose Pink"],"coral and moon silver","coral crescent moon","Moonstone",90,"sunken city boss"),
 ("Celestial Root",["Sky Blue","Mithril Silver","Forest Green","Burnished Gold"],"living wood and mithril","root reaching to a star","Emerald",160,"sky islands event"),
 ("Shattered Aurora",["Glacier Cyan","Violet","Aurora Green","Polished Silver"],"aurora glass shards","broken aurora ribbons","Ice Sapphire",200,"winter event"),
 ("Glacier Volcano",["Ice White","Teal","Magma Orange","Obsidian Black"],"glacier crystal and magma glass","ice peak over a magma core","Magma Garnet",240,"volcano boss"),
 ("Sapphire Throne",["Deep Sapphire Blue","Pearl White","Burnished Gold","Cyan"],"sapphire crystal and gold","throne gem in a crown","Sapphire",260,"arena season"),
 ("Storm Pack",["Brown Fur","Storm Grey","Turquoise","Antique Bronze"],"rich fur and storm iron","pack paw in a storm ring","Turquoise",110,"storm event"),
 ("Northern Standard",["Crimson Red","Pearl White","Clan Iron Grey","Royal Blue"],"standard cloth and clan iron","raised northern banner","Amber",70,"guild event"),
 ("Amber Wolf",["Amber Gold","Brown Fur","Forest Green","Burnished Gold"],"amber and carved bone","engraved wolf head (motif only)","Amber",140,"world boss"),
 ("Magma Chain",["Obsidian Black","Magma Orange","Bone White","Burnished Gold"],"magma glass and gold chain","broken magma chain","Magma Garnet",190,"dungeon boss"),
 ("Turquoise Trophy",["Turquoise","Bone White","Ruby Red","Antique Bronze"],"turquoise stone and bone","trophy tusks around a gem","Turquoise",130,"arena season"),
 ("Violet Riot",["Violet","Emerald Green","Rough Iron Grey","Autumn Orange"],"war paint and rough iron","raised fist in a violet ring","Amethyst",85,"riot event"),
 ("Midnight Court",["Midnight Violet","Turquoise","Moon Silver","Rose Pink"],"velvet and moon silver","midnight crescent court seal","Moonstone",170,"season event"),
 ("Crimson Debt",["Obsidian Black","Crimson Red","Burnished Gold","Pearl White"],"velvet and gold seals","debt seal in crimson wax","Ruby",210,"long quest"),
]
kits = []
for i, (name, colors, mats, motif, gem, lvl, source) in enumerate(KIT_THEMES):
    tier = i + 1
    total_def = round((30 + lvl*2.0) * 1.05)
    pal = [{"role": r, "color": c} for r, c in zip(
        ["primary_metal_or_material","secondary_cloth_or_leather","gem_accent","luminous_trim"], colors)]
    kit = dict(id=f"kit-universal-{tier:02d}-{slug(name)}", name=f"{name} Kit", kind="universal_armor_kit",
        universal=True, usable_by=[r["name"] for r in RACES], level_required=lvl, source=source,
        palette=pal, materials=[mats], motif=motif, gem=gem,
        lore=f"A universal thematic kit of Dripus: {motif}. Any character who meets the level can wear it; "
             "the same item passes between characters, adapted only in body fit, never redesigned per race.",
        stats=dict(total_defense=total_def, total_magic_defense=total_def//2,
                   hp_bonus=round(20+lvl*0.6), primary_stat_bonus=round(4+lvl*0.05)),
        requirements=dict(level=lvl, class_restriction="Any"),
        body_fits=[r["name"] for r in RACES], pieces=[], separated_items=True,
        quality_floor="rich_heroic_never_poor",
        coordinated_weapon_forms={r["name"]: f"{name} {r['weapon']}" for r in RACES},
        coordinated_shield_for=["Shadow Knight","Ice Knight","Viking"],
        coordinated_wings=f"{name} Wings (separate item)",
        transformation=dict(full_set="Motif runes light on chest, pauldrons and weapon; central gem activates.",
                            plus9="The armor itself glows animated; energy runs through seams and plates.",
                            plus13_excellent="Maximum material glow, edge sparks, brief trail; excellent keeps its green reading.",
                            unequip="Removing a key piece turns the awakening off; each piece keeps its own +n/options."))
    for slot, label, share in PIECES:
        pid = f"{kit['id']}-{slot}"
        kit["pieces"].append(pid)
        kit.setdefault("piece_defs", []).append(dict(id=pid, name=f"{name} {label}", slot=slot,
            stats=dict(defense=max(1, round(total_def*share))),
            separated_item=True, attached_to_body=False))
    kits.append(kit)

solar = dict(id="kit-universal-21-solar-awakening", name="Solar Awakening", kind="invisible_wings_aura",
    universal=True, usable_by=[r["name"] for r in RACES], level_required=220,
    source="awakening quest chain / season event",
    palette=[{"role":"aura_primary","color":"Solar Blue"},{"role":"aura_secondary","color":"Radiant Gold"},
             {"role":"circle","color":"Turquoise Light"},{"role":"gem_accent","color":"Pearl White"}],
    materials=["dynamic aura (particles/shader)","luminous ground circle","no wing mesh"],
    motif="invisible wings: dynamic blue/gold aura + luminous circle under the feet",
    gem="Solar Pearl",
    lore="An invisible-wings item: no feathers are seen. Equipping it wakes a blue and gold aura "
         "around the body and a luminous circle under the feet, and the hair rises golden. "
         "It combines with any race set or kit; unequipping restores normal hair and removes aura and circle.",
    stats=dict(defense=round(12+220*0.22), damage_increase_percent=21, damage_absorption_percent=16),
    requirements=dict(level=220, class_restriction="Any"),
    slot="wings", armor_pieces=0, pieces=[], single_item=True, invisible_wings=True,
    visible_wing_mesh=False, aura="dynamic blue/gold aura around the body",
    ground_circle="luminous circle under the feet",
    transformation=dict(equip="Hair turns golden and rises in spikes (Viking beard too; Orc keeps green skin "
                              "and tusks with a golden crest; Elf/Witch long golden hair); aura and circle ignite.",
                        unequip="Hair returns to normal; aura and circle disappear.",
                        plus9="Aura and circle glow animated with more intensity; equipped armor keeps its own +9 glow.",
                        plus13_excellent="Maximum aura; excellent keeps its green reading without covering the palette."),
    color_variants=[dict(variant=v, aura_color=c, stats_identical=True) for v, c in
                    [("Blue","Solar Blue"),("Gold","Radiant Gold"),("Violet","Violet"),("Crimson","Crimson Red")]],
    optional_coordinated_armor="An orange/blue/gold thematic armor may exist as a separate kit; it is not this item nor a requirement.",
    separated_items=True, attached_to_body=False, quality_floor="rich_heroic_never_poor")
kits.append(solar)

UPGRADE = dict(
  levels=[dict(plus=n, stat_multiplier=round(1 + n*0.07 + max(0, n-9)**2*0.012, 3),
               jewel=("Dawn Jewel" if n<=6 else "Ember Jewel" if n<=9 else "Eclipse Jewel") if n>0 else None,
               risk_band=("none" if n==0 else "safe/moderate" if n<=6 else "risky" if n<=9 else "high risk"),
               armor_glow=("none, metallic reflection only" if n<=6 else
                           "faint edge glints" if n<=8 else
                           "armor itself bright and animated, light sweeping the plates" if n<=10 else
                           "intense animated glow, colors of the set preserved" if n<=12 else
                           "maximum glow, pieces near-incandescent, set colors preserved"),
               glow_from_plus9=n>=9) for n in range(14)],
  excellent=dict(options_count="1-6", mark="emerald-green runes/aura on model and icon at any +n",
                 armor_options=["defense +10%","damage reflection 5%","max HP +4%","max mana +4%",
                                "damage absorption +4%","HP regeneration +8%"],
                 weapon_options=["damage +2%","critical damage +20%","excellent damage rate +10%",
                                 "attack speed +7","HP recovery on kill","mana recovery on kill"],
                 note="Excellent is a variant of the item; its green reading never covers the set/kit palette."),
  additional_options=dict(jewel="Prism Jewel", steps=[4,8,12,16],
                 effect="damage/defense/HP/mana according to item type, in steps"),
  rules=["+0 to +13 per piece/item, never on the character body.",
         "From +9 the equipped armor itself glows animated; no external aura or ground ring is added by the upgrade.",
         "Glow belongs to the equipped item and disappears on unequip; skin and hair never glow.",
         "Failure risk bands are configurable on the server; final rates are not invented here (balance pending).",
         "Pilot Shadow Knight must prove +0/+6/+9/+13 normal and excellent in the real client before mass production."])

catalog = dict(meta=dict(game="Dripus", date="2026-12-18", status="production catalog, offline; no mass 3D until Shadow Knight pilot is validated",
    sources=["COORDINACION-PLAN-APROBADO.md","PLAN-SETS-UNICOS.md","PLAN-ITEMS-DRIPUS.md"],
    rules=["105 race-unique sets, never recolors; identity from silhouette/material/motif, palette rotates 3-5 colors.",
           "21 universal kits usable by any character, incl. Solar Awakening (invisible wings + aura + circle).",
           "Every equipable is a separate item, only visible when equipped; nothing attached to the body.",
           "No set or kit is poor: rich heroic materials from tier 1.",
           "No third-party assets or names; original Dripus identity.",
           "Production order: Shadow Knight pilot first (15 sets/90 pieces + 15 weapons + 15 shields + 5 wings), user validation, then race by race."],
    counts=dict(sets=len(sets), set_pieces=len(pieces), weapons=len(weapons), shields=len(shields),
                wings=len(wings), lineage_jewelry=len(jewelry), pets=len(pets), general=len(general),
                base_catalog_total=len(pieces)+len(weapons)+len(shields)+len(wings)+len(jewelry)+len(pets)+len(general),
                universal_kits=len(kits),
                universal_armor_kit_pieces=sum(len(k["pieces"]) for k in kits),
                solar_awakening_items=1)),
  sets=sets, set_pieces=pieces, weapons=weapons, shields=shields, wings=wings,
  lineage_jewelry=jewelry, pets=pets, general_items=general, universal_kits=kits, upgrade_system=UPGRADE)

def dump(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
dump("catalogo-produccion.json", catalog)
dump("kits-universales.json", dict(universal_kits=kits, reserve_theme_not_in_count="Emerald Moon (reserve; 21 kits include Solar Awakening)"))
dump("reglas-mejora.json", UPGRADE)

def write_csv(name, rows, fields):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in rows: w.writerow({k: r.get(k, "") for k in fields})

write_csv("sets.csv", [dict(id=s["id"], name=s["name"], race=s["race"], tier=s["tier"],
    level_required=s["level_required"], stage_required=s["stage_required"],
    unique_feature=s["unique_feature"], palette=" | ".join(p["color"] for p in s["palette"]),
    materials=" | ".join(s["materials"]), gem=s["gem"],
    total_defense=s["stats"]["total_defense"], total_magic_defense=s["stats"]["total_magic_defense"],
    hp_bonus=s["stats"]["hp_bonus"], drop_zone=s["drop_zone"], lore=s["lore"]) for s in sets],
    ["id","name","race","tier","level_required","stage_required","unique_feature","palette","materials",
     "gem","total_defense","total_magic_defense","hp_bonus","drop_zone","lore"])
write_csv("piezas-set.csv", [dict(id=p["id"], set_id=p["set_id"], set_name=p["set_name"], race=p["race"],
    name=p["name"], slot=p["slot"], tier=p["tier"], level_required=p["level_required"],
    stage_required=p["stage_required"], palette=" | ".join(x["color"] for x in p["palette"]),
    materials=" | ".join(p["materials"]), gem=p["gem"], defense=p["stats"]["defense"],
    magic_defense=p["stats"]["magic_defense"]) for p in pieces],
    ["id","set_id","set_name","race","name","slot","tier","level_required","stage_required","palette",
     "materials","gem","defense","magic_defense"])
other = weapons+shields+wings+jewelry+pets+general
write_csv("armas-escudos-alas-joyas-otros.csv", [dict(id=o["id"], name=o["name"], type=o["type"],
    race=o["race"], level_required=o["level_required"],
    palette=" | ".join(x["color"] for x in o["palette"]), materials=" | ".join(o["materials"]),
    gem=o["gem"], stats=json.dumps(o["stats"]), lore=o["lore"]) for o in other],
    ["id","name","type","race","level_required","palette","materials","gem","stats","lore"])
write_csv("kits-universales.csv", [dict(id=k["id"], name=k["name"], kind=k["kind"],
    level_required=k["level_required"], usable_by=" | ".join(k["usable_by"]),
    palette=" | ".join(x["color"] for x in k["palette"]), materials=" | ".join(k["materials"]),
    motif=k["motif"], gem=k["gem"], armor_pieces=len(k["pieces"]), source=k["source"],
    lore=k["lore"]) for k in kits],
    ["id","name","kind","level_required","usable_by","palette","materials","motif","gem",
     "armor_pieces","source","lore"])

# RESUMEN.md
c = catalog["meta"]["counts"]
lines = ["# Dripus — Catálogo de producción: sets únicos + kits universales", "",
 "Fecha: 2026-12-18 · Frente offline (sin cliente, sin 3D en masa) · Plan aprobado por el usuario.",
 "Fuentes: `COORDINACION-PLAN-APROBADO.md`, `PLAN-SETS-UNICOS.md`, `PLAN-ITEMS-DRIPUS.md`.", "",
 "## Conteos", "",
 f"- Sets únicos por raza: **{c['sets']}** (7 personajes × 15) · piezas separadas: **{c['set_pieces']}** (6 por set: casco, pecho, hombreras, guantes, pantalón, botas)",
 f"- Armas coordinadas: **{c['weapons']}** · escudos (Shadow/Ice/Viking): **{c['shields']}** · alas/capa: **{c['wings']}** (5 tiers × 7)",
 f"- Joyería de estirpe: **{c['lineage_jewelry']}** · mascotas exclusivas: **{c['pets']}** (lobo Viking, cuervo Witch) · generales: **{c['general']}**",
 f"- **Catálogo base total: {c['base_catalog_total']}** ítems (630+105+45+35+14+2+50)",
 f"- Kits universales: **{c['universal_kits']}** = 20 kits de armadura ({c['universal_armor_kit_pieces']} piezas universales, ×7 calces visuales, no ×7 ítems) + **Solar Awakening** (1 ítem de alas invisibles)",
 "- Nota de conteo: el plan listaba 21 temas de armadura + Solar Awakening; como el encargo manda **21 kits incluyendo Solar**, el tema *Emerald Moon* queda de reserva fuera del conteo de producción.", "",
 "## Archivos", "",
 "- `catalogo-produccion.json` — catálogo completo máquina (sets, piezas, armas, escudos, alas, joyas, mascotas, generales, kits, mejora).",
 "- `sets.csv` (105) · `piezas-set.csv` (630) · `armas-escudos-alas-joyas-otros.csv` (251) · `kits-universales.csv` (21)",
 "- `kits-universales.json` · `reglas-mejora.json` (+0..+13, excelente, opciones, brillo desde +9)",
 "- `generar_catalogo.py` (fuente determinista) · `validar_catalogo.py` → `VALIDACION.md`",
 "- `PILOTO-SHADOW-KNIGHT.md` — orden de fabricación del piloto, antes de cualquier masa 3D.", "",
 "## Reglas que cumple el catálogo", "",
 "- **Sets únicos, no recolores**: cada raza con silueta/material/motivo/casco/hombreras propios; cada set con rasgo único obligatorio (`unique_feature`) y nombre propio en inglés.",
 "- **Multicolor, ninguna raza monocromo**: cada set combina 4 colores (metal/material + tela/cuero + gema + acento luminoso) y la paleta rota sin repetirse dentro de la raza (validado por script).",
 "- **Ninguno pobre**: materiales ricos desde el tier 1 (`quality_floor: rich_heroic_never_poor`); la progresión es ornamentado → épico.",
 "- **Ítems separados, nunca pegados**: `separated_item: true`, `attached_to_body: false` en todo; alas/arma/escudo/mascota solo se ven equipados. Pantalón y botas siempre visibles (sin túnica/manto en Dark Sage/Witch/Elf).",
 "- **Kits universales de verdad**: mismo ítem para las 7 razas (`usable_by` completo), 7 calces de cuerpo sin rediseñar, arma coordinada en el tipo de cada clase, escudo solo para clases con escudo, alas coordinadas como ítem separado.",
 "- **Solar Awakening**: ítem único de slot alas, alas invisibles (sin mesh), aura dinámica azul/dorada + círculo luminoso a los pies, pelo dorado en punta al equipar, 4 variantes de color (Blue/Gold/Violet/Crimson) con stats idénticos, combinable con cualquier set/kit. La armadura naranja/azul coordinada es opcional y aparte, no es el kit.",
 "- **Sin assets ni nombres de terceros** (validado contra lista de términos prohibidos).", "",
 "## Stats y requisitos (fórmula provisional de balance)", "",
 "- Niveles de set: 1, 20, 40, 60, 80, 100, 120, 150, 180, 220, 260, 300, 340, 380, 400. Etapas: clases de 3 etapas = 5 sets/etapa; de 2 etapas = 7 base + 8 evolución.",
 "- Defensa total del set = `(22 + nivel×1.9 + tier^1.55×6) × mult. de raza` (Shadow 1.15, Ice 1.12, Viking 1.10, Orc 1.08, Elf 0.92, Witch 0.87, Sage 0.85); defensa mágica inversa para lanzadores. Reparto por pieza: pecho 30%, pantalón 18%, casco 16%, hombreras 14%, guantes 12%, botas 10%.",
 "- Requisito principal: STR (Shadow/Ice/Viking/Orc), AGI (Elf), ENE (Sage/Witch) = `20 + nivel×1.35 + tier×4`, más VIT y nivel/etapa. Armas, escudos, alas (80/150/220/320/400) y joyas con la misma curva; detalle por ítem en el JSON.",
 "- Son números de producción para fabricar y probar el piloto; el balance fino y las tasas de fallo se cierran con datos del cliente, no se inventan aquí.", "",
 "## Mejora +0..+13, excelente y opciones", "",
 "- Multiplicador de stats por +n y joya por tramo (Dawn +1..+6, Ember +7..+9, Eclipse +10..+13), riesgo seguro/moderado → riesgo → riesgo alto (configurable en servidor).",
 "- **Brillo desde +9**: la armadura misma queda brillante y animada (luz recorriendo placas, colores del set conservados); +7/+8 solo destello de bordes; +13 máximo. Sin aura externa ni anillo en el suelo por la mejora; al desequipar desaparece.",
 "- **Excelente**: 1-6 opciones, runas/aura verde esmeralda en modelo e icono en cualquier +n, sin tapar la paleta. **Opciones adicionales**: Prism Jewel, pasos 4/8/12/16 según tipo de ítem.",
 "- Tabla completa en `reglas-mejora.json`.", "",
 "## Sets por raza (nombre · nivel · rasgo único)", ""]
for race in RACES:
    lines.append(f"### {race['name']} — {race['silhouette']}; motivo: {race['motif']}")
    for s in [x for x in sets if x["race_id"] == race["id"]]:
        pal = ", ".join(p["color"] for p in s["palette"])
        lines.append(f"{s['tier']}. **{s['name']}** (nv {s['level_required']}, {s['stage_required']}) — {s['unique_feature']}; paleta: {pal}; gema: {s['gem']}; def {s['stats']['total_defense']}.")
    lines.append("")
lines += ["## Kits universales (cualquier personaje)", ""]
for k in kits:
    pal = ", ".join(p["color"] for p in k["palette"])
    lines.append(f"- **{k['name']}** (nv {k['level_required']}, {k['kind']}, {len(k['pieces'])} piezas de armadura) — {k['motif']}; paleta: {pal}; gema: {k['gem']}; fuente: {k['source']}.")
lines += ["", "## Orden de producción", "",
 "1. **Piloto Shadow Knight primero** (ver `PILOTO-SHADOW-KNIGHT.md`): 15 sets/90 piezas + 15 armas + 15 escudos + 5 alas, iconos, datos servidor, +0/+6/+9/+13 normal y excelente en cliente real, equipar/desequipar pieza a pieza.",
 "2. Validación del usuario contra mockup. Sin su sí, no se replica masa 3D.",
 "3. Réplica clase por clase contra su hoja aprobada; kits solo con hoja del mismo kit en los 7 personajes aprobada.",
 "4. Solar Awakening se prueba equipado en cliente (aura + círculo + pelo dorado) combinable con sets de raza.", ""]
with open(os.path.join(OUT, "RESUMEN.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

# PILOTO
sk = [s for s in sets if s["race_id"] == "shadow_knight"]
pl = ["# Piloto Shadow Knight — orden de fabricación (antes de masa 3D)", "",
 "Alcance piloto: 15 sets (90 piezas separadas) + 15 armas + 15 escudos + 5 alas/capa = 125 ítems,",
 "con iconos, datos de servidor y prueba en cliente real (un cliente a la vez, con lock).",
 "Sin validación del usuario del piloto no se replica ninguna otra raza ni kit en 3D.", "",
 "## Sets del piloto", ""]
for s in sk:
    pal = ", ".join(p["color"] for p in s["palette"])
    pl.append(f"{s['tier']}. **{s['name']}** (nv {s['level_required']}, {s['stage_required']}) — {s['unique_feature']}; paleta: {pal}; gema: {s['gem']}; def total {s['stats']['total_defense']}; piezas: {', '.join(s['pieces'])}")
pl += ["", "## Pruebas obligatorias en cliente", "",
 "- Equipar/desequipar pieza a pieza: cada pieza se ve sola y en conjunto; sin alas/arma/escudo/set/mascota pegados ni por defecto.",
 "- +0/+6/+9/+13 normal y excelente: desde +9 la armadura misma brilla animada; excelente se lee verde en cualquier +n.",
 "- Casco sin tapar rostro; pantalón y botas visibles; icono = silueta/paleta del modelo, legible a tamaño HUD.",
 "- Video entrar → seleccionar → caminar con set visible, fotogramas validados antes de mostrar.",
 "- Comparación contra mockup aprobado de la raza; defectos se arreglan antes de entregar.", ""]
with open(os.path.join(OUT, "PILOTO-SHADOW-KNIGHT.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(pl))

print(json.dumps(c, indent=1))
