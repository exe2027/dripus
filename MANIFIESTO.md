# Manifiesto del respaldo DRIPUS

Actualizado el 2026-12-18 (frente offline, plan aprobado 20:15).
Carpeta `dripus-repo/` lista para subir a un repositorio GitHub
**privado**. Contiene solo creación propia. **No subido en esta
pasada**: la subida por tandas la ejecuta/verifica el padre.

## Totales medidos (verificación automática)

Comando: `python3 scripts/verificar_respaldo.py`

- **Archivos: 2.345**
- **Tamaño total: 712.159.393 bytes (679,2 MiB)**
- **Ningún archivo > 25 MB** (sin partir, sin LFS): el mayor es
  `video-concepto-dripus.mp4` con 13.364.400 bytes.
- **Sin secretos por patrones**: tokens GitHub/AWS, claves privadas,
  bearer, api-key/secret/token asignados y media-handles = 0. El
  patrón `password/clave asignada` solo da 7 falsos positivos
  («Clave: RESOLVE_IP=loopback», «clave = mismo/nombre»). La clave
  local de BD que reapareció al refrescar `docs/FASE0-RESULTADO.md`
  y las claves de cuentas plantilla en 6 scripts fueron redactadas.
- **Sin rutas heredadas**: rutas con `MuMain` = 0; extensiones
  heredadas/binarias (`.bmd .ozj .map .att .exe .dll .so .log .pyc
  .blend1 .pid`) = 0. Las únicas rutas con carpeta `Data` (920
  archivos) son espejo de destino de overlay con contenido propio:
  875 `.wav` + 40 `.mp3` + 3 `.ogg` de audio propio y 1 `.glb` +
  1 `.json` propios. Ningún archivo de Webzen.
- `cliente-codigo/parche-dripus-cliente.patch` es solo el parche de
  cambios propios (contexto mínimo) para reaplicar sobre un clon
  original obtenido por el dueño; no es la fuente de MuMain.

## Contenido por carpeta

| Carpeta | Archivos | Tamaño | Qué es |
|---|---|---|---|
| `assets/` | 760 | 153,8 MiB | Modelos .glb propios: pack v1, pack v2 por capas, ítems (iconos + armas), prueba Sculta (sin logs), referencias |
| `audio/` | 940 | 95,0 MiB | Pack propio + overlay de reemplazo completo (875 efectos + 43 músicas), generadores |
| `catalogos/` | 412 | 315,8 MiB | Pilotos propios: Shadow Knight capas/cuerpos (.glb/.blend), ítems y poderes Shadow Knight, evoluciones quest, corrección personajes, monstruos híbridos 16+4 (GLB, referencias, overlay v13, capturas, plan 55 tipos) |
| `mockups/` | 98 | 80,0 MiB | Mockups aprobados: sets 15 por raza multicolor/únicos, kits universales, poderes, ítems, identidad, referencias monstruos |
| `cliente-overlay/` | 48 | 14,6 MiB | Tema interfaz Dripus, renombrado/localización, overlay glTF golem |
| `mapas-8/` | 50 | 2,4 MiB | Diseño/scripts/datos propios de los 8 mapas 256×256 (sin binarios de terreno heredados) |
| `capturas/` | 4 | 4,5 MiB | Selección chica de evidencia |
| `docs/` | 19 | 0,2 MiB | Planes, arquitectura, lore/poderes, identidad, fases, coordinación |
| `cliente-codigo/` | 2 | 0,0 MiB | Inventario + parche de cambios propios del cliente |
| `servidor/` | 4 | 0,0 MiB | Reconstrucción OpenMU + SQL propios |
| `scripts/` | 1 | 0,0 MiB | Verificador del respaldo |
| raíz | 7 | 12,8 MiB | README, ESTADO-Y-PLAN, HANDOFF-RECONSTRUCCION, este manifiesto, CONTINUAR-CON-GEMINI-ANTIGRAVITY, .gitignore, video concepto |

## Excluido y por qué

- **MuMain completo + datos de Webzen**: sin licencia / material
  ajeno; se baja del repo original y encima va nuestra capa
  (parche + overlays).
- **OpenMU**: MIT de terceros; se clona del oficial
  (`servidor/RECONSTRUIR-SERVIDOR.md`).
- **Secretos/claves, BD local (`pgdata*`), logs, herramientas**
  (Blender/.NET/CMake), binarios compilados, rootfs/layers de la
  imagen oficial: se crean/reinstalan en cada máquina.
- **Intermedios y duplicados**: `media-generation-*` (metadatos con
  media-handles), frames de video, overlays duplicados de pilotos
  (cientos de .glb repetidos), capturas pesadas de fases,
  `image-to-3d/` (herramienta + modelos de terceros), híbridos
  masivos sin curar y binarios de terreno de mapas
  (`.ozj/.ozt/.map/.att/.bmd`, regenerables con `mapas-8/*.py`).

## Qué falta para la subida (para el padre)

1. Confirmar repo destino privado y rama (en ESTADO-Y-PLAN consta
   `exe2027/dripus`, creado 18-dic; verificar en vivo, no asumir) y
   si es actualización sobre lo ya subido o subida completa.
2. Subir **por tandas** (un commit por carpeta, en este orden):
   raíz+`docs/`+`scripts/`+`servidor/`+`cliente-codigo/` →
   `mockups/` → `catalogos/` → `cliente-overlay/`+`mapas-8/`+
   `capturas/` → `assets/` → `audio/`. Total 679,2 MiB; ningún
   archivo exige LFS (>25 MB: ninguno).
3. Si se usa la API `push_files`, recordar que payloads grandes
   aplican parcial: verificar leyendo de vuelta y comparando
   byte a byte antes de dar por subida cada tanda; los binarios
   (.glb/.wav/.webp) conviene subirlos por git, no por API de texto.
4. Tras subir: clonar/leer de vuelta, correr
   `scripts/verificar_respaldo.py` sobre lo bajado y comparar
   conteos/tamaños con este manifiesto (2.345 archivos,
   712.159.393 bytes, con la salvedad del tamaño de este mismo
   manifiesto si se edita después de medir).
