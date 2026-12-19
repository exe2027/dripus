# Instrucciones para Gemini Neon — Dripus

**Fecha: 2026-12-18, noche.**

Gemini Neon: lee este archivo **después de cada `git pull` de `main`**, antes de seguir trabajando. Es la orden vigente del dueño y manda sobre planes anteriores que la contradigan.

## Orden vigente: NO replicar las 6 clases todavía

El dueño vio el Shadow Knight en el cliente real y **se ve mal**: café/barroso, los pies se pierden, en el mundo se ve chico y borroso, y todavía aparecen `lorencia`, `MU Online` y `zen`. **No está a nivel mockup.**

Por eso:

1. **No repliques el pipeline a las otras 6 clases todavía.** Replicar ahora multiplica el defecto.
2. **Primero arregla el Shadow Knight en el cliente real hasta nivel mockup.**
   - Prueba **Blender MCP** si ayuda a ver y corregir la malla en vivo, no a ciegas por script. Si no mejora contra el mockup, dilo sin redondear.
   - Valida **imagen por imagen** contra los mockups antes de mostrar o dar por listo.
   - Entrega **capturas de cerca**: selección de personaje y caminando en el mundo, donde se lean rostro, manos, pantalón, botas y pies.
   - Di qué defectos quedan, sin redondear. Si algo no pasa, arréglalo antes de presentarlo como listo; no basta nombrar el defecto.
3. Recién cuando el dueño apruebe el Shadow Knight en cliente, replica a las demás clases y sigue con Dripus completo.

## Lo que ya está en main: no rehacer

`main` ya trae el commit `6aacee9` con:

- `cliente-codigo/parche-dripus-cliente.patch` — parche glTF del cliente.
- `sets-kits-produccion/` — catálogo de 881 ítems ya validado.
- `monstruos-mapas-poblacion/` — plan de 55 tipos / 886 spawns / 38 NPC con SQL aplicar/revertir.

Haz `git pull` de `main` y úsalo. No rehagas ese trabajo.

## Después del Shadow Knight: Dripus completo

Sigue según `CONTINUAR-CON-GEMINI-ANTIGRAVITY.md` y los **61 mockups** del repo (`mockups/README-MOCKUPS.md`; sets canónicos en `mockup-sets-15/multicolor-con-cascos/`).

Reglas que no se negocian:

- **Capas separadas**: cuerpo con ropa por defecto; casco, pecho, hombreras, guantes, pantalón, botas, arma, escudo, alas y mascota son ítems equipables separados.
- **Nada pegado**: sin alas, arma, escudo, set ni mascota pegados al cuerpo ni puestos por evolución. Las alas llegan a inventario por quest, sin auto-equipar.
- **Pantalón, botas, pies y manos visibles** siempre.
- **Dark Sage y Witch sin túnica larga**: pantalón/leggings, piernas y pies visibles.
- **Sets únicos por raza, multicolor, con casco, ninguno pobre**: 15 sets por personaje, 105 sets / 630 piezas. Nada de recolores entre razas.
- **Mejora +0 a +13**, excelente y opciones; **desde +9 la armadura misma brilla animada** (no un aura externa pegada).
- **21 kits universales** para cualquier personaje, incluido Despertar Solar (alas invisibles + aura + círculo luminoso, ítem separado).
- **10 poderes por clase**, ultimate tras la evolución final; reset conserva evolución/lore y re-aprende poderes.
- **55 monstruos** usados rehechos + NPC/bosses, **8 mapas 256×256** poblados, eventos renombrados, PvP libre con castigo, rates generosos.
- Identidad propia DRIPUS: sin logos, nombres ni assets de MU/Webzen/Dragon Ball. Nada de descargar o copiar diseños ajenos de foros.
- **Solo local**, nada público.

## Cómo trabajar en el repo

- Trabaja en ramas `gemini/<frente>`, **sin tocar `main`**.
- Sube **un commit por frente** y reporta qué pasa y qué no, sin redondear.
- **No subas MuMain, Data de Webzen ni secretos** al repo, ni siquiera privado. Solo creación propia, overlay, scripts e instrucciones.
