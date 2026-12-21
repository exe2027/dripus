# Shadow "final" v3 + ActionForge (21-dic-2026)

**Veredicto honesto: NO es nivel mockup #14. Es el mejor cuerpo disponible
(v3 plantilla repintada por zonas + piezas en capas) animado de verdad con
clips ActionForge CC0, sin modelo caja.** No validado en cliente plantilla.

## Qué se hizo
- Candidatos descartados con render: shadow-stage2 (negro, gemas huevo,
  capa plano), hibrido set épico (solo torso/casco), piloto-dk TripoSR
  (oscuro, grueso). Queda v3 marfil/carmesí/dorado/turquesa.
- `exportar_v3_glb.py`: geometría v3 (2.871 tris, 16 texturas) → GLB con
  rig semántico 12 huesos `dripus_*`, pesos por región (hombreras al
  torso, faldón a cadera, capa torso/cadera). Manos vacías, sin
  alas/arma/escudo pegados.
- `aplicar_actionforge.py`: retarget corregido por diferencia de pose
  bind (T-pose fuente vs brazos abajo v3; el retarget anterior dejaba
  brazos horizontales). Clips: af_idle, af_walk, af_sword_combo,
  af_spell_shoot, af_shield.
- Renders Blender Workbench frente/perfil/espalda (idle) + video 8,27 s
  15 fps: walk×2 + combo espada + hechizo×2 + idle, cámara 3/4.

## Pasa
- Identidad #14 legible: cuernos, gema turquesa casco/pecho/hombreras,
  hombreras 3 capas, faldón placas, manos con dedos, capa carmesí espalda.
- Animación real: camina con zancada, combo embiste, hechizo levanta brazo;
  brazos abajo en idle (arreglado), pies en suelo en walk.

## No pasa (visible en hoja)
- Placas planas tipo tarjeta, no esculpidas; perfil delgado, capa tablero
  rígido que en combo/hechizo tapa el cuerpo.
- Piernas/pantalón anchos tipo bolsa, botas puntera caja, gemas rodilla
  rojas flotando a los lados, rostro chico pálido, pecho sin V carmesí
  grande del mockup.
- Combo con root motion se sale de cuadro; sin huesos mano/pie (grip y
  pies rígidos); deformación dura por pesos de región.
- Para nivel mockup sigue faltando piezas esculpidas (TRELLIS GPU≥24 GB
  desde mockup propio) o cuerpo MakeHuman/MPFB bajo armadura esculpida.

## Suma reels 21-dic
- **ANIMATE 5 Blender**: no es un addon; es la palabra clave del reel con
  5 herramientas ya evaluadas: MapAnything, Blender MCP (queda, probado),
  Hunyuan3D, UniRig (sin demo/cuota), Poly Haven (queda, probado).
  Nada nuevo que instalar.
- **MakeHuman/WASD**: MakeHuman/MPFB cuerpo humano CC0, rig game_engine
  53 huesos, export vía Blender a GLB; WASD = prueba de movimiento.
  Candidato real como cuerpo base bajo armadura (manos/pies/rostro de
  verdad), pero humano genérico realista, no héroe mockup; asset pack
  ~280 MB y MPFB sobre Blender 4.2.3 sin probar aquí. No ejecutado.
- **Comfy Tatami PBR**: Comfy Org 16-dic-2026, Apache-2.0, foto/texto →
  5 mapas PBR (basecolor/normal/altura/roughness/AO) sin costuras.
  Queda como candidato para texturas mapas/sets, pero exige ComfyUI
  0.49+ y ~28 GB (foto) a >70 GB (texto) de modelos Qwen; en esta VM
  sin GPU no corre. Ruta texto usa MiniMax H3 con licencia restringida:
  usar solo ruta foto. No ejecutado.

Archivos: `hoja-shadow-final.jpg`, `hoja-video-frames.jpg`,
`shadow-final-actionforge.mp4`, `shadow_final_actionforge.glb`,
`final-{frente,perfil,espalda}.png`, scripts export/retarget.
