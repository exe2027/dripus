# Dripus — Catálogo de producción: sets únicos + kits universales

Fecha: 2026-12-18 · Frente offline (sin cliente, sin 3D en masa) · Plan aprobado por el usuario.
Fuentes: `COORDINACION-PLAN-APROBADO.md`, `PLAN-SETS-UNICOS.md`, `PLAN-ITEMS-DRIPUS.md`.

## Conteos

- Sets únicos por raza: **105** (7 personajes × 15) · piezas separadas: **630** (6 por set: casco, pecho, hombreras, guantes, pantalón, botas)
- Armas coordinadas: **105** · escudos (Shadow/Ice/Viking): **45** · alas/capa: **35** (5 tiers × 7)
- Joyería de estirpe: **14** · mascotas exclusivas: **2** (lobo Viking, cuervo Witch) · generales: **50**
- **Catálogo base total: 881** ítems (630+105+45+35+14+2+50)
- Kits universales: **21** = 20 kits de armadura (120 piezas universales, ×7 calces visuales, no ×7 ítems) + **Solar Awakening** (1 ítem de alas invisibles)
- Nota de conteo: el plan listaba 21 temas de armadura + Solar Awakening; como el encargo manda **21 kits incluyendo Solar**, el tema *Emerald Moon* queda de reserva fuera del conteo de producción.

## Archivos

- `catalogo-produccion.json` — catálogo completo máquina (sets, piezas, armas, escudos, alas, joyas, mascotas, generales, kits, mejora).
- `sets.csv` (105) · `piezas-set.csv` (630) · `armas-escudos-alas-joyas-otros.csv` (251) · `kits-universales.csv` (21)
- `kits-universales.json` · `reglas-mejora.json` (+0..+13, excelente, opciones, brillo desde +9)
- `generar_catalogo.py` (fuente determinista) · `validar_catalogo.py` → `VALIDACION.md`
- `PILOTO-SHADOW-KNIGHT.md` — orden de fabricación del piloto, antes de cualquier masa 3D.

## Reglas que cumple el catálogo

- **Sets únicos, no recolores**: cada raza con silueta/material/motivo/casco/hombreras propios; cada set con rasgo único obligatorio (`unique_feature`) y nombre propio en inglés.
- **Multicolor, ninguna raza monocromo**: cada set combina 4 colores (metal/material + tela/cuero + gema + acento luminoso) y la paleta rota sin repetirse dentro de la raza (validado por script).
- **Ninguno pobre**: materiales ricos desde el tier 1 (`quality_floor: rich_heroic_never_poor`); la progresión es ornamentado → épico.
- **Ítems separados, nunca pegados**: `separated_item: true`, `attached_to_body: false` en todo; alas/arma/escudo/mascota solo se ven equipados. Pantalón y botas siempre visibles (sin túnica/manto en Dark Sage/Witch/Elf).
- **Kits universales de verdad**: mismo ítem para las 7 razas (`usable_by` completo), 7 calces de cuerpo sin rediseñar, arma coordinada en el tipo de cada clase, escudo solo para clases con escudo, alas coordinadas como ítem separado.
- **Solar Awakening**: ítem único de slot alas, alas invisibles (sin mesh), aura dinámica azul/dorada + círculo luminoso a los pies, pelo dorado en punta al equipar, 4 variantes de color (Blue/Gold/Violet/Crimson) con stats idénticos, combinable con cualquier set/kit. La armadura naranja/azul coordinada es opcional y aparte, no es el kit.
- **Sin assets ni nombres de terceros** (validado contra lista de términos prohibidos).

## Stats y requisitos (fórmula provisional de balance)

- Niveles de set: 1, 20, 40, 60, 80, 100, 120, 150, 180, 220, 260, 300, 340, 380, 400. Etapas: clases de 3 etapas = 5 sets/etapa; de 2 etapas = 7 base + 8 evolución.
- Defensa total del set = `(22 + nivel×1.9 + tier^1.55×6) × mult. de raza` (Shadow 1.15, Ice 1.12, Viking 1.10, Orc 1.08, Elf 0.92, Witch 0.87, Sage 0.85); defensa mágica inversa para lanzadores. Reparto por pieza: pecho 30%, pantalón 18%, casco 16%, hombreras 14%, guantes 12%, botas 10%.
- Requisito principal: STR (Shadow/Ice/Viking/Orc), AGI (Elf), ENE (Sage/Witch) = `20 + nivel×1.35 + tier×4`, más VIT y nivel/etapa. Armas, escudos, alas (80/150/220/320/400) y joyas con la misma curva; detalle por ítem en el JSON.
- Son números de producción para fabricar y probar el piloto; el balance fino y las tasas de fallo se cierran con datos del cliente, no se inventan aquí.

