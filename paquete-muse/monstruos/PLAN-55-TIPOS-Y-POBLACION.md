# Plan: 55 tipos usados + NPC + poblar los 8 mapas

Decisiones del dueño (18-dic-2026): ampliar monstruos híbridos a los
**55 tipos usados en los 8 mapas** + NPC colocados (**27 colocados /
23 roles**), lore oscuro épico aprobado, poblar más los 8 mapas
256x256 sin amontonar, validar en cliente serial y luego respaldo
GitHub con todo.

Correcciones que mandan:
- **Alas solo ítem equipable separado**: la quest de evolución entrega
  el ítem al inventario; no aparece con alas por evolucionar.
- **Lobo del vikingo: mascota exclusiva separada**, no va en la skin ni
  por defecto al principio, no cuenta como parte del personaje. Igual
  criterio para el cuervo de la bruja: mascota separada, no capa del
  cuerpo. (En el pack híbrido actual lobo/cuervo quedaron como capa
  05: hay que sacarlos del personaje y tratarlos como mascota ítem/
  invocación exclusiva de su clase, con rig propio.)
- Validar imagen por imagen antes de mostrar; solo local; arte local
  gratis; un solo cliente a la vez.

## Inventario verificado (spawns.json)

- 8 mapas, 59 zonas spawn, **610 monstruos** spawneados, **55 tipos**.
- NPC: 27 colocados, 23 roles (herrero x3 variantes, mercader x6,
  sacerdotisa x5, guardia x3, banquero, entrenador de mascotas,
  maestro de gremios, Marlon x2, guía del desierto).
- Por mapa hoy: Capital 79, Cumbres 81, Sumergida 65, Selva 71,
  Desierto 73, Islas 67, Volcán 73, Mazmorra 101.

Tipos (cantidad): Alquamos 12, Assassin 12, Bahamut 1 (boss),
Balgass 1 (boss), Balram 12, Balrog 1 (boss), BeamKnight 12,
BeetleMonster 12, BudgeDragon 10, BurningLavaGiant 10,
ChainScorpion 14, CursedWizard 14, Cyclops 10, DarkPhoenix 9,
DeathBeamKnight 10, DeathCow 12, DeathGorgon 10, DeathKnight 12,
DeathSpirit 10, DeathTree 10, EliteGoblin 14, EliteSkeleton 16,
EliteYeti 22, Erohim 1 (boss), FireGolem 14, ForestMonster 14,
ForestOrc 14, Ghost 14, Gorgon 1 (boss), HellHound 14, HellSpider 10,
Hommerd 12, Hound 12, Hunter 12, Hydra 8, IceMonster 12, IceQueen 9,
Kundun 1 (boss final), Larva 14, LizardKing 12, LizardWarrior 12,
Persona 10, PoisonBull 8, Shadow 12, SilverValkyrie 12,
SkeletonArcher 16, SkeletonWarrior 28, Soram 12, Spider 12,
Tantallos 10, Valkyrie 12, Vepar 14, Werewolf 10, Yeti 14, Zaikan 8.

## Método híbrido por arquetipos (para no tardar días)

TripoSR CPU serial tarda ~2-9 min por pieza según contención; 78
piezas únicas serían 6+ horas solo de TripoSR. Ruta aprobada en la
práctica para las 7 clases, aplicada por arquetipo:

1. **Arquetipos base híbridos** (referencia pintada propia -> TripoSR
   local -> textura frontal -> rig por zonas idle/walk/attack/die):
   golem, esqueleto, orco/goblin, trol/ogro, minotauro, hombre lobo,
   vampiro, dragón, araña, escorpión, slime, murciélago + NPC herrero/
   mercader/guardia/sacerdote. En curso: 20 piezas.
2. **Variantes por tipo** sobre arquetipo: referencia pintada propia
   por tipo usada como textura frontal + escala/proporción + paleta/
   emisión por bioma + nombre propio en español. Bosses (Gorgon,
   Bahamut, Erohim, Balrog, Kundun, Balgass) y tipos sin arquetipo
   claro (Hydra, DeathTree, BeetleMonster, Larva, Zaikan, Persona)
   van como pieza TripoSR propia.
3. NPC 23 roles: 4 arquetipos + variantes de textura/props por rol y
   bioma (mercader submarino, mercader alado, guía del desierto, etc.).
4. Cada tipo entra al overlay por su slot MODEL_* con adaptador de
   texturas; verificación en cliente serial por mapa (captura validada
   imagen por imagen, sin rechazos en log).

## Poblar más sin amontonar

- Subir de 610 a ~850-900 spawns: +2 zonas por mapa en áreas vacías
  verificadas caminables + cantidad por zona +20-30% con radio mayor,
  densidad máxima por zona para no amontonar; niveles por anillo
  (cerca de ciudad bajo, lejos/boss alto) y lore por bioma.
- NPC: completar roles faltantes por mapa (herrero/mercader/
  sacerdotisa/guardia en cada aldea) sin duplicar en la plaza.
- Aplicación: regenerar SQL de `MonsterSpawnArea` desde spawns.json
  con respaldo de tabla, como `integrar_servidor.py`.
- Rendimiento: medir en cliente serial por mapa (FPS/frame time y RAM
  del cliente con la zona más densa en pantalla) antes/después;
  conectividad: re-correr verificador de objetivos alcanzables
  (106/106 en la integración) tras mover/añadir zonas.
- Si el cliente cae de rendimiento, bajar densidad de la zona densa,
  no el número de tipos.

## Orden de producción

1. Cerrar las 20 piezas base (TripoSR serial -> ensamble Blender ->
   overlay v13 -> captura cliente validada).
2. Referencias pintadas de los 55 tipos + 23 roles NPC (hoja mockup
   para juicio del dueño antes de producir en masa).
3. Variantes + bosses propios, overlay por mapa, capturas seriales.
4. Población nueva + rendimiento + conectividad.
5. Respaldo GitHub actualizado con todo (ver CONTINUAR-CON-GEMINI-
   ANTIGRAVITY.md, cliente-codigo/, servidor/).
