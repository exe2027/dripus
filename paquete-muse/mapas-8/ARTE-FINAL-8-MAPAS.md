# DRIPUS — Arte final 8 mapas (18-dic-2026)

Pasada de arte por bioma aplicada en datos (ambas copias de Data), validada en
cliente real serial (cliente fresco por mapa, 16 capturas revisadas imagen por
imagen, dos iteraciones de corrección tras ver capturas). Solo local.

## Qué se hizo
- Scripts idempotentes `arte_final_a.py` (Capital/Islas/Mazmorra),
  `arte_final_b.py` (Cumbres/Sumergida/Selva), `arte_final_c.py`
  (Desierto/Volcán + moods Look.json 8 mapas). Respaldo previo en
  `respaldo-antes-arte-final/{a,b,c}/`. `.att` caminabilidad intacta.
- Texturas tile pintadas multicapa por bioma (adoquín irregular, nieve/hielo,
  teal sumergido con cáusticas, selva, arena dunas, nube con volumen, ceniza/
  basalto/lava, losas mazmorra), sin grilla 32px ni damero de slots.
  Se pintan a 512 y se instalan a **256×256**: a 512 el cliente saturaba
  memoria (3,5 GB en selección, login timeout); a 256 entra y captura bien.
- Lightmaps por bioma + moods Look.json dentro de rango válido (Capital
  nocturno cálido, Cumbres frío, Sumergida azul profundo, Selva verde oscuro,
  Desierto atardecer, Islas luminoso, Volcán oscuro lava, Mazmorra oscuro).
- Objetos: poda fuera de contexto (gusano Selva, cristal/máquina Volcán,
  aurora/muros Cumbres, pulpo/barco Sumergida, signs flotantes Capital,
  pilares blancos Islas) y contexto añadido cerca de vistas (puestos/faroles/
  fuente Capital, fogata/pinos Cumbres, coral/columnas Sumergida, antorchas
  Selva/Mazmorra, campamento Desierto, muros/lava Volcán).
- Correcciones tras primera captura: anillo agua fuente (damero azul) fuera,
  tablones Islas 4516→408 tiles solo puentes, Volcán fortaleza aclarada y
  lava visible en vista, Desierto sin mancha quemada, Selva oscurecida.

## Evidencia
- `capturas-arte-final/hoja-arte-final-8-mapas.jpg` (16 capturas, 2 por mapa)
- `capturas-arte-final/comparacion-mockup-vs-capital.jpg`
- Capturas individuales `capturas-arte-final/0*.png`, previews por frente.

## Defectos que quedan (vistos, no redondeados)
- **No es nivel mockup**: plaza Capital sigue vacía en encuadre frente al
  mockup lleno (casas fuera de cámara, pilar marrón de casa a la derecha,
  fuente moteada sin agua azul luminosa, sin niebla/brasas).
- Bordes zigzag de tile visibles en Selva/Islas/Desierto oasis (transición
  capa2 suaviza pero la grilla de tiles se lee en diagonal).
- Cumbres aldea sin casas (tipos casa son fragmentos, podados); nieve azul
  algo plana en valle. Sumergida sin coral legible en cuadro, rocas grandes.
- Selva templo sin estructura de templo en cuadro; Desierto campamento con
  ataúdes/cajas grandes y haz de luz raro; Islas pasto claro plano, nube
  apenas visible en bordes, lluvia/remolinos heredados.
- Volcán fortaleza oscura y vacía en cuadro (lava sí visible en vista lava);
  Mazmorra entrada morada vacía, antorchas apenas en bordes.
- Personaje de captura con glow +15 y montura Fenrir: no es captura limpia.
- Captura sin overlay glTF (con overlay el cliente no entraba por memoria):
  personaje de plantilla en estas capturas, no el híbrido Dripus.

## Estado
Servidor OpenMU + Postgres locales corriendo (panel 127.0.0.1:8080 HTTP 200),
cliente cerrado. Nada expuesto a internet.
