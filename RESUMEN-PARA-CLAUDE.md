# Dripus — resumen del proyecto para Claude (24-dic-2026)

## Qué es
**Dripus** es un MMORPG medieval dark-fantasy propio, hand-painted estilo WoW/LoL,
construido sobre OpenMU (servidor) + MuMain (cliente) solo como plantilla interna
privada de desarrollo. Identidad, nombres, lore, arte y textos propios; sin
contenido MU/Webzen/Dragon Ball. Hoy es **solo local**, no publicado.
Repo privado de respaldo: `exe2027/dripus` (sin MuMain/Data ni secretos:
eso no se sube nunca; el repo guarda diseño, catálogos, informes y arte propio).

Tagline: **«Las alas se ganan. El nombre se paga.»**
Gancho: un dios murió, su sangre (la Gota de Rubí) cayó al valle y latió; siete
pueblos llevan mil años peleando por lo que cada uno escuchó en ese latido, y
ahora late más rápido. Villano: Casimir Vell, el Primer Deudor, que vendió su
nombre para detener la guerra y quiere recuperarlo. Corona del Consejo dorada
con rubíes sobre la silla vacía: quien la porta no manda, responde.

## Diseño cerrado
- **7 clases** con evoluciones por quest: Shadow Knight→Blade Warden→Blade
  Sovereign; Dark Sage→Soul Sage→Archmage; Elf Huntress→Elf Muse→Elf Queen;
  Ice Knight→Frost Duelist; Viking→Wolf Emperor; Orc Brute→Fist Tyrant;
  Witch→Blood Witch→Void Witch.
- **8 mapas 256×256**: Rubyheart Vale (Capital), Frostspire Peaks, Sunken City
  of Mirath, Gloomgrove Wilds, Ashen Desert, Skyward Isles, Embermaw Volcano,
  The Hollow Below. Cada clase nace en su región; Capital e Inframundo de todos.
- **Reset a nivel 600**. PvP libre con castigo, rates generosos, eventos todos.
- Monedas: **Droins** (normal) y **Runas** (shop).
- **Todo hand-painted, diffuse-only**, sin PBR fotorrealista ni espalda sin
  pintar: personajes, sets, alas, monturas, monstruos, NPC, mapas, interfaz,
  minimapa, cursor, orbes. Paleta cálida dorada (HUD tipo WoW clásico); el
  turquesa quedó fuera como acento dominante.
- Alas, arma, escudo, set y mascota son ítems equipables separados, nunca
  pegados al cuerpo. La evolución cambia rostro/pelo/ropa base, no alas/arma.
- **El set manda visualmente** (fiel a su imagen 2D), pero el personaje se ve
  debajo donde el set abre: cara, brazos, manos y pelo visibles; manga corta o
  set rajado deja ver piel. Casco/gorro con cabeza y pelo integrados
  (sistema tipo WoW geosets / MU partes base: Head_Base + Hair_Cap,
  HelmMode NONE/HIDE_HAIR/HIDE_ALL).
- Inventario: cada pieza como en su 2D, gira en 3D al pasar el mouse y muestra
  detalle en español. Cámara de juego 850, todo distinguible cerca y de lejos.

## Poderes
- Plantilla: 387 poderes definidos; **224 activos = 32 por clase** sin cruces
  incoherentes (elfo solo Elf, hielo Ice, sangre/vacío Witch…), 157 pasivos de
  árbol maestro, 85 armas con poder propio.
- **Cada poder es un orbe-ítem, color por clase** (rubí Shadow, violeta Dark
  Sage, esmeralda Elf, celeste Ice, ámbar Viking, brasa Orc, magenta Witch);
  usarlo aprende el poder. Diseño 2D de los 7 orbes aprobado.
- Catálogo de nombres/detalles: **956 entradas** (140 sets×5 piezas, 140 armas,
  71 escudos, 45 alas), nombres propios en inglés, descripción en español,
  rareza, nivel, stats y mejora +0..+13 (aura +9 dorada, +13 coral/dorada).
