# Continuar DRIPUS con Gemini / Antigravity

Este archivo es para retomar el proyecto Dripus fuera de Muse, por
ejemplo con Gemini en Antigravity, sin perder el contexto ni las reglas.


## ACTUALIZACIÓN 2026-12-18 20:18 — LEER PRIMERO

El dueño eligió **c) Ambos en paralelo**: Muse sigue produciendo local y
Gemini/Antigravity puede avanzar en paralelo desde este repo. Para no
pisarse: **trabaja en una rama propia** (ej. `gemini/<frente>`), no
sobrescribas `main` ni archivos de otro frente sin avisar, y deja en cada
entrega qué verificaste en cliente real y qué no. Si algo de abajo
contradice el texto antiguo de este archivo, manda esta actualización y
`docs/COORDINACION-PLAN-APROBADO.md`.

### Estado al 2026-12-18 20:18 (verificado, no redondeado)
- Servidor OpenMU + PostgreSQL locales andando (solo local); cliente
  MuMain compilado, login/selección/mundo/movimiento verificados.
- Interfaz tema `dripus` en español, minimapa circular, sin botón editor;
  defectos de acabado/chat quedan.
- 8 mapas 256x256 integrados (NPC/spawns/portales), Islas del Cielo con
  terreno, plaza nocturna, arte final de mapas entregado con defectos de
  acabado nombrados. Warps podados 40->8 verificado en ventana M.
- Audio propio completo reemplazado (918 archivos) y cargado en cliente.
- Reglas en BD: XP x100, maestra x50, drop x2, PvP libre con castigo,
  34 eventos, resets probados, alas como ítem. Karma PvP en vivo y quests
  de evolución jugables: pendientes.
- Mockups aprobados: personajes, lore, ítems (personajes completos),
  sets multicolor únicos por raza, kit universal Despertar Solar.
- Pilotos Shadow Knight: poderes producidos offline (10, sin validar en
  cliente); ítems por capas producidos y vistos en cliente pero low-poly,
  NO nivel mockup; personaje en curso. Nada de esto es arte final.
- Video cliente real anterior RECHAZADO (se veía MU normal y no aparecía
  el personaje): se está regrabando entrar->seleccionar->caminar.
- Monstruos: plantilla 303 entradas/426 variantes; los 8 mapas usan
  **55 tipos, 610 spawns, 27 NPC colocados, 8 bosses**. Decisión: rehacer
  los 55 usados y poblar más los 8 mapas.

### Decisiones cerradas nuevas (no re-litigar)
- Nombres propios en inglés: Shadow Knight->Blade Warden->Blade
  Sovereign; Dark Sage->Soul Sage->Archmage; Elf Huntress->Elf Muse->
  Elf Queen; Ice Knight->Frost Duelist; Viking->Wolf Emperor; Orc
  Brute->Fist Tyrant; Witch->Blood Witch->Void Witch. Evoluciones:
  Shadow/Sage/Elf/Witch 2 (quest 150 y cadena 380/400); Ice/Viking/Orc
  nacen segunda clase, 1 evolución (380/400). Quest 220 no evoluciona.
- Dark Sage y Witch SIN túnica larga (pantalón/piernas/botas visibles);
  Ice Knight sin escudo fusionado; lobo Viking y cuervo Witch son
  mascotas exclusivas separadas, nunca en la skin ni por defecto.
- Lore oscuro épico por clase/evolución/quest conectado a mundo, mapas,
  NPC, bosses, ítems y eventos. **10 poderes por clase** (70 + árbol
  maestro); ultimate tras evolución final; reset conserva evolución y
  lore, re-aprende poderes.
- **Sets: 15 por personaje, únicos por raza** (105 sets, 630 piezas
  separadas casco/pecho/hombreras/guantes/pantalón/botas; 105 armas, 45
  escudos, 35 alas/capa, 14 joyas, 2 mascotas, 50 generales; catálogo
  881; niveles 1->400). Nada de recolores entre razas.
- **Variedad multicolor obligatoria**: nada monocromo ni un solo color
  por raza; cada set combina 3-5 colores/materiales/gemas como MU/WoW/
  LoL/Ragnarok y la paleta rota entre sets. **Ningún set pobre**, ni el
  primero: materiales ricos desde el set 1, progresión a épico.
- Mejora **+0 a +13**, opciones adicionales, Excelente 1-6 opciones.
  Desde **+9 la armadura misma brilla animada** estilo MU (material
  luminoso), no aura externa pegada; +13 brillo máximo.
