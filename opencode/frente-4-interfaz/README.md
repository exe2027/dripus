# Frente 4 — Interfaz completa DRIPUS sobre el kit Classic Dark Fantasy

Rama: `opencode/frente-4-interfaz` (parte de `main` `814be71`).
Evidencia: capturas reales del cliente `MuMain/Main.exe` en `capturas-ui/`, sin retoques, 1618×947, `MuError.log` con 0 errores/fatal/tj/sintaxis.

## Qué se hizo

Se completó el tema instalado `MuMain/Data/interface/RmlUi/themes/dripus/` (piedra azul-gris + oro envejecido + gemas rubí/zafiro) y se copió su fuente al overlay versionado `cliente-overlay/tema-interfaz-dripus/`:

- **Global (`base.rcss`, `item_grid.rcss`, `docked_panel_frame.rcss`)**: override al final del `base.rcss` de `modern` para `.modern-frame`, `.modern-panel`, `.modern-shell-edge`, `.modern-header-rail`, `.modern-groove`, `.btn`, `.checkbox-box`, `.text-field`, `.slot`, wallet, scrollbars. Todas las ventanas que enlazan `base.rcss` reciben el material sin tocar contratos ni C++.
- **HUD (`main_frame.rml/.rcss`, `main_frame_top.rcss`)**: marcos de orbe propios (`art/orbe-vida.OZT`, `art/orbe-mana.OZT`) con anillo dorado, perlas, gemas y remates; ranuras de hotbar/skills con bisel dorado; barra central de piedra con filo oro; EXP dorada; botonera superior con hover dorado.
- **Inventario y familia (`my_inventory.rcss`, `inventory_extension`, `lucky_item`, `mix_inventory`, `my_shop`, `npc_shop`, `purchase_shop`, `storage`, `storage_ext`, `trade`)**: panel de piedra con marco dorado, riel compacto para que `[Establecer opción]` y `[Opción de enchufe]` se vean completos, ranuras de equipo y rejilla con bisel oro, wallet Zen con moneda dorada.
- **Stats (`character_info.rml/.rcss`)**: panel de piedra con resumen y filas de atributos legibles. Clase y servidor se apilan en dos líneas propias (con `opacity: 1 !important` sobre el fade del cliente) para que nunca se superpongan.
- **Orden mockup stats izquierda / inventario derecha**: fork propio `workspace.rml` que mueve el slot `character` después de `inventory` en el DOM; con `row-reverse` del riel derecho, stats queda a la izquierda e inventario a la derecha (`06-stats-e-inventario.png`).
- **Ventana de viaje M (`move_command.rml/.rcss`)**: fork del documento base (mismos ids/modelo/eventos) con columnas flex dentro del panel escalado; cabecera dorada, filas legibles, barra Cerrar carmesí con filo oro (`08-ventana-viaje.png`).
- **Minimapa**: `corner_minimap.rcss` usa `art/minimapa-marco.OZT` (anillo ornamentado propio, 194×194 sobre el domo de 176 px); `mini_map.rcss` del mapa completo (Tab) elimina los mosaicos heredados del template y usa marco piedra/oro, marcadores propios (`marcador-heroe/npc/portal.OZT`) y botón cerrar propio (`cerrar-mapa.OZT`) (`09-mapa-tab.png`).
- **Chat (`chat_input.rcss`, `chat_log.rcss`, `workspace.rcss`)**: paneles de piedra con filo dorado.
- **Menú de sistema / menú de ventanas (`window_menu.rcss`)**: panel piedra/oro movido a `left: 398px; top: 248px` (referencia) a la izquierda del orbe de maná; las 6 filas quedan completas y legibles (`11-menu-sistema.png`).
- **Login, selección de servidor y selección de personaje**: se conservan los archivos/arte aprobados del tema instalado copiados al overlay (`login.*`, `server_select.*`, `char_sel_main.*`, `loading.*`, `login_scene.*`, `lucky_coin.rcss`, `login_main.rcss`); capturados en `01`–`04`.

## Arte propio

`art/generar_arte.py` dibuja por código (PIL + numpy, sin material Webzen/MU) y escribe `.OZT` (contenedor propio + TGA 32-bit) y PNG de revisión:

| Archivo | Tamaño | Uso |
|---|---|---|
| `orbe-vida.OZT` | 256×256 RGBA | Marco de orbe de vida (hueco central transparente) |
| `orbe-mana.OZT` | 256×256 RGBA | Marco de orbe de maná |
| `minimapa-marco.OZT` | 256×256 RGBA | Anillo del minimapa circular |
| `emblema-dripus.OZT` | 128×128 RGBA | Emblema gota |
| `marcador-heroe.OZT` | 32×32 RGBA | Jugador en mapa Tab |
| `marcador-npc.OZT` | 32×32 RGBA | NPC en mapa Tab |
| `marcador-portal.OZT` | 32×32 RGBA | Portal en mapa Tab |
| `cerrar-mapa.OZT` | 40×40 RGBA | Cerrar mapa Tab |