## Mejora +0..+13, excelente y opciones

- Multiplicador de stats por +n y joya por tramo (Dawn +1..+6, Ember +7..+9, Eclipse +10..+13), riesgo seguro/moderado → riesgo → riesgo alto (configurable en servidor).
- **Brillo desde +9**: la armadura misma queda brillante y animada (luz recorriendo placas, colores del set conservados); +7/+8 solo destello de bordes; +13 máximo. Sin aura externa ni anillo en el suelo por la mejora; al desequipar desaparece.
- **Excelente**: 1-6 opciones, runas/aura verde esmeralda en modelo e icono en cualquier +n, sin tapar la paleta. **Opciones adicionales**: Prism Jewel, pasos 4/8/12/16 según tipo de ítem.
- Tabla completa en `reglas-mejora.json`.

## Sets por raza (nombre · nivel · rasgo único)

### Shadow Knight — Heavy plate, V-shaped torso, short fauld skirt; motivo: Drop oath, curved dragon horns
1. **Oathbound Set** (nv 1, Shadow Knight) — sworn leather with an oath-drop clasp; paleta: Obsidian Black, Crimson Cloth, Sapphire Blue, Copper Trim; gema: Ruby; def 34.
2. **Iron Vigil Set** (nv 20, Shadow Knight) — plain watch-plate with riveted seams; paleta: Polished Silver, Emerald Cloth, Topaz Amber, Pearl White; gema: Sapphire; def 89.
3. **Crimson March Set** (nv 40, Shadow Knight) — red march cloth over campaign plate; paleta: Antique Bronze, Teal Cloth, Emerald Green, Burnished Gold; gema: Emerald; def 151.
4. **Frontier Warden Set** (nv 60, Shadow Knight) — patched frontier plate, proudly mended; paleta: Ivory Steel, Royal Blue Cloth, Ruby Red, Scarlet Enamel; gema: Amethyst; def 216.
5. **Dragonhide Guard Set** (nv 80, Shadow Knight) — overlapping dragon scales; paleta: Midnight Blue Steel, Violet Cloth, Amethyst Violet, Turquoise Enamel; gema: Topaz; def 284.
6. **Bloodsworn Set** (nv 100, Blade Warden) — ruby veins running through dark plate; paleta: Polished Silver, Royal Blue Cloth, Amethyst Violet, Burnished Gold; gema: Ruby; def 355.
7. **Night Bastion Set** (nv 120, Blade Warden) — tower-like bastion plate; paleta: Antique Bronze, Violet Cloth, Sapphire Blue, Scarlet Enamel; gema: Sapphire; def 428.
8. **Ruby Vanguard Set** (nv 150, Blade Warden) — one great central ruby; paleta: Ivory Steel, Crimson Cloth, Topaz Amber, Turquoise Enamel; gema: Emerald; def 526.
9. **Sovereign Herald Set** (nv 180, Blade Warden) — heraldic banner worked into the chest; paleta: Midnight Blue Steel, Emerald Cloth, Emerald Green, Copper Trim; gema: Amethyst; def 627.
10. **Crownless King Set** (nv 220, Blade Warden) — a broken crown motif; paleta: Obsidian Black, Teal Cloth, Ruby Red, Pearl White; gema: Topaz; def 751.
11. **Throne of Ash Set** (nv 260, Blade Sovereign) — gilded ash inlaid in the plate; paleta: Antique Bronze, Emerald Cloth, Ruby Red, Turquoise Enamel; gema: Ruby; def 877.
12. **Eclipse Guard Set** (nv 300, Blade Sovereign) — half black, half gold split plate; paleta: Ivory Steel, Teal Cloth, Amethyst Violet, Copper Trim; gema: Sapphire; def 1006.
13. **Dropfall Sovereign Set** (nv 340, Blade Sovereign) — a giant falling-drop gem; paleta: Midnight Blue Steel, Royal Blue Cloth, Sapphire Blue, Pearl White; gema: Emerald; def 1136.
14. **Ruby Sovereign Set** (nv 380, Blade Sovereign) — full ruby-and-gold regalia; paleta: Obsidian Black, Violet Cloth, Topaz Amber, Burnished Gold; gema: Amethyst; def 1268.
15. **Eternal Oath Set** (nv 400, Blade Sovereign) — ruby aura fittings and maximal horns; paleta: Polished Silver, Crimson Cloth, Emerald Green, Scarlet Enamel; gema: Topaz; def 1358.

