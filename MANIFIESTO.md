# Manifiesto del respaldo DRIPUS

Generado el 18-dic-2026. Carpeta lista para subir a un repositorio GitHub
privado vacío. Contiene solo creación propia del proyecto.

## Totales verificados

- **Archivos: 1.789**
- **Tamaño total: 273 MB** (281.567.988 bytes)
- **Ningún archivo supera 95 MB** (límite de GitHub por archivo: 100 MB).
  El mayor es `video-concepto-dripus.mp4` con 12,7 MB.
- **Sin secretos**: grep de tokens, claves privadas y la clave local de BD
  sobre todo el árbol = 0 coincidencias. El informe de Fase 0 va redactado
  (sin clave de BD ni de cuentas).

## Contenido por carpeta

| Carpeta | Archivos | Tamaño | Qué es |
|---|---|---|---|
| `assets/` | 780 | 156 MB | Modelos .glb propios: pack v1 (43 piezas), pack v2 por capas (7 cuerpos + 149 equipo), ítems (182 iconos + 16 armas), prueba Sculta, mockups de referencia |
| `audio/` | 940 | 97 MB | Pack propio + overlay de reemplazo completo (875 efectos + 43 músicas), generadores, manifiesto viejo→nuevo |
| `capturas/` | 4 | 4,5 MB | Selección chica: login, selección, hoja Fase 1, personaje en el mundo |
| `cliente-overlay/` | 25 | 1,3 MB | Tema interfaz Dripus, scripts de renombrado, overlay de localización (372 reemplazos), overlay glTF del golem |
| `docs/` | 5 | 76 KB | Arquitectura, auditoría, dirección de arte, Fase 0, guía Docker |
| `mapas-8/` | 31 | 1,3 MB | Diseño 8 mapas 256×256, spawns, generador, verificador, poda |
| raíz | 4 | 13 MB | README, este manifiesto, .gitignore, video concepto |

## Excluido y por qué

- **`MuMain/` completo (3,7 GB)** — fuentes filtradas sin licencia + carpeta
  `Data/` de Webzen (731 MB) + binarios compilados. Material ajeno: no se
  redistribuye. Se baja de su repo original al reconstruir; nuestros cambios
  van como overlay/scripts en `cliente-overlay/`.
- **JSON de datos ya renombrados dentro de `Data/`** — son datos plantilla con
  nombres cambiados; ante duda de autoría quedan fuera. Los scripts de
  renombrado y poda los regeneran en segundos sobre un cliente fresco.
- **`OpenMU/` (204 MB)** — servidor MIT de terceros; se clona de su repo
  oficial. Nuestro aporte es la configuración documentada, no su código.
- **`rootfs-openmu/`, `layers/`, rootfs de prueba (~400 MB)** — imagen Docker
  oficial extraída; se vuelve a bajar de `munique/openmu`.
- **`tools/` (2,2 GB)** — Blender portable y .NET SDK; se reinstalan.
- **Capturas y videos de fases (~155 MB)** — evidencia pesada; queda una
  selección de 4 capturas y el video concepto. El resto se regenera corriendo
  el cliente.
- **Respaldos de datos plantilla** (`respaldo-antes*`), logs, `__pycache__`,
  `config.ini` local y la BD PostgreSQL local — datos ajenos, ruido o estado
  local sin valor de respaldo.

## Nota de estado

Fase 1 (interfaz) y Fase 2 (golem glTF) seguían en curso al generar este
respaldo; se incluyó lo que ya existía en disco (tema dripus completo y
overlay del golem). Al cerrar esas fases conviene refrescar
`cliente-overlay/` y `capturas/` antes de subir.
