# Frente 0 - Inventario total con porcentaje

Rama: `opencode/frente-0-inventario`, creada desde `main` actualizada (`814be71`).

## Entregado en esta rama

- `respaldar_cliente.py`, `restaurar_cliente.py`, `RESPALDO-Y-RESTAURACION.md`,
  `respaldo-cliente-2026-12-19.json` (+ `.jsonl` con el manifiesto SHA-256):
  respaldo local verificado de 15.240 archivos (4.045,8 MiB) y restauracion
  probada de punta a punta antes de tocar el cliente.
- `inventariar.py`: inventario reproducible en solo-lectura sobre `MuMain/Data`
  contra el archivo pristino local `MuMain/mumain-data.tar.gz`.
- `INVENTARIO-FRENTE-0.md`: reporte por categoria con conteos, `%` por item y
  definiciones; `inventario-activos-2026-12-19.json` (totales) y `.jsonl`
  (una fila por archivo activo: categoria, ruta, estado, origen, bytes, SHA-256).
- `capturar_linea_base.py` + `capturas-linea-base/01..10-*.png`: capturas de
  cliente real Windows (login, lista de servidor, formulario, seleccion, mundo
  con HUD, inventario, stats, ventana de viaje, mapa Tab, chat) tomadas sin
  errores/fatal/TurboJPEG en log (`[LOG] errores/fatal/tj: 0`).

## Resumen del inventario (8.832 archivos activos)

| Categoria | Total | Reemplazado | Provisional | Pendiente MU |
|---|---:|---:|---:|---:|
| Personajes (7 clases x formas/evoluciones) | 1.113 | 0 | 442 (39,71 %) | 671 (60,29 %) |
| Sets e items | 1.322 | 0 | 228 (17,25 %) | 1.094 (82,75 %) |
| Monstruos | 950 | 0 | 120 (12,63 %) | 830 (87,37 %) |
| NPC | 335 | 0 | 34 (10,15 %) | 301 (89,85 %) |
| Interfaz | 1.682 | 0 | 165 (9,81 %) | 1.517 (90,19 %) |
| Mapas y objetos | 1.534 | 0 | 185 (12,06 %) | 1.349 (87,94 %) |
| Efectos y poderes | 725 | 0 | 26 (3,59 %) | 699 (96,41 %) |
| Textos y localizacion | 236 | 0 | 11 (4,66 %) | 225 (95,34 %) |
| Sonidos y musica | 931 | 0 | 930 (99,89 %) | 1 (0,11 %) |
| Otros / metadatos tecnicos | 4 | 0 | 0 | 4 (100 %) |
| **TOTAL** | **8.832** | **0 (0,00 %)** | **2.141 (24,24 %)** | **6.691 (75,76 %)** |

- **reemplazado = 0** mientras no haya integracion + captura en rama + juicio
  del dueno. El registro `reemplazados-aprobados.txt` esta vacio a proposito.
- **provisional** = distinto a la plantilla o agregado propio, aun sin juicio
  del dueno o con metodo temporal (incluye todo lo hecho con rampa de
  luminancia en oleadas previas; no se declara final).
- **pendiente MU** = identico byte a byte a la plantilla original.

## Defectos de interfaz vistos en la linea base (pasan al frente de interfaz)

De las capturas reales `05` a `10`:

1. HUD: orbes grandes pero planos (sin marco ornamentado ni gema), barra de
   skills/pociones con marcos simples; labels SD/AG en pildoras simples.
2. Inventario: panel estrecho con grilla oscura plana y titulo diminuto;
   `Establecer opcion / Opcion de enchufe` se recorta arriba; el panel de
   stats queda cortado por el borde derecho de la pantalla.
3. Ventana de viaje (M): pegada al borde izquierdo, columnas sin separacion
   (`CumbresHeladas40`), encabezados cortados y boton Cerrar rojo plano.
4. Mapa Tab: fondo cuadrado con marco viejo de plantilla asomando en las
   esquinas inferiores; HUD y otras ventanas quedan por encima.
5. Chat: barra de botones aceptable pero iconos simples y sin panel de marco;
   top bar (SHOP/CHAR/INV/FRIEND/MENU) son rectangulos planos.
6. Login/seleccion tienen arte propio decente; el resto de pantallas no.

Estos puntos se atacan en la rama `opencode/frente-4-interfaz`.
