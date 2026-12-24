# NPC todos Dripus — 73 únicos por oficio (2026-12-24)

Orden del usuario: «Haz los npc, no iguales, depende de que haga el npc, invéntatelos, hazle sets supongo en vez de cuerpos».

## Hecho y verificado
- **73 NPC inventados, ninguno igual a otro**, repartidos por los 8 mapas: Capital 12, Cumbres Heladas 9, Ciudad Sumergida 9, Selva Oscura 9, Desierto Ceniza 9, Islas del Cielo 8, Volcán Infernal 8, Mazmorra Inframundo 9.
- Cada uno con **set/ropa completa de su oficio** en vez de cuerpo genérico (delantal y guantes de fragua la herrera, bandolera de frascos la alquimista, tabardo rubí el guardia, traje de buzo de latón, manto de corteza el chamán, etc.), herramienta de oficio, **nombre propio y frase** en `catalogo-npc.json`.
- Ejemplos: Bruna Forjaclara, herrera mayor («El acero recuerda cada golpe, hijo»); Kaelith Vane, capitana de la Guardia Rubí; Sibila Redoma, alquimista; Ragna Wolfmother, domadora de grifos; Urzha Chainbreaker, minera de corazón de lava; Casimiro Eco, cobrador menor («Tu nombre suena a deuda»); La Vacante, juez de la silla vacía.
- **73 imágenes individuales** en `imagenes/npc-001-*.png` … `npc-073-*.png`: PNG 1024×1024, fondo plano exacto #808080, personaje de frente centrado ocupando ~86% del alto, hand-painted, sin texto. QA: cobertura de personaje 14–38%, ninguno toca el borde.
- Hoja completa con nombre y oficio: `hoja-completa-73.jpg` (verificada visualmente, 73/73 presentes y distintos).
- **Paquete Kaggle listo**: `dripus-npc-73-kaggle.zip` (3,58 MB, SHA-256 `73924ab3c063c32b48ad82ab08229cb6436b7c9a89c0caf7f47f298b15f55cfc`, zip íntegro verificado): 73 WebP calidad 92 en `npc/`, `runner-corregido.py` (RGBA silueta 86%, misma imagen a forma y Paint 2048, QA dura de color, sin post de saturación), `PILOTO.txt` con 4 piloto (herrera, guardia, alquimista de mareas, cobrador) y `catalogo-npc.json`.

## Honesto
- Las imágenes nacen de 4 hojas 4×5 generadas (celda fuente ~448 px, personaje ~200–350 px de alto) recortadas y escaladas a 1024: sirven para Hunyuan forma+Paint y proyección, no son textura final nativa. Para un NPC protagonista conviene regenerarlo individual en 1024 nativo.
- Desviaciones menores del generador: Lirien Eco salió con cola de sirena, Pluma Real con alas de plumas, algunos domadores traen su animal al lado (lobo, jaguar, grifo, sombra-perro) — en 3D eso puede fusionarse al modelo; si molesta, regenerar esos sin compañero.
- Sin copiar MU: nombres, oficios, sets y frases son propios de Dripus, atados al lore (Gota de Rubí, deuda del nombre, Droins, orbes).
- Falta: piloto 4 en Kaggle, masa 73 GLB, montaje en cliente por slot con nombre/frase en diálogo. No afirmo NPC en cliente todavía.