### Dark Sage — Slim, asymmetric, short side panel, pants and boots always visible; motivo: Written runes, black feather, watching eye
1. **Umbral Scholar Set** (nv 1, Dark Sage) — rich scholar cloth with silver clasps; paleta: Violet Black Cloth, Obsidian Trim, Sapphire Blue, Gold Script; gema: Amethyst; def 25.
2. **Inkbound Set** (nv 20, Dark Sage) — ink-dark runes stitched in thread; paleta: Silver Grey Cloth, Copper Thread, Ruby Red, Turquoise Glow; gema: Sapphire; def 66.
3. **Violet Theorem Set** (nv 40, Dark Sage) — violet geometric theorem patterns; paleta: Deep Teal Cloth, Crimson Lining, Moonstone White, Silver Runes; gema: Moonstone; def 111.
4. **Soulscript Set** (nv 60, Dark Sage) — luminous soul-writing across the chest; paleta: Burgundy Cloth, Bone White Lining, Amethyst Violet, Cyan Glow; gema: Emerald; def 159.
5. **Gravemind Set** (nv 80, Dark Sage) — tomb obsidian and grave silver; paleta: Indigo Cloth, Emerald Lining, Emerald Green, Magenta Glow; gema: Ruby; def 210.
6. **Black Feather Set** (nv 100, Soul Sage) — layered black feathers; paleta: Silver Grey Cloth, Bone White Lining, Emerald Green, Silver Runes; gema: Amethyst; def 262.
7. **Void Lexicon Set** (nv 120, Soul Sage) — floating page motifs on the chest; paleta: Deep Teal Cloth, Emerald Lining, Sapphire Blue, Cyan Glow; gema: Sapphire; def 317.
8. **Soul Harvest Set** (nv 150, Soul Sage) — souls held inside the central gem; paleta: Burgundy Cloth, Obsidian Trim, Ruby Red, Magenta Glow; gema: Moonstone; def 389.
9. **Eighth Wound Set** (nv 180, Soul Sage) — eight wound-marks in a ring; paleta: Indigo Cloth, Copper Thread, Moonstone White, Gold Script; gema: Emerald; def 463.
10. **Starless Sage Set** (nv 220, Soul Sage) — starless black with silver depth; paleta: Violet Black Cloth, Crimson Lining, Amethyst Violet, Turquoise Glow; gema: Ruby; def 555.
11. **Archmage Regent Set** (nv 260, Archmage) — regal silver regalia; paleta: Deep Teal Cloth, Copper Thread, Amethyst Violet, Magenta Glow; gema: Amethyst; def 648.
12. **Eternal Script Set** (nv 300, Archmage) — eternal runes in continuous script; paleta: Burgundy Cloth, Crimson Lining, Emerald Green, Gold Script; gema: Sapphire; def 743.
13. **Drop Reader Set** (nv 340, Archmage) — an eye-drop gem that seems to read; paleta: Indigo Cloth, Bone White Lining, Sapphire Blue, Turquoise Glow; gema: Moonstone; def 840.
14. **Void Archmage Set** (nv 380, Archmage) — violet void crystal fittings; paleta: Violet Black Cloth, Emerald Lining, Ruby Red, Silver Runes; gema: Emerald; def 937.
15. **First Sentence Set** (nv 400, Archmage) — the complete first sentence worked into the armor; paleta: Silver Grey Cloth, Obsidian Trim, Moonstone White, Cyan Glow; gema: Ruby; def 1004.

