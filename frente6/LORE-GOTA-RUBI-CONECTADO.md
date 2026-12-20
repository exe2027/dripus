# DRIPUS — Lore Gota de Rubí conectado (frente 6, 20-dic-2026)

Fuente de verdad de diseño: `ARQUITECTURA-LORE-Y-PODERES.md` +
`IDENTIDAD-DRIPUS.md`. Este documento conecta ese lore con lo que hoy
existe en datos (`mapas-8/spawns.json`, nombres visibles renombrados en
`MuMain/src/bin/Data`) y marca qué es diseño y qué está en el juego.
No se inventan NPC/bosses: los de la tabla salen de `spawns.json`.

## Hilo conductor

La **Gota de Rubí** cayó sobre el valle, latió y dio alas a los mortales.
Su luz se filtró a los 8 mapas: son las ocho heridas de una misma caída.
Evolucionar = cargar una parte mayor de la Gota sin romperse; por eso las
**alas son ítem equipable separado** (la quest entrega el ítem al
inventario, no pone alas visibles) y la moneda es **Oro** con la Gota
grabada. El emblema (gota alada) va en logo, centro del HUD, minimapa
(norte), carga y sellos de eventos.

## Clases × herida × NPC guía × boss de su prueba

| Clase (visible ES) | Evoluciones | Herida/mapa ligado | NPC guía (en datos) | Boss de la cadena |
|---|---|---|---|---|
| Caballero Oscuro | Blade Warden → Blade Sovereign | Volcán Infernal / Mazmorra | Sacerdotisa de evolución (Capital) | Señor del Inframundo |
| Mago Oscuro | Soul Sage → Archmage | Ciudad Sumergida | Sacerdotisa del templo (Sumergida) | Bahamut renombrado en datos* |
| Elfa | Elf Muse → Elf Queen | Selva Oscura | Sacerdotisa (Selva) | Guardián de la Selva |
| Caballero de Hielo | Frost Duelist | Cumbres Heladas | Guardia del paso / Marlon | Reina de Hielo |
| Vikingo | Wolf Emperor | Desierto de Ceniza (rutas) | Guía del desierto | Balrog de las ruinas renombrado* |
| Orco | Fist Tyrant | Volcán Infernal (minas) | Herrero de la fortaleza | General de Ceniza |
| Bruja | Blood Witch → Void Witch | Mazmorra / Ciudad Sumergida | Sacerdotisa (entrada Mazmorra) / Mercader oscuro | Señor del Inframundo |

\* `spawns.json` aún etiqueta dos bosses con nombre de plantilla
(Bahamut, Balrog, y también Balgass/Kundun/Erohim); en los datos visibles
del cliente ya están renombrados (Kundun→Señor del Inframundo,
Balgass→General de Ceniza, Erohim→Guardián de la Selva). Defecto de
documento de diseño, no de pantalla; queda nombrado.

Nombres de clase en inglés propio (decisión cerrada): Shadow Knight,
Dark Sage, Elf Huntress, Ice Knight, Viking, Orc Brute, Witch. En
pantalla en español: Caballero Oscuro, Mago Oscuro, Elfa, Caballero de
Hielo, Vikingo, Orco, Bruja (overlay resx, ver auditoría frente 6).

## Mapas: herida, NPC y boss reales en datos

| Mapa | Herida de la Gota | NPC colocados (spawns.json) | Boss |
|---|---|---|---|
| Valle de las Quests — Capital | Corazón y juramento | Herrero, Mercader, Sacerdotisa de evolución, Guardia, Entrenador de mascotas, Banquero, Maestro de gremios, Marlon | Gorgona del valle |
| Cumbres Heladas | Luz congelada | Herrero de la aldea, Mercader, Guardia del paso, Marlon | Reina de Hielo |
| Ciudad Sumergida | Luz ahogada | Mercader submarino, Sacerdotisa del templo | (ver nota *) |
| Selva Oscura | Luz que germina | Mercader, Herrero, Sacerdotisa | Guardián de la Selva |
| Desierto de Ceniza | Luz quemada | Mercader del campamento, Herrero, Guía del desierto | (ver nota *) |
| Islas del Cielo | Luz que vuela (exige alas ítem) | Sacerdotisa del cielo, Mercader alado | Fénix Oscuro |
| Volcán Infernal | Luz furiosa | Herrero de la fortaleza, Mercader, Guardia | General de Ceniza |
| Mazmorra del Inframundo | Luz enterrada | Sacerdotisa de entrada, Mercader oscuro | Señor del Inframundo |

## Ítems y eventos en el lore

- **Joyas de mejora**: Bendición, Alma, Vida, Caos, Creación, Guardián —
  fragmentos de la Gota según la herida donde se forjaron.
- **Sets por clase**: cuentan la etapa (base → evolución → final);
  alas/arma/escudo siempre ítems separados, mejora +0..+13 con brillo
  de la armadura desde +9.
- **Eventos renombrados**: Castillo Carmesí (defender un fragmento que
  sangra), Plaza del Juicio (la Gota juzga), Castillo del Abismo
  (fragmentos inestables), Fortaleza del Lobo (antes Crywolf en textos;
  corregido en overlay frente 6) y **La Caída de la Gota** como invasión
  mayor.
- **Quests**: 150 = primera evolución en el mapa de su herida; 220 =
  juramento en la Capital (no evoluciona); cadena 380/400 = prueba final
  con boss/ritual de su herida. Reset conserva evolución y lore.

## Qué NO está conectado todavía (honesto)

- Diálogos de NPC con lore por estirpe: diseño cerrado, no escritos en
  datos del servidor/cliente (los `.bmd` de diálogo siguen heredados).
- Mentor/rival/cronista por estirpe en la Capital: diseño, no colocados.
- Mensajes del servidor en inglés («entered the game», eventos): origen
  servidor OpenMU compilado, fuera del overlay del cliente.
