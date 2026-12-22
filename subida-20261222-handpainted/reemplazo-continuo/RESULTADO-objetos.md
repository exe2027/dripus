# Dripus — objetos GLB pintados disponibles para reemplazar en cliente
# (mientras Kaggle genera masa) — 2026-12-22, sin correr cliente

Script de montaje en serie con lock: `reemplazo-continuo/montaje.py`
(`--listar`, `--dry-run`, `--montar <grupo[:id]>`, `--serie g1,g2`; flock
`/tmp/dripus-client.lock`, el mismo de `sets-cliente/corrida_sets.py`; copia al
overlay `reemplazo-continuo/overlay/Data/...`, parchea `ModelFiles.json`
sembrado desde `sets-cliente/overlay`, registra sha en `estado.json`, rechaza
GLB sin skin salvo `--forzar`. NO lanza cliente/servidor. Verificado:
`--listar` 8/8 grupos completos en disco; dry-run de montaje OK. El lock
`/tmp/dripus-client.lock` estaba OCUPADO por otra corrida al probar, así que
no se montó nada de verdad: el script esperó como debe.)

## Resumen honesto
- **Listos para cliente hoy (con skin+animaciones):** 13 sets de
  `sets-cliente/glb-cliente/` + 3 de lote30 (`glb-cliente/`) + 14 alas fase3.
- **Pintados pero SIN skin (no montables tal cual):** viking piloto 5 piezas,
  piloto corregido 10, lote30 30. Necesitan skinning sobre plantilla
  `shadow_pecho_v3` (`sets-cliente/skinning_all.py`, hoy apunta a
  `piloto-pintado/`, no a piloto-corregido: cambiar la ruta de origen).
- **Objetos de mapa:** 20 GLB ya en overlay v2, montaje directo por
  `MODEL_OBJECT_<tipo>`; +2 candidatos sin slot confirmado.
- **Alas nuevas (45) y monturas/mascotas (21): 0 GLB**, solo PNG/zip Kaggle
  (`objetos-todos/alas/`, `objetos-todos/monturas-mascotas/`). Las únicas alas
  GLB son las 14 viejas de fase3 (abajo).
- **Bloqueo conocido antes de celebrar:** en lote30 el set montado como
  `set_actual.glb` (`MODEL_ITEM_8_29`) NO se vio en las capturas cliente
  (salió la plantilla blanco/azul/dorado). Depurar ese enganche primero;
  montar más sets fusionados sin eso es repetir la foto.

## 1. Viking piloto 5 piezas (ropa sola, Kaggle pintado)
`sets-masa/ropa-sola/proceso-3d/piloto-pintado/glb-pintado/` — 5 GLB, 1 malla,
0 skins, 0 anims, 1 imagen difusa 2048 c/u. Slot destino = set plantilla 29
(único harness probado; el índice de set Viking real aún no existe en cliente):

| GLB | Bytes | Reemplaza (modelo cliente) | Estado |
|---|---:|---|---|
| viking-01-casco.glb | 1.026.240 | MODEL_ITEM_7_29 (casco) | requiere skinning |
| viking-01-armadura.glb | 1.574.656 | MODEL_ITEM_8_29 (pecho) | requiere skinning |
| viking-01-pantalon.glb | 1.101.208 | MODEL_ITEM_9_29 (pantalón) | requiere skinning; 1 pieza suelta 61 verts |
| viking-01-guantes.glb | 1.111.480 | MODEL_ITEM_10_29 (guantes) | requiere skinning; 2 discos flotantes |
| viking-01-botas.glb | 1.172.140 | MODEL_ITEM_11_29 (botas) | requiere skinning; par fusionado |

Defectos del piloto (su RESULTADO.md): Metallic 1.0/Roughness 0.904 reales
(no 0/0.85), cada pieza normalizada a ~2 u (reescalar por slot al montar),
espaldas planas. Alternativa anterior en disco, mismo mapeo 7/8/9/10/11_29:
`sets-masa/viking01-solo-ropa/piezas/viking01-{casco,armadura,pantalon,guantes,botas}.glb`
(0,7–3,1 MB, casco cúpula sin carrilleras) y `sets-masa/viking01-perfecto/piezas/`
(5 piezas con rostro/barba/manos incluidos: peor para equipable).