### Elf Huntress — Light, organic curves, marked waist, no mantle covering the pants; motivo: Leaf, root, moon, white feather
1. **Whisperwood Set** (nv 1, Elf Huntress) — forest leather with leaf tooling; paleta: Forest Green Leather, Pale Bark Cloth, Moonstone White, Copper Leaf; gema: Emerald; def 28.
2. **Thornpath Set** (nv 20, Elf Huntress) — thorn guards along arms and legs; paleta: Turquoise Leather, Bronze Bark Cloth, Rose Pink, Pearl White; gema: Moonstone; def 71.
3. **Moonleaf Set** (nv 40, Elf Huntress) — moonlit silver-green leaves; paleta: Autumn Orange Leather, Sky Blue Cloth, Sapphire Blue, Leaf Gold; gema: Sapphire; def 120.
4. **Museleaf Set** (nv 60, Elf Huntress) — golden song-leaves; paleta: Moon Silver Leather, White Linen, Emerald Green, Scarlet Blossom; gema: Amber; def 172.
5. **Silverroot Set** (nv 80, Elf Huntress) — silver root filigree; paleta: Coral Leather, Rose Cloth, Amber Gold, Turquoise Enamel; gema: Rose Quartz; def 227.
6. **Canopy Singer Set** (nv 100, Elf Muse) — canopy feathers and song bells; paleta: Turquoise Leather, White Linen, Amber Gold, Leaf Gold; gema: Emerald; def 284.
7. **White Feather Set** (nv 120, Elf Muse) — a great white feather motif; paleta: Autumn Orange Leather, Rose Cloth, Moonstone White, Scarlet Blossom; gema: Moonstone; def 343.
8. **Forest Crown Set** (nv 150, Elf Muse) — a crown of living branches; paleta: Moon Silver Leather, Pale Bark Cloth, Rose Pink, Turquoise Enamel; gema: Sapphire; def 421.
9. **Elderbloom Set** (nv 180, Elf Muse) — ancient blossom enamel; paleta: Coral Leather, Bronze Bark Cloth, Sapphire Blue, Copper Leaf; gema: Amber; def 501.
10. **Queen's Guard Set** (nv 220, Elf Muse) — mithril guard regalia; paleta: Forest Green Leather, Sky Blue Cloth, Emerald Green, Pearl White; gema: Rose Quartz; def 601.
11. **Canopy Queen Set** (nv 260, Elf Queen) — canopy-queen leaf regalia; paleta: Autumn Orange Leather, Bronze Bark Cloth, Emerald Green, Turquoise Enamel; gema: Emerald; def 702.
12. **Starwood Regent Set** (nv 300, Elf Queen) — starwood with star inlay; paleta: Moon Silver Leather, Sky Blue Cloth, Amber Gold, Copper Leaf; gema: Moonstone; def 804.
13. **Root of Ages Set** (nv 340, Elf Queen) — millennial root carving; paleta: Coral Leather, White Linen, Moonstone White, Pearl White; gema: Sapphire; def 909.
14. **Moon Queen Set** (nv 380, Elf Queen) — full-moon silver regalia; paleta: Forest Green Leather, Rose Cloth, Rose Pink, Leaf Gold; gema: Amber; def 1014.
15. **Eternal Canopy Set** (nv 400, Elf Queen) — the eternal tree worked in mithril and leaf; paleta: Turquoise Leather, Pale Bark Cloth, Sapphire Blue, Scarlet Blossom; gema: Rose Quartz; def 1087.

### Ice Knight — Angular, crystalline, spikes rising upward; motivo: Glacier, aurora, frost
1. **Frostbound Set** (nv 1, Ice Knight) — frost-tooled rich leather and pale steel; paleta: Glacier Cyan Crystal, Aurora Violet Cloth, Moonstone White, Burnished Gold; gema: Ice Sapphire; def 33.
2. **Pale Iron Set** (nv 20, Ice Knight) — pale iron with frost etching; paleta: Pale Silver Steel, Emerald Frost Cloth, Topaz Amber, Pearl White; gema: Moonstone; def 87.
3. **Glacier Scout Set** (nv 40, Ice Knight) — light glacier crystal; paleta: Deep Blue Crystal, Black Frost Cloth, Amethyst Violet, Aurora Green Glow; gema: Amethyst; def 147.
4. **Winter Oath Set** (nv 60, Ice Knight) — winter oath knotwork in crystal; paleta: White Rime Enamel, Crimson Duel Cloth, Ice Sapphire Blue, Scarlet Enamel; gema: Emerald; def 210.
5. **Rimeguard Set** (nv 80, Ice Knight) — thick rime crystal guards; paleta: Teal Ice Crystal, Gold-trimmed Cloth, Emerald Green, Turquoise Glow; gema: Topaz; def 276.
6. **Frozen Duel Set** (nv 100, Ice Knight) — duelist crystal with a split crest; paleta: Pale Silver Steel, Crimson Duel Cloth, Emerald Green, Aurora Green Glow; gema: Ice Sapphire; def 345.
7. **Aurora Knight Set** (nv 120, Ice Knight) — aurora light trapped in plate; paleta: Deep Blue Crystal, Gold-trimmed Cloth, Moonstone White, Scarlet Enamel; gema: Moonstone; def 417.
8. **Glacier Duelist Set** (nv 150, Frost Duelist) — full glacier crystal regalia; paleta: White Rime Enamel, Aurora Violet Cloth, Topaz Amber, Turquoise Glow; gema: Amethyst; def 513.
9. **Absolute Rime Set** (nv 180, Frost Duelist) — absolute rime, sharp and clear; paleta: Teal Ice Crystal, Emerald Frost Cloth, Amethyst Violet, Burnished Gold; gema: Emerald; def 610.
10. **Throne of Ice Set** (nv 220, Frost Duelist) — throne-crystal facets; paleta: Glacier Cyan Crystal, Black Frost Cloth, Ice Sapphire Blue, Pearl White; gema: Topaz; def 731.
11. **Winter Sovereign Set** (nv 260, Frost Duelist) — winter sovereign crystal and silver; paleta: Deep Blue Crystal, Emerald Frost Cloth, Ice Sapphire Blue, Turquoise Glow; gema: Ice Sapphire; def 854.
12. **Shattered Glacier Set** (nv 300, Frost Duelist) — shattered glacier shards bound in gold; paleta: White Rime Enamel, Black Frost Cloth, Emerald Green, Burnished Gold; gema: Moonstone; def 979.
13. **Eternal Frost Set** (nv 340, Frost Duelist) — eternal frost that never dulls; paleta: Teal Ice Crystal, Crimson Duel Cloth, Moonstone White, Pearl White; gema: Amethyst; def 1106.
14. **Crown of Rime Set** (nv 380, Frost Duelist) — a rime crown over the helm; paleta: Glacier Cyan Crystal, Gold-trimmed Cloth, Topaz Amber, Aurora Green Glow; gema: Emerald; def 1235.
15. **Absolute Zero Set** (nv 400, Frost Duelist) — pure crystal at absolute zero; paleta: Pale Silver Steel, Aurora Violet Cloth, Amethyst Violet, Scarlet Enamel; gema: Topaz; def 1323.

