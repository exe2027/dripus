# Mockups Dripus (binarios en base64)

Subidos el 2026-12-18 a `main` para que Gemini/Neon los vea tal cual.
El conector GitHub de Muse solo sube texto UTF-8 (max 16 MiB por snapshot),
asi que cada imagen va como `<nombre>.b64` junto a su ruta original.

## Reconstruir (Windows/Linux, Python 3)

```
python mockups/reconstruir_mockups.py
```

Decodifica cada `.b64` a su imagen original y verifica SHA256 contra
`MANIFIESTO-MOCKUPS.json` (61 archivos). Si imprime `OK 61/61`,
los mockups quedaron identicos a los locales.

## Contenido

- `mockup-personajes/` mockup aprobado 7 clases y evoluciones (sin alas/arma pegados)
- `mockup-lore/` mockup lore aprobado, Gota de Rubi y 8 mapas
- `mockup-poderes/` 10 poderes por clase
- `mockup-items/` items corregido final; `mockup-viking/` Viking/Wolf Emperor final
- `mockup-sets-15/multicolor-con-cascos/` VERSION CANONICA de sets: 15 sets
  multicolor por raza (7 razas) con la pieza de cabeza del set puesta
  (105/105 con casco; aprobado por el dueno 2026-12-18, «Ok perfecto»).
- `mockup-sets-15/multicolor/` SUPERADA: misma serie sin cascos (faltaban
  en Viking 15/15, Orc/Witch casi todos). No usar como vigente.
- `mockup-sets-15/kits-universales/` Eclipse de la Gota y Despertar Solar
  (alas invisibles + aura + circulo, webp y gif animado; la hoja de armadura
  naranja/azul es variante opcional superada como definicion)
- `mockup-sets-15/mejora-0-a-13-excelente.webp` y `viking-15-sets-plus13.webp`
  brillo desde +9 en la armadura misma
- `mockups-completos/` hojas 01/03/07 y corregidas 02/04/06 + indice
- `identidad/` hoja de identidad, logo y emblema Gota de Rubi
- `monstruos-referencias/` 20 referencias propias monstruos/NPC
- `referencias/` mockups de referencia entregados por el dueno

Solo creacion propia: sin MuMain/Data Webzen, sin assets MU/Dragon Ball ajenos,
sin credenciales ni secretos. Los videos y el paquete completo de 23 partes
siguen pendientes de subida por navegador (ver LEEME-SUBIDA-NOCHE.md).
