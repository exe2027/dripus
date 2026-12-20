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

## Actualización 2026-12-18 23:52 — método preferido de personajes: repintar la plantilla

Orden del dueño. El método preferido para los personajes ya **no** es generar una malla nueva con TripoSR: esa malla pierde pies y manos y se ve café/barrosa en el cliente.

En vez de eso:

1. **Usa el cuerpo, el rig y la animación de la clase plantilla** que ya calza en tamaño y proporciones.
2. **Edita y repinta las imágenes/texturas que cubren el cuerpo** (rostro, pelo, ropa base) y las **piezas separadas** (casco, pecho, hombreras, guantes, pantalón, botas, arma, escudo, alas) con identidad propia según los mockups aprobados.
3. **No copies el diseño MU**: la plantilla aporta estructura, rig y animación; el aspecto visible es DRIPUS según mockup.

### Mapeo por tamaño (plantilla → Dripus)

- Rage Fighter → **Orc Brute** (el bruto grande)
- Dark Lord → **Viking** (alto)
- Dark Knight → **Shadow Knight**
- Dark Wizard → **Dark Sage**
- Fairy Elf → **Elf Huntress**
- Magic Gladiator → **Ice Knight**
- Summoner → **Witch**

### Reglas que se mantienen

- Identidad propia por textura, rostro, pelo, ropa y piezas, según los mockups.
- **Capas separadas, nada pegado**: sin alas, arma, escudo, set ni mascota fusionados al cuerpo; ítems solo equipados.
- **Pantalón y botas visibles**, pies legibles; Dark Sage y Witch **sin túnica larga**.

### Piloto de comparación, antes de replicar

1. Haz el **Shadow Knight repintado** sobre su plantilla y compáralo en el cliente real contra el Shadow Knight TripoSR actual.
2. Entrega **capturas de cerca** de ambos: selección de personaje y caminando en el mundo, donde se lean rostro, manos, pantalón, botas y pies.
3. Valida imagen por imagen contra el mockup y di qué defectos quedan, sin redondear.
4. **No repliques a las demás clases hasta el sí del dueño** tras ver esa comparación.

## Regla general (2026-12-18 23:55): reemplazar sobre la plantilla, no empezar de cero

En **todo** Dripus se trabaja reemplazando sobre la plantilla, no empezando de cero: personajes, armas, sets, escudos, alas, joyas, skills/poderes, monstruos, NPC, mapas, eventos, interfaz y audio.

- **Heredar de la plantilla:** mecánica, IDs internos, rig, animación, calce de equipo, tamaños/proporciones, efectos base, tiempos y estructura que ya funciona en cliente.
- **Reemplazar por identidad Dripus:** textura y, si hace falta, modelo por piezas separadas; nombre visible, lore, colores/materiales, iconos, sonido, textos e interfaz, según los mockups y planes del repo.
- **Desde cero solo** si la plantilla no sirve para ese frente o rompe una regla cerrada (por ejemplo túnica larga en Dark Sage/Witch, alas/arma pegados, set sin casco). En ese caso justifícalo **antes** en tu informe y en el commit, no después.
- **No copiar el diseño MU/Webzen** ni subir Data ajena al repo: lo heredado es estructura/mecánica local de prototipo; los assets finales deben ser propios de Dripus.
- **Validar en cliente real, imagen por imagen**, contra mockup/plan antes de mostrar o dar por listo. **Piloto primero, masa después**: un frente aprobado por el dueño antes de replicarlo a todo el catálogo.

## 2026-12-18 noche — paquete Muse completo, aplicar antes de seguir
Pull main y aplica `paquete-muse/` entero según `paquete-muse/README-APLICAR.md`: reconstruir .b64, 8 mapas 256x256 + poda warps + spawns/NPC/portales + SQL servidor, localización (fuera lorencia/MU Online/zen visibles HUD/chat/título), interfaz/identidad, audio propio, ítems, poderes piloto, monstruos, docs. Manifiesto y qué no subió y por qué: `paquete-muse/MANIFIESTO.json`. Valida en cliente ventana M solo 8 y capturas de cerca antes de replicar clases.

## Revisión Muse 2026-12-19 01:11 — piloto repintado V2/V3 (`gemini/piloto-sk-repintado` `9bc93e1` + `ab4503b`): NO pasa todavía, no replicar

