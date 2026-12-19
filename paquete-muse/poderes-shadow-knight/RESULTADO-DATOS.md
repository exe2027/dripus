# Dripus piloto Shadow Knight — frente A: datos / iconos / efectos / sonido

Trabajo solo en `poderes-shadow-knight/`. Data y cliente **no tocados** (solo
lectura; el instalador se probó en dry-run contra la Data real y aplicado
sobre una copia parcial en `/tmp/data-sk`).

## Entregado

- `manifiesto.json` — 10 poderes (23, 19, 22, 48, 41, 43, 42, 232, 44, 344):
  nombre EN, descripción lore EN, tipo, etapa, nombre actual de plantilla,
  familia de efecto, icono con celda de atlas, textura y sonido asignados.
- `iconos/` — 10 PNG propios 256×256, procedural PIL, rojo/negro/dorado,
  marco dorado con remaches rubí (ultimate con corona). Sin copiar MU.
- `hoja-contacto.png` — validada visualmente por mí (2 pasadas: se corrigió
  espada invisible en 22/42 y el mordisco negro visible en 44). Incluye
  inset de celda HUD 20×28 ×3: los 10 se distinguen a tamaño de barra.
- `efectos/` — 9 texturas sprite propias 256×256 RGBA por familia
  (slash_arc, falling_blade, cyclone_ring, buff_pulse, blood_vortex,
  mark_sigil, ground_crack, crescent_wave, ruby_burst) + `hoja-efectos.png`
  validada visualmente. 19 y 232 comparten `falling_blade` a propósito.
- `sonidos/` — 10 WAV propios por síntesis local (numpy: whoosh filtrado,
  anillo metálico inarmónico, thud, chimes), 44,1 kHz 16-bit mono,
  0,53–1,85 s, normalizados a −1 dB aprox., sin clipping.
- `scripts/generar.py` — regenera todo, determinista (semillas fijas).
- `scripts/instalar.py` — instalador idempotente sobre una **copia** de Data
  (`--data` obligatorio, dry-run por defecto, `--apply` para aplicar):
  nombres EN en `Skills.json` (+ campo `icon` explícito), tooltip maestro
  344, iconos pegados en celdas de atlas OZJ lit+grey, efectos a `Effect/`
  (PNG + OZJ JPEG sobre negro), sonidos a `Sound/` + 10 IDs
  `SOUND_DRIPUS_SK_<n>` en `SoundFiles.json`, respaldo con timestamp en
  `_respaldo-dripus-sk/` y sello `Skills/dripus-shadow-knight.json`
  (re-ejecutar = no-op, verificado en la copia).

## Verificado en datos reales (solo lectura)

- Los 10 números existen en `Data/Skills/Skills.json` (399 skills), todos
  `darkKnight` (344: clase 3, `masterTreeCast`, delay 10000, en
  `MasterSkills.json` rank 8, `magicIcon 44` → celda master col 19, fila 1).
- Celdas de icono deducidas de `SkillIconAtlas.cpp` (regla HUD actual):
  skill1 (n−1)%8/(n−1)/8 para 19/22/23/41/42/43/44/48; 232 especial
  skill2 (7,2); 344 master por magicIcon. Celdas 20×28 en atlas 256
  (master 512), confirmado en `skill_icons.rcss`.
- OZJ = JPEG plano (magic `ffd8` en offset 0): pegar celdas con PIL es
  viable; verificado visualmente en la copia (23 y 344 en su celda).
- `Skills.json` admite campo `icon {atlas,column,row}` (`SkillsJson.cpp`
  ReadIcon; atlas válidos skill1/2/3/command/master).

## Defectos y límites honestos

1. **Colisión de nombre**: la plantilla ya llama «Blood Storm» al 344
   (maestro) y la arquitectura llama Blood Storm al 41. Se resuelve al
   renombrar 344 → Ruby Judgment (hecho en manifiesto/instalador), pero
   hasta aplicar, conviven dos «Blood Storm» en el diseño.
2. **Sin campo de descripción** en `Skills.json` (solo `displayName`):
   la descripción lore vive en el manifiesto y, para el 344, en
   `MasterSkillTooltips.json`. Mostrar lore de los otros 9 exige campo
   nuevo en el loader (frente cliente) o reusar tooltips; no se inventó
   un campo que el loader ignoraría/avisararía como desconocido.
3. **Enganche efecto/sonido por poder es C++**: el casteo usa
   `SOUND_SKILL_SWORD1..4` compartidos y `CreateEffect` fijo
   (`ZzzCharacter.cpp`); `Effects.json` solo trae 27 looks y ninguno de
   estas skills. El instalador deja archivos + IDs listos, pero que cada
   poder suene/ se vea distinto en juego requiere el frente cliente
   (mapear número→`SOUND_DRIPUS_SK_<n>` y textura `dripus_sk_<familia>`).
   IDs nuevos en `SoundFiles.json` sin entrada en `SoundIds.cpp` pueden
   ser ignorados o avisar al cargar: sin verificar en cliente real.
4. **Atlas OZJ truncados**: los 6 atlas cargan en PIL solo con
   `LOAD_TRUNCATED_IMAGES` (sin EOI limpio). El instalador re-codifica el
   atlas completo a JPEG q95 sin subsampling: las celdas no tocadas
   pierden una generación JPEG (leve). Alternativa futura: parcheo por
   bloques MCU, no hecho.
5. **Iconos procedurales, no arte final**: siluetas geométricas limpias y
   legibles, pero planas comparadas con el mockup; 41 (anillo de hojas)
   se lee como anillo segmentado y 19 como señal de caída más que espada.
   Suficientes para piloto; arte pintado sería otra pasada.
6. **Sonidos sin escuchar en juego**: síntesis verificada por forma de
   onda/duración/normalización, no auditivamente en cliente ni mezclados
   con el resto del audio. El whoosh es ruido filtrado: puede sonar
   genérico hasta oírlo en contexto.
7. **Nombres es/pt = EN** en el instalador (identidad en inglés aprobada);
   si se quiere localización real, es trabajo aparte.
8. No se tocó servidor/BD: `Skill.Name` localizado en OpenMU sigue con el
   nombre de plantilla hasta que el frente servidor lo renombre; cliente
   y servidor podrían mostrar nombres distintos en el intertanto.