## 2. Piloto corregido 10 (sets fusionados, 1 malla)
`sets-masa/piloto-corregido/glb-pintado/` — 10/10, 4,2–5,1 MB, difusa 2048,
0 skins. Cada uno reemplaza el set completo vía `MODEL_ITEM_8_29` =
`Item/set_actual.glb`, con 7/9/10/11_29 en `adamantine_vacio.glb` (así lo hace
`sets-cliente/overlay/Data/Models/ModelFiles.json`):
shadow-knight-01, shadow-knight-02, dark-sage-01, dark-sage-02,
elf-huntress-01, elf-huntress-02, ice-knight-01, viking-01, orc-brute-01,
witch-01. Sin rombo; brazos desconectados en shadow-01/ice-01/viking-01/elf-02.
**Ojo:** los 10 con skin que ya existen en `sets-cliente/glb-cliente/` salieron
de `piloto-pintado/` (versión anterior, con rombo), NO de piloto-corregido.
Re-skinnear desde piloto-corregido = trabajo pendiente, no hecho.

## 3. Lote30
- `sets-masa/lote30-pintado/glb-pintado/`: 30/30 pintados (vertex colors, 0
  imágenes, 0 skins, 0,35–0,76 MB): los 10 piloto + shadow-knight-03..22.
  Mismo destino `MODEL_ITEM_8_29`/`set_actual.glb` tras skinning. Pintura v1
  oscura (16–22 casi negros), flotantes en 08/09/17.
- `sets-masa/lote30-pintado/glb-cliente/`: solo 3 con skin+82 anims, listos:
  shadow-knight-03 (7.372.560), shadow-knight-15 (7.375.332),
  shadow-knight-22 (7.455.196) → `MODEL_ITEM_8_29`. Ya capturados +0 y NO se
  vieron (bloqueo de arriba).
- Bonus ya con skin: `sets-cliente/glb-cliente/` 13 (los 10 piloto +
  negro-dorado, marfil-carmesi, adamantine), 2,5–8,4 MB, skin+82 anims+1 img.

## 4. Objetos de mapa
`handpainted-mapas-v2/overlay/Data/Object/objeto-<tipo>.glb` (v2, farolas
engrosadas; v1 en `handpainted-mapas/overlay/...`). Montaje directo, sin skin:
MODEL_OBJECT_40 estatua→altar, 44/45/46 tumbas, 50/51 fuego→antorcha/farol,
52 fogata→brasero, 59 cofre, 90 farola, 91 cañón→catapulta, 96/97 letreros→
estandartes, 98/99 carros, 140/141 puestos de mercado, 150 vela, 151/152
barriles, 153 barril→yunque. Slot compartido entre mundos (cambiar el tipo lo
cambia en todo mapa que lo use). Sin montar: `handpainted-mapas-v2/props-candidatos/`
arbol-gobkit-cc0.glb y fuente-plaza-propia.glb (falta confirmar slot árbol/fuente).
Los 64 objetos nuevos por bioma (`mapas-nuevos-20261222/kaggle-objetos/`) son
solo PNG+notebook: 0 GLB todavía.

## 5. Alas / monturas
- Alas GLB sí, pero viejas (fase3, con skin+4 anims+2 imgs):
  `fase3-capas/overlay/Data/Item/<clase>_alas_{evo1,epico}.glb`, 14 total →
  mago_oscuro 12_1/12_37, caballero_oscuro 12_2/12_36, elfa 12_0/12_38,
  caballero 12_6/12_39, vikingo 13_30/12_40, bruja 12_41/12_43, orco 12_49/12_50
  (prefijo MODEL_ITEM_). No son las 45 nuevas: esas son 0 GLB.
- Monturas/mascotas: **0 GLB en disco** (21 PNG en objetos-todos). Nada que montar.

## Orden sugerido en serie (cuando el lock quede libre)
1. Depurar por qué `MODEL_ITEM_8_29/set_actual.glb` no se ve (1 captura basta).
2. `montaje.py --serie objetos-mapa,alas` (directo, sin skinning) + captura.
3. Re-skinnear piloto-corregido 10 → `sets-cliente13` renovado + captura +0/+13.
4. Viking 5 piezas: limpiar flotantes guantes/pantalón, corregir material,
   skinning por slot 7/8/9/10/11_29 + captura.
5. Lote30 restante (27 sin skin) solo tras 1–3 en verde.