Revisadas las láminas en cliente real (`comparacion_sk_v2_vs_v3_seleccion.png`, `zoom_sel_v3.png`, `zoom_mundo_v3_frente/espalda.png`). El método repintar plantilla es el correcto y V3 gana definición frente a V2/TripoSR, pero **todavía no es nivel mockup** y no autoriza replicar a las otras 6 clases. Defectos exactos a corregir en el mismo piloto, antes de cualquier réplica:

1. **Rostro oscuro y borroso** en selección: no se leen ojos/cejas/barba que el informe promete; subir luz y contraste del rostro sin quemarlo, y entregar zoom de rostro de cerca.
2. **Botas/pies blancos quemados**: se leen como zapatillas blancas, no grebas de acero; bajar el brillo de puntera/espinillera al tono obsidiana/bronce del resto, manteniendo pies legibles sobre adoquín oscuro.
3. **Ruido moteado PBR**: la cota/relieve se lee como granulado sucio a distancia de mundo, no como placas; reducir microdetalle de alta frecuencia y reforzar bordes grandes (placas, correas, remaches) que sí se leen en 1280×720.
4. **Panel frontal tipo delantal** sobre el pantalón: acortarlo o integrarlo como escarcela articulada; el pantalón completo debe leerse sin una placa rectangular colgando.
5. **Siguen visibles `lorencia`, `MU Online`, `Webzen`, `ZEN` y `caballero oscuro`** (reconocido en tu propio informe): aplicar `paquete-muse/` de main actual (`8fa8036`, no `71dd860` como dice tu README) y recompilar `Main.exe` en el frente `gemini/paquete-muse-mapas-loc` antes de dar el piloto por cerrado. Capturas de validación sin texto temporal de chat (`vvvvbbv`).
6. Mantener lo que sí pasa: capas separadas, manos vacías, pantalón/botas/pies visibles, nada pegado, sin MuMain/Data/secretos en el repo. Eso no se toca.

Siguiente paso único: V4 del Shadow Knight corrigiendo 1–4 + localización de 5, láminas de cerca selección/mundo frente y espalda, y espera del sí del dueño. Sin ese sí, no replicar clases ni evoluciones.

## Revisión Muse 2026-12-19 ~04:30 — 6 ramas nuevas de Neon: avance real, evidencia NO en el repo, nada a nivel mockup todavía

Revisados `c78bfd7` (blender-mcp), `41fa5ac` (paquete-muse-mapas-loc), `26ba75d` (planificacion-e-inventario-total), `7f15278` (tripo-studio-mcp), `93bf3cf` (piloto-sk-v4-graficos) y `c73cf83` (oleada-1-chrome-audio-100). En los 6: solo scripts y docs, **sin MuMain/Data Webzen ni secretos** (búsqueda `password` en el repo: 0). Eso pasa. Lo que no pasa es la evidencia:

1. **Ningún commit trae las capturas que cita.** Todos los README apuntan a `out/*.png` local que no subió. Sin láminas en el repo, Muse no puede verificar «PASA» de V4, oleada-1 ni paquete-muse, y **no se afirma nivel mockup**. Siguiente paso: subir las láminas de cerca (selección, mundo frente/espalda, ventana M, login/carga) a cada rama o a una rama de evidencia, sin Data ni binarios del cliente.
2. **V4 Shadow Knight (`93bf3cf`)**: el informe ataca los defectos V3 correctos (rostro iluminado, botas oscuras con clamp ≤92, sin ruido fino, Enhanced 16x/8x, 2048 MUX2, ventana M con 8 mapas) y reconoce lo que queda (`Bóveda de Lorencia` en aviso del servidor, cursor guantelete). Pero sin imágenes en el repo queda **pendiente de juicio del dueño**, no aprobado. No replicar las 6 clases como definitivas sin ese sí; si avanzan provisionales por orden del dueño, etiquetarlas provisional en cada informe.
3. **Ramas nacidas de `8fa8036`, no de main actual**: pull main antes del siguiente commit de cada frente para no perder estas instrucciones ni el paquete completo.
4. **Oleada-1 (`c73cf83`) y paquete-muse (`41fa5ac`)**: diagnóstico correcto (cliente viejo `MU Online` vs `Main.exe` DRIPUS propio, audio 918/918, 8 logos, carga panorámica). Falta lo mismo: capturas en repo y barrido final de textos visibles (`lorencia`, `Bóveda de Lorencia`, `MU Online`, `Webzen`, `ZEN`) en HUD/chat/avisos de servidor, no solo título y logos.
5. **Planificación (`26ba75d`)**: decisiones cerradas (reset tope 50, sin oficios, solo+party+clanes, PvP karma+duelos) e inventario 12,74% quedan como registro; no reabrir sin orden del dueño. El inventario manda: monstruos/NPC 0,1%, objetos/cielo 0%, poderes 0%, sets 0,7% — ahí está el trabajo, no en más planificación.
6. **Blender MCP (`c78bfd7`) y Tripo (`7f15278`)**: solo local, loopback, telemetría off, OAuth sin secretos y regla de no gastar créditos: pasa. Tripo/TripoSR ya falló en el piloto (V2): ningún asset Tripo entra como personaje/set definitivo sin retexturizado propio y validación en cliente contra mockup, imagen por imagen.

