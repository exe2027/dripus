# DRIPUS — Primer pack de audio propio

Muestra funcional para juzgar el estilo. **Todavía no está integrado al cliente MuMain ni al servidor OpenMU**; eso va en la fase de integración.

Todo fue generado localmente por código/síntesis (`scripts/generar_audio.py`, Python + numpy/scipy + ffmpeg). **Sin samples, sin música con derechos y sin ningún asset de audio de Webzen/MU.**

## Música

| Archivo | Duración | Descripción |
|---|---|---|
| `musica/tema-ingreso.mp3` | 53,3 s | Pantalla de ingreso/selección. Orquestal medieval oscuro y épico en Re menor, 72 BPM: cuerdas y coro sintetizados, arpegios de arpa, campanas, timbales y melodía de corno. Loopable (la cola de reverb se pliega sobre el inicio). |
| `musica/tema-plaza.mp3` | 50,0 s | Mapa principal/plaza nocturna. Medieval cálido y tranquilo en Sol mayor, 96 BPM: laúd arpegiado, flauta con melodía, cuerdas suaves, tambor de mano y campanas lejanas. Loopable. |
| `demo-ingreso-a-plaza.mp3` | 30,0 s | Mezcla demo de la secuencia del video concepto: tema de ingreso → clic ENTRAR + confirmación → selección de personaje + aleteo → transición al tema de plaza con fuente, fragua, pasos sobre piedra y moneda de oro de fondo. |

## Efectos (`sfx/`, WAV estéreo 44,1 kHz)

| Archivo | Duración | Cómo se generó |
|---|---|---|
| `clic-interfaz.wav` | 0,12 s | Pulso senoidal agudo + ruido filtrado |
| `entrar-confirmar.wav` | 1,4 s | Dos campanas (parciales inarmónicos) + arpa |
| `seleccionar-personaje.wav` | 1,8 s | Arpegio ascendente de arpa + campana |
| `pasos-piedra.wav` | 2,4 s | 6 pasos: golpe grave filtrado + roce de piedra, alternando paneo |
| `fuente-loop.wav` | 4,0 s | Ruido de agua filtrado en loop sin corte + gotas |
| `fragua-loop.wav` | 4,0 s | Fuego grave en loop + crepitación + martillo lejano |
| `aleteo-alas.wav` | 1,6 s | 3 barridos de ruido con envolvente de ala |
| `desenvainar-espada.wav` | 1,2 s | Roce metálico ascendente + brillo final |
| `beber-pocion.wav` | 1,6 s | Tragos/burbujas + brillo de curación |
| `subir-nivel-evolucion.wav` | 3,2 s | Fanfarria de cornos + campanas + coro + timbal + destello |
| `moneda-oro.wav` | 1,0 s | 3 tintineos metálicos |
| `abrir-ventana-inventario.wav` | 0,9 s | Pergamino/madera + dos notas de laúd |

## Cómo se generó

- **Cuerdas/coro/corno/flauta**: síntesis aditiva (armónicos con vibrato y desafinación leve; el coro usa formantes tipo vocal).
- **Arpa/laúd**: Karplus-Strong (cuerda pulsada física simulada).
- **Campanas/monedas/espada**: parciales inarmónicos con decaimiento exponencial.
- **Agua/fuego/pasos/aleteo**: ruido filtrado por bandas con envolventes.
- **Reverb**: convolución con impulso sintético estéreo (ruido con decaimiento).
- **Master**: saturación suave (sin clipping duro) y normalización de pico.

## Verificación ejecutada

- `ffprobe` en los 15 archivos: duraciones y formatos correctos (MP3 192 kbps / WAV PCM, 44,1 kHz estéreo).
- Niveles (`volumedetect`): picos máximos entre −6,3 dB (temas) y −2,0 dB (fanfarria); **sin clipping**.
- Loudness (`loudnorm`): tema ingreso −17,0 LUFS, tema plaza −17,5 LUFS, demo −15,4 LUFS; true peak ≤ −4,9 dBTP.
- `silencedetect` (−50 dB, >1,5 s): **sin silencios accidentales** en temas ni demo.
- RMS por segundo de la demo revisado: secuencia continua sin huecos.

## Límites honestos de calidad

Es síntesis local, no una orquesta real ni librerías de samples profesionales: cuerdas y coro se reconocen como sintetizados, sin articulaciones humanas (arco, respiración, fraseo). Alcanza para prototipo y para juzgar estilo/dirección; el audio final puede subir de nivel con mejores instrumentos virtuales o grabación, manteniendo las mismas composiciones.

## Plan de audio para la fase de integración

### Por mapa (8 mapas, un tema loopable + ambiente por mapa)
1. **Valle de las Quests — Capital**: tema plaza (este pack) + fuente, fragua, murmullo de mercado.
2. **Cumbres Heladas**: cuerdas frías y campanas de hielo, viento, pasos en nieve.
3. **Ciudad Sumergida**: arpa con reverb larga, burbujas, coro lejano, agua profunda.
4. **Selva Oscura**: percusión de madera, flauta grave, insectos y gotas.
5. **Desierto de Ceniza**: laúd solitario, viento seco, campanas de ruina.
6. **Islas del Cielo**: coro y arpa etéreos, viento alto, aleteos.
7. **Volcán Infernal**: timbales, coro oscuro, lava y fragua grande.
8. **Mazmorra del Inframundo**: drones graves, gotas en caverna, cadenas, coro disonante; tema de boss final aparte.

Variantes: combate (misma armonía + percusión/cuerdas rítmicas, crossfade al entrar en pelea), boss por mapa y jingle de quest completada.

### Por clase y skill
- **Firma sonora por clase**: caballero oscuro (campana grave + espada), mago oscuro (cristal + coro), elfa (arpa + flecha), caballero de hielo (hielo quebrándose), vikingo (cuerno + hacha + lobo), orco (tambor grave + rugido sintetizado), bruja (campanillas + cuervo).
- **Skills**: capas reutilizables por elemento (fuego, hielo, rayo, veneno, luz, oscuridad) × tipo (lanzamiento, impacto, área, buff), para cubrir las ~294 skills de la plantilla OpenMU sin grabar una por una.
- **Combate**: golpes por tipo de arma, bloqueos de escudo, muerte de monstruo por familia, drops por rareza.
- **Interfaz**: clic, confirmar, cancelar/error, abrir/cerrar ventana, equipar/desequipar, compra/venta, chat y aviso de quest (base ya incluida en este pack).
- **Evolución**: fanfarria de este pack como base, con variante mayor para la evolución épica.

### Integración técnica (cuando toque)
- Música en streaming con loop sin corte (OGG/MP3) y crossfades entre mapas/combate.
- SFX cortos en WAV/OGG precargados, con variación aleatoria leve de tono en pasos/golpes para no sonar repetitivos.
- Buses separados música/ambiente/efectos/interfaz con volumen independiente en opciones.
