# Catálogo de alas — 5 capturas del usuario (2026-12-22)

Sí, se pueden hacer: con el mismo flujo de los sets (imagen hand-painted propia →
modelo 3D en masa Kaggle → pintura por capas → ítem equipable separado).
Las capturas son solo referencia visual de variedad; no se descargó ningún
asset y las versiones serán propias, con nombre Dripus, sin copiar diseños
ni nombres de la tienda.

## Conteo
- **45 ítems catalogados**: 35 alas + 10 capas, 9 por página (páginas 2, 3, 4, 5 y 6 de 9 de la tienda).
- La tienda tiene 9 páginas: faltan las páginas 1, 7, 8 y 9 si el usuario las manda.
- 16 marcadas como kit universal (cualquier clase), el resto calza por clase.
- Página 4 sumada 2026-12-22 (ala-37 a ala-45): 4 capas + 5 alas; cierra los huecos tier 1-2 de Shadow Knight, tier 1 de Dark Sage y tier 1 de Viking.
- Nombres con `*` en el catálogo: se leen parciales en la captura (tapados por el borde de la tarjeta).

## Mapeo a nuestro plan (35 alas/capa = 5 tiers × 7 clases + kits universales)
| Clase | Catalogadas | Tiers cubiertos | Hueco |
|---|---|---|---|
| Shadow Knight | 5 | 1,2,3,4,5 | — completo |
| Dark Sage | 7 | 1,2,3,4,4,5,5 | — completo (sobran 2 → universal) |
| Elf Huntress | 6 | 1,2,3,4,5,5 | — completo (sobra 1 → universal) |
| Ice Knight | 6 | 1,2,3,4,4,5 | — completo (sobra 1 → universal) |
| Viking | 6 | 1,2,3,4,5,5 | — completo (sobra 1 → universal) |
| Orc Brute | 5 | 1,2,3,4,5 | — completo |
| Witch | 6 | 1,2,3,3,4,5 | — completo (sobra 1 → universal) |
| Universal | 4 (+12 marcadas) | — | kits |

Con 45 referencias el plan de 35 (5 tiers × 7 clases) queda cubierto
completo, sin huecos; las 10 sobrantes alimentan kits universales.

## Archivos
- `catalogo.json` / `catalogo.csv`: 45 filas con página, nombre referencia,
  nombre Dripus, tipo, colores, forma, material, clase, tier, kit universal,
  prompt de espalda y prompt frontal, y ruta de imagen esperada.
- `generar_catalogo.py`: regenera ambos desde la tabla.

## Prompts para masa Kaggle
Cada fila trae `prompt_espalda` (principal: alas desplegadas vistas de
espalda, sin personaje, fondo gris plano, hand-painted diffuse-only) y
`prompt_frontal` (control). Para generar 3D se usa **una imagen por ítem**,
la de espalda desplegada, porque el slot se ve desde atrás en cámara
isométrica; la frontal sirve para validar simetría. Capas: mismo prompt,
capa desplegada sin personaje (2 referencias venían con personaje puesto:
«Wings of Angel and Devil» y «Control Cloak»; se genera la capa sola).

## Tanda piloto recomendada (10 alas)
Una por clase + universales, mezclando formas para validar el pipeline:
1. ala-02 Alas del Eclipse Rojo — Shadow Knight T5 (pluma oscura)
2. ala-20 Manto de la Polilla Fúnebre — Dark Sage T2 (capa)
3. ala-11 Alas del Arcángel Lavanda — Elf Huntress T5 (pluma suave)
4. ala-08 Alas del Rey Glacial — Ice Knight T5 (cristal)
5. ala-05 Alas del Rey Seráfico — Viking T5 (blanco/dorado)
6. ala-10 Alas del Dragón Verde — Orc Brute T3 (membrana)
7. ala-18 Alas del Cuervo Carmesí — Witch T5 (cuervo, mascota afín)
8. ala-14 Alas del Fénix Solar — universal (fuego)
9. ala-19 Alas de la Mariposa Ámbar — Elf Huntress T2 (mariposa)
10. ala-36 Manto de Luz Azul — Ice Knight T1 / universal (energía)

Validación piloto: imagen generada vs referencia de forma/color, GLB
frente/perfil/espalda, pintado por capas, y captura en cliente equipada
como ítem separado (sin fusionar al cuerpo, se puede desequipar).

## Honesto
- Sin cliente en esta corrida; nada montado aún.
- Las alas grandes con mucha pluma fina pueden salir como masa en 3D a
  10k caras: el piloto mezcla formas justamente para medir eso antes de la masa.
- Precios WCoin de la captura ignorados: no son parte del diseño.
