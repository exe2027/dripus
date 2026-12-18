# DRIPUS — Planificación definitiva de personajes

> Estado: **para aprobación del usuario** (18-dic-2026). No se produce ningún
> modelo nuevo hasta que este plan se apruebe. Estos personajes serán los
> definitivos del juego: se hacen una vez y bien.
>
> Regla madre, aprendida a la mala: **todo lo equipable es un ítem separado**.
> Alas, arma, escudo y cada pieza de set se ven solo si están equipados.
> La base y las evoluciones de quest se muestran y se construyen SIN ellos.

---

## 1. Las 7 clases y sus evoluciones de quest (plantilla OpenMU)

Verificado en código (`CharacterClassInitialization.cs`, `Quests.cs` Season 6).
No se inventan etapas: se usa la plantilla tal cual.

| Clase Dripus | Plantilla | Evoluciones | Etapas visuales |
|---|---|---|---|
| Caballero Oscuro | Dark Knight | **2** | Base → Evo1 (quest 150) → Evo2 (cadena 380/400) |
| Mago Oscuro | Dark Wizard | **2** | Base → Evo1 (150) → Evo2 (380/400) |
| Elfa | Fairy Elf | **2** | Base → Evo1 (150) → Evo2 (380/400) |
| Bruja | Summoner | **2** | Base → Evo1 (150) → Evo2 (380/400) |
| Caballero de hielo | Magic Gladiator | **1** | Base (nace 2ª clase) → Evo (380/400) |
| Viking | Dark Lord | **1** | Base (2ª clase) → Evo (380/400), **sin lobo en el modelo** |
| Orco | Rage Fighter | **1** | Base (2ª clase) → Evo (380/400) |

- Total etapas de cuerpo: 4×3 + 3×2 = **18**.
- La quest 220 «Gain Hero Status» **no evoluciona** (da +1 punto/nivel); no
  genera etapa visual.
- Qué cambia visualmente al evolucionar (sin ítems), corrección usuario
  18-dic 18:50: **el rostro y la ropa/armadura base de la etapa cambian**,
  manteniendo la identidad de clase/raza; no es el mismo cuerpo con solo
  ítems encima. También postura/porte, pelo/barba/cuernos más marcados,
  acentos de color y gema de clase más intensos. **Nunca alas, nunca arma,
  nunca escudo ni set equipable pegados** (eso sigue siendo ítem separado).
- Nombres propios en inglés aprobados por el usuario (18-dic 18:55), sin
  nombres MU visibles: Shadow Knight→Blade Warden→Blade Sovereign;
  Dark Sage→Soul Sage→Archmage; Elf Huntress→Elf Muse→Elf Queen;
  Ice Knight→Frost Duelist; Viking→Wolf Emperor; Orc Brute→Fist Tyrant;
  Witch→Blood Witch→Void Witch.

## 2. Cuerpo base: ropa de verdad

Cada clase tiene **un cuerpo** con su ropa por defecto (la ropa de verdad,
no un set):

- Sin set, sin alas, sin arma, sin escudo, sin casco pegados.
- Ropa simple y reconocible por clase: parte superior de tela/cuero con su
  color, cinturón, **pantalón y piernas completas**, botas simples o pies
  visibles (ver §5). **Prohibida la túnica larga hasta el suelo en Dark Sage
  y Witch** (corrección usuario 18-dic 18:57): se ve mal con pies sueltos y
  taparía pantalón y botas equipables. Su ropa base es torso + pantalón;
  como máximo faldón corto trasero/lateral que no tape el frente de las
  piernas.
- Del cuerpo quedan siempre: cara, pelo, barba (vikingo), orejas largas
  (elfa), colmillos y mohawk (orco), piel verde (orco).
- La evolución SÍ cambia rostro y ropa/armadura base de su etapa, sin perder
  la identidad de la clase/raza: es una mejora visible, como Elfa → Musa o
  Dark Knight → Blade Knight en la plantilla MU. Cada etapa tiene nombre
  propio Dripus equivalente. Los ítems equipables siguen separados encima.
