# Tema DRIPUS (Fase 1)

Interfaz propia estilo MU/mockup de la plaza, como tema RmlUi puro: sin tocar
C++ ni romper los temas existentes. Hereda de `modern` (`theme.ini`
`Base=modern`); todo documento no bifurcado aquí resuelve desde modern.

Activación: `config.ini` → `[UI] RmlTheme=dripus` (o `$theme dripus` en el
chat, solo sesión). Verificado en vivo en Xvfb contra el servidor local:
selección de servidor, login y selección de personaje con el tema puesto.

## Qué trae

- `tokens.ini` — paleta Dripus para TODAS las ventanas: piedra azul-grisácea
  oscura, dorado envejecido en marcos/títulos, texto pergamino, acentos
  acero/carmesí/dorado, orbes rubí (vida) y zafiro (maná).
- `main_frame.rcss` — HUD del mockup: orbe rojo de vida a la izquierda y
  orbe azul de maná a la derecha, anillo dorado, relleno vertical con
  degradado radial y número dentro; SD/AG como píldoras bajo cada orbe;
  barra central de piedra con slots de pociones (Q/W/E/R) y skills (1–5)
  con marco dorado; barra de experiencia verde bajo el centro.
- `workspace.rcss` — el chat sube sobre el orbe de vida (abajo a la
  izquierda, como el mockup) en vez de taparlo.
- `chat_log.rcss` / `chat_input.rcss` — chat translúcido piedra/dorado.
- `login.rml` + `login.rcss` — panel de piedra con logo **DRIPUS** dorado
  en la banda superior y el servidor como subtítulo.
- `char_sel_main.rml` + `.rcss` — título **DRIPUS** + «Elige a tu héroe»,
  botones piedra/dorado.
- `mini_map.rcss` — mapa de pantalla completa (Tab) con velo azul-piedra y
  marco dorado en la pista inferior.

## Qué exige C++ (no alcanzable por tema)

1. **Minimapa circular permanente arriba a la derecha** (mockup): el
   documento `mini_map.rml` actual es el mapa completo de Tab, con
   geometría en píxeles físicos desde `MiniMapLayout.h`. Un minimapa de
   esquina exige documento/modelo nuevo: recorte de la textura del mapa
   centrado en el héroe, marcadores y recorte circular. El tema solo puede
   re-estilar el mapa de Tab (hecho).
2. **Logo MU 3D de la escena de login/selección y copyright Webzen**: son
   escena nativa/datos del cliente, no RmlUi. Reemplazarlos es trabajo de
   escena/assets (Fase de renombrado total), no de tema.
3. **Textos en español de login/selección** (Account/Password/Create/
   Connect…): vienen del modelo C++ vía `I18N::Game` (resx), no del tema.
   Con `Language=Spn` en config siguieron en inglés en la prueba en vivo;
   hay que revisar la cadena de localización (Game.es.resx / carga Spn) en
   la fase de renombrado. El tema sí aporta los textos propios estáticos
   («Elige a tu héroe»).
4. **Ornamentos esculpidos del marco de orbes** (dragones/garras del
   mockup): el tema da anillo dorado + sombras; el ornamento pintado exige
   arte en imagen `.OZT` propia del tema (posible sin C++, pendiente de
   arte final).

## Verificación

- `python3 tools/check_rml_rcss_drift.py` → OK (112 documentos, 448
  variantes de tema, 158 archivos).
- Capturas en vivo (cliente real, Xvfb, servidor local):
  `~/workspace/openmu-test/fase1-capturas/` — servidor, login DRIPUS y
  selección de personaje. La captura del HUD dentro del mundo quedó
  pendiente: el cliente murió por memoria al entrar al mundo mientras otro
  cliente corría en paralelo en la misma VM (el servidor no se cayó).
- Previews `tools/rml_preview.py` generados (HTML) en la misma carpeta; el
  screenshot del preview no corrió porque el Chromium local está bloqueado
  por política de la VM, así que la evidencia visual es el cliente real.

## Pasada de arte 2026-12-18 (contra mockup/anclas)
- Arte propio en `art/` (generador `art/generar_arte.py`, composición desde anclas del video concepto, sin assets Webzen): `bg-login`, `logo-dripus`, `panel-frame`, `btn-entrar`, `orb-frame`, `marco-seleccion`, `bg-seleccion`. Formato .OZT (máx 1024x1024 del motor) + PNG de revisión.
- `login_scene.rml/.rcss` propios: fondo castillo nocturno a pantalla completa tapando la escena nativa, logo MU/copyright/versión ocultos.
- Login: logo DRIPUS imagen, panel piedra marco dorado (ninepatch), botón ENTRAR dorado.
- Selección: marco salón gótico con centro transparente (personajes 3D visibles), logo imagen, botones piedra/dorado.
- HUD: orbes borde dorado grueso con glow, slots dorados, bandas piedra.
- Verificado en cliente real: pantalla de servidor con fondo propio sin logo MU ni copyright. Login/selección/HUD no capturados en vivo en esta pasada: la lista de canales no aparece ni con tema modern (bloqueo servidor/lista, no del tema).
