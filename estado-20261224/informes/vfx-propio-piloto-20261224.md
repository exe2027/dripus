# VFX propio piloto — 2026-12-24

## Sí, se puede crear: demostrado el efecto, pendiente el casteo en cliente

Effekseer no está instalado en la VM (`which effekseer` vacío), así que el
piloto se creó por código, desde cero, sin assets externos:

- `crear_vfx.py`: simulación de 260 partículas (esquirlas rubí con
  velocidad, gravedad leve, rotación y vida), media luna que barre, anillo
  de choque y núcleo pulsante. Ultimate Shadow Knight rojo rubí.
- `vfx-propio.gif`: 64 frames animados del efecto completo.
- `flipbook-ruby-judgment-8x8.png`: atlas 512 (celda 64), dentro del
  presupuesto VFX ≤512.
- `textura-impacto-rubi.png` + `Explotion01-propio.OZJ` (9.885 bytes):
  frame de impacto máximo listo para instalar en `Data/Effect/`, donde el
  cliente usa esa textura en partículas de explosión/impacto
  (`BITMAP_EXPLOTION` en ZzzOpenData.cpp / ZzzEffectParticle.cpp).
- `hoja-vfx-propio.jpg`: 6 frames grandes del efecto.
- Rendimiento de generación: 64 frames 256×256 en 1,7 s medidos en esta VM
  saturada; en cliente es una textura 256, costo igual al efecto actual.

## Integración en cliente: intentada 5 veces, bloqueada por la VM

`corrida.py` (adaptada de la corrida de leveleo verificada) instala la
textura propia, entra al cliente real y castea 344 Ruby Judgment y 44
Crescent Eclipse contra monstruos grabando frames. Resultado honesto:

1. Corrida 1: cliente muerto por OOM (rc=-9), BD restaurada verificada.
2. Corrida 2: servidor tardó >180 s en arrancar bajo carga.
3. Corrida 3: cliente OOM al primer screenshot, BD restaurada.
4. Corrida 4 (720p, corta): esperó flock ~24 min, cliente cargó con
   RSS 2,25 GB y no respondió ping antes del timeout; BD y textura
   restauradas a mano y verificadas (hash t, 0 ítems distintos, 124,114).
5. Corrida 5: en cola de flock con 447 MB disponibles; detenida antes de
   tocar BD/cliente.

Causa: muchos frentes en paralelo (proyecciones 140, videos, compilación)
dejan la VM de 8 GB sin memoria para el cliente SwiftShader. No es el VFX:
la textura es 256 y más liviana que la original (9,9 KB vs 41,9 KB).

## Límites honestos vs efecto plantilla

- Hoy es textura/flipbook propio sobre el sistema de partículas existente,
  no un motor de partículas nuevo ni Effekseer integrado.
- El flipbook 8×8 aún no lo reproduce el cliente: falta cablear atlas
  animado o instalar Effekseer y su runtime.
- Sin casteo verificado en cliente no se afirma que se vea en juego;
  queda listo para correr `corrida.py` con la VM libre.