- Proporciones heroicas tipo MU: hombros anchos, torso en V, cabeza algo
  pequeña (no chibi), manos grandes para leerse en isométrico.

## 3. Capas equipables separadas (ítems)

Cada pieza es un modelo propio, anclado al rig compartido, que se pone y se
quita. Slots por clase y tier (base / evo1 / épico según etapa):

| Slot | Notas |
|---|---|
| Casco | Incluye capucha (mago), sombrero (bruja), corona/cuernos. Ver §6 pelo. |
| Pecho | Con faldón y capa donde corresponda; la capa no tapa las alas equipadas. |
| Hombreras | Grandes, en capas; no deben atravesar cabeza ni alas. |
| Guantes | Manos sobredimensionadas; dedos legibles. |
| Pantalón | Piernas completas; en mago/bruja ver §5. |
| Botas | Siempre visibles al equiparlas, también con túnica (§5). |
| Arma | Emblemática por clase; se ve solo equipada. Mano derecha. |
| Escudo | Solo caballero oscuro, hielo y vikingo. Mano izquierda. |
| Alas | Solo ítem: evo1 medianas, épicas enormes; aleteo propio. Nunca por evolución. |
| Mascota | Lobo exclusivo de Viking y cuervo de Witch: **ítem/entidad separada**, con rig propio. No van en la skin/modelo por defecto, no aparecen al principio ni pegados al personaje; solo aparecen cuando la mascota está equipada/activada (corrección usuario 18-dic 19:27). En el mockup aprobado se ven junto a la evolución solo como referencia de la mascota, no como parte del cuerpo. |

- Equipar = montar la pieza sobre el rig sin offset; desequipar = desaparece.
- Ninguna pieza puede depender de otra para verse bien (probar cada una sola
  y en conjunto).
- Glow de mejora (+0 a +15): el brillo se aplica sobre la pieza equipada;
  debe probarse que no quema la textura a blanco/naranja (falló antes en
  cliente con +15). Capturas de validación siempre a +0 y una a +15.

## 4. Rig, sockets y animaciones

- Un esqueleto compartido por clase (contrato glTF ya probado en cliente:
  huesos BMD + joints extra propios), sockets: cabeza, torso, hombros,
  antebrazos (arma/escudo), piernas, espalda (alas).
- El cliente define **298 acciones `PLAYER_*`**; hoy tenemos 4 clips base
  (quieto, caminar, atacar, morir) reutilizados. Plan de clips por prioridad:
  1. **Imprescindibles:** quieto, caminar, correr, atacar por tipo de arma
     (espada, bastón, arco, hacha), recibir daño, morir, volar con alas.
  2. **Skills:** una pose/animación por familia de skill de cada clase.
  3. **Montura:** sentado y galope (Fenrir/caballo), sin atravesar la montura.
  4. **Gestos:** saludar, sentarse, bailar y demás sociales.
- Alas con huesos propios y aleteo en quieto/caminar/volar; sin alas
  equipadas no hay huesos visibles ni sombra de alas.
- Cada clip se valida con set completo + arma + alas equipados y también
  solo con ropa: sin clipping grave en hombros, faldón, túnica ni capa.

## 5. Piernas, pantalón, botas: sin túnica larga (Dark Sage y Witch)

Corrección usuario 18-dic 18:57: **quitar la túnica larga** a Dark Sage y
Witch. Con túnica y pies sueltos se ve mal, y al equipar pantalón/botas
quedaría tapado o atravesando tela.

- Ropa base = torso de clase + **pantalón completo con piernas y pies**;
  nada de cono de tela hasta el suelo. Faldón solo corto y trasero/lateral.
- Pantalón equipable reemplaza/cubre el base sin tela larga encima; botas
  equipadas visibles completas, sin clipping caminando/corriendo/atacando.