Regenerar: `python cliente-overlay/tema-interfaz-dripus/art/generar_arte.py cliente-overlay/tema-interfaz-dripus/art`
(escribe en la carpeta indicada; los PNG son solo revisión, el cliente carga los `.OZT`).

## Defectos corregidos respecto a la línea base del Frente 0

1. Orbes planos y hotbar simple → marcos de orbe ornamentados propios, ranuras y EXP con bisel dorado, botonera superior de piedra/oro.
2. Inventario angosto con etiquetas de opción recortadas → riel compacto y etiquetas completas; panel y rejilla de piedra/oro.
3. Stats cortado en el borde derecho / textos de clase y servidor superpuestos → panel completo y dos líneas limpias; además queda a la izquierda del inventario como pide el mockup.
4. Ventana de viaje (M) pegada a la izquierda con columnas aplastadas → fork RML/RCSS con columnas flex, filas legibles y cierre carmesí.
5. Mapa Tab con marco cuadrado del template viejo → marco piedra/oro propio, marcadores y cierre propios.
6. Menú de ventanas tapado por el orbe de maná → reubicado a la izquierda del orbe, seis filas visibles.
7. Chat con marco básico → paneles de piedra/oro.

## Capturas reales (`capturas-ui/`)

Cliente real `Main.exe`, cuenta/servidor locales, 1618×947, `MuError.log`: `[LOG] errores/fatal/tj/sintaxis: 0`.

| Captura | Pantalla |
|---|---|
| `01-login-espera.png` | Espera/login |
| `02-lista-servidor.png` | Lista de servidores |
| `03-login-formulario.png` | Formulario de cuenta |
| `04-seleccion-personaje.png` | Selección de personaje |
| `05-mundo-hud.png` | Mundo + HUD completo |
| `06-stats-e-inventario.png` | Stats izquierda + inventario derecha |
| `06b-inventario-solo.png` | Inventario solo (borde derecho) |
| `06c-mundo-sin-ventanas.png` | Mundo sin ventanas |
| `07-stats.png` | Stats solo |
| `08-ventana-viaje.png` | Lista de viaje (M) |
| `09-mapa-tab.png` | Mapa completo (Tab) |
| `10-chat-abierto.png` | Chat abierto (Enter) |
| `11-menu-sistema.png` | Menú de ventanas desde MENU |

Reproducir: definir `DRIPUS_CAPTURE_ACCOUNT` y `DRIPUS_CAPTURE_PASSWORD` en el entorno local (nunca en el repo), servidor OpenMU local en `127.127.127.127:44406`, y ejecutar `python opencode/frente-4-interfaz/capturar_interfaz.py`. El script respeta un solo `Main.exe`, usa `DRIPUS_CAPTURE_OUT` opcional como carpeta de salida y no guarda credenciales.

## Despliegue al cliente

Los archivos del overlay ya están copiados en `MuMain/Data/interface/RmlUi/themes/dripus/` (texto + `.OZT`/`.png` en `art/`). Para reinstalar desde este repo:

```powershell
$src = 'cliente-overlay\tema-interfaz-dripus'
$dst = 'MuMain\Data\interface\RmlUi\themes\dripus'
Get-ChildItem $src -File | Where-Object { $_.Extension -in '.rcss','.rml','.ini' } | Copy-Item -Destination $dst -Force
Copy-Item "$src\art\*" "$dst\art" -Force
```

Respaldo previo verificado y restauración probada: ver rama `opencode/frente-0-inventario` (`RESPALDO-Y-RESTAURACION.md`). No se commiteó `MuMain/Data` ni binarios.

## Solicitud de arte héroe a Muse (tamaños y formatos exactos)

Todo es arte propio Dripus (nada de Webzen/MU/Dragon Ball), sin recoloreo por rampa. Entrega preferida: **PNG-32 RGBA, sRGB, alfa recto** (o TGA 32-bit); nosotros lo convertimos a `.OZT` localmente. Para fondos sin transparencia: PNG-24 RGB. Los tamaños son el archivo final exacto; los de panel/ventana son 2× del espacio de referencia para nitidez al escala de acople.

