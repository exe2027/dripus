# Dripus — Curva de balance: nombres + detalles (2026-12-24)

Catálogo: `catalogo-nombres-detalles.json` / `.csv` — **956 entradas**: 140 sets × 5 piezas = 700 piezas, 140 armas, 71 escudos, 45 alas/capas.
Validación: `python3 validar.py` (conteos exactos, 0 duplicados de nombre/id, 0 nombres prohibidos, monotonía nivel/stats por clase).

## Fuentes reutilizadas (nombres ya inventados, no se reinventó lo que existía)
- Sets y piezas: `sets-masa/catalogo.json` (140 sets: Shadow Knight 38 = 23 + 15 bk, Elf Huntress 21, Dark Sage 18, Ice Knight 17, Viking 16, Witch 16, Orc Brute 14) + `sets-masa/ropa-sola/*/catalogo-*.json`.
- Armas: `objetos-todos/armas/catalogo.json` (`nombre_arma`, `set_origen`, `tipo_arma`).
- Escudos: `objetos-todos/escudos/catalogo.json` (71: shadow 38, ice 17, viking 16; solo traía nombre de set → escudo = `<set> Shield`).
- Alas: `objetos-todos/alas/catalogo.json` (45; nombres en español → inglés propio, el original queda en `nombre_origen_es`).
- Niveles guía y tiers de alas: `PLAN-ITEMS-DRIPUS.md` (1→400; alas 80/150/220/320/400).

### Lo que faltaba y se completó
- Los 15 `shadow-knight-bk-*` traían nombre placeholder en español («Variante Guerrero NN <color> Set»). Reciben nombre inglés propio según su color/rasgo del catálogo: Emerald Horn, Ashen Plate, Crimson Spike, Sapphire Gild, Dark Crimson, Violet Spike, Gilded Crown, Obsidian Gold, Verdant Leaf, Venomglow, Boneheart, Turquoise Crystal, Ivory Gild, Scarlet Obsidian, Full Gilded Sovereign. Sus armas pasan a `<nombre> Blade` en vez del placeholder.
- Pieza = nombre de set + sufijo único por set, con equivalente por clase: Shadow/Ice/Viking `Helm/Chestplate/Gauntlets/Greaves/Boots`; Orc `Warhelm/Warplate/Gauntlets/Greaves/Boots`; Elf `Circlet/Chestguard/Gloves/Leggings/Boots`; Dark Sage `Hood/Robe/Gloves/Trousers/Boots`; Witch `Veil/Gown/Gloves/Leggings/Boots`.
- `id_existente` = id exacto del catálogo origen; `id_unico` desambigua (pieza/arma/escudo comparten el id del set en origen): `<set>-helm|chest|gauntlets|greaves|boots|weapon|shield`, alas conservan `ala-NN`.

## Escalera de nivel por clase
Nivel según índice `i` (0-based) dentro de la clase con `n` sets, para que toda clase recorra 1→400 sin importar cuántos sets tenga:

```
nivel = round(1 + 399 * (i/(n-1))^1.15)
```

Exponente 1.15: pasos cortos al principio (subir rápido de equipo) y pasos largos al final (cada set tardío dura más niveles). Shadow Knight trata los 15 bk como rama tardía (índices 24–38, niveles 232–400), después de los 23 principales (1–220).
Alas: nivel dentro de la banda de su `tier_sugerido` de origen — tier 1: 80–149, 2: 150–219, 3: 220–319, 4: 320–369, 5: 370–400 — repartido por id dentro de la banda.

## Rareza por tramo de nivel
| Nivel | Rareza | Entradas |
|---|---|---|
| 1–79 | Common | 227 |
| 80–149 | Rare | 170 |
| 150–219 | Epic | 144 |
| 220–319 | Legendary | 217 |
| 320–400 | Mythic | 198 |

Los cortes 80/150/220/320 son los tiers de alas del plan, así rareza y desbloqueo de alas hablan el mismo idioma.

## Fórmulas de stats (base +0)
Defensa de coraza (pieza de pecho) según nivel `L` y factor de clase; el resto de piezas es fracción de la coraza:

```
def_coraza = round((4 + 0.55*L + 0.0016*L^2) * factor_def_clase)
pieza: coraza 1.00 · grebas/calzas/pantalón 0.78 · casco/diadema/capucha/velo 0.62 · botas 0.48 · guantes 0.45
escudo = round(def_coraza * 0.85)
factor_def: Shadow 1.00 · Ice 0.95 · Viking 0.92 · Orc 0.88 · Elf 0.72 · Witch 0.60 · Dark Sage 0.58
```

Ataque de arma (min–max alrededor de un promedio por nivel):