- Lo mismo aplica a faldones largos de otras clases y a la capa.
- Validación obligatoria: render y cliente con pantalón/botas y sin ellos,
  de frente y de lado, caminando.

## 6. Pelo, barba, orejas, colmillos vs casco

- Pelo/barba/orejas/colmillos son del cuerpo; el casco es ítem.
- Al equipar casco: el pelo se oculta o se recorta donde el casco cubre
  (sin atravesarlo); barba del vikingo puede asomar bajo el casco si el
  diseño lo permite sin clipping; orejas de la elfa quedan fuera o con
  hueco en el casco; colmillos del orco nunca atraviesan la visera.
- Capucha del mago y sombrero de la bruja son casco (ítem), no del cuerpo.
- Probar cada clase con y sin casco, de frente, lado y espalda.

## 7. Arte: mockup, texturas y materiales

- Meta: el mockup del usuario y la dirección de arte vigente (MU original
  como ancla; WoW/LoL/Ragnarok secundarios). Sin cajas, sin pixelart, sin
  look Blender, sin fondo blanco de catálogo.
- Ninguna superficie lisa: textura pintada/procedural con desgaste, costuras,
  remaches, filigrana dorada envejecida, gemas con emisión del color de clase.
- Silueta legible en isométrico a tamaño de juego, no solo en render grande:
  validar también en captura de cliente a distancia normal y en selección.
- Selección de personaje: mismo modelo, sin ítems que no tenga equipados;
  tamaño y luz comparables al mockup (hoy chicos/oscuros: corregir escala
  y luz de selección).
- Cada etapa se distingue de la anterior a simple vista sin alas ni arma.
  Corrección usuario 18-dic 18:57: hoy se ven prácticamente iguales, eso
  **no pasa**. Diferenciación obligatoria y fuerte por etapa, manteniendo
  identidad: rostro (rasgos/marcas/visera), pelo/cuernos/corona, ropa o
  armadura base (corte, capas, hombreras, capa/faldón), paleta y gema más
  intensos, porte. Base simple → Evo1 reforzada → Evo2 ornamentada/épica,
  legible en miniatura isométrica y sin ningún ítem equipado.
- **Ice Knight sin escudo fusionado** (corrección 18:57): el escudo que trae
  pegado en la malla híbrida se elimina re-esculpiendo brazo/antebrazo/
  guantelete; el escudo vuelve solo como ítem equipable separado.

## 8. Rendimiento

- Presupuesto por personaje completo (cuerpo + set + arma + alas): mallas y
  texturas acotadas para que plaza con varios personajes + monstruos no
  tumbe la VM ni un PC modesto; una sola skin por pieza, texturas ≤1024.
- Un solo cliente a la vez en esta VM (~2,9 GB por cliente): las capturas de
  validación se serializan, nunca dos clientes en paralelo.

## 9. Pipeline local gratis (sin GPU pagada, sin subir assets)

1. Referencia limpia por pieza desde el mockup/repintado aprobado.
2. TripoSR local por pieza (cuerpo, set, alas, arma por separado) como base
   de silueta; nunca una sola malla fusionada de todo el personaje.
3. Limpieza y ensamble en Blender: separar capas, abrir túnica (§5),
   recortar pelo bajo casco (§6), UV y textura pintada por pieza.
4. Rig al esqueleto compartido + clips §4.
5. Export glTF por capa → overlay del cliente → captura en cliente real.
6. Sculta solo para props/armas rígidas con pasada de arte; nunca personajes.

Techo honesto ya medido: este pipeline da familia mockup reconocible, no
nivel mockup. Si tras el piloto el usuario quiere más, se decide a/b/c
antes de producir en masa.

## 10. Orden de producción

1. **Piloto completo: Caballero Oscuro** — cuerpo base con ropa, Evo1, Evo2,
   set por tier, arma, escudo, alas ítem, clips imprescindibles. Validado en
   selección y mundo, con y sin cada ítem, +0 y +15, montura y vuelo.