### Viking — Tall and broad-shouldered, layered furs over clan iron; motivo: Wolf, clan knots, war standard
1. **Clan Iron Set** (nv 1, Viking) — clan iron with knot engraving; paleta: Clan Iron Grey, Brown Bear Fur, Turquoise Stone, Gold Clan Rings; gema: Amber; def 33.
2. **Fur and Fang Set** (nv 20, Viking) — rich fur and fang trophies; paleta: Blackened Iron, Red Dyed Fur, Sapphire Blue, Copper Knots; gema: Turquoise; def 85.
3. **Northroad Set** (nv 40, Viking) — northroad traveler leathers and iron; paleta: Polished Silver Iron, Black Fur, Ruby Red, Bronze Rivets; gema: Ruby; def 144.
4. **Bloodraid Set** (nv 60, Viking) — red raid cloth and scarred iron; paleta: Bronze Iron, White Wolf Fur, Amber Gold, Scarlet Standard Cloth; gema: Emerald; def 206.
5. **Iron Wolf Set** (nv 80, Viking) — an iron wolf worked into the chest (motif only); paleta: Blue Steel Iron, Green Dyed Fur, Emerald Green, Bone White Carving; gema: Sapphire; def 271.
6. **Storm Clan Set** (nv 100, Viking) — storm-grey iron and lightning knots; paleta: Blackened Iron, White Wolf Fur, Emerald Green, Bronze Rivets; gema: Amber; def 339.
7. **Night Pack Set** (nv 120, Viking) — night-dark fur and pack marks; paleta: Polished Silver Iron, Green Dyed Fur, Turquoise Stone, Scarlet Standard Cloth; gema: Turquoise; def 410.
8. **Wolf Emperor Set** (nv 150, Wolf Emperor) — wolf-emperor bronze and fur regalia; paleta: Bronze Iron, Brown Bear Fur, Sapphire Blue, Bone White Carving; gema: Ruby; def 503.
9. **Emperor's Guard Set** (nv 180, Wolf Emperor) — imperial guard iron and gold; paleta: Blue Steel Iron, Red Dyed Fur, Ruby Red, Gold Clan Rings; gema: Emerald; def 599.
10. **Red Banner Set** (nv 220, Wolf Emperor) — a red standard worked into the back plate; paleta: Clan Iron Grey, Black Fur, Amber Gold, Copper Knots; gema: Sapphire; def 718.
11. **Throne of Fangs Set** (nv 260, Wolf Emperor) — fang trophies of the throne; paleta: Polished Silver Iron, Red Dyed Fur, Amber Gold, Bone White Carving; gema: Amber; def 839.
12. **Winter Wolf Set** (nv 300, Wolf Emperor) — white winter fur and pale iron; paleta: Bronze Iron, Black Fur, Emerald Green, Gold Clan Rings; gema: Turquoise; def 962.
13. **Clan Sovereign Set** (nv 340, Wolf Emperor) — sovereign of all clans regalia; paleta: Blue Steel Iron, White Wolf Fur, Turquoise Stone, Copper Knots; gema: Ruby; def 1086.
14. **Pack Eternal Set** (nv 380, Wolf Emperor) — the eternal pack in bronze relief; paleta: Clan Iron Grey, Green Dyed Fur, Sapphire Blue, Bronze Rivets; gema: Emerald; def 1213.
15. **Wolf God-Emperor Set** (nv 400, Wolf Emperor) — god-emperor wolf regalia, maximal fur and gold; paleta: Blackened Iron, Brown Bear Fur, Ruby Red, Scarlet Standard Cloth; gema: Sapphire; def 1299.