```
promedio = (6 + 0.85*L + 0.0022*L^2) * factor_atk_clase
ataque_min = round(promedio*0.82) · ataque_max = round(promedio*1.18)
factor_atk: Orc 1.15 · Viking 1.08 · Dark Sage 1.02 · Shadow 1.00 · Ice 0.98 · Witch 0.95 · Elf 0.92
```

La idea de balance: las clases de placa (Shadow/Ice/Viking/Orc) aguantan ~1.6× la defensa de las de tela (Witch/Dark Sage), que compensan con ataque mágico alto (Dark Sage) o movilidad (Elf/Witch, alas con velocidad). Orc pega más fuerte y aguanta menos que Shadow: riesgo/recompensa.

Alas/capas (bono, ítem separado, nunca pegado):

```
bono_defensa = round(20 + 0.35*L + 0.0009*L^2)   (54 a nivel 80 → 304 a nivel 400)
velocidad_pct = round(2 + 13*L/400)              (5% a nivel 80 → 15% a nivel 400)
dano_pct      = round(3 + 22*L/400)              (7% a nivel 80 → 25% a nivel 400)
```

Durabilidad: pieza `round(50+0.35L)`, arma `round(60+0.30L)`, escudo `round(70+0.35L)`, alas `round(80+0.30L)` (50–190 según tipo y nivel).

## Mejora +0..+13
```
stat(+n) = round(stat_base * (1 + 0.04*n + 0.0035*n^2))
+n:    +0    +3     +6     +9     +13
mult:  1.00  1.1515 1.366  1.6435 2.1115
```
Cada entrada trae `mejora` con la fórmula, multiplicadores y el stat resultante a +9 y +13 (defensa en piezas/escudo, ataque min/max en armas, bono defensa/daño en alas).
Aura: **+9** brillo animado dorado sobre la superficie de la pieza; **+13** brillo máximo coral y dorado con pulso intenso. Sin halo externo en ningún tramo (coherente con el brillo sobre la pieza del plan). Un +13 vale ~2.11× la base: equivale a saltar aprox. un tramo y medio de nivel, sin superar el set siguiente de su tramo a +9.

## Tabla por tramo (rangos reales del catálogo generado)
| Nivel | Rareza | Defensa coraza (min–max entre clases) | Ataque arma (min–max) | Alas en el tramo |
|---|---|---|---|---|
| 1–79 | Common | 3–50 | 5–111 | 0 |
| 80–149 | Rare | 39–114 | 68–216 | 7 |
| 150–219 | Epic | 83–189 | 150–356 | 7 |
| 220–319 | Legendary | 124–334 | 230–613 | 8 |
| 320–400 | Mythic | 199–480 | 400–947 | 23 |

Extremos por clase (set completo = suma 5 piezas, sin escudo/alas):
| Clase | Nivel 1: defensa set / arma | Nivel 400: defensa set / arma |
|---|---|---|
| Shadow Knight | 16 / 6–8 | 1598 / 572–824 |
| Ice Knight | 13 / 6–8 | 1519 / 561–807 |
| Viking | 13 / 6–9 | 1472 / 618–890 |
| Orc Brute | 13 / 6–9 | 1406 / 658–947 |
| Elf Huntress | 9 / 5–7 | 1153 / 527–758 |
| Witch | 9 / 5–8 | 960 / 544–782 |
| Dark Sage | 9 / 6–8 | 925 / 584–840 |

## Validación (script `validar.py`, corrido 2026-12-24)
```
entradas: 956 {'pieza_set': 700, 'arma': 140, 'escudo': 71, 'alas': 45} sets: 140
duplicados nombre: 0 | errores: 0
```
Chequea: conteos exactos (700/140/71/45, 140 sets × 5 piezas), 0 nombres duplicados entre pieza/arma/escudo/ala, 0 id_unico duplicados, 0 nombres prohibidos (MU/Zen/WoW/LoL/Dragon Ball y variantes), nivel 1–400, y monotonía estricta de nivel + stat por clase (piezas por tipo, ataque min y max, escudos; alas: bono no decreciente por clase requerida ordenando por nivel).

## Decisiones que quedan para el usuario / integración (no tocado cliente ni BD)
- Shadow bk como rama tardía 232–400: si se prefieren como variantes paralelas de nivel bajo, hay que reasignar su escalera (rompe la monotonía por índice tal como está definida).
- Stats son propuesta de curva, no valores de servidor: al integrar hay que contrastarlos con daño/defensa de monstruos por mapa.
- Descripciones en español generadas por material/bioma de clase y tramo; los rasgos únicos por set (`rasgo_unico`) quedan en el catálogo origen si se quiere una descripción única por set.