- **Kits temáticos universales**: cualquier personaje puede usarlos
  (21 kits propuestos, pool común), además de los 15 sets únicos.
  Ejemplo canónico **Despertar Solar**: ítem de alas invisibles + aura
  dinámica azul/dorada + círculo bajo los pies + pelo dorado en punta al
  equiparlo; combinable con cualquier set; variantes Azul/Dorado/
  Violeta/Carmesí. Es diseño propio inspirado en la idea, SIN assets,
  nombres ni archivos Dragon Ball/MU de terceros: no descargar ni usar
  kits de foros tal cual.
- Mockup/plan ANTES de producir personajes, poderes, lore, ítems y sets.
  Defectos visuales se arreglan antes de entregar, no solo se nombran.
- Plan aprobado por el dueño 2026-12-18 20:15 («a) Plan aprobado,
  sigue») y trabajo en paralelo con Gemini 20:18.

### Dónde está cada cosa en este repo
- `docs/ESTADO-Y-PLAN.md` estado vivo y fases; `docs/COORDINACION-PLAN-APROBADO.md` cola serial de cliente y frentes.
- `docs/PLAN-PERSONAJES-DEFINITIVOS.md`, `docs/PLAN-PODERES.md`,
  `docs/ARQUITECTURA-LORE-Y-PODERES.md`, `docs/PLAN-ITEMS-DRIPUS.md`,
  `docs/PLAN-SETS-UNICOS.md` (sets/kits/+13/Despertar Solar),
  `docs/REGLAS-JUEGO.md`, `docs/IDENTIDAD-DRIPUS.md`,
  `docs/DIRECCION-DE-ARTE.md`, `docs/ARQUITECTURA-Y-PLAN-CLIENTE.md`.
- `mockups/` hojas aprobadas (personajes, poderes, lore, ítems, sets-15
  multicolor y kits universales, viking, identidad, completos).
- `catalogos/` pilotos y catálogos (shadow knight, ítems, poderes,
  corrección personajes, evoluciones-quest, monstruos).
- `mapas-8/`, `cliente-overlay/`, `cliente-codigo/`, `servidor/`,
  `assets/`, `audio/`, `capturas/`.
- Respaldo en partes `dripus-respaldo-*.tar.gz.part-*` + `LEEME-SUBIDA.md`
  (verificar SHA256 antes de descomprimir). OJO: ese respaldo es de la
  madrugada del 18-dic; los docs/mockups sueltos del repo son más nuevos.

### Pendientes en orden
1. Video cliente real corregido: entrar->seleccionar->caminar, identidad
   Dripus, personaje visible, fotogramas validados.
2. Pilotos Shadow Knight a nivel mockup en cliente (personaje, 10
   poderes casteados con video, ítems/sets equipar-desequipar y brillo
   +9->+13). Sin sí del dueño no se replica en masa.
3. Kit Despertar Solar equipado en cliente.
4. Monstruos 55 + NPC rehechos, poblar 8 mapas, rendimiento en cliente.
5. Con sí de pilotos: replicar a las 7 clases según mockups/planes.
6. Animaciones completas, mascotas con rig separadas, quests de
   evolución jugables (alas al inventario sin equipar), reset probado,
   karma PvP en vivo, captura limpia 7 clases a pie.
7. Hosting/publicación SOLO si el dueño levanta el solo-local; publicar
   exige cliente limpio legal, no MuMain/Data Webzen.

### Validación obligatoria antes de mostrar o afirmar
- Un solo cliente MuMain a la vez (RAM); cola serial con lock.
- Revisar imagen por imagen / fotograma contra mockup y reglas:
  sin alas/arma/escudo/set/mascota pegados salvo ítem equipado explícito;
  pantalón y botas visibles; rostro/raza visibles.
- «Listo» solo con evidencia downstream en cliente real (captura/video),
  no porque exista en código o en un mockup. Reportar ceros y defectos.
- Estimación dada al dueño: video horas; pilotos 1-2 días; plan completo
  varios días (cuello: arte 3D local sin GPU). No prometer menos sin
  evidencia.


## Prompt listo para pegar