### Orc Brute — Brutal and uneven, one arm far more heavily armored; motivo: Tusks, broken chain, crushing fist
1. **Broken Chain Set** (nv 1, Orc Brute) — a broken chain worn as a trophy; paleta: Rough Iron Grey, Bone White Hide, Turquoise Stone, Gold Trophy Rings; gema: Magma Garnet; def 32.
2. **Bonehide Set** (nv 20, Orc Brute) — carved bone over rich hide; paleta: Black Iron, Violet Hide, Ruby Red, Copper Bands; gema: Turquoise; def 84.
3. **Mine Riot Set** (nv 40, Orc Brute) — mine iron and riot trophies; paleta: Bronze Iron, Brown Hide, Amber Gold, Chain Steel; gema: Amber; def 141.
4. **Ashfist Set** (nv 60, Orc Brute) — ash-black fist plate; paleta: Green-patinated Iron, Red Hide, Magma Orange Garnet, Cyan War Paint; gema: Emerald; def 202.
5. **Iron Tusk Set** (nv 80, Orc Brute) — iron tusk guards; paleta: Blue Steel Iron, Turquoise Hide, Emerald Green, Scarlet War Paint; gema: Ruby; def 266.
6. **Volcano Brute Set** (nv 100, Orc Brute) — magma glass set in rough iron; paleta: Black Iron, Red Hide, Emerald Green, Chain Steel; gema: Magma Garnet; def 333.
7. **Chainbreaker Set** (nv 120, Orc Brute) — shattered chain links as ornament; paleta: Bronze Iron, Turquoise Hide, Turquoise Stone, Cyan War Paint; gema: Turquoise; def 402.
8. **Fist Tyrant Set** (nv 150, Fist Tyrant) — tyrant fist regalia; paleta: Green-patinated Iron, Bone White Hide, Ruby Red, Scarlet War Paint; gema: Amber; def 494.
9. **Bone Throne Set** (nv 180, Fist Tyrant) — throne-bone carving; paleta: Blue Steel Iron, Violet Hide, Amber Gold, Gold Trophy Rings; gema: Emerald; def 588.
10. **Tyrant Guard Set** (nv 220, Fist Tyrant) — tyrant guard iron and gold; paleta: Rough Iron Grey, Brown Hide, Magma Orange Garnet, Copper Bands; gema: Ruby; def 705.
11. **Magma Sovereign Set** (nv 260, Fist Tyrant) — regal magma glass and bronze; paleta: Bronze Iron, Violet Hide, Magma Orange Garnet, Scarlet War Paint; gema: Magma Garnet; def 824.
12. **Chain God Set** (nv 300, Fist Tyrant) — divine chain links in gold; paleta: Green-patinated Iron, Brown Hide, Emerald Green, Gold Trophy Rings; gema: Turquoise; def 944.
13. **Eternal Riot Set** (nv 340, Fist Tyrant) — the eternal riot in war paint and iron; paleta: Blue Steel Iron, Red Hide, Turquoise Stone, Copper Bands; gema: Amber; def 1067.
14. **Crown of Tusks Set** (nv 380, Fist Tyrant) — a crown of great tusks; paleta: Rough Iron Grey, Turquoise Hide, Ruby Red, Chain Steel; gema: Emerald; def 1191.
15. **Worldbreaker Set** (nv 400, Fist Tyrant) — worldbreaker plate, maximal bone and magma; paleta: Black Iron, Bone White Hide, Amber Gold, Cyan War Paint; gema: Ruby; def 1276.

