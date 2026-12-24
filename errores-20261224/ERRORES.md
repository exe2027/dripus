# Dripus — Errores con foto (24-dic-2026)

Índice para Claude. Cada problema: **qué se ve** (foto), **causa conocida**,
**solución pedida** y **estado honesto**. Las fotos son hojas reales ya
existentes en el proyecto, copiadas y renombradas en `fotos/`; ninguna fue
inventada. Donde no hay foto se marca **SIN FOTO**.

En el repo público las fotos van como `fotos/*.jpg.b64` (el conector de
GitHub solo sube texto UTF-8); `python3 decodificar.py` las devuelve a JPG.
En local están como JPG directo.

Regla que gobierna todo: «listo» = probado en cliente real, cámara 850, HD,
cerca y lejos, frente/perfil/espalda/caminando. Render o tests no bastan.
Piloto aprobado antes de masa. Todo hand-painted diffuse-only, sin turquesa
dominante, set fiel a su 2D pero personaje visible debajo.

---

## 1. Cabeza invisible / chica — Witch sin cabeza
![Witch](fotos/01-cabeza-witch-invisible.jpg)
![Cabeza chica](fotos/01b-cabeza-chica-antes-despues.jpg)
- **Qué se ve:** gorro puesto y no se le ve la cabeza; al agrandarla se veía chica y rara.
- **Causa:** la cabeza existía como columna de piel plana sin rostro ni pelo, igual en las 7 clases; el set reemplaza el cuerpo, así que casco = sin cabeza.
- **Solución pedida:** casco/gorro con cabeza y pelo integrados (idea del usuario), proporción WoW/LoL (regla 70/30, cabeza agrandada para lectura cenital), cara legible de lejos. Plan exacto del usuario: cuello cilindro angosto, `Head_Base` + `Hair_Cap` geosets, tabla `HelmMode NONE|HIDE_HAIR|HIDE_ALL`, `hideForearms/hideShins/hideTorso`, Data Transfer de weights.
- **Estado:** cabeza/pelo integrados y agrandados en render 7/7; parche «cabeza bajo casco» aplicado (causa raíz en `SetCharacterScale`: casco nuevo quedaba Type=-1 sin cabeza). **Sin compilar/capturar en cliente todavía** (lock ocupado, RAM).

## 2. Cascos/gorro en los hombros, no en la cabeza
![Gorro cliente](fotos/02-gorro-casco-en-hombros-cliente.jpg)
![7 cascos](fotos/02b-7-cascos-render.jpg)
- **Qué se ve:** borde del gorro en cuello/hombros, tapa la cara.
- **Causa:** cascos normalizados a caja y151–195 contra cabeza y159–188.
- **Solución pedida:** altura por clase sobre la frente, cara debajo visible, en las 7 clases.
- **Estado:** corregido por clase y verificado Witch/Elf en cliente; otras 5 solo render. GLB v10-gorro falta instalar sobre inventario-gira.

## 3. Cara, pelo, brazos y manos no se ven bajo el set
![7 cabezas](fotos/03-7-cabezas-con-casco.jpg)
- **Qué se ve:** con set puesto desaparece el personaje; manga corta o set rajado no muestra piel.
- **Causa:** cada pieza reemplaza el cuerpo en vez de ir encima.
- **Solución pedida:** cuerpo base siempre presente; cada pieza trae su parte visible (casco cabeza/pelo, guantes manos/antebrazos, botas pies); donde el set abre se ve piel propia por clase.
- **Estado:** sets v13 y 35 piezas con cuerpo en render; captura cliente pendiente.

## 4. Personaje base no se ve como las 7 imágenes oficiales
![Tu imagen vs cliente](fotos/04-personaje-base-no-igual-imagen.jpg)
- **Qué se ve:** sin set, cuerpo plantilla oscuro sin rostro/pelo/barba/orejas; Shadow, Elf y Witch con colores de set que no calzan con su imagen.
- **Causa:** nunca se proyectó la imagen base sobre el personaje; ropa base humilde no existe en cliente.
- **Solución pedida:** piloto Shadow Knight proyectando su imagen exacta, sin set primero y con set después, cerca frente/perfil/caminando.
- **Estado:** piloto en curso, sin resultado validado.