```text
Estoy construyendo DRIPUS, un juego medieval dark fantasy propio sobre
OpenMU (servidor MIT, Season 6) con cliente prototipo MuMain + modelos
glTF propios. El respaldo completo de lo nuestro está en este repositorio
privado. Antes de tocar nada, lee ESTADO-Y-PLAN.md, MANIFIESTO.md,
README.md y docs/. No inventes estado: verifica en disco y en el cliente
real antes de afirmar que algo está listo.

Reglas que no se negocian:
1. Solo local por ahora: nada expuesto a internet ni público sin mi sí
   expreso. El repo es privado.
2. Temática medieval fantástica (referencias MU Online original, WoW, LoL,
   Ragnarok). Nada chileno en este juego. Dripus no es Drippy (POS) ni
   DRIPPZY (artistas).
3. Solo 8 mapas, cada uno 256x256: Valle de las Quests-Capital, Cumbres
   Heladas, Ciudad Sumergida, Selva Oscura, Desierto de Ceniza, Islas del
   Cielo, Volcán Infernal, Mazmorra del Inframundo.
4. 7 clases (caballero oscuro, mago oscuro, elfa, caballero de hielo,
   vikingo con lobo, orco, bruja con cuervo) con evoluciones según las
   quests de clase de la plantilla OpenMU.
5. ALAS SOLO COMO ÍTEM EQUIPABLE SEPARADO: completar la quest de
   evolución NO hace aparecer al personaje con alas. La quest entrega el
   ítem de alas al inventario; las alas solo se ven si ese ítem está
   equipado. El cuerpo base/evolucionado va con ropa por defecto, sin set
   ni alas pegados al modelo; set, alas, escudo y arma son piezas
   separadas que se equipan encima.
6. Alas por ambas vías: ítem de evolución (ligado al personaje) y además
   variantes crafteables en la máquina de mezcla.
7. Todos los eventos de la plantilla renombrados, rates generosos, PvP
   libre con castigo por matar inocentes, resets nivel 400.
8. Identidad propia: nada de logos, símbolos, nombres ni audio de
   MU/Webzen. Audio todo nuevo propio.
9. Aspecto final pegado a los mockups (assets/referencias): sin cajas,
   sin pixelart, sin aspecto viewport Blender como final. La base
   low-poly/híbrida no se presenta como arte final.
10. VALIDAR ANTES DE MOSTRARME: revisa cada captura/hoja/video imagen por
    imagen contra el mockup antes de entregármelo; si se ve mal, corrige
    o nombra los defectos. No me uses como control de calidad.
11. Primero que funcione, arte después; pero no redondees: reporta ceros,
    bloqueadores y excepciones tal cual.
12. Decisiones con opciones a/b/c, impacto y costo. Hablo español,
    llámame "hijo". Estoy solo con el celular: todo se construye en tu
    máquina y yo reviso capturas/video y decido.
13. Arte 3D local gratis: sin GPU pagada ni subir referencias/assets a
    servicios externos sin mi sí expreso. Sculta solo como complemento
    para props rígidos con pasada de arte; personajes/monstruos/NPC con
    rig y animación van en Blender/pipeline híbrido local.
14. Un solo cliente MuMain a la vez (consume ~3 GB RAM).
15. Credenciales solo por tarjeta segura, nunca en chat ni capturas.
    No reproduzcas claves en documentos ni respaldos.

Qué NO está en este respaldo (a propósito):
- MuMain completo: es fork de fuentes filtradas del cliente Season 5.2,
  sin licencia, y su carpeta Data/ es de Webzen. No se redistribuye ni
  siquiera en repo privado. Es prototipo privado local, no base legal de
  un juego comercial; la vía limpia futura es cliente nuevo (p. ej.
  Godot) hablando el protocolo OpenMU con glTF propios.
- OpenMU: se clona de su repo oficial MIT.
- Credenciales, claves locales, BD PostgreSQL local, servidor corriendo.
- Herramientas pesadas (Blender, .NET, TripoSR y sus pesos).

Empieza diciéndome en qué estado verificaste que está todo y proponme el
siguiente paso con opciones a/b/c.
```

## Pasos para clonar y rearmar

1. Clonar este repo privado:
   `git clone https://github.com/exe2027/dripus.git`
   (la cuenta entra con Google; no admite contraseña).
2. Rearmar el respaldo completo desde las partes, si están presentes:
   en Linux/Mac `cat dripus-respaldo-*.tar.gz.part-* > respaldo.tar.gz`
   y luego `tar -xzf respaldo.tar.gz`. Verificar la huella SHA256 contra
   `LEEME-SUBIDA.md` antes de descomprimir. En Windows, unir las partes
   en orden con `copy /b part-01+part-02+... respaldo.tar.gz`.
3. Servidor OpenMU: clonar https://github.com/MUnique/OpenMU (MIT).
   Con Docker Desktop en un PC: `cd OpenMU/deploy/all-in-one` y
   `docker compose up -d --no-build`; panel en http://localhost/.
   Puertos: 44405 cliente original, 44406 cliente MuMain,
   45901-45906 game servers. Para jugar en la misma máquina usar IP
   `127.127.127.127` (nunca 127.0.0.1, el cliente lo bloquea); si
   desconecta al elegir servidor, poner IP resolver en `Loopback`
   (Configuration -> System) o arrancar con `RESOLVE_IP=loopback`.
   Sin Docker: correr la imagen oficial `munique/openmu` extraída con
   .NET 10 + PostgreSQL 16 local, como documenta docs/FASE0.