### Witch — Dark elegance, corset waist, pants and boots always visible, no long robe; motivo: Moon, raven, debt seal
1. **Midnight Debt Set** (nv 1, Witch) — midnight velvet with a debt seal; paleta: Midnight Violet Velvet, Moon Silver Leather, Moonstone White, Pearl White; gema: Onyx; def 26.
2. **Ravenfeather Set** (nv 20, Witch) — raven feather layers (motif only); paleta: Crimson Velvet, White Leather, Emerald Green, Gold Seals; gema: Moonstone; def 67.
3. **Grave Price Set** (nv 40, Witch) — grave silver and price seals; paleta: Black Velvet, Rose Leather, Ruby Red, Silver Crescents; gema: Ruby; def 114.
4. **Blood Pact Set** (nv 60, Witch) — blood-red pact ribbons; paleta: Teal Velvet, Gold-tooled Leather, Onyx Black, Scarlet Ribbon; gema: Amethyst; def 163.
5. **Crimson Court Set** (nv 80, Witch) — crimson court velvet; paleta: Burgundy Velvet, Turquoise Leather, Amethyst Violet, Turquoise Glow; gema: Emerald; def 215.
6. **Debt Collector Set** (nv 100, Blood Witch) — collector seals and ledger clasps; paleta: Crimson Velvet, Gold-tooled Leather, Amethyst Violet, Silver Crescents; gema: Onyx; def 268.
7. **Moonless Witch Set** (nv 120, Blood Witch) — moonless black with silver depth; paleta: Black Velvet, Turquoise Leather, Moonstone White, Scarlet Ribbon; gema: Moonstone; def 324.
8. **Blood Sovereign Set** (nv 150, Blood Witch) — blood sovereign velvet and gold; paleta: Teal Velvet, Moon Silver Leather, Emerald Green, Turquoise Glow; gema: Ruby; def 398.
9. **Void Court Set** (nv 180, Blood Witch) — void court onyx and violet; paleta: Burgundy Velvet, White Leather, Ruby Red, Pearl White; gema: Amethyst; def 474.
10. **Starless Queen Set** (nv 220, Blood Witch) — starless queen regalia; paleta: Midnight Violet Velvet, Rose Leather, Onyx Black, Gold Seals; gema: Emerald; def 568.
11. **Eternal Debt Set** (nv 260, Void Witch) — eternal debt seals in gold; paleta: Black Velvet, White Leather, Onyx Black, Turquoise Glow; gema: Onyx; def 664.
12. **Raven Throne Set** (nv 300, Void Witch) — raven throne feather regalia; paleta: Teal Velvet, Rose Leather, Amethyst Violet, Pearl White; gema: Moonstone; def 761.
13. **Void Regent Set** (nv 340, Void Witch) — void regent onyx and moon silver; paleta: Burgundy Velvet, Gold-tooled Leather, Moonstone White, Gold Seals; gema: Ruby; def 859.
14. **Mother of Debts Set** (nv 380, Void Witch) — mother-of-debts seal regalia; paleta: Midnight Violet Velvet, Turquoise Leather, Emerald Green, Silver Crescents; gema: Amethyst; def 959.
15. **Final Price Set** (nv 400, Void Witch) — the final price, maximal moon silver and onyx; paleta: Crimson Velvet, Moon Silver Leather, Ruby Red, Scarlet Ribbon; gema: Emerald; def 1028.

## Kits universales (cualquier personaje)

