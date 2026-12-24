# Corona puesta dorada con rubíes — proyección de la 2D aprobada, 2026-12-24

![Hoja corona 2D proyectada](hoja-corona-2d-proyectada.jpg)

## Hecho

- El usuario aprobó la corona 2D («Me encanto»): hoja frente/perfil/
  espalda dorada con rubíes en `corona-2d-20261224/`.
- `proyectar-corona-2d.py` recorta las 3 vistas de la hoja y las
  proyecta como textura cilíndrica 2048×1024 sobre la malla corona
  HF: frente al centro (u=0,5 hacia +Z local), perfil a los lados,
  espalda partida en los bordes (costura atrás). Fondo gris de la
  hoja reemplazado por dorado oscuro degradado.
- Corona bajada sobre el casco: base a −34 cm del ancla GM (antes
  −10, flotaba una corona de alto sobre la cabeza), ancho 34 cm
  (antes 37), bounds y −34…−6,7. Material mate Metallic 0 /
  Roughness 0,85, doble cara, textura embebida (sin material sin
  textura: sin trazo blanco), sin turquesa.
- GLB `corona-gm-dorada.glb` (2.484.672 bytes) instalado idéntico
  (md5 `18f86b586488b3a10c7ec1f6e1466c26`) en
  `cliente-run/Data/Skill/corona-gm.glb` y
  `MuMain/src/bin/Data/Skill/corona-gm.glb`; la copia Release se
  recrea al instalar porque `MuMain/out/` no existe tras el
  reemplazo de VM. Respaldo de la turquesa en `respaldo/`.
- También quedó `pintar-corona-dorada.py` (versión pintada a mano
  dorada/rubí) por si se quiere comparar; la instalada es la
  proyectada desde la 2D aprobada.

## Validación en cliente: BLOQUEADA por entorno, no por la corona

- 13 corridas de captura (`corrida*.log`): el cliente murió por OOM
  al login/screenshot en 1920×1080 y 1280×720 (memoria disponible
  100–500 MB con 8+ frentes en paralelo), esperas de flock de hasta
  1 h, dos reinicios de VM que borraron usuario postgres, bcrypt de
  /tmp y `MuMain/out/`, y Postgres caído en carrera con otros
  frentes. En la corrida 12 el cliente llegó a lanzar con la corona
  ya instalada y murió antes de abrir el socket de control.
- BD restaurada en cada corrida que tocó datos:
  `hash_igual|items_distintos|posicion = t|0|124,114`.
- **Falta la captura en cliente** (frente/perfil/caminando cámara
  850, vikingo v10) para confirmar altura exacta sobre el casco y
  que el frente de la textura mira al frente del personaje; si mira
  a otro lado se corrige con el parámetro `offset_u` de
  `proyectar-corona-2d.py` sin tocar geometría.
- Reintento cuando haya memoria/lock:
  `cd ~/workspace/openmu-test && python3 corona-puesta-20261224/capturar.py`
  (requiere Postgres arriba y bcrypt en /tmp/pylibs; el script
  espera flock, instala la corona, captura y restaura BD).

## Honesto

- La malla HF tiene más puntas que la corona 2D de 3 puntas; la
  textura proyectada le da el dorado, grabados y rubíes de la
  imagen aprobada, pero la silueta sigue siendo la de la malla.
  Igualar la silueta exige generar la malla desde la imagen 2D
  (Hunyuan con la vista frontal) cuando haya GPU.
- Solo sale sobre personajes GM/operador, como el distintivo
  original.