## 5. Colores del set no calzan con el 2D
![Colores](fotos/05-colores-no-calzan-2d.jpg)
- **Qué se ve:** pelaje marrón vuelto naranja, gemas cian neón, oro amarillo, shadow blanco/rojo/azul vuelto verde eléctrico.
- **Causa:** saturación acumulada Kaggle ×1,22 + HD ×1,38 + v6 ×1,15 ≈ ×1,93, más emissive turquesa y contorno grueso.
- **Solución pedida:** sin post de saturación/posterizado en regeneraciones; desaturar hacia paleta exacta del 2D; el set manda, colores exactos.
- **Estado:** v8-fiel validado Viking/Shadow en cliente; techo = regenerar Paint sin post.

## 6. Espalda y perfil planos (proyección 2D)
![v10 v11](fotos/06-espalda-perfil-v10-v11.jpg)
![Proyección cliente](fotos/06b-proyeccion-2d-cliente.jpg)
- **Qué se ve:** frente casi igual al 2D; espalda/perfil color base plano, costura en casco de perfil, craquelado en guantes/pantalón v11.
- **Causa:** no existe imagen 2D trasera; espalda v11 es derivada espejada, no reverso real.
- **Solución pedida:** en el juego casi igual al 2D puesto en el personaje; decidir si generar vistas traseras.
- **Estado:** v10 aprobado y aplicado 674/700 piezas, error color 35,0→0,29; v11 construido, **validación cliente en cola**.

## 7. Trazo blanco alrededor del personaje
![Trazo blanco](fotos/07-trazo-blanco-material.jpg)
- **Qué se ve:** halo blanco en contorno y piezas.
- **Causa:** material sin textura embebida: el cargador GLB del cliente ignora `baseColorFactor` y pinta textura de reserva blanca.
- **Solución pedida:** regla permanente, ningún material GLB sin textura embebida.
- **Estado:** corregido y validado en cliente (PNG sólida 16×16 del propio color).

## 8. Pies elásticos / botas pegadas al caminar
![Pies](fotos/08-pies-elasticos-caminata.jpg)
- **Qué se ve:** lámina elástica entre piernas, pies pegados.
- **Causa:** pantalón con 1.307 vértices con peso en ambas piernas; cada bota ~7% amarrada a la pierna contraria.
- **Solución pedida:** cada bota/pierna 100% su hueso, hueco real entre botas.
- **Estado:** v7 corregido, hueco 10,4, distancia en ciclo 11,2–39,6; captura solo Shadow/Viking.

## 9. Cuerpo cortado y guantes de un solo guante
![Cuerpo cortado](fotos/09-cuerpo-cortado-cliente.jpg)
![Botas](fotos/09b-botas-pegadas-separadas.jpg)
- **Qué se ve:** cuerpo se corta bajo la armadura; guantes masa con un solo guante (21 casos, shadow-knight-02 sin ambos).
- **Causa:** limpieza de flotantes borró el otro guante del par como isla; bajo-armadura tubo oscuro.
- **Solución pedida:** un guante en cada brazo; regenerar conservando 2 componentes tipo prenda. Revisar además 15 armaduras, 5 botas y 22 imágenes de ropa truncadas en el borde.
- **Estado:** lista exacta identificada; regeneración pendiente de GPU. **SIN FOTO específica de guantes** (la hoja es del cuerpo cortado).

