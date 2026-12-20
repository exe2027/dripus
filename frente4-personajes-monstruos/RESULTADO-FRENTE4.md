# DRIPUS Frente 4 — Personajes/evoluciones + 55 monstruos/bosses (20-dic-2026)

Dueño sin Neon: Muse hace todo. **Veredicto: NO PASA para masa.** Hay piloto
estructuralmente separado y arquetipos de monstruos, pero ningún piloto
alcanza nivel mockup ni cumple todas las reglas de capas. Producir las
7 clases o los 55 en masa desde esto repetiría los defectos ya rechazados.
Este paquete deja la evidencia, el plan cerrado y el piloto exacto que
falta validar antes de masa. Sin MuMain/Data Webzen ni secretos en el paquete.

## 1. Piloto Shadow Knight vs mockup — NO PASA (familia sí, nivel no)

Evidencia: `piloto-dk/definitivo/cuerpos/renders/HOJA_comparativa_mockup_vs_cuerpos.png`,
capturas cerca en `capturas-cerca/shadow_knight-cerca.jpg`,
`blade_warden-cerca.jpg`, `blade_sovereign-cerca.jpg`, cliente real previo
`piloto-dk/definitivo/capturas/04-seleccion-test1.png` (Shadow base en
selección, sin alas/arma visibles).

Validado imagen por imagen, defectos exactos:
- **No es repintado sobre plantilla Dark Knight**: es TripoSR desde celdas
  del mockup. Hereda silueta del mockup pero no el rig/animación/calce de la
  plantilla; el método ordenado (reemplazar sobre plantilla) aún no tiene
  piloto propio de Muse validado. El repintado de Neon (V2/V3) ya fue juzgado
  no-nivel-mockup (rostro oscuro/borroso, botas blancas quemadas, ruido
  moteado, panel delantal).
- Cuerpo base ya parece set épico fusionado (hombreras, faldón-capa, placas):
  viola "ropa por defecto, set separado". Sin alas/arma/escudo/casco pegados ✔.
- Blade Warden/Sovereign: piernas como dos masas, pantalón y botas no se
  leen separados; en Sovereign el faldón/capa tapa pies. Manos-masa sin
  dedos. Rostro pequeño, pintado, se estira en tres-cuartos; espalda masa
  oscura. Evoluciones sí se distinguen entre sí ✔, pero por ornamento
  fusionado, no por rostro/pelo/ropa de etapa.
- Capas: 26 GLB separados (casco/pecho/hombreras/guantes/pantalón/botas/
  arma/escudo × base/evo1/épico + alas evo1/épico), auditados hoy:
  26/26 skin 14 joints, clips idle/walk/run/attack/hurt/die
  (`auditoria-glb.json`). Visualmente NO pasa: geometría caja low-poly,
  casco base/evo1 tapa la cara sin visera, guantes sin dedos, botas apenas
  se distinguen de la pierna, pantalón se lee short bajo el faldón, alas
  evo1 triángulos planos. Solo casco/arma/alas épicos en familia mockup.
  Calce capas↔cuerpo nuevo sin verificar pieza por pieza en cliente.
- Cliente hoy NO abierto: lock `/tmp/dripus-client.lock` libre, pero RAM
  disponible ~0,6 GB con otros frentes en paralelo y el cliente usa ~2,9 GB;
  abrirlo arriesga OOM de los demás frentes. Capturas nuevas de cerca en
  cliente quedan para ventana serial con memoria; las de arriba son las
  reales ya existentes, no se venden como nuevas.

### Piloto que falta (antes de cualquier masa)
1. Shadow Knight **repintado sobre plantilla Dark Knight**: heredar
   cuerpo/rig/animación/calce, repintar identidad (oscuro-carmesí-dorado,
   gema, filigrana) por etapa; rostro/pelo/ropa cambian por evolución.
2. Base = ropa de verdad; alas/arma/escudo/set/mascota solo ítems separados,
   probados equipar/desequipar uno por uno en cliente (serial, flock).
3. Pantalón/botas/manos/rostro legibles de cerca y en isométrico; +0 y +15
   sin quemar textura; selección y mundo, frente/lado/espalda caminando.
4. Solo con sí del dueño sobre ese piloto se replica a las otras 6.

## 2. Corrección 18 etapas existente — NO PASA, no replicar