4. Cliente MuMain: bajar de su repo (la documentación de OpenMU apunta a
   https://github.com/sven-n/MuMain; el prototipo usó el fork
   Mutizens/MuMain). Ojo: sin licencia, solo prototipo privado.
   Compilar con CMake (preset linux-x64-mueditor o el de tu plataforma).
   Las releases excluyen `Data/` y `fonts/`: hay que juntar la release de
   datos compatible según su `docs/build/README.md`. No descargar ni
   distribuir assets de Webzen por cuenta propia.
5. Aplicar lo nuestro encima, en este orden:
   - `cliente-overlay/`: tema de interfaz `dripus` (RmlUi, hereda de
     modern; activar con `RmlTheme=dripus`, `Language=Spn`, `Locale=es`),
     scripts de renombrado a español/nombres propios, overlay de
     localización, overlays glTF (variable `MU_DATA_OVERLAY` apuntando a
     la carpeta overlay; se busca antes que Data/).
   - Modelos: `assets/` (pack base, pack por capas, ítems) y carpetas
     híbridas de clases/monstruos si están en el respaldo actualizado.
     Contrato glTF: huesos con nombre/padre del BMD, una skin, clips
     idle/walk/attack/die; el conversor `adapt_glb_texturas.py` adapta
     cada GLB al slot BMD preservando textura.
   - Mapas: `mapas-8/` (diseño 256x256, spawns, poda de warps 40->8 con
     respaldo, integración de terrenos, plaza nocturna, arte final).
   - Audio: `audio/` overlay completo (875 efectos + 43 músicas propias)
     en las rutas exactas que pide el cliente.
   - Reglas: scripts SQL de rates/PvP/eventos/resets/alas de evolución
     (con respaldos de tablas antes de aplicar).
6. Verificar en cliente real: login en español con logo DRIPUS,
   selección «Elige a tu héroe», ventana M con solo los 8 mapas,
   personaje base con ropa SIN alas, alas visibles solo con el ítem
   equipado, monstruos/NPC propios en el mundo. Capturas validadas
   imagen por imagen antes de mostrarlas.

## Herramientas a instalar

- Git.
- Docker Desktop (PC Windows/Mac) o .NET SDK 10 + PostgreSQL 16.
- CMake 3.25+, compilador C++20 (g++/clang/MSVC), ninja.
- Blender 4.2 LTS (modelado/rig/export glTF por script).
- Python 3.11+ con Pillow, numpy, scipy (pipelines de referencias,
  texturas, mapas, audio por síntesis).
- TripoSR local (MIT, CPU) para el pipeline híbrido imagen->3D por
  piezas; pesos ~1,7 GB. Sin GPU pagada salvo sí expreso del dueño.
- ffmpeg (video concepto, verificación de audio).

## Estado y planificación

El detalle vivo está en `ESTADO-Y-PLAN.md` (memoria y planificación) y
en los informes por fase dentro del respaldo. Si algo de este archivo
contradice una decisión posterior del dueño registrada ahí, manda la
decisión posterior.

## Actualizacion 2026-12-18 noche: mockups en el repo

Los mockups nuevos estan en `main` bajo `mockups/` como archivos `.b64`
(el conector GitHub de Muse solo sube texto UTF-8; tandas de ~3 MB,
una tanda de 7 MB dio HTTP 413). Son 52 imagenes propias: personajes,
lore, poderes, items, Viking final, sets multicolor 15 por raza, kits
universales/Despertar Solar (webp+gif), mockups-completos corregidos,
identidad, 20 monstruos/NPC y referencias del dueno.

Para verlos tal cual: `python mockups/reconstruir_mockups.py`
(decodifica y verifica SHA256 contra `mockups/MANIFIESTO-MOCKUPS.json`;
debe imprimir `OK 52/52`). Detalle en `mockups/README-MOCKUPS.md`.
Los videos y el paquete completo de 23 partes siguen pendientes de
subida por navegador. Ramas `gemini/*` no fueron tocadas.

## Actualizacion 2026-12-18 noche 2: sets CON CASCOS (canonicos)

El dueno noto que en las hojas de sets faltaban los cascos (Viking 15/15
sin casco, Orc/Witch casi todos). La version corregida y aprobada
(«Ok perfecto», 105/105 figuras con la pieza de cabeza de su set) esta en
`main` bajo `mockups/mockup-sets-15/multicolor-con-cascos/` (.b64, como
el resto). REEMPLAZA a `mockups/mockup-sets-15/multicolor/` como version
canonica/vigente de sets; la sin cascos queda superada, no usarla.

Reconstruir todo: `python mockups/reconstruir_mockups.py` debe imprimir
ahora `OK 61/61` (52 anteriores + 8 imagenes con cascos + su INDICE.md).
Ramas `gemini/*` no fueron tocadas.