## 10. Inventario desalineado y detalle genérico
![Inventario 2D](fotos/10-inventario-desalineado-2d.jpg)
![Hover detalle](fotos/10b-inventario-hover-detalle-generico.jpg)
- **Qué se ve:** pieza no alineada con la casilla; guantes/botas en V/diagonal y chicos; nombre genérico «Caballero Dragón» para todo.
- **Causa:** un solo ítem nº29 por grupo compartido por los 140 sets; pose 3D heredada.
- **Solución pedida:** cada pieza como su 2D, gira en hover, detalle propio en español; ítem propio por set/pieza.
- **Estado:** alineación corregida −3px, hover gira a 45°/s en código; **giro suave sin verificar en cliente**; ítem propio pendiente.

## 11. Aura +13 mancha roja y glow turquesa +9
![Aura +13](fotos/11-aura-mas13-mancha-roja.jpg)
![Brillo quemado](fotos/11b-brillo-quemado-aura.jpg)
- **Qué se ve:** aura coral como mancha roja opaca a los pies, tapa el set; aura +9 turquesa.
- **Causa:** `RenderBurnedGlow` escala 3,4/5,2 sin limpiar; paleta turquesa anterior.
- **Solución pedida:** +9 aura dorada, +13 halo coral/dorado limpio sin tapar el set, brillo quemado pedido por el usuario.
- **Estado:** glow dorado en código verificado; **foto +9/+13 sin turquesa pendiente** por cola de cliente.

## 12. Marcador al apretar un punto en el mapa no se ve
![Cursor marcador](fotos/12-marcador-mapa-cursor.jpg)
- **Qué se ve:** cursor mano-gauntlet sí; selección en el suelo no fotografiada visible.
- **Causa:** marcador dura ~1,2 s; nunca se capturó en el momento.
- **Solución pedida:** marcador visible y fotografiado en cliente.
- **Estado:** pendiente, no afirmar que se ve.

## 13. Mapas: se parece al MU, hexágono, casas caja, turquesa
![Identidad](fotos/13-se-parece-al-mu-turquesa.jpg)
![Suelo](fotos/13b-suelo-hexagono-mapas.jpg)
![8 mapas](fotos/13c-capital-y-8-mapas.jpg)
- **Qué se ve:** suelo hexagonal, casas caja techo plano plantilla, banner cruzando, chat cortado a la derecha, objeto verde/turquesa en primer plano plaza, turquesa dominante.
- **Causa:** geometría y texturas de plantilla; LUT anterior teñía verde-petróleo.
- **Solución pedida:** mapas súper bien en los 8: manchas grandes, camino piedra cálida, techos de color por región, niebla por bioma, props con historia, minimapa igual al real, colisión en objetos.
- **Estado:** identidad cálida dorada validada; Capital piloto aplicado en disco **sin captura del después**; otros 7 con suelo viejo/turquesa. No replicar hasta aprobar Capital.

## 14. Monstruos y NPC sin validar en cliente
![Monstruos 207](fotos/14-monstruos-207-sin-validar-cliente.jpg)
![NPC 73](fotos/14b-npc-73-sin-validar-cliente.jpg)
![Grises](fotos/14c-monstruos-grises-por-diseno.jpg)
- **Qué se ve:** 207 monstruos y 73 NPC en 2D; algunos tiernos, kentauros es jinete, Lirien cola de sirena, Pluma Real alas, 7 NPC con animal fusionado.
- **Causa:** masa 3D incompleta; QA de color absoluto rechazaba grises legítimos por diseño (29 grises, 60 desaturados).
- **Solución pedida:** QA relativo a la fuente; regenerar 7 NPC HOLD; montar por slot y validar a distancia de juego, jefes con aura.
- **Estado:** NPC 66/73 listos para GPU, paquete v2 listo; monstruos en masa 463.

