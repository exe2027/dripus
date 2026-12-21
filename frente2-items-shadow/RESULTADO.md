# Frente 2 Dripus — ítems/armas piloto Shadow Knight: resultado

Set piloto: **Ruby Sovereign** (mockup multicolor-con-cascos #14), un set
completo. Método dueño: reemplazar sobre plantilla — geometría/rig/
animación/calce heredados de la plantilla local, identidad propia por
repintado multicolor marfil/carmesí/dorado/turquesa (script reproducible
`scripts/repintar_y_preparar.py`). Sin Neon. Cliente serial con
`flock /tmp/dripus-client.lock`, un cliente a la vez.

## Veredicto: NO PASA como set final; pasa como piloto funcional

Funciona en cliente real (equipo completo, +9/+13, excelente/opciones en
tooltip, iconos), pero no cumple todo el listón: hombreras sin capa
separada en cliente, excelente no verde, brillo +9/+13 lava los colores
del set, y la evidencia en mundo quedó bajo un toldo. Defectos abajo, sin
redondear.

## Piezas (capas separadas)
Casco/pecho/pantalón/guantes/botas + arma + escudo + alas, ítems separados
en slots 2/3/4/5/6/0/1/7 (ver `catalogo.json`). Nada pegado a la base:
sin equipar no se ven. **Hombreras: defecto** — la plantilla las trae en
la malla del pecho y el cliente no tiene slot propio; el GLB propio
separado existe (`piloto-items-shadow-knight/glb/ruby_sovereign_pauldrons.glb`)
pero en cliente van con el pecho.

## Mejora +0..+13, excelente, opciones
- Tooltip cliente (`capturas/tooltips.json`): defensa 88 (+0) → 106 (+6)
  → 115 (+9) → 137 (+13) → 176 (+13 excelente+opción); nombre
  «Excelente … +13»; arma y alas +13 con opción verificadas.
- Brillo: mapeo de niveles en JSON de modelos (+7/+8 → brillo 6, desde
  +9 chrome/metal dorado con shine azul, sin aura pegada). En selección
  +9 y +13 la armadura misma queda luminosa dorada.
- **Defecto:** +9/+13 lava marfil/carmesí a dorado casi incandescente;
  el plan pide conservar colores del set.
- **Defecto:** el resplandor excelente del cliente plantilla cicla
  magenta/azul (hardcodeado), no verde esmeralda del plan; en +13
  excelente no se distingue del brillo de mejora. Requiere parche de
  código cliente.
- Excelente real en servidor: enlaces de opción excelente defensa
  (reflect/HP) en armadura/escudo y físico en arma, fase glow13exc;
  alas sin excelente (plantilla).

## Evidencia cliente (capturas/, validadas imagen por imagen)
- `00-texturas-antes-despues.jpg`: repintado marfil/carmesí/dorado.
- `base-02-seleccion.jpg`: set completo +0 multicolor, alas rojas/doradas,
  no pobre; personaje chico en selección.
- `base-04-inventario.jpg`: iconos de piezas/arma/escudo/alas legibles,
  misma paleta.
- `glow9-02-seleccion.jpg` / `glow13exc-02-seleccion.jpg`: brillo desde
  +9 y máximo +13 excelente sobre la armadura.
- `video-cliente-base.mp4` (142 s) + `fotogramas-video-base.jpg`.
- `capas-01-mundo-abierto.jpg` (132,132): set completo en mundo; las
  alas rojas dominan y tapan cuerpo, arma/escudo no se leen, pies
  diminutos — defecto visual sin redondear. En base/glow el personaje
  quedó bajo el toldo (138,135).
- Equipar/desequipar en cliente (fase capas, clic derecho): casco y
  escudo se desequiparon a inventario (slots 2 y 1 vacíos, ver
  `log-capas.json`); alas y arma no se desequiparon (sin hueco 4x3/1x4
  en inventario principal). El comando `equip` no acepta origen equipo
  (empty_slot). Estado BD restaurado a original tras la sesión.
- Nombres en cliente siguen plantilla («Caballero Dragón», «Ala de
  Tormenta»): renombrado Dripus pendiente, no es de este frente.
- Personaje de prueba quedó nivel 1 (reset de otro frente): requisitos
  del set sin cumplir en tooltip, aunque el equipo puesto se dibuja.

## Reproducción
1. `DRIPUS_DATA_SRC=<Data prístina> python3 scripts/repintar_y_preparar.py
   <Release> cliente` (la Data de Release está modificada por otros
   frentes y el cliente muere con fatal de SoundFiles.json; usar prístina).
2. `scripts/bd_fases.py base|glow9|glow13exc|restaurar` (BD local,
   reversible, respaldo en tablas frente2_backup_*).
3. `flock /tmp/dripus-client.lock bash scripts/sesion_cliente.sh`
   (clave de cuenta de prueba por entorno, nunca en el repo).
   Cliente necesita `VK_ICD_FILENAMES=.../lvp_icd.json` + LD_LIBRARY_PATH
   de tools-bin o SDL_gpu no crea dispositivo.

## Qué no se sube
Geometría/texturas derivadas de plantilla (MuMain/Data Webzen) y la
carpeta cliente/ con symlinks: quedan locales. Se sube código propio,
catálogo, resultado y logs/tooltips de texto. Capturas/video binarios no
entran por push_files (solo UTF-8): quedan en paquete local.
