# Monstruos híbridos 16+4 — resultado 2026-12-18

Método híbrido local gratis (decisión usuario: seguir local, sin GPU
pagada ni subir assets): referencia pintada propia → TripoSR local
CPU (mc128 primeras, mc96 desde orco_guerrero por contención) →
ensamble Blender UV frontal + textura de la referencia → rig por
zonas con clips idle/walk/attack/die.

## Hecho y verificado
- 20/20 referencias pintadas, 20/20 piezas TripoSR, 20/20 GLB con
  rig y textura, 20/20 renders frente.
- Hoja `hoja-20-monstruos-npc.jpg` validada imagen por imagen: las
  20 criaturas legibles y en familia MU/WoW dark fantasy (golems con
  núcleo, esqueleto caballero/arquero, orco, goblin, trol, ogro,
  minotauro, hombre lobo, vampiro, dragón joven, araña, escorpión,
  slime, murciélago, herrero, mercader, guardia, sacerdote).
- Overlay v13 (`overlay-v13/`, copia de v12 de las 7 clases) con los
  20 slots Monster reemplazados vía adaptador con texturas, escalas
  70–110, clips mapeados; 20/20 adaptaciones OK.
- Cliente real serial con `MU_DATA_OVERLAY=overlay-v13`: login,
  selección y mundo OK; 4 capturas en Capital (plaza, pradera,
  bosque, ruinas) sin rechazos de modelo en el log.

## Defectos honestos (no es nivel mockup)
- Techo híbrido local: masa fundida, detalle fino perdido.
- Losas blancas entre piernas en varias piezas (fondo de referencia
  fusionado); araña se lee cangrejo; escorpión con base-losa;
  goblin chico en render.
- Capturas cliente: plaza sin NPC en encuadre; pradera/bosque
  oscuros; ruinas muestra esqueletos de plantilla (otro slot) y una
  losa naranja. Cierre NPC/dragones en primer plano falló 3 veces
  por contención/OOM con otros frentes (cliente paralelo), no por
  rechazo de modelos. Falta esa captura limpia.

## Ampliación ordenada (55 tipos + NPC 27/23 + poblar mapas)
Plan en `PLAN-55-TIPOS-Y-POBLACION.md`: arquetipos base (estas 20)
+ variantes por tipo con referencia/textura propia, bosses con
pieza propia, NPC 23 roles desde 4 arquetipos; población
610→~850-900 spawns sin amontonar, rendimiento y conectividad en
cliente serial. Pendiente: hoja mockup de referencias 55+23 para
juicio del dueño antes de producir en masa.

## Reglas reflejadas
- Alas solo ítem equipable separado: evolucionar por quest entrega
  el ítem al inventario, no pone alas visibles.
- Lobo del vikingo = mascota exclusiva separada, no en la skin ni
  por defecto al principio; cuervo de la bruja mismo criterio.