- VFX: reutilizar efectos que funcionan recoloreando por clase + flipbooks
  libres con licencia verificada (CGHEVEN, Kenney CC0); ultimates desde cero.
  Piloto VFX propio Shadow (rubí) creado; casteo en cliente por verificar.

## Arte producido (conteos reales)
- **Sets**: 140 sets, **700 imágenes de ropa sola** (casco/armadura/guantes/
  pantalón/botas por pieza, fondo gris, luz plana) y **700 GLB pintados** vía
  Kaggle/Hunyuan3D. Defectos conocidos: 21 guantes con un solo guante,
  15 armaduras y 5 botas a revisar, 22 imágenes truncadas en el borde.
- **Proyección 2D**: la superficie frontal de cada pieza recibe el píxel exacto
  de su imagen 2D (error de color ~35→0,3); v10 aplicada a 674/700 piezas,
  v11 (espalda/perfil derivados) construida, validación en cliente en cola.
- **Objetos**: 533 imágenes (armas 140, escudos 71, alas/capas 45, monturas 7,
  mascotas 14, monstruos 64 + jefes 16, props 32, mapa extra 64, ítems 80)
  + 64 objetos de mapa por bioma. Total inicial catalogado: 1.297 imágenes.
- **Monstruos**: 207 modelos únicos de plantilla diseñados en 2D hand-painted
  (+80 propios por bioma). Masa 3D de 463 (alas 45 + armas 140 + escudos 71 +
  monstruos 207) en producción GPU gratuita (Kaggle/Lightning), QA de color
  relativo a la fuente (los grises por diseño no se rechazan).
- **NPC**: 73 únicos inventados por oficio y mapa, cada uno con set de trabajo,
  nombre y frase; 66 listos para GPU, 7 a regenerar.
- Video publicitario del lore terminado: 6 min 24 s, narración y subtítulos.

## Estado en cliente (validado jugando, no solo en papel)
Login/mundo/movimiento, 8 mapas, spawns/NPC/jefes/rates/PvP/eventos, audio
propio 918/918, HUD cálida dorada, minimapa ilustrado, Droins/Runas, cámara
850, sets de las 7 clases puestos +0/+9/+13, inventario por pieza girando con
detalle, pies sin efecto elástico, trazo blanco corregido, gorros/cascos en la
cabeza con cabeza/pelo integrados (render validado; captura cliente en cola),
corona dorada instalada sobre el casco, reset 600 en configuración (falta
reiniciar servidor y probarlo en vivo).

## Lo que falta (honesto)
Masa 463 completa montada por slot con ítem propio por set (hoy ítem nº29
compartido), NPC/monturas/ítems en 3D, personajes base iguales a sus imágenes
oficiales (rostro/pelo/barba), mapas «súper bien» en los 8 (Capital piloto
aplicada, falta captura), aura +13 limpia fotografiada, 224 poderes casteados
uno por uno (70 principales catalogados, casteo parcial), orbes-ítem
aprendiendo poder en vivo, videos de presentación por personaje, login
animado en cliente, textos de servidor en español (Zen→Droins), comunidad.
Licencia Hunyuan (Tencent) a revisar si algún día se publica global.

## Cómo se trabaja
Piloto primero, aprobación, luego masa. Nada se dice «listo» sin validar en
cliente real en condiciones reales y mostrar evidencia grande. GPU gratuita en
paralelo (Kaggle/Colab/Lightning/HF), nada pagado sin aprobación. Reemplazar
por mismo slot sobre la plantilla, nunca desde cero si se puede heredar
rig/animación. Documentos clave en el repo: `PLAN-MAESTRO-DRIPUS-20261224.md`,
`plan-maestro-20261224/`, `lore-v3-20261224/`, este resumen.