`correccion-personajes/hoja-correccion.jpg` validada imagen por imagen:
- Dark Sage y Witch: túnica quitada ✔ pero piernas = cilindros lisos
  desconectados del torso, botas-barril, aros neón en tobillo/cintura.
  Pantalón/botas "visibles" pero no creíbles ni nivel mockup.
- Ice Knight: escudo fusionado reducido a cilindro azul liso en el brazo;
  no es brazo/guantelete re-esculpido. Sigue sin pasar.
- Evoluciones de todas: se diferencian solo por cuernos dorados, hombreras
  bola y gema ovalada caricatura pegados; rostro/pelo/ropa no cambian de
  verdad. Viking/Orc evo casi idénticos a base salvo esos adornos.
- Estructural: 18 GLB, skin 14–15 joints, pero clips duplicados
  (`attack_rig_dripus.001…` + `attack`): export sucio, hay que limpiar
  antes de cualquier uso en cliente.
- Mascotas: lobo/cuervo no aparecen pegados ✔ (tampoco existen aún como
  entidad separada validada en este frente).

## 3. Plan 7 clases (mapeo cerrado, orden tras piloto Shadow)

| Dripus | Plantilla | Etapas | Reglas específicas |
|---|---|---|---|
| Shadow Knight→Blade Warden→Blade Sovereign | Dark Knight | 3 | Piloto; escudo ítem |
| Dark Sage→Soul Sage→Archmage | Dark Wizard | 3 | **Sin túnica larga**: torso+pantalón+botas visibles |
| Elf Huntress→Elf Muse→Elf Queen | Fairy Elf | 3 | Orejas fuera del casco-ítem |
| Witch→Blood Witch→Void Witch | Summoner | 3 | Sin túnica larga; cuervo mascota separada |
| Ice Knight→Frost Duelist | Magic Gladiator | 2 | **Sin escudo fusionado**; escudo solo ítem |
| Viking→Wolf Emperor | Dark Lord | 2 | Lobo mascota separada, nunca en la skin |
| Orc Brute→Fist Tyrant | Rage Fighter | 2 | Piel verde, colmillos, mohawk por etapa |

18 etapas de cuerpo; cada una cambia rostro/pelo/ropa base manteniendo
raza; capas separadas por slot (casco/pecho/hombreras/guantes/pantalón/
botas/arma/escudo/alas/mascota) solo si el slot aplica. Detalle completo:
`PLAN-PERSONAJES-DEFINITIVOS.md` (vigente, no se duplica aquí).

## 4. Monstruos 55 tipos + bosses — hoja de estado, NO masa

`hoja-55-monstruos-bosses-estado.jpg` + `catalogo-55-estado.csv`
(55 tipos usados, 8 bosses, 1 por mapa). Estado real hoy:
- **8** tipos con arquetipo piloto existente tal cual.
- **34** variantes pendientes sobre arquetipo (repintado/reescala propios
  por tipo: hielo, coral, ígneo, espectral…), ninguna producida aún.
- **13** piezas propias pendientes (8 bosses + élites únicos: Hidra,
  Devorador, Árbol, Escarabajo, Máscara…), sin modelo.
- Arquetipos base: 20 GLB auditados (16 monstruos + 4 NPC), skin 14 joints,
  clips idle/walk/attack/die. Defectos que bloquean masa: losas blancas
  entre piernas en varias piezas, araña se lee cangrejo, escorpión con
  base-losa, goblin chico, masa fundida sin detalle fino. Reemplazar sobre
  plantilla exige primero arreglar arquetipo (quitar losa, patas de araña,
  cola/pinzas de escorpión) y validar 1 variante + 1 boss en cliente
  cerca, serial con flock, antes de las 47 restantes.

## 5. Archivos de este paquete (propios, sin Webzen)
- `RESULTADO-FRENTE4.md` (este), `validar_frente4.py` (reproducible),
  `auditoria-glb.json`, `catalogo-55-estado.csv`,
  `hoja-55-monstruos-bosses-estado.jpg`, `capturas-cerca/*.jpg` (8).
- GLB/render fuente quedan en sus carpetas locales (`piloto-dk/`,
  `correccion-personajes/`, `hibrido-monstruos/`); no se duplican ni se
  suben binarios grandes.