## 15. Alas/armas Lightning grises tipo blob
![Alas grises](fotos/15-alas-lightning-grises-blob.jpg)
![Armas grises](fotos/15b-armas-lightning-grises.jpg)
![Causa Paint](fotos/15c-paint-sin-alfa-causa.jpg)
- **Qué se ve:** 56/60 texturas grises, alas sin forma, huecos y fragmentos.
- **Causa:** imágenes RGB sobre gris sin alfa: Paint leyó la losa gris como objeto. Kaggle ropa salió bien porque preparaba RGBA silueta 86%.
- **Solución pedida:** RGBA alfa por distancia al gris, misma imagen a forma y Paint 2048, compuerta QA dura de color, sin post saturación.
- **Estado:** lote gris descartado (~140); Lightning corregido produjo 64 GLB QA OK y agotó créditos gratis; Kaggle es lane principal.

## 16. Corona flotante turquesa / corona nueva sin foto
![Corona flotante](fotos/16-corona-flotante-turquesa.jpg)
![Corona nueva](fotos/16b-corona-nueva-sin-foto-cliente.jpg)
- **Qué se ve:** corona GM flotando alto, turquesa; corona dorada con rubíes aprobada en 2D instalada sin foto en cliente.
- **Causa:** offset GM original; capturas murieron por OOM/lock.
- **Solución pedida:** corona puesta sobre el casco, dorada cálida, silueta de 3 puntas como el 2D aprobado.
- **Estado:** instalada bajada −34 cm; falta foto cliente y malla con silueta exacta (GPU).

## 17. Personaje miniatura, no distinguible de lejos
![Cámara 850](fotos/17-lectura-lejos-camara-850.jpg)
![Cerca HD](fotos/17b-personaje-cerca-hd.jpg)
- **Qué se ve:** a distancia de juego ~90 px, parece pixel art; detalle fino no cabe.
- **Causa:** cámara 1300 original y config Classic que apaga filtrado/AA/nitidez.
- **Solución pedida:** cámara 850 permanente, config HD siempre, silueta gruesa, color de clase, contorno fino, sombra de contacto; mostrar cerca y grande.
- **Estado:** cámara 850 instalada; config HD falta fijar en carpeta de usuario.

## 18. Textura moteada/ruidosa de cerca
![HD moteado](fotos/18-hd-moteado-piernas-botas.jpg)
- **Qué se ve:** piernas y botas moteadas, ruido en textura HD.
- **Causa:** fuente ~480 px escalada a 1024 y saturación acumulada.
- **Solución pedida:** regenerar elegidas en 1024 nativo, Paint sin post, difusa 2048.
- **Estado:** conocido, techo de calidad actual.

## 19. Interfaz: minimapa, barra, orbes, tienda y textos
![Minimapas](fotos/19-minimapas-ilustrados.jpg)
![Barra](fotos/19b-barra-inferior-pociones.jpg)
![Monedas](fotos/19c-monedas-droins-runas-tienda.jpg)
- **Qué se ve:** minimapa «hecho en paint», barra recortada/deformada en intentos previos, orbes sin degradado en una versión, tienda con «Runas de merito» sin tilde y categorías en inglés, mensajes servidor con «Zen».
- **Causa:** diseño aplicado recortando en vez de tal cual; textos servidor OpenMU sin tocar.
- **Solución pedida:** barra entera todo ancho sin deformar, HUD dorada cálida tipo foto ejemplo, Droins/Runas en todo, español completo, compra tienda verificada contra servidor.
- **Estado:** HUD dorada y monedas en inventario validados; tienda en preview, compra sin verificar.

## 20. Movimientos y ataques de plantilla
![Movimientos](fotos/20-movimientos-ataques-plantilla.jpg)
- **Qué se ve:** caminar/correr/ataque funcionan pero son clips de plantilla; sin estela de arma ni respiración idle.
- **Causa:** 7 clases traen 82 clips idénticos entre sí; ninguna animación propia todavía.
- **Solución pedida:** estela color de orbe por clase, idle procedural, ritmo por clase, clips propios solo ultimates; castear y verificar los 224 activos (hoy 5 verificados al inicio, 70 principales parcial).
- **Estado:** auditoría hecha; VFX propio Shadow creado sin casteo verificado en cliente.

---

## Problemas técnicos SIN FOTO