- **Eclipse of the Drop Kit** (nv 120, universal_armor_kit, 6 piezas de armadura) — falling drop over an eclipse; paleta: Navy Blue, Burnished Gold, Turquoise, Ruby Red; gema: Ruby; fuente: season event.
- **Ashen Oath Kit** (nv 80, universal_armor_kit, 6 piezas de armadura) — oath knot in ash; paleta: Polished Silver, Ash Grey, Crimson Red, Royal Blue; gema: Sapphire; fuente: long quest.
- **Drop Dragon Kit** (nv 180, universal_armor_kit, 6 piezas de armadura) — coiled drop dragon; paleta: Emerald Green, Antique Bronze, Ruby Red, Obsidian Black; gema: Ruby; fuente: world boss.
- **Void Ink Kit** (nv 150, universal_armor_kit, 6 piezas de armadura) — ink swirl and watching eye; paleta: Violet, Turquoise, Polished Silver, Magenta; gema: Amethyst; fuente: dungeon boss.
- **Dead Library Kit** (nv 100, universal_armor_kit, 6 piezas de armadura) — closed book and key; paleta: Obsidian Black, Parchment Cream, Burnished Gold, Emerald Green; gema: Emerald; fuente: long quest.
- **Eye of the First Sentence Kit** (nv 220, universal_armor_kit, 6 piezas de armadura) — open eye over a written line; paleta: Royal Blue, Pearl White, Violet, Burnished Gold; gema: Moonstone; fuente: final quest chain.
- **Autumn Court Kit** (nv 60, universal_armor_kit, 6 piezas de armadura) — autumn leaf crown; paleta: Autumn Orange, Crimson Red, Forest Green, Antique Bronze; gema: Amber; fuente: season event.
- **Coral Moon Kit** (nv 90, universal_armor_kit, 6 piezas de armadura) — coral crescent moon; paleta: Turquoise, Coral Pink, Polished Silver, Rose Pink; gema: Moonstone; fuente: sunken city boss.
- **Celestial Root Kit** (nv 160, universal_armor_kit, 6 piezas de armadura) — root reaching to a star; paleta: Sky Blue, Mithril Silver, Forest Green, Burnished Gold; gema: Emerald; fuente: sky islands event.
- **Shattered Aurora Kit** (nv 200, universal_armor_kit, 6 piezas de armadura) — broken aurora ribbons; paleta: Glacier Cyan, Violet, Aurora Green, Polished Silver; gema: Ice Sapphire; fuente: winter event.
- **Glacier Volcano Kit** (nv 240, universal_armor_kit, 6 piezas de armadura) — ice peak over a magma core; paleta: Ice White, Teal, Magma Orange, Obsidian Black; gema: Magma Garnet; fuente: volcano boss.
- **Sapphire Throne Kit** (nv 260, universal_armor_kit, 6 piezas de armadura) — throne gem in a crown; paleta: Deep Sapphire Blue, Pearl White, Burnished Gold, Cyan; gema: Sapphire; fuente: arena season.
- **Storm Pack Kit** (nv 110, universal_armor_kit, 6 piezas de armadura) — pack paw in a storm ring; paleta: Brown Fur, Storm Grey, Turquoise, Antique Bronze; gema: Turquoise; fuente: storm event.
- **Northern Standard Kit** (nv 70, universal_armor_kit, 6 piezas de armadura) — raised northern banner; paleta: Crimson Red, Pearl White, Clan Iron Grey, Royal Blue; gema: Amber; fuente: guild event.
- **Amber Wolf Kit** (nv 140, universal_armor_kit, 6 piezas de armadura) — engraved wolf head (motif only); paleta: Amber Gold, Brown Fur, Forest Green, Burnished Gold; gema: Amber; fuente: world boss.
- **Magma Chain Kit** (nv 190, universal_armor_kit, 6 piezas de armadura) — broken magma chain; paleta: Obsidian Black, Magma Orange, Bone White, Burnished Gold; gema: Magma Garnet; fuente: dungeon boss.
- **Turquoise Trophy Kit** (nv 130, universal_armor_kit, 6 piezas de armadura) — trophy tusks around a gem; paleta: Turquoise, Bone White, Ruby Red, Antique Bronze; gema: Turquoise; fuente: arena season.
- **Violet Riot Kit** (nv 85, universal_armor_kit, 6 piezas de armadura) — raised fist in a violet ring; paleta: Violet, Emerald Green, Rough Iron Grey, Autumn Orange; gema: Amethyst; fuente: riot event.
- **Midnight Court Kit** (nv 170, universal_armor_kit, 6 piezas de armadura) — midnight crescent court seal; paleta: Midnight Violet, Turquoise, Moon Silver, Rose Pink; gema: Moonstone; fuente: season event.
- **Crimson Debt Kit** (nv 210, universal_armor_kit, 6 piezas de armadura) — debt seal in crimson wax; paleta: Obsidian Black, Crimson Red, Burnished Gold, Pearl White; gema: Ruby; fuente: long quest.
- **Solar Awakening** (nv 220, invisible_wings_aura, 0 piezas de armadura) — invisible wings: dynamic blue/gold aura + luminous circle under the feet; paleta: Solar Blue, Radiant Gold, Turquoise Light, Pearl White; gema: Solar Pearl; fuente: awakening quest chain / season event.

## Orden de producción

1. **Piloto Shadow Knight primero** (ver `PILOTO-SHADOW-KNIGHT.md`): 15 sets/90 piezas + 15 armas + 15 escudos + 5 alas, iconos, datos servidor, +0/+6/+9/+13 normal y excelente en cliente real, equipar/desequipar pieza a pieza.
2. Validación del usuario contra mockup. Sin su sí, no se replica masa 3D.
3. Réplica clase por clase contra su hoja aprobada; kits solo con hoja del mismo kit en los 7 personajes aprobada.
4. Solar Awakening se prueba equipado en cliente (aura + círculo + pelo dorado) combinable con sets de raza.
