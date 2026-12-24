# Poderes por raza Dripus — 2026-12-24

Regla del usuario: todos los poderes de la plantilla repartidos por igual según raza; ningún poder de elfo a un vikingo ni cruces incoherentes. Cada poder es un orbe ítem del color de su clase; al usar el orbe se aprende. Los poderes genéricos/universales quedan como variante temática de la clase que los recibe, con su orbe y nombre propio.

## Conteo por clase

| Clase | Orbe | Activos | Pasivos maestro | Total |
|---|---|---:|---:|---:|
| Shadow Knight | rojo rubí | 32 | 23 | 55 |
| Dark Sage | violeta | 32 | 23 | 55 |
| Elf Huntress | verde esmeralda | 32 | 23 | 55 |
| Ice Knight | celeste hielo | 32 | 22 | 54 |
| Viking | ámbar dorado | 32 | 22 | 54 |
| Orc Brute | naranja brasa | 32 | 22 | 54 |
| Witch | magenta sangre | 32 | 22 | 54 |
| Utilidad general (no raza) | sin orbe | 6 | 0 | 6 |

Total: **224 activos = 32 por clase × 7**, **157 pasivos** (23/23/23/22/22/22/22), 6 utilidad = **387**. Nombres únicos 387/387; los 70 principales conservan su nombre ya aprobado. Niveles activos escalonados 1–600 (reset 600), pasivos desde 400.

## Poderes de arma (catálogo aparte, no rompe el reparto)

85 armas de plantilla traen poder propio (`Item.Skill` en Weapons.cs), 14 poderes distintos, 32 armas generales (las puede usar más de una clase; el orbe/tooltip toma el color de la clase que la equipa). Al equiparla el poder aparece en la barra y se castea como propio, sin consumir orbe; al desequipar desaparece. Tooltip del arma: «Poder de arma: <nombre> — solo con esta arma equipada». Lista completa en `poderes-de-arma.json`.

| Poder de arma | Nº | Clase dueña en reparto | Armas |
|---|---:|---|---:|
| Triple Bloom Shot | 24 | Elf Huntress | 23 |
| Cyclone Guard | 22 | Shadow Knight | 17 |
| Falling Oath | 19 | Shadow Knight | 10 |
| Clanwave Shove | 66 | Viking | 10 |
| Oathbound Slash | 20 | Shadow Knight | 5 |
| Crimson Slash | 23 | Shadow Knight | 5 |
| Frost Strike | 56 | Ice Knight | 5 |
| Ember Fist | 21 | Orc Brute | 3 |
| Bone Crush | 260 | Orc Brute | 2 |
| Beast Uppercut | 261 | Orc Brute | 1 |
| Ember Fist Volley | 270 | Orc Brute | 1 |
| Debt Detonation | 223 | Witch | 1 |
| Void Rift | 224 | Witch | 1 |
| Rot of Names | 225 | Witch | 1 |

## Cableado y verificación

- Catálogo completo: `poderes-por-raza.json` / `.csv` (387 filas: clase, orbe, número, nombre, tipo, nivel, daño %, maná, cooldown, animación, origen plantilla, nota).
- `aplicar_poderes_por_raza.sql`: renombra los 387 en BD `config.Skill` con respaldo previo; idempotente. **No ejecutado en esta corrida**: el cliente/servidor están ocupados por el frente nombres-poderes casteando las 7 clases y compilando inventario; aplicarlo con el lock libre para no pisar Skills.json/BD. BD no tocada, nada que restaurar.
- Muestra de casteo existente verificada: 5 poderes (19, 23, 22, 44, 344) y corrida 7 clases en curso en `nombres-poderes-20261224/` (capturas shadow/sage al corte). No se afirma que los 224 casteen hasta probarlos uno por uno.
- Honesto: reparto y nombres son diseño sobre números reales de plantilla; animación/efecto se reutiliza por familia salvo los 70 con animación exacta registrada. Los poderes de monstruo/ítem incluidos en los 224 (Selupan, pociones, inmunidades) quedan retematizados como variante de su clase asignada.
