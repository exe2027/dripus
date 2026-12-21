# Validacion poblacion v3 (offline, avisos corregidos)

Resultado: **TODO OK** · 8 mapas · 55 tipos · 75 zonas · 886 spawns (antes 610) · 38 NPC (antes 27) · 8 bosses

## Rendimiento estimado (simulacion determinista, no medicion en cliente)

| Mapa | Spawns | NPC | Dens. max no-boss/100 | Rect. min caminable | Sep. min zonas | Max visible r=18 | Spawns/1000 tiles caminables |
|---|---|---|---|---|---|---|---|
| Valle de las Quests — Capital | 114 | 8 | 1.19 | 0.66 | 52.3 | 13 | 1.88 |
| Cumbres Heladas | 116 | 5 | 1.43 | 0.841 | 43.1 | 16 | 2.49 |
| Ciudad Sumergida | 98 | 4 | 1.19 | 0.68 | 58.5 | 12 | 1.67 |
| Selva Oscura | 105 | 4 | 1.12 | 0.703 | 50.8 | 14 | 1.78 |
| Desierto de Ceniza | 107 | 5 | 1.43 | 0.887 | 46.1 | 14 | 1.86 |
| Islas del Cielo | 99 | 4 | 2.23 | 0.722 | 41.8 | 14 | 3.5 |
| Volcán Infernal | 107 | 4 | 1.24 | 0.798 | 40.3 | 16 | 1.87 |
| Mazmorra del Inframundo | 140 | 4 | 2.42 | 0.803 | 57.8 | 19 | 5.12 |

Servidor: 886 monstruos + 38 NPC en total entre los 8 mapas (+45% vs hoy). Cliente: el maximo visible estimado queda muy por debajo de 50 entidades por pantalla en todos los mapas; el costo real (FPS/RAM con la zona mas densa en pantalla) se mide en la pasada serial.

## Avisos

- ninguno

## Chequeos