Siguiente paso único: subir evidencia visual de V4 + oleada-1 a las ramas, pull main en cada frente, y esperar el sí del dueño sobre V4 antes de declarar clases replicadas.

## Piloto Colab GPU autorizado por el dueño — 2026-12-19

El dueño autorizó **un piloto único con GPU de Google Colab** (plan Google AI Pro: 200 unidades de cómputo/mes; la GPU de 96 GB no está garantizada en Pro, queda para planes superiores y según disponibilidad). Esto cambia la regla anterior de no subir referencias **solo para este piloto y solo con mockups propios de Dripus**.

Orden de ejecución, sin saltarse pasos:

1. **Verificar antes de gastar**: confirma en la cuenta del dueño que el plan Google AI Pro está activo, cuántas unidades Colab quedan y qué GPU asigna Colab al runtime. Reporta esos tres datos antes de correr nada pesado. No gastes unidades de más: nada de runtimes encendidos sin uso.
2. **Piloto único: Shadow Knight.** Genera el modelo con **TRELLIS.2** o el mejor image-to-3D disponible en ese runtime, desde el mockup propio de Shadow Knight ya en el repo (`mockups/`). Una sola clase, una sola prueba.
3. **Reglas Dripus intactas en el resultado**: capas separadas (cuerpo con ropa por defecto; casco/pecho/hombreras/guantes/pantalón/botas/arma/escudo/alas como ítems equipables separados), **sin alas ni arma pegados** al cuerpo, pantalón/botas/pies visibles, manos legibles. Si el modelo sale fusionado en una sola masa, dilo y sepáralo o descártalo: no entra como definitivo.
4. **Comparación obligatoria en cliente real**: el piloto Colab contra (a) el repintado sobre plantilla actual y (b) el mockup. Capturas de cerca en selección y caminando en el mundo, donde se lean rostro, manos, pantalón, botas y pies. Valida imagen por imagen y di qué defectos quedan, sin redondear.
5. **No replicar en masa**: ni a las otras 6 clases ni a sets/monstruos hasta que el dueño vea la comparación y dé su sí expreso. El piloto no autoriza producción en serie.
6. **Límites duros**: a Colab solo suben mockups propios de Dripus. **Nunca** MuMain, Data de Webzen, assets de terceros ni secretos/credenciales. Nada de eso entra tampoco al repo.
7. **Apagar al terminar**: detén el runtime de Colab apenas bajes los resultados, para no quemar unidades. Reporta cuántas unidades consumió el piloto y cuántas quedan.

Entrega del piloto: modelo + texturas en tu rama `gemini/<frente>`, capturas de la comparación en el repo (no solo citadas: los archivos tienen que estar), informe pasa/no pasa contra mockup y unidades gastadas. Sin evidencia en el repo, el piloto no se da por hecho.

## Revisión Muse 2026-12-19 tarde — oleadas 5 a 10: avance grande, NO pasa todavía (evidencia y método)

Revisados `1974d76` (oleada-5), `b6b580d` (oleada-6), `e0cc91a` (oleada-7), `7cf89c4` (oleada-8), `a6853bd` (oleada-9) y `b9e6895` (oleada-10). Lo bueno y que se mantiene: sin MuMain/Data Webzen en el repo, capas separadas declaradas (parcial +0, set +0 sin alas, alas como ítem), brillo +9/+13, slide.bmd sin Elveland/Lorencia/Webzen/zen según informe, nombres DRIPUS en poderes/monstruos/NPC. Lo que NO pasa:

