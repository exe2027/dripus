# Dripus sin texturas MU — auditoría y repintado v3 (2026-12-22)

## Qué seguía siendo plantilla (antes)
- Objetos de los 8 mapas: 608 texturas Object{1,3,8,34,9,11,39,2} ya
  repintadas en v2 pero derivadas de la textura MU (misma geometría BMD
  y UV): el usuario las seguía reconociendo como MU. Geometría BMD
  plantilla: 587 modelos en esos Object + 101 NPC (casas/árboles/fuente
  incluidos; solo 20 props GLB propios montados).
- Mundo no-suelo: 30 texturas (hojas, lluvia, TerrainLight, etc.).
  Suelos Tile*: frente suelos-v3 en paralelo, excluidos aquí.
- NPC visibles: 223 texturas sin repintar. Monstruos: 603.
- UI: 955 texturas Interface (.OZJ/.OZT) plantilla + 41 .tga/.png.
- Fuera de este frente (siguen plantilla, conteo honesto): Player 559,
  Item 743, Skill 201, Effect 237, Logo 160, Local 107 texturas;
  geometría BMD de todo lo anterior.

## Hecho v3 (aplicado permanente, 2 copias Data; cliente-run enlaza a src/bin)
Repintado fuerte hand-painted conservando UV/alfa/tamaño: paleta por
bioma, posterizado, pinceladas, contorno oscuro, madera sin tinte verde,
UI marcos a oscuro/dorado conservando orbes/iconos saturados.
Script `sin-mu/repintar_v3.py`, manifiesto `sin-mu/manifiesto-v3.json`,
respaldo `sin-mu/respaldo/`, hoja `sin-mu/hoja-antes-despues-v3.jpg`.

| Categoría | Antes plantilla/reconocible | Después |
|---|---|---|
| Objetos 8 mapas | 608 | 608 repintadas v3 |
| Mundo no-suelo | 30 | 30 repintadas |
| NPC | 223 | 223 repintadas |
| Monstruos | 603 | 603 repintadas |
| UI Interface | 955 | 955 repintadas |
| **Total** | **2419** | **2417 cambiadas por sha, 0 errores** |

## Honesto / pendiente
- La geometría sigue plantilla BMD (587 objetos + 101 NPC + resto):
  casas/árboles/fuente se leen con forma MU aunque la textura ya no.
  Reemplazo de geometría = frente modelos (props GLB por slot).
- Player/Item/Skill/Effect/Logo/Local sin tocar en este frente
  (2007 texturas): sets/personajes van por su pipeline propio.
- UI .tga/.png (41) sin repintar.
- Captura cliente 8 mapas: ver capturas-sin-mu/ y hoja-sin-mu.jpg.
- Sin assets Webzen nuevos; nada subido a GitHub.

## Captura cliente (verificado)
16 capturas en capturas-sin-mu/ (8 mapas + minimapa Tab), hoja-sin-mu.jpg
revisada: los 8 mapas cargan con nombre propio, UI con marcos
oscuro/dorado y orbes conservados, NPC presentes. BD restaurada
(hash_igual=t, posición 150,215), cliente/servidor detenidos.
