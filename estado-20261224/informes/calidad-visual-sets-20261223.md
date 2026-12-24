# Calidad visual sets — repintado fiel a la fuente 2D, 2026-12-23

![2D vs antes vs despues](hoja-2d-antes-despues.jpg)

## Diagnóstico medido (el usuario tenía razón)
- **Saturación acumulada**: Kaggle post ×1.22 + HD ×1.38 + v6 ×1.15 ≈ ×1.93.
  Saturación mediana textura v7 0.50–1.00 por pieza vs fuente 2D 0.12–0.41
  (viking armadura 0.50 vs 0.12; casco 0.98 vs 0.34; shadow botas/casco 1.00
  vs 0.29/0.26). Resultado: pelaje marrón → naranja, gemas turquesa → cian
  neón, oro → amarillo, shadow blanco/rojo/azul → verde/azul eléctrico.
- **Emissive turquesa** [0.05,0.16,0.15] en las 5 piezas lavaba el color
  propio con tinte de paleta global.
- **Contorno inverted-hull 1.5** engrosaba y borraba separación de piezas;
  engrosado XZ (hasta ×1.32 guantes) deformaba proporciones.
- Posterizado 14 + contraste local = moteado, sobre todo piernas/botas.

## Arreglo v8-fiel (`repintar_sets.py`, 7 sets, receta reusable para 140)
Por pieza contra su imagen 2D fuente: desaturación hacia paleta fuente
(factor según saturación p90 fuente), suavizado mediana+gaussiana que
conserva detalle fuerte (grabados), delineado suave en bordes, sombras
levantadas levemente, **sin emissive**, contorno acercado 55% (más fino)
y marrón oscuro, engrosado revertido a la mitad. Pesos/hueco botas v7
intactos. GLB en `glb/*-completo-v8-fiel.glb` (48–62 MB, texturas viejas
quedan embebidas sin uso: compactar antes de empaquetar).
Saturación mediana viking: armadura 0.50→0.26 (fuente 0.12), botas
0.92→0.61 (0.39), casco 0.98→0.67 (0.34), guantes 0.76→0.45 (0.41),
pantalón 0.59→0.32 (0.25). Shadow: 0.73–1.00→0.23–0.83. Detalle en
`stats-repintado.json`; paletas por pieza en la hoja.

## Validado en cliente real
1920×1080 HD plaza Capital +0 (sin quemado), viking y shadow v8 frente,
caminando ida/vuelta y orbital F9 (`capturas/`). En la hoja: viking se
lee acero gris + pelaje marrón + gemas turquesa como su 2D, piezas
distinguibles y botas separadas; shadow se lee set blanco/rojo/azul con
casco y piezas, ya no monstruo verde. BD restaurada: hash igual, 0 ítems
distintos, posición 124,114; config/PlayerZoom/texturas restaurados.
Prioridad aplicada: el set manda; personaje/cara quedan cubiertos por el
casco como en la fuente.

## Honesto / techo
- Aún más saturado que la fuente en casco/botas (fondo de islas UV cuenta
  en la medición y el Paint original ya venía ×1.22 posterizado).
- Piernas/botas siguen algo moteadas de cerca: el filtro limpia, no
  repinta manchas; el techo real es regenerar Paint sin post de
  saturación/posterizado o con imagen fuente mayor.
- Solo viking y shadow fotografiados en cliente; otros 5 sets con misma
  receta y medición numérica, sin captura propia.
- Capturas antes con luz verde del overlay de otro frente y después
  cálida: el entorno difiere, el color del set es comparable igual.
- Suelo hexágono, banner y objeto en primer plano siguen ajenos.
