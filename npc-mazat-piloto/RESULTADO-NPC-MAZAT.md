# Frente 1 — NPC piloto Mazat / alternativa repintada (20-dic-2026)

## Veredicto

**Mazat: NO PASA, descartado sin redondear. Alternativa herrero repintado:
NO PASA nivel mockup** (mejora real de frente, defectos exactos abajo).
No replicar a otros NPC hasta decisión del dueño.

## Mazat (maravillalabs/mazat, MIT)

- Verificado en el repo oficial (README + skill create-avatar, main
  235ef9f): «Create a rigged Chibi, Anime or PS2 character», export VRM 1.0
  con **MToon**; presets de sombreado Anime/Flat/Hoyo/Manga (cel shading);
  PS2 = geometría compacta, pelo facetado, sombreado horneado.
- No existe registro adulto oscuro pintado tipo MU/WoW: las tres vías son
  anime, chibi o PS2 toon. Forzarlo daría exactamente lo prohibido
  (anime/chibi/toon brillante). Por la regla del frente se descarta sin
  producir VRM: ningún tinte oscuro cambia la silueta/rostro anime ni el
  MToon.
- Licencia (si algún día se usa para otra cosa): MIT, Copyright © 2026
  Maravilla Labs LLC; personajes exportados usables en proyectos
  personales/comerciales sin royalties ni atribución según README; assets
  de terceros del demo Canopy Walk con sus propias licencias. Nada de
  Mazat entró al modelo entregado, no hay notices que arrastrar.
- Intento de clon local quedó colgado por el proxy y se mató; la evidencia
  de descarte es documental del propio repo (README/skill/LICENSE leídos
  vía conector GitHub), no una captura de editor.

## Alternativa: Blacksmith repintado sobre plantilla propia

Base: herrero híbrido propio ya existente (referencia pintada propia →
TripoSR local → rig zonas idle/walk/attack/die), slot NPC Smith de la
plantilla. Trabajo de este frente:

1. **Repintado de textura** (`scripts/repintar.py`): 32.200 px blancos de
   fondo fusionados → cuero/madera oscura; camisa clara oscurecida ×0,70
   (no quema a blanco); curva oscura + contraste, tinte cálido fragua,
   sombras azuladas, grime moteado, brasa sutil en emblema del delantal,
   enfoque. Resultado: adulto oscuro pintado, familia del mockup
   Blacksmith (barba, delantal cuero, hombrera, martillo).
2. **Geometría** (`scripts/construir_y_renderizar.py`): eliminadas 1.344
   caras del yunque/tronco fusionado (x>0,34, y<0,88) de 11.278; quedan
   9.934. GLB `modelo/herrero-repintado.glb` (2,7 MB) con rig y clips
   idle/walk/attack/die intactos.
3. **Adaptación cliente**: `adapt_glb_texturas.py` contra el BMD del slot
   Smith (solo local, no subido) → overlay `overlay-npc/` copia de v13 con
   HerreroDripus.glb reemplazado (43 huesos BMD + 14 joints propios,
   escala 90, clips idle/walk/attack/die).

## Validación imagen por imagen (capturas/)

- `01-frente-idle`: frente adulto oscuro legible, barba/delantal/pantalón/
  botas visibles, yunque casi fuera. Defectos: halo/cáscara negra tras la
  silueta, resto de tronco junto a pierna derecha, mano izquierda fundida
  en el delantal (se lee muñón con venda), frente calva estirada (pelo
  superior perdido), martillo chico pegado a la mano derecha.
- `02-perfil`: **falla** — cuerpo-losa de relieve: perfil angosto, textura
  frontal estirada/borrosa, sin lectura de rostro/brazo de lado.
- `03-espalda`: **falla** — UV frontal proyectada: se ve el rostro y el
  delantal espejados en la espalda. No es una espalda.
- `04-rostro`: rostro adulto barbudo legible de frente; frente/cuero
  cabelludo deformado, oreja y pelo laterales fundidos.
- `05-manos`: cinturón/bolsa/herramientas legibles; manos no legibles como
  manos (fundidas, dedos ausentes).
- `06-pantalon-botas`: pantalón completo y botas visibles con hebillas,
  sin túnica; resto de tronco a la derecha y bordes serrados.
- `07-frente-walk`: clip walk existe y deforma el rig (desplazamiento
  medido), pero la pose se lee casi igual a idle de frente; no prueba
  caminata legible.
- Comparación mockup (02-monstruos-bosses-npc-corregido, Blacksmith):
  misma familia de frente (barba, delantal, martillo, oscuro cálido);
  el mockup tiene volumen real 360°, manos, pelo y espalda — el piloto
  solo cumple de frente.

## Cliente real

Intentado con lock serial `flock -w 1800 /tmp/dripus-client.lock`: el
cliente arrancó (overlay-npc) pero el socket de control nunca apareció en
5 min y la corrida murió (capturas/captura-cliente.log, cliente.log solo
con la línea de user folder). Causa medida: contención de otros frentes,
RAM disponible 288–884 MB durante la ventana (el cliente necesita ~3 GB)
y otro cliente Main en paralelo. Segunda espera con compuerta de RAM
>3,4 GB tampoco se abrió y se cortó. Sin captura de cliente NO se afirma
integración en cliente: solo adaptación GLB al slot Smith verificada por
parseo (clips idle/walk/attack/die, 59 nodos). Reintentar cuando la VM
esté libre: `flock -w 1800 /tmp/dripus-client.lock -c 'python3
scripts/capturar_cliente.py'`.

## Qué falta para que pase

Volumen real (no relieve): re-esculpir/re-riggear cuerpo 360° con espalda
y perfil propios, manos con dedos, pelo completo, quitar cáscara/halo y
resto de tronco. Eso es el frente de personajes definitivos, no un
repintado. Mazat no es la vía (registro anime/toon).

## Material y límites

Solo material propio en este paquete. Sin MuMain, sin Data Webzen, sin
secretos (la credencial de prueba local no va en ningún archivo subido).
Binarios (GLB/PNG) quedan en paquete local: el push del conector GitHub
solo acepta UTF-8; a main suben este informe y los scripts.
