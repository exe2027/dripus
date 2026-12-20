# DRIPUS frente 6 — interfaz/HUD/audio/lore/cliente/video/respaldo
Fecha: 2026-12-20. Sin Neon. Solo local.

## Interfaz tema `dripus` — estado verificado en capturas previas + código
Capturas revisadas imagen por imagen:
`continuacion/capturas-interfaz/01-servidores,03-login,04-seleccion,10-mundo-final.png`
- Ingreso: logo DRIPUS Gota de Rubí, fondo castillo nocturno propio,
  Cuenta/Clave/Recordar/ENTRAR/Cancelar en español. PASA.
- Selección: «Elige a tu héroe», Crear/Menú/Conectar/Borrar, personajes
  visibles. Defectos: personajes chicos/oscuros; clases con minúscula
  («caballero oscuro», «señor oscuro») — corregido en overlay (abajo),
  falta recompilar para verlo.
- HUD mundo: orbes rojo (110) / azul maná (25/25), barra Q/W/E/R,
  TIENDA/HÉROE/BOLSA/AMIGOS/MENÚ, minimapa circular arriba-derecha con
  anillo dorado y marcadores NPC, chat abajo-izquierda. Defectos exactos:
  orbes planos de un color (no ornamentados como mockup), chat recortado
  por el borde izquierdo, globo NPC «Amy la Chica de las Pócimas»
  recortado a la izquierda, «test1Dk entered the game.» en inglés
  (mensaje del servidor, no del cliente), texto de Fortaleza de Crywolf
  en globo NPC (corregido en overlay, falta recompilar).
- Servidores: botón «Dripus» propio; botones de esquina sin etiqueta
  visible (solo icono), pantalla muy vacía.

## Textos visibles lorencia/MU Online/Webzen/zen — corregido en fuente
Auditoría de valores `<value>` del overlay resx (lo visible; las claves
`name=` internas no se tocan): antes 71+11 valores con Zen, 9 con
Crywolf, 2 con «Mu Online» (la lista tenía «MU Online», no esa caja).
Arreglo en el generador reproducible
`renombrado/preparar_overlay_resx.py`: Zen/zen→Oro/oro,
Fortaleza de Crywolf→Fortaleza del Lobo, Mu Online→DRIPUS, y las
correcciones manuales que regenerar perdía (Elf→Elfa, Menu→Menú,
close/Close388→Cerrar, Ventana de viaje, Caballero Oscuro, Vikingo,
Oro) ahora como fixes por clave exacta.
Regenerado: 555 reemplazos; re-auditoría: **0 valores** con
lorencia/webzen/mu online/zen/noria/devias/atlans/tarkan/icarus/
kanturu/crywolf/blood castle/chaos castle/kundun/balgass en los 4 resx.
JSON visibles del cliente: 0 en name/displayName/description salvo
claves internas (buffs/renderStyle cryWolf*, no visibles).
PENDIENTE para verse en pantalla: recompilar cliente (los resx van
compilados) y mensajes del servidor en inglés (otro origen).

## Audio propio — verificado hoy
`audio/scripts/verificar_reemplazo.py`: rutas 918/918 en overlay y
918/918 en destino, ffprobe válido 918/918, 50,3 min, pico WAV máx
0,700 sin clipping, 0 extras, 0 audio heredado. Carga en cliente ya
registrada por strace el 18-dic (212 archivos abiertos, sin ENOENT);
ALSA sin tarjeta en la VM: no hay escucha real, evidencia por log.

## Cliente: parches propios reproducibles
- `cliente-parches-propios.patch`: diff de código propio vs upstream
  MuMain, 25 archivos, 56.102 B, sin `src/bin/Data` (Webzen fuera).
  Incluye tema/minimapa circular/carga propia/título DRIPUS/locale es/
  sin botón editor/glTF. Aplicar: `git apply` sobre clon MuMain +
  overlay de localización + tema dripus + renombrado de datos + audio.
- Tema `themes/dripus/`: 46 archivos, arte propio 26 MB (logo/fondos/
  orbes/marcos .OZT+PNG + generador). No va en el patch de código.
- Localización: generador + overlay regenerado (arriba).

## Lore
`LORE-GOTA-RUBI-CONECTADO.md`: Gota de Rubí conectada a 7 clases, 8
mapas, NPC y bosses reales de `spawns.json`, ítems/joyas y eventos,
con lo no conectado nombrado (diálogos, mentor/rival/cronista,
mensajes servidor).

## Video y respaldo GitHub
Ver `MANIFIESTO-RESPALDO.md` y carpeta `video/` de este frente.