### 21. Kaggle masa 463 falló sin monitoreo — SIN FOTO
Corrida Versión #1 terminó en fallo a los 56m47s, 0 lotes, por carpeta
`/kaggle/working/Hunyuan3D-2/piloto/` inexistente. Nadie monitoreó hasta que
el usuario preguntó. Cuota restante 25 h 35 min de 30, cuenta única
sebastianmontes20222@gmail.com / sebamontes. Solución: crear carpetas antes,
piloto 4 con QA relativo, verificar primer lote, monitorear por lotes y
reportar conteo real. Lightning agotó créditos gratis con 64 GLB QA OK,
quedan 399 de 463. Colab detenido por orden del usuario; reactivable si
Kaggle cae. No crear cuentas nuevas; bitsoner01 suspendida, vikingosfood sin
verificación aplicable y sesión cerrada.

### 22. VM 8 GB: OOM y lock de cliente — SIN FOTO
Capturas mueren por memoria con 8+ frentes en paralelo peleando el mismo
cliente/BD. Solución: serializar cliente, un solo proceso con cliente/BD,
GPU en paralelo, BD siempre restaurada hash igual posición 124,114.

### 23. GLB pesados y disco lleno — SIN FOTO
Sets GLB 48–77 MB; disco llegó a llenarse y el usuario borró workspaces.
Limpieza segura liberó 9,65 GB reales. Solución: compactar GLB antes de
empaquetar, no duplicar zips.

### 24. Reset 600 contra maestro 400 y SQL sin ejecutar — SIN FOTO
Reset configurado a 600 en BD pero servidor sin reiniciar (en vivo manda 400);
cliente asume maestro desde 400 y eventos con techo 400; equipo 401–600 sin
definir (Claude propuso sin sets nuevos: árbol maestro, +10 a +13, títulos).
SQL de renombre de poderes por raza listo sin ejecutar. Solución: reiniciar,
probar 400 no resetea y 600 sí, resolver tramo 401–600.

### 25. Montaje por slot incompleto — SIN FOTO
140 sets sin ítem propio, armas/escudos/alas/monstruos/NPC descargados sin
montar todos por slot con nombre y detalle. Solución: cablear ítem/slot real
por pieza y validar +0/+9/+13 frente/perfil/espalda/caminando/lejos.

### 26. Licencias — SIN FOTO
Origen/licencia de los 7 GLB de personaje sin confirmar; Hunyuan licencia
Tencent con territorios fuera si se publica global; MuMain/Data Webzen nunca
a GitHub ni publicación; crudos CGHEVEN no van a GitHub por licencia.
Juego solo local salvo sí nuevo del usuario.

### 27. Nacer por región — SIN FOTO
Diseño: cada clase nace en su región, pero Viking/Witch/Orc/Elf caerían en
mapas nivel 120–320. Usuario eligió **b) zona inicial segura nivel 1 por
región** contra la recomendación a). Bolsillos 1–10 diseñados con NPC y
portal a Capital, SQL listo sin ejecutar; riesgos: Mirath safezone=0, Viking
sin alas no vuelve, NPC sin spawn en BD.

### 28. Videos y login pendientes — SIN FOTO
Video publicitario de lore terminado 6:24. Faltan 7 videos de presentación
por clase, video absorbiendo orbe Shadow y matando monstruos, login animado
estilo LoL en cliente y regrabar recorrido con HUD actual. Entregable mínimo
pedido: recorrido en cliente real con cara y pelo, sin set y con set,
Capital, pelea, subida de nivel y poder, todo en español.

---

## Qué se le pide a Claude
Por cada problema 1–28: causa raíz, solución ordenada ejecutable sin rehacer
lo que funciona, cómo se valida en cliente real y qué evidencia lo prueba.
Sin reinventar la rueda: WoW geosets, MU partes base + equipo hijo, LoL
regla 70/30. Honestidad con el plazo: qué queda listo hoy y qué no, con
horas por frente. Decisiones en a/b/c con impacto, costo y recomendación.