1. **Evidencia citada, no subida (otra vez, 6 de 6)**: cada rama trae solo README + scripts/SQL; las capturas `01_*.png`, hojas `out/*.png` y el video no están en el repo. Sin láminas de cerca en el repo no se verifica rostro/manos/pantalón/botas ni sets contra los mockups 61, y **no se afirma nivel mockup**. Siguiente paso antes de oleada-11: subir la evidencia visual de oleadas 5–10 (selección y mundo, frente/espalda, cerca por clase/set) a una rama de evidencia o a cada rama, sin Data ni binarios del cliente.
2. **Credencial escrita en scripts**: `validar_7_clases_live.py` (oleada-5, 3 llamadas) y `validar_oleada6_live.py` (oleada-6, 2 llamadas) pasan la clave de la cuenta de prueba como literal en `run_account(...)`. Quitarla de los scripts (variable de entorno local), cambiar esa clave en local y no volver a subirla; el valor no se registra aquí. Oleadas 7–10 ya no lo hacen: mantener ese patrón.
3. **Método rampa de luminancia**: `ramp3` + `repaint_multicolor` (oleadas 8, 9 y 10) recolorea por luma/saturación sobre la textura original. Es el método que ya dio café/barroso y rostro borroso en el piloto SK: sirve como provisional, no como definitivo. Antes de declarar sets/monstruos definitivos: comparación en cliente contra mockup, set por set y monstruo por monstruo, con láminas en el repo; lo que salga lavado, pobre o sin casco legible se rehace, no se redondea. Sets únicos multicolor con casco, ninguno pobre; Dark Sage/Witch sin túnica que tape pantalón/botas.
4. **Ramas desde `8fa8036`, no de main**: los 6 README dicen «sobre origin/main» pero el padre real es `8fa8036`. Pull main (con esta revisión y el piloto Colab) antes del siguiente commit de cada frente y corregir esa línea en los informes.
5. **Oleada-7**: el `.patch` de sonidos quedó como symlink ilegible en el repo (blob no válido al leerlo): subir el parche como archivo de texto real o los archivos C++ propios modificados, para que el enganche de los 10 sonidos sea revisable.
6. **Réplica a 6 clases (oleada-10)**: fue orden del dueño, no se marca como no autorizada. Queda provisional hasta evidencia en repo + juicio del dueño en cliente; no declarar 490 texturas/354 ítems como definitivos sin eso.

Siguiente paso único: evidencia visual en repo de oleadas 5–10 + quitar la credencial de los dos validadores + pull main en cada frente; después, juicio del dueño sobre láminas de cerca antes de seguir replicando.

## Piloto NPC Mazat autorizado por el dueño — 2026-12-20

El dueño eligió **a) Piloto NPC Mazat**. Herramienta: `maravillalabs/mazat` (MIT). Es un piloto acotado, no una vía principal ni reemplazo del repintado sobre plantilla.

1. **Un solo NPC** medieval oscuro de Dripus (p. ej. guardián/herrero de la Capital), adulto y proporcionado: **nada anime chibi**, nada toon brillante que rompa la dirección de arte oscura. Si Mazat no puede salir de ese registro, dilo sin redondear y descarta el piloto.
2. Exporta **VRM** desde Mazat y conviértelo/integralo en el **cliente real** (ruta BMD/glTF propia según corresponda), con rig y animaciones **idle y walk** funcionando en el mundo, no solo render del editor.
3. Evidencia **dentro del repo** en tu rama `gemini/<frente>`: capturas de cerca en cliente (frente/perfil/espalda, rostro, manos, pantalón, botas/pies legibles), comparación contra el mockup de NPC/personajes y informe pasa/no pasa con defectos exactos. Evidencia citada fuera del repo = no verificable = no pasa.
4. **Licencia**: incluye el aviso MIT de Mazat y notices de cualquier asset de terceros que uses; verifica que cada asset exportado permite uso en el juego. Sin assets de licencia dudosa.
5. **No subas** MuMain, Data Webzen, assets ajenos ni secretos al repo; a Mazat/Colab solo material propio.
6. **No repliques en masa** (más NPC, clases o sets con Mazat) hasta el sí expreso del dueño tras ver este piloto en cliente.
7. **Orden**: este piloto **no desplaza** el piloto TRELLIS Shadow en Colab ni el repintado sobre plantilla; va según la cola actual de frentes. Si compite por tiempo con esos, primero TRELLIS/repintado y Mazat después.
