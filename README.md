# DRIPUS

Juego medieval dark fantasy propio, construido sobre el servidor open source
[OpenMU](https://github.com/MUnique/OpenMU) (MIT, Season 6) como plantilla de
sistemas, con todo lo visible rehecho: personajes, monstruos, NPC, ítems,
mapas, interfaz, nombres en español y audio 100% propio.

Referencias de estilo: MU Online original como ancla visual, con WoW, LoL y
Ragnarok como referencias secundarias. Diseños y nombres propios; ningún asset
de Webzen forma parte de este repositorio.

## Diseño cerrado

- **7 clases con evoluciones** (base sin alas → alas medianas → alas épicas):
  caballero oscuro, mago oscuro, elfa, caballero de hielo, vikingo (con lobo),
  orco y bruja (con cuervo).
- **Sistema por capas**: cuerpo con ropa por defecto; encima se equipan set,
  alas, arma y escudo como ítems separados. La evolución es el tier de equipo.
- **Solo 8 mapas, todos 256×256 tiles**: Valle de las Quests (quests/capital),
  Cumbres Heladas, Ciudad Sumergida, Selva Oscura, Desierto de Ceniza, Islas
  del Cielo, Volcán Infernal y Mazmorra del Inframundo.
- **Audio todo nuevo**: 918 archivos generados por síntesis local reemplazan
  cada ruta de audio que el cliente pide. Nada heredado suena.
- Primero que funcione, arte después. Aspecto final sin cajas ni pixelart:
  modelo MU original, no lo mismo pero tampoco tan diferente.

## Estado por fases (18-dic-2026)

- **Fase 0 — completa y verificada**: servidor OpenMU local andando sin Docker
  (panel localhost, puertos 44405/44406 y 45901–45906), cliente compilado con
  editor, login y personaje dentro del mundo moviéndose. Ver
  `docs/FASE0-RESULTADO.md`.
- **Renombrado — aplicado por datos**: servidor «Dripus», 37 mapas de plantilla
  renombrados (luego podados a 8), 423 monstruos/NPC, 922 ítems y 399 skills
  en español. Overlay de localización con 372 reemplazos listo para la próxima
  compilación. Ver `cliente-overlay/renombrado/RENOMBRADO.md`.
- **Poda a 8 mapas — datos listos**: `mapas-8/PODA-A-8.md` y `podar_a_8.py`;
  paso servidor identificado (un UPDATE sobre `config."WarpInfo"` dejando
  warpables solo los 8 mapas + reinicio), pendiente de aplicar con el servidor
  en pausa.
- **Fase 1 — interfaz en curso**: tema RmlUi propio en
  `cliente-overlay/tema-interfaz-dripus/` (HUD con orbes rojo/azul, login y
  selección con identidad Dripus), capturas en `capturas/`.
- **Fase 2 — glTF en curso**: golem de piedra como primer monstruo propio vía
  overlay en `cliente-overlay/fase2-gltf/`, con scripts de adaptación y
  validación.
- **Assets base listos**: 43 piezas v1 (7 clases ×3 evoluciones, 16 monstruos,
  4 NPC, 2 mascotas), pack v2 por capas (7 cuerpos + 149 piezas de equipo),
  182 ítems con iconos y 16 armas 3D, base de los 8 mapas con spawns.
  Es base low-poly de prototipo, no arte final.

## Retomar en otra máquina

Leer primero `HANDOFF-RECONSTRUCCION.md` y `ESTADO-Y-PLAN.md`.
Inventario y verificación del paquete: `MANIFIESTO.md` y
`scripts/verificar_respaldo.py`.

## Qué hay en este repo

- `docs/` — arquitectura y plan del cliente, auditoría + lluvia de ideas,
  dirección de arte, resultado Fase 0, guía Docker Desktop para PC.
- `assets/` — modelos .glb propios (personajes, monstruos, NPC, equipo por
  capas, armas), iconos de ítems, prueba Sculta, mockups de referencia.
- `audio/` — pack propio (temas de ingreso y plaza, 12 SFX, demo), overlay
  completo de reemplazo (875 efectos + 43 músicas), generadores y manifiesto.
- `mapas-8/` — diseño de los 8 mapas 256×256: heightmaps, caminabilidad,
  minimapas, spawns, generador, verificador y poda.
- `cliente-overlay/` — todo lo nuestro que va encima del cliente: tema de
  interfaz, scripts de renombrado y poda, overlay de localización, overlay
  glTF del golem.
- `mockups/` — mockups aprobados: sets 15 por raza (multicolor/únicos),
  kits universales, poderes, ítems, identidad, referencias monstruos.
- `catalogos/` — pilotos propios: Shadow Knight por capas/cuerpos,
  ítems y poderes Shadow Knight, evoluciones quest, corrección
  personajes, monstruos.
- `capturas/` y `video-concepto-dripus.mp4` — evidencia visual y video
  concepto ingreso → selección → plaza → mapa.

## Cómo reconstruir

Este repo guarda **solo lo nuestro**. El motor se baja de sus fuentes
originales; nada ajeno se redistribuye aquí.

1. **Servidor**: clonar https://github.com/MUnique/OpenMU (MIT). Con Docker
   Desktop: `cd OpenMU/deploy/all-in-one && docker compose up -d --no-build`,
   panel en http://localhost/. Sin Docker: imagen oficial `munique/openmu`
   extraída y corrida directa con .NET 10 + PostgreSQL local, como detalla
   `docs/FASE0-RESULTADO.md`. Clave del arranque local: `RESOLVE_IP=loopback`
   (sin eso anuncia la IP pública y el cliente se desconecta tras elegir
   servidor). La BD se inicializa sola en Season 6 con cuentas de prueba de la
   plantilla de OpenMU (ver su documentación; aquí no van claves).
2. **Cliente**: el cliente que la documentación de OpenMU indica es MuMain
   (puerto 44406; el cliente original Season 6 usa 44405 con el launcher de
   OpenMU). Bajarlo de su repo original y compilar con CMake + .NET 10 SDK
   (preset Linux con editor: `linux-x64-mueditor`, `BUILD_TESTING=OFF`).
   Para jugar en la misma máquina usar IP `127.127.127.127`, nunca `127.0.0.1`.
   **Advertencia de licencia**: MuMain es un fork de fuentes filtradas sin
   licencia y su carpeta `Data/` es contenido de Webzen; sirve como prototipo
   privado local, no como base legal de un juego comercial. La vía limpia
   futura es un cliente nuevo hablando el protocolo OpenMU con glTF propios.
3. **Aplicar lo nuestro encima del cliente**, en este orden:
   - Audio: `audio/scripts/instalar_reemplazo.sh` instala el overlay completo.
   - Renombrado: `cliente-overlay/renombrado/renombrar_datos.py` sobre la
     carpeta `Data/` del cliente; el overlay de localización se aplica
     reconfigurando CMake con `MU_LOCALIZATION_OVERLAY_DIR` y recompilando.
   - Poda a 8 mapas: `mapas-8/podar_a_8.py` + el UPDATE servidor de
     `mapas-8/PODA-A-8.md`.
   - Interfaz: copiar `cliente-overlay/tema-interfaz-dripus/` a
     `Data/Interface/RmlUi/themes/dripus/` y seleccionar el tema.
   - Modelos: overlay glTF de `cliente-overlay/fase2-gltf/` vía
     `MU_DATA_OVERLAY`; el resto del pack está en `assets/`.
4. **Herramientas** (no van en el repo, se reinstalan): Blender 4.2.3 LTS
   portable para los generadores de assets, .NET 10 SDK, CMake, ninja, clang.

## Reglas del proyecto

- Solo local por ahora: nada expuesto a internet ni público.
- Sculta solo como complemento para props/arquitectura/armas rígidas, siempre
  con pasada de arte estilo MU; personajes y animación van en Blender.
- Ninguna pieza se da por final sin compararla contra los mockups de
  `assets/referencias/`.