| Archivo destino | Tamaño exacto | Formato / alfa | Notas de encuadre |
|---|---|---|---|
| `orbe-vida.png` | 256×256 | RGBA32, hueco central circular transparente Ø 186 px | Anillo dorado envejecido sobre piedra azul, gemas rubí en 0/90/180/270° y remates/hojas cada 45°, perlas doradas alrededor (reemplaza `art/orbe-vida`) |
| `orbe-mana.png` | 256×256 | RGBA32, hueco central Ø 186 px transparente | Igual al de vida pero acentos zafiro |
| `minimapa-marco.png` | 256×256 | RGBA32, hueco central Ø 216 px transparente | Aro circular ornamentado con agujas cardinales y rubí al norte (reemplaza `art/minimapa-marco`) |
| `emblema-dripus.png` | 128×128 | RGBA32 transparente | Emblema redondo con gota Dripus |
| `marcador-heroe.png` | 32×32 | RGBA32 transparente | Flecha/estrella carmesí con filo oro, legible sobre mapa oscuro |
| `marcador-npc.png` | 32×32 | RGBA32 transparente | Gema verde con aro dorado |
| `marcador-portal.png` | 32×32 | RGBA32 transparente | Rombo azul con filo oro |
| `cerrar-mapa.png` | 40×40 | RGBA32 transparente | Botón redondo carmesí con aro oro y X clara |
| `bg-login.png` | 1920×1080 | RGB24/PNG-24 sRGB | Escena principal del login (fondo completo, sin UI) |
| `bg-seleccion.png` | 1920×1080 | RGB24/PNG-24 sRGB | Fondo de selección de personaje (sin marcos ni texto) |
| `logo-dripus.png` | 1024×320 | RGBA32 transparente | Logo ornamentado DRIPUS; zona segura central 900×240 |
| `panel-inventario.png` | 380×858 | RGBA32 opaco en el interior, 9-slice inset 20 px | Panel de piedra azul con marco dorado y remate superior; reemplaza el fondo degradado de `my_inventory` |
| `panel-stats.png` | 380×858 | RGBA32, 9-slice inset 20 px | Misma familia que inventario para la ficha de personaje |
| `panel-viaje.png` | 460×862 | RGBA32, 9-slice inset 20 px | Panel de 230×431 de referencia con filo/ornamentos laterales |
| `marco-ranura-equipo.png` | 128×128 | RGBA32, 9-slice inset 16 px | Ranura de equipo con bisel dorado y centro oscuro |
| `marco-celda-grilla.png` | 128×128 | RGBA32, 9-slice inset 16 px | Celda de rejilla de inventario/tienda |
| `riel-cabecera.png` | 512×48 | RGBA32, 9-slice horizontal 24 px | Riel de título con remaches y acento dorado |
| `boton-normal.png` | 192×64 | RGBA32, 9-slice inset 12 px | Botón de piedra con filo oro |
| `boton-hover.png` | 192×64 | RGBA32, 9-slice inset 12 px | Variante iluminada |
| `boton-pulsado.png` | 192×64 | RGBA32, 9-slice inset 12 px | Variante hundida |
| `fondo-menu-ventanas.png` | 256×304 | RGBA32, 9-slice inset 24 px | Menú de 6 filas (122×152 de referencia a 2×) |
| `fondo-tooltip.png` | 256×128 | RGBA32, 9-slice inset 16 px | Tooltip de objeto |
| `fondo-chat.png` | 512×256 | RGBA32, 9-slice inset 16 px | Registro/entrada de chat |
| `barra-hud-fondo.png` | 1024×128 | RGBA32, 9-slice inset 32 px | Banda inferior del HUD detrás de hotbar/skills |
| `icono-tienda.png`, `icono-personaje.png`, `icono-inventario.png`, `icono-amigos.png`, `icono-menu.png` | 64×64 cada uno | RGBA32 transparente | Iconos de la botonera superior (se muestran a 24 dp) |
| `icono-chat-global.png`, `icono-chat-party.png`, `icono-chat-guild.png`, `icono-chat-whisper.png`, `icono-chat-comercio.png`, `icono-chat-sistema.png`, `icono-chat-aviso.png` | 32×32 cada uno | RGBA32 transparente | Iconos de canales de chat |
| `cerrar-ventana.png` | 64×64 | RGBA32 transparente | Botón X de ventanas acopladas |
| `fondo-mapa-piedra.png` | 256×256 | RGBA32 opaco repetible (tile) | Textura de fondo para el mapa completo |

Nota de integración: los `.OZT` actuales generados por `art/generar_arte.py` son el arte provisional propio que ya se ve en las capturas; al recibir los PNG de Muse se convierten al mismo nombre `.OZT` (TGA-32 sin pérdida dentro del contenedor) y se recaptura. Para piezas 9-slice se respetarán los insets indicados; si Muse entrega otra dimensión, se reescala solo la pieza completa antes de convertir, manteniendo proporción.

## Límites y pendientes honestos

- Esta tanda cubre y captura: login, servidor, selección, HUD/mundo, stats, inventario (solo y en pareja), viaje, mapa Tab, chat y menú de sistema, todo en cliente real con 0 errores de log.
- Quedan restilizados por CSS/tokens pero **sin captura propia en esta tanda** (requieren NPC/objetos/otro PJ): tienda NPC, trade, storage, my shop, lucky item, gremio/party, confirmación genérica, tooltip en juego. No se declaran verificados hasta abrirlos y capturarlos.
- No se tocó el modelo de personajes ni se agregó arte externo; los fondos de login/selección provienen del tema instalado aprobado y se copiaron al overlay.
- No se generaron imágenes con Flow MCP (sigue pendiente la validación del piloto Orc por el dueño; login listo con `cd C:\Users\2026\flow-mcp; npm run login`).
