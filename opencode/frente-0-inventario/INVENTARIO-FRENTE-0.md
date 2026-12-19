# DRIPUS - Frente 0: inventario total del cliente jugable

Generado: 2026-12-19T22:13:23+00:00 (UTC). Solo metadatos locales; ningun archivo de Data se copia al repo.

## Definiciones aplicadas

- **reemplazado**: identidad Dripus integrada en el cliente jugable, capturada en el repo y con juicio del dueno.
- **provisional**: aplicado en el cliente pero sin juicio del dueno o con metodo temporal (incluye la rampa de luminancia).
- **pendiente MU**: identico a la plantilla original; sigue cargando el material de MU.

El `%` se calcula por item dentro de cada categoria; el total se muestra aparte y no mezcla categorias.

## Porcentaje por categoria

| Categoria | Total | Reemplazado | % reemplazado | Provisional | % provisional | Pendiente MU | % pendiente |
|---|---:|---:|---:|---:|---:|---:|---:|
| Personajes (7 clases x formas/evoluciones) (`personajes`) | 1113 | 0 | 0.00% | 442 | 39.71% | 671 | 60.29% |
| Sets e items (`sets_items`) | 1322 | 0 | 0.00% | 228 | 17.25% | 1094 | 82.75% |
| Monstruos (`monstruos`) | 950 | 0 | 0.00% | 120 | 12.63% | 830 | 87.37% |
| NPC (`npc`) | 335 | 0 | 0.00% | 34 | 10.15% | 301 | 89.85% |
| Interfaz (`interfaz`) | 1682 | 0 | 0.00% | 165 | 9.81% | 1517 | 90.19% |
| Mapas y objetos (`mapas_objetos`) | 1534 | 0 | 0.00% | 185 | 12.06% | 1349 | 87.94% |
| Efectos y poderes (`efectos_poderes`) | 725 | 0 | 0.00% | 26 | 3.59% | 699 | 96.41% |
| Textos y localizacion (`textos`) | 236 | 0 | 0.00% | 11 | 4.66% | 225 | 95.34% |
| Sonidos y musica (`sonidos`) | 931 | 0 | 0.00% | 930 | 99.89% | 1 | 0.11% |
| Otros / metadatos tecnicos (`otros`) | 4 | 0 | 0.00% | 0 | 0.00% | 4 | 100.00% |
| **TOTAL** | **8832** | **0** | **0.00%** | **2141** | **24.24%** | **6691** | **75.76%** |

## Base del calculo

- Archivos totales en `MuMain/Data`: 15099.
- Archivos activos inventariados: 8832.
- Excluidos por no cargarse: 6267 (mundos/objetos fuera de los 8 mapas activos [1, 2, 3, 8, 9, 11, 34, 39] y carpeta interna `_respaldo-dripus-sk`).
- Archivos de plantilla ausentes en el cliente: 0.
- Estado `provisional` = distinto al archivo pristino del archivo local `mumain-data.tar.gz` o agregado propio (tema, audio, efectos, mapas).
- No hay ningun item en `reemplazado` mientras no exista captura en rama + juicio del dueno (registro `reemplazados-aprobados.txt`).

## Resumen logico (catalogos cargados)

- `items_definiciones`: 922
- `items_grupos`: 16
- `skills`: 399
- `master_skills`: 289
- `master_skill_tree_nodos`: 293
- `poderes_shadow_knight`: 10
- `monster_models`: 295
- `maps_json_entradas`: 37
- `warps_json`: 8
- `mundos_activos`: [1, 2, 3, 8, 9, 11, 34, 39]
- `mapas_activos`: 8

## Evidencia

- `inventario-activos-2026-12-19.json`: totales, porcentajes y faltantes.
- `inventario-activos-2026-12-19.jsonl`: una fila por archivo activo (categoria, ruta relativa, estado, origen, bytes, sha256 actual).
- `inventariar.py`: script reproducible (solo lectura sobre Data y archivo pristino local).
- `respaldar_cliente.py` / `restaurar_cliente.py` y manifiesto del respaldo verificable.

## Pendiente del frente

- Capturas de cliente real de la linea base y registro de juicio del dueno para pasar items de `provisional` a `reemplazado`.
- Repintado sobre patron UV real (Frente 1+) reemplaza el metodo rampa hoy marcado provisional.