- OK: 8 mapas (hay 8)
- OK: numeros de mapa servidor unicos
- OK: todos 256x256
- OK: 55 tipos usados (hay 55)
- OK: 56 nombres Dripus unicos (55 tipos + variante clon veterana)
- OK: clon escalado: solo la entrada de Mazmorra usa Skeleton Warrior Veterano
- OK: cada tipo con lore y arquetipo hibrido
- OK: mismos 55 tipos que el estado integrado (ninguno nuevo ni perdido)
- OK: 75 zonas, 16 nuevas (hay 75/16)
- OK: 2 zonas nuevas por mapa
- OK: spawns 886 en rango 850-900 (antes 610)
- OK: NPC colocados 38 (antes 27, +11 nuevos)
- OK: 8 bosses, 1 por mapa, cantidad 1
- OK: Valle de las Quests — Capital: boss Sibila de Piedra del Valle al techo nv 40
- OK: Valle de las Quests — Capital: niveles de zona dentro de 1-40
- OK: Valle de las Quests — Capital: zona de entrada cerca del nivel de warp 1
- OK: Valle de las Quests — Capital: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Cumbres Heladas: boss Reina del Velo Blanco al techo nv 120
- OK: Cumbres Heladas: niveles de zona dentro de 40-120
- OK: Cumbres Heladas: zona de entrada cerca del nivel de warp 40
- OK: Cumbres Heladas: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Ciudad Sumergida: boss Leviatán de la Ciudad Ahogada al techo nv 160
- OK: Ciudad Sumergida: niveles de zona dentro de 80-160
- OK: Ciudad Sumergida: zona de entrada cerca del nivel de warp 80
- OK: Ciudad Sumergida: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Selva Oscura: boss Padre de la Canopia Negra al techo nv 200
- OK: Selva Oscura: niveles de zona dentro de 120-200
- OK: Selva Oscura: zona de entrada cerca del nivel de warp 120
- OK: Selva Oscura: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Desierto de Ceniza: boss Señor Ígneo de las Ruinas de Ceniza al techo nv 250
- OK: Desierto de Ceniza: niveles de zona dentro de 150-250
- OK: Desierto de Ceniza: zona de entrada cerca del nivel de warp 150
- OK: Desierto de Ceniza: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Islas del Cielo: boss Fénix de la Noche Alta al techo nv 280
- OK: Islas del Cielo: niveles de zona dentro de 180-280
- OK: Islas del Cielo: zona de entrada cerca del nivel de warp 180
- OK: Islas del Cielo: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Volcán Infernal: boss Tirano de la Arena Ígnea al techo nv 320
- OK: Volcán Infernal: niveles de zona dentro de 200-320
- OK: Volcán Infernal: zona de entrada cerca del nivel de warp 200
- OK: Volcán Infernal: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: Mazmorra del Inframundo: boss Soberano del Pozo Final al techo nv 400
- OK: Mazmorra del Inframundo: niveles de zona dentro de 250-400
- OK: Mazmorra del Inframundo: zona de entrada cerca del nivel de warp 250
- OK: Mazmorra del Inframundo: aldea completa (herrero/mercader/sacerdotisa/guardia)
- OK: progresion: union de rangos cubre 1-400 sin huecos
- OK: techo 400 = nivel de reset (400 -> 1, sin limite, ya probado en vivo)
- OK: tipo SkeletonWarrior entre nv 22 y 255 con clon escalado (no comparte stats)
- OK: Valle de las Quests — Capital: centro de zona mas cercano a la llegada a 75.3 tiles (>=16, sin aggro al llegar)
- OK: Valle de las Quests — Capital: borde de rect mas cercano a la llegada a 50.0 tiles (>=6)
- OK: Valle de las Quests — Capital: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Valle de las Quests — Capital: ningun portal dentro de rects de spawn
- OK: Valle de las Quests — Capital: tiene safezone (4916 tiles)
- OK: Valle de las Quests — Capital: densidad maxima 1.19/100 tiles <= 2.5 (sin amontonar)
- OK: Valle de las Quests — Capital: zonas nuevas con rectangulo >= 0.65 caminable (min 1.0)
- OK: Valle de las Quests — Capital: todas las zonas con rectangulo >=0.65 caminable (min 0.66)
- OK: Valle de las Quests — Capital: centros de zona no-boss separados >= 34 tiles (min 52.3)
- OK: Valle de las Quests — Capital: max estimado visible r=18: 13 <= 50
- OK: Cumbres Heladas: centro de zona mas cercano a la llegada a 45.0 tiles (>=16, sin aggro al llegar)
- OK: Cumbres Heladas: borde de rect mas cercano a la llegada a 26.0 tiles (>=6)
- OK: Cumbres Heladas: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Cumbres Heladas: ningun portal dentro de rects de spawn
- OK: Cumbres Heladas: tiene safezone (1941 tiles)
- OK: Cumbres Heladas: densidad maxima 1.43/100 tiles <= 2.5 (sin amontonar)
- OK: Cumbres Heladas: zonas nuevas con rectangulo >= 0.65 caminable (min 0.992)
- OK: Cumbres Heladas: todas las zonas con rectangulo >=0.65 caminable (min 0.841)
- OK: Cumbres Heladas: centros de zona no-boss separados >= 34 tiles (min 43.1)
- OK: Cumbres Heladas: max estimado visible r=18: 16 <= 50
- OK: Ciudad Sumergida: centro de zona mas cercano a la llegada a 46.6 tiles (>=16, sin aggro al llegar)
- OK: Ciudad Sumergida: borde de rect mas cercano a la llegada a 25.0 tiles (>=6)
- OK: Ciudad Sumergida: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Ciudad Sumergida: ningun portal dentro de rects de spawn
- OK: Ciudad Sumergida: tiene safezone (1929 tiles)
- OK: Ciudad Sumergida: densidad maxima 1.19/100 tiles <= 2.5 (sin amontonar)
- OK: Ciudad Sumergida: zonas nuevas con rectangulo >= 0.65 caminable (min 0.997)
- OK: Ciudad Sumergida: todas las zonas con rectangulo >=0.65 caminable (min 0.68)
- OK: Ciudad Sumergida: centros de zona no-boss separados >= 34 tiles (min 58.5)
- OK: Ciudad Sumergida: max estimado visible r=18: 12 <= 50
- OK: Selva Oscura: centro de zona mas cercano a la llegada a 52.5 tiles (>=16, sin aggro al llegar)
- OK: Selva Oscura: borde de rect mas cercano a la llegada a 25.8 tiles (>=6)
- OK: Selva Oscura: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Selva Oscura: ningun portal dentro de rects de spawn
- OK: Selva Oscura: tiene safezone (1369 tiles)
- OK: Selva Oscura: densidad maxima 1.12/100 tiles <= 2.5 (sin amontonar)
- OK: Selva Oscura: zonas nuevas con rectangulo >= 0.65 caminable (min 1.0)
- OK: Selva Oscura: todas las zonas con rectangulo >=0.65 caminable (min 0.703)
- OK: Selva Oscura: centros de zona no-boss separados >= 34 tiles (min 50.8)
- OK: Selva Oscura: max estimado visible r=18: 14 <= 50
- OK: Desierto de Ceniza: centro de zona mas cercano a la llegada a 47.2 tiles (>=16, sin aggro al llegar)
- OK: Desierto de Ceniza: borde de rect mas cercano a la llegada a 26.0 tiles (>=6)
- OK: Desierto de Ceniza: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Desierto de Ceniza: ningun portal dentro de rects de spawn
- OK: Desierto de Ceniza: tiene safezone (1649 tiles)
- OK: Desierto de Ceniza: densidad maxima 1.43/100 tiles <= 2.5 (sin amontonar)
- OK: Desierto de Ceniza: zonas nuevas con rectangulo >= 0.65 caminable (min 0.959)
- OK: Desierto de Ceniza: todas las zonas con rectangulo >=0.65 caminable (min 0.887)
- OK: Desierto de Ceniza: centros de zona no-boss separados >= 34 tiles (min 46.1)
- OK: Desierto de Ceniza: max estimado visible r=18: 14 <= 50
- OK: Islas del Cielo: centro de zona mas cercano a la llegada a 35.6 tiles (>=16, sin aggro al llegar)
- OK: Islas del Cielo: borde de rect mas cercano a la llegada a 20.0 tiles (>=6)
- OK: Islas del Cielo: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Islas del Cielo: ningun portal dentro de rects de spawn
- OK: Islas del Cielo: tiene safezone (1245 tiles)
- OK: Islas del Cielo: densidad maxima 2.23/100 tiles <= 2.5 (sin amontonar)
- OK: Islas del Cielo: zonas nuevas con rectangulo >= 0.65 caminable (min 0.722)
- OK: Islas del Cielo: todas las zonas con rectangulo >=0.65 caminable (min 0.722)
- OK: Islas del Cielo: centros de zona no-boss separados >= 34 tiles (min 41.8)
- OK: Islas del Cielo: max estimado visible r=18: 14 <= 50
- OK: Volcán Infernal: centro de zona mas cercano a la llegada a 45.5 tiles (>=16, sin aggro al llegar)
- OK: Volcán Infernal: borde de rect mas cercano a la llegada a 24.0 tiles (>=6)
- OK: Volcán Infernal: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Volcán Infernal: ningun portal dentro de rects de spawn
- OK: Volcán Infernal: tiene safezone (1617 tiles)
- OK: Volcán Infernal: densidad maxima 1.24/100 tiles <= 2.5 (sin amontonar)
- OK: Volcán Infernal: zonas nuevas con rectangulo >= 0.65 caminable (min 0.992)
- OK: Volcán Infernal: todas las zonas con rectangulo >=0.65 caminable (min 0.798)
- OK: Volcán Infernal: centros de zona no-boss separados >= 34 tiles (min 40.3)
- OK: Volcán Infernal: max estimado visible r=18: 16 <= 50
- OK: Mazmorra del Inframundo: centro de zona mas cercano a la llegada a 28.9 tiles (>=16, sin aggro al llegar)
- OK: Mazmorra del Inframundo: borde de rect mas cercano a la llegada a 21.0 tiles (>=6)
- OK: Mazmorra del Inframundo: 0 tiles safezone dentro de rects de spawn (hay 0)
- OK: Mazmorra del Inframundo: ningun portal dentro de rects de spawn
- OK: Mazmorra del Inframundo: tiene safezone (1084 tiles)
- OK: Mazmorra del Inframundo: densidad maxima 2.42/100 tiles <= 2.5 (sin amontonar)
- OK: Mazmorra del Inframundo: zonas nuevas con rectangulo >= 0.65 caminable (min 0.803)
- OK: Mazmorra del Inframundo: todas las zonas con rectangulo >=0.65 caminable (min 0.803)
- OK: Mazmorra del Inframundo: centros de zona no-boss separados >= 34 tiles (min 57.8)
- OK: Mazmorra del Inframundo: max estimado visible r=18: 19 <= 50
- OK: sin NPC duplicados en el mismo tile
- OK: NPC separados >= 6 tiles dentro de cada mapa (min 6.1)
- OK: catalogo-55-tipos.csv con 55 filas (hay 55)
- OK: SQL: 113 inserts (zonas+NPC)
- OK: SQL: crea clon veterano con atributos escalados
- OK: SQL: respaldo creado antes de cualquier DELETE
- OK: SQL en una transaccion
- OK: reversion restaura desde el respaldo y respalda el estado previo
- OK: aplicar.sh exige confirmacion y respalda con pg_dump
