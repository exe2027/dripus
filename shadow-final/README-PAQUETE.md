# Paquete shadow-final (propio, texto)

Respaldo en repo del trabajo Shadow "final" v3 + ActionForge del
21-dic-2026. Veredicto honesto en `RESULTADO.md`: **no es nivel
mockup #14** y no está validado en cliente plantilla.

## Qué va en el repo
- `RESULTADO.md` — qué se hizo, qué pasa y qué no pasa.
- `exportar_v3_glb.py` — exporta la geometría v3 a GLB con rig
  semántico `dripus_*` (12 huesos, pesos por región, manos vacías,
  sin alas/arma/escudo pegados).
- `aplicar_actionforge.py` — retarget de clips ActionForge CC0
  (idle, walk, sword combo, spell, shield) corrigiendo la diferencia
  de pose bind.
- `MANIFIESTO.json` — hashes SHA256 y tamaños de los binarios
  locales excluidos.

## Qué NO va y por qué
Los GLB (`shadow_v3_rig.glb`, `shadow_final_actionforge.glb`)
incrustan texturas derivadas de la plantilla de cliente de terceros,
repintadas por zonas; los renders, la hoja, el video y los frames
las muestran. Ese material no es propio y no se sube al repo, ni
siquiera privado. Queda solo local, identificado por hash en el
manifiesto. Sin el material plantilla local los GLB no se regeneran
desde el repo: es intencional.

## Herramientas
El frente herramientas ya está en el repo en `herramientas/`
(informe, resultados, scripts y notebook TRELLIS; commit
`16dc4d02bc4cca18c3a0196f016534c44bd39c9a`), verificado presente en
el head de `main` al preparar este paquete. Sin cambios pendientes.