2. Juicio del usuario sobre el piloto contra el mockup. Sin su sí, no hay masa.
3. Réplica a las otras 6 clases con el mismo checklist, en tandas de 2–3,
   serializando cliente y renders pesados.
4. Mascotas lobo/cuervo con rig y clips propios.
5. Animaciones de skills, montura y gestos (§4 prioridades 2–4).
6. Prueba jugable: crear personaje → ropa base → equipar set/arma/alas →
   quest de evolución en vivo → desequipar todo y verificar que no queda
   nada pegado.

## 11. Validación y criterios de aceptación

Nada se muestra al usuario sin validarlo antes imagen por imagen contra el
mockup. Una clase se da por lista solo si:

- [ ] Base sin set/alas/arma/escudo/casco; ropa de verdad y pies visibles.
- [ ] Cada ítem aparece solo equipado y desaparece al desequipar.
- [ ] Evoluciones según plantilla (2 o 1), distinguibles sin ítems.
- [ ] Dark Sage/Witch sin túnica larga: pantalón, piernas, pies y botas
      equipables visibles, caminando y atacando.
- [ ] Ice Knight sin escudo fusionado; brazo completo re-esculpido.
- [ ] Evoluciones muy distintas entre sí en rostro/ropa sin ítems; si se
      ven prácticamente iguales, no pasa.
- [ ] Casco sin clipping de pelo/barba/orejas/colmillos.
- [ ] Clips imprescindibles sin clipping grave, con y sin equipo.
- [ ] Glow +15 sin quemar textura; captura +0 limpia sin montura.
- [ ] Legible en isométrico y en selección, luz y escala correctas.
- [ ] Sin rechazos de modelo en el log del cliente.

## 12. Checklist anti-errores (de los fallos ya cometidos)

- [ ] ¿Aparece con alas sin tener el ítem equipado? → mal.
- [ ] ¿Aparece con arma/escudo sin equipar? → mal.
- [ ] ¿Viking aparece con lobo o Witch con cuervo por defecto/pegados? → mal, mascota separada equipable.
- [ ] ¿La base parece ya con set? → mal, es ropa.
- [ ] ¿Etapas inventadas o quest 220 como evolución? → mal, plantilla manda.
- [ ] ¿Túnica larga en Dark Sage/Witch o pantalón/botas tapados? → mal.
- [ ] ¿Escudo fusionado en Ice Knight? → mal, es ítem.
- [ ] ¿Evoluciones prácticamente iguales? → mal, diferenciar rostro/ropa.
- [ ] ¿Captura con glow +15, montura o personaje de plantilla vendida como
      prueba limpia? → mal, decirlo o recapturar.
- [ ] ¿Render grande bonito pero ilegible en el juego? → mal.
- [ ] ¿Se validó imagen por imagen antes de enviar? Si no, no se envía.

## 13. Riesgos y licencia

- MuMain es fuente filtrada sin licencia y la Data es de Webzen: prototipo
  privado local. Nuestros modelos son propios y reutilizables en un cliente
  limpio futuro; nada de esto se sube a GitHub salvo lo nuestro.
- Techo de arte local gratis (§9): se decide tras el piloto, no a mitad de masa.
- Animaciones completas tipo MU (298 acciones) son el frente más largo;
  se prioriza por uso real en juego (§4).

## 14. Decisiones que faltan (a/b/c al aprobar el plan)

a) Piloto Caballero Oscuro primero y luego masa (recomendado), o
b) producir las 7 bases con ropa primero y sets después, o
c) otro orden que diga el usuario.

Y aparte: nombres Dripus de cada etapa de evolución, cuando el usuario quiera.

> PAUSA 18-dic 19:06: producción del piloto detenida hasta aprobación del
> mockup nuevo pedido por el usuario. No entregar modelos antes.
