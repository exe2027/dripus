#!/usr/bin/env python3
"""Genera CATALOGO-ITEMS.md y manifest.json de DRIPUS desde items_base.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos_items import CLASES, TIERS, NIVELES_TIER, PIEZAS, EXTRAS

BASE = os.path.expanduser("~/workspace/openmu-test/items")
items = json.load(open(os.path.join(BASE, "scripts", "items_base.json")))

# enlazar modelos 3D: arma t1=base, t3=epico; escudo hielo igual
MODELO_ARMA = {"caballero_oscuro": "espada_caballero_oscuro", "mago_oscuro": "baston_mago_oscuro",
               "elfa": "arco_elfa", "caballero_hielo": "espada_caballero_hielo",
               "vikingo": "hacha_vikingo", "orco": "espada_orco", "bruja": "baston_bruja"}
for it in items:
    for cid, modelo in MODELO_ARMA.items():
        if it["id"] == f"{cid}_arma_t1": it["modelo"] = f"modelos/{modelo}_base.glb"
        if it["id"] == f"{cid}_arma_t3": it["modelo"] = f"modelos/{modelo}_epico.glb"
    if it["id"] == "caballero_hielo_escudo_t1": it["modelo"] = "modelos/escudo_caballero_hielo_base.glb"
    if it["id"] == "caballero_hielo_escudo_t3": it["modelo"] = "modelos/escudo_caballero_hielo_epico.glb"

manifest = {
  "juego": "DRIPUS",
  "descripcion": "Pack de items medieval dark fantasy sobre plantilla OpenMU Season 6. Iconos y modelos base para prototipo; aun no integrados al cliente MuMain.",
  "total_items": len(items),
  "total_iconos": sum(1 for i in items if i["icono"]),
  "total_modelos_glb": len({i["modelo"] for i in items if i["modelo"]}),
  "items": items,
}
json.dump(manifest, open(os.path.join(BASE, "manifest.json"), "w"), ensure_ascii=False, indent=1)

L = []
L.append("# DRIPUS — Catálogo de ítems\n")
L.append("Sistema de ítems de **DRIPUS** (medieval dark fantasy) adaptado sobre la plantilla de "
         "**OpenMU Season 6**: se reutilizan sus grupos de ítems, alas por clase, joyas de mejora, "
         "pociones, mascotas y mezcla del caos, con nombres y visuales propios.\n")
L.append("## Base real inspeccionada en OpenMU\n")
L.append("- Grupos (`src/Persistence/Initialization/Items/ItemGroups.cs`): Swords=0, Axes=1, Scepters=2, "
         "Spears=3, Bows=4, Staff=5, Shields=6, Helm=7, Armor=8, Pants=9, Gloves=10, Boots=11, "
         "Orbs=12, Misc1=13 (mascotas/anillos/pendientes), Misc2=14 (pociones), Scrolls=15.")
L.append("- Definiciones S6 en `VersionSeasonSix/Items/`: Weapons.cs, Armors.cs, Wings.cs, Jewels.cs, "
         "Potions.cs, Pets.cs, Jewelery.cs, Quest.cs, Scrolls.cs, Orbs.cs, AncientSets.cs, SocketSystem.cs, HarmonyOptions.cs.")
L.append("- Alas reales por clase y nivel (Wings.cs): 1er nivel WingsOfElf/Heaven/Satan/Curse; "
         "2º nivel WingsOfSpirits/Soul/Dragon/Darkness/Despair + CapeOfLord/CapeOfFighter; "
         "3er nivel WingOfStorm/Eternal/Illusion/Ruin/Dimension + CapeOfEmperor/CapeOfOverrule; "
         "además alas pequeñas (SmallWings/SmallCape). Nuestro tier Base/Evolución I/Épico mapea a esos 3 niveles.")
L.append("- Mejora de ítems: nivel máximo +15 (Weapons.cs `MaximumItemLevel = 15`) con tablas de daño/defensa por nivel; "
         "joyas Bless/Soul/Life/Chaos/Creation y en S6 Guardian/Harmony (Jewels.cs).")
L.append("- Opciones Excellent, Harmony y sockets ya existen en OpenMU: se heredan sin cambios de reglas.\n")

L.append("## Tiers de progresión (alineados a los 8 mapas)\n")
L.append("| Tier | Niveles / mapas | Qué se consigue |")
L.append("|---|---|---|")
L.append("| Base | 1–120 · Valle de las Quests, Cumbres Heladas | Arma, set completo y alas menores; drops comunes y tienda NPC |")
L.append("| Evolución I | 80–280 · Ciudad Sumergida, Selva Oscura, Desierto de Ceniza, Islas del Cielo | Arma/set reforzados y alas medianas; requiere quest de 1ª evolución |")
L.append("| Épico (Evolución II) | 200–400 · Volcán Infernal, Mazmorra del Inframundo | Arma/set épicos brillantes y alas enormes; requiere quest de 2ª evolución; drops de boss |")
L.append("")
L.append("Regla de evolución: sin alas en la etapa inicial del personaje; las alas Base se equipan tras la "
         "primera quest corta del Valle, las de Evolución I con la quest de clase y las Épicas con la quest final "
         "(equivalente a las quests de clase de MU que OpenMU ya trae). Mejora +0 a +15 con joyas en cualquier tier.\n")

L.append("## Equipo por clase\n")
for c in CLASES:
    L.append(f"### {c['nombre']}  (= {c['openmu']} en OpenMU)\n")
    L.append("| Tier | Arma | Set (casco/pecho/pantalón/guantes/botas) | Alas | Mapeo alas OpenMU |")
    L.append("|---|---|---|---|---|")
    for t in range(3):
        L.append(f"| {TIERS[t]} ({NIVELES_TIER[t]}) | {c['armas'][t]} | {c['sets'][t]} | {c['alas'][t]} | {c['ala_openmu'][t]} |")
    L.append("")
    extra = "Escudo propio en los 3 tiers (Shields=6). " if c["escudo"] else "Sin escudo (arma a dos manos / foco mágico). "
    L.append(extra + "Iconos de arma, alas y las 5 piezas del set en los 3 tiers en `iconos/`; "
             "arma emblemática en 3D (.glb) en tier Base y Épico en `modelos/`.\n")

L.append("## Consumibles, joyas, joyería y especiales\n")
L.append("| Ítem | Tipo | Mapeo OpenMU | Uso en DRIPUS |")
L.append("|---|---|---|---|")
USOS = {
 "pocion_vida_menor": "Restaura vida (mapas 1–2)", "pocion_vida_mayor": "Restaura mucha vida (mapas 5–8)",
 "pocion_mana_menor": "Restaura maná (mapas 1–2)", "pocion_mana_mayor": "Restaura mucho maná (mapas 5–8)",
 "antidoto": "Quita veneno (Selva Oscura)", "elixir_furia": "Buff temporal de daño (BuffItems)",
 "joya_bendicion": "Sube ítem hasta +6 sin riesgo", "joya_alma": "Sube de +7 a +9 con riesgo",
 "joya_vida": "Añade opción adicional", "joya_caos": "Mezcla del caos: crear alas/ítems",
 "joya_creacion": "Mezclas avanzadas", "joya_guardian": "Protege en mejoras altas (S6)",
 "anillo_fuego": "Resistencia/daño de fuego", "anillo_hielo": "Resistencia/daño de hielo",
 "amuleto_luna": "Regeneración de maná", "amuleto_sangre": "Robo de vida",
 "moneda_oro": "Moneda del juego (equivalente a Zen)", "lobo_vikingo": "Mascota del vikingo",
 "cuervo_bruja": "Mascota de la bruja", "caballo_guerra": "Montura (slot DarkHorse)",
 "pergamino_evolucion1": "Quest de 1ª evolución", "pergamino_evolucion2": "Quest de 2ª evolución",
 "fragmento_ala": "Material para crear alas en la mezcla del caos",
 "corazon_boss": "Prueba de boss para quests", "flechas": "Munición de la elfa",
 "escudo_vikingo": "Escudo redondo alternativo del vikingo",
}
for eid, nombre, tipo, grupo, *_ in EXTRAS:
    L.append(f"| {nombre} | {tipo} | {grupo} | {USOS.get(eid, '—')} |")
L.append("")

L.append("## Drops de bosses de los 8 mapas\n")
L.append("| Mapa | Boss | Drop emblemático |")
L.append("|---|---|---|")
for fila in [
 ("1. Valle de las Quests (1–40)", "Gorgon", "Pergamino de la Primera Evolución, Joya de la Bendición"),
 ("2. Cumbres Heladas (40–120)", "Ice Queen", "Anillo de hielo, Fragmento de ala ancestral"),
 ("3. Ciudad Sumergida (80–160)", "Bahamut", "Amuleto de la luna, Joya del Alma"),
 ("4. Selva Oscura (120–200)", "Erohim", "Antídoto mayor, Joya de la Vida"),
 ("5. Desierto de Ceniza (150–250)", "Balrog", "Anillo de fuego, Joya del Caos"),
 ("6. Islas del Cielo (180–280)", "Dark Phoenix", "Fragmento de ala ancestral ×3, Joya de la Creación"),
 ("7. Volcán Infernal (200–320)", "Balgass", "Pergamino de la Segunda Evolución, Joya del Guardián"),
 ("8. Mazmorra del Inframundo (250–400)", "Kundun", "Corazón del jefe caído, pieza épica aleatoria de tu clase"),
]:
    L.append(f"| {fila[0]} | {fila[1]} | {fila[2]} |")
L.append("")
L.append("## Archivos de este pack\n")
L.append(f"- `iconos/` — {manifest['total_iconos']} iconos PNG 256×256 (fondo oscuro, borde dorado; brillo en tier épico).")
L.append("- `hoja-contacto-iconos.png` — armas y alas por clase ×3 tiers + consumibles/joyas/mascotas/quest.")
L.append(f"- `modelos/` — {manifest['total_modelos_glb']} modelos .glb low-poly de armas emblemáticas (Base + Épico brillante).")
L.append("- `previews/` + `hoja-contacto-armas-3d.png` — renders de cada modelo.")
L.append("- `manifest.json` — cada ítem con nombre, clase, tier, tipo, mapeo OpenMU, icono y modelo.")
L.append(f"- Total ítems en catálogo: **{manifest['total_items']}** "
         "(7 clases × (arma+alas+5 piezas de set) × 3 tiers = 147, + 9 escudos de clase, + 26 especiales).")
L.append("")
L.append("> Honestidad: iconos y modelos base para el prototipo de DRIPUS. Todavía no están integrados "
         "al cliente MuMain ni dados de alta como definiciones en el servidor OpenMU; eso va en la fase de integración.")
open(os.path.join(BASE, "CATALOGO-ITEMS.md"), "w").write("\n".join(L) + "\n")
print("items", manifest["total_items"], "iconos", manifest["total_iconos"], "modelos", manifest["total_modelos_glb"])
