# DRIPUS — Balance Fino de los 70 Poderes y Árbol Maestro (70/70)

Estado: **Planificación cerrada** (2026-12-19), alineada con `DECISIONES-CERRADAS-2026-12-19.md` (solo viable, party/clan con ventaja, PvP mundo con karma + duelos, tope 50 resets, sin oficios).

## Reglas Globales de Balance
- **10 poderes por clase × 7 clases = 70 poderes** (9 poderes de progresión 1–350 + **1 Ultimate** desbloqueado tras la 3ª evolución y nivel 300/350).
- **Amortiguación PvP global:** en PvP (mundo abierto y duelos), todo daño de habilidad se multiplica por **`0.42`** (y las Ultimates por **`0.35`**) para evitar one-shots incluso cerca del tope de **50 resets**.
- **Los 12 números marcados para confirmación** (identificados en el catálogo previo de lore/poderes como críticos de balance entre PvE solo y PvP) quedan **confirmados** y marcados con `[CONF-XX]` abajo.
- **Re-aprendizaje tras Reset:** al hacer Reset (nv 400 → 1), los 10 poderes se desbloquean de nuevo automáticamente al alcanzar el nivel/stat indicado (no hace falta repetir quests de historia).

## 1. Shadow Knight → Blade Warden → Blade Sovereign (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 1 | Falling Oath (`019`) | Melee / Arma | 1 | 10 | 0.6s | `145%` ATK | Habilidad base de espada |
| 2 | Cyclone Guard (`022`) | AoE corto | 18 | 18 | 1.2s | `160%` ATK | 360° radio 2.5 |
| 3 | Crimson Slash (`023`) | Melee / Bleed | 35 | 22 | 1.5s | `180%` ATK + `12%`/s 3s | Sangrado PvP tope 2 stacks |
| 4 | Blood Storm (`041`) | AoE móvil | 80 | 32 | 1.0s | `195%` ATK | Sustituye Spinning Slash |
| 5 | Rageful Blow (`042`) | AoE pesado | 120 | 45 | 2.5s | `245%` ATK | **`[CONF-01]`** confirmado: CD `2.5s` (no 1.5s) para evitar spam en PvP |
| 6 | Death Mark (`043`) | Debuff/Dash | 150 | 40 | 5.0s | `+18%` daño recibido 6s | **`[CONF-02]`** confirmado: `+18%` en PvE, `+10%` en PvP |
| 7 | Crescent Eclipse (`044`) | Proyectil arco | 185 | 48 | 2.0s | `215%` ATK | Alcance 5 tiles |
| 8 | Swell of the Drop (`048`) | Buff HP (Party) | 220 | 60 | 12s | `+25%` HP max (90s) | Party recibe `+25%` (solo `+25%` igual; nunca nerf al solo) |
| 9 | Sovereign Fall (`232`) | AoE salto | 280 | 75 | 4.5s | `290%` ATK | Radio 4 tiles |
| 10 | **Ruby Judgment (`344`) — ULT** | Ultimate AoE | 340 | 120 | 10s | `420%` ATK + stun `1.0s` | **`[CONF-03]`** confirmado: CD `10s`, stun PvP `0.6s`, requiere espada |

## 2. Dark Sage → Soul Sage → Archmage (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 11 | Ember Shard | Proyectil | 1 | 8 | 0.5s | `135%` MAG | Básico rápido |
| 12 | Obsidian Bolt | Proyectil | 20 | 18 | 0.9s | `165%` MAG | Perforante ligero |
| 13 | Blink Step | Movilidad | 45 | 30 | 4.0s | Teletransporte 6 tiles | Sin inmunidad al daño |
| 14 | Miasma Veil | DoT AoE | 75 | 38 | 3.0s | `155%` MAG + veneno 5s | Control de oleadas |
| 15 | Soul Vortex | AoE canal | 115 | 52 | 1.1s | `185%` MAG | Principal de farmeo solo |
| 16 | Aegis of Ink | Buff Escudo (Party) | 150 | 65 | 14s | `-20%` daño recibido (90s) | **`[CONF-04]`** confirmado: `-20%` (antes `-35%` rompía duelos) |
| 17 | Tempest Spire | AoE lineal | 190 | 60 | 2.5s | `240%` MAG | Alcance 7 tiles |
| 18 | Meteor Ash | AoE impacto | 235 | 85 | 4.0s | `285%` MAG | Radio 3.5 tiles |
| 19 | Void Nova | AoE radial | 290 | 95 | 5.0s | `310%` MAG | Empuja monstruos |
| 20 | **Astral Cataclysm — ULT** | Ultimate AoE | 340 | 160 | 12s | `450%` MAG | **`[CONF-05]`** confirmado: CD `12s`, radio 5 tiles |

## 3. Elf Huntress → Elf Muse → Elf Queen (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 21 | Twin Arrow | Proyectil | 1 | 10 | 0.55s | `140%` AGI | Disparo doble |
| 22 | Piercing Thorn | Línea | 25 | 18 | 1.2s | `170%` AGI | Atraviesa hasta 3 blancos |
| 23 | Verdant Mend | Cura (Solo/Party) | 50 | 35 | 2.5s | `180%` ENE + HP base | **`[CONF-06]`** confirmado: CD `2.5s` (anti-inmortalidad en duelo) |
| 24 | Windward Stride | Buff ATK (Party) | 85 | 50 | 10s | `+18%` daño (90s) | Escala con ENE hasta `+28%` |
| 25 | Bark Ward | Buff DEF (Party) | 115 | 50 | 10s | `+18%` defensa (90s) | Escala con ENE hasta `+28%` |
| 26 | Volley of Pines | Cono AoE | 150 | 45 | 1.6s | `205%` AGI | 5 flechas en abanico |
| 27 | Frost Snare | Control | 190 | 42 | 5.0s | `160%` AGI + slow `40%` 3s | Clave PvP/kiting |
| 28 | Starfall Arrow | Proyectil crit | 240 | 68 | 3.0s | `275%` AGI (`+20%` crit) | Single-target jefe |
| 29 | Sylvan Tempest | AoE lluvia | 290 | 82 | 4.5s | `295%` AGI | Radio 4 tiles |
| 30 | **Queen's Horizon — ULT** | Ultimate AoE+Buff | 340 | 135 | 11s | `410%` AGI + `+15%` vel. 6s | Requiere arco/ballesta |

## 4. Ice Knight → Frost Duelist (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 31 | Rime Thrust | Melee | 1 | 12 | 0.6s | `150%` ATK | Estocada helada |
| 32 | Glacial Arc | Onda media | 28 | 22 | 1.1s | `175%` Híbrido ATK/MAG | Alcance 4 tiles |
| 33 | Permafrost Step | Dash | 60 | 28 | 4.0s | `140%` + slow `30%` 2s | Gap closer |
| 34 | Shard Lance | Proyectil | 95 | 36 | 1.4s | `200%` MAG | Atraviesa escudos |
| 35 | Hoarfrost Edge | Buff arma | 130 | 55 | 14s | `+15%` daño frío + slow `15%` | 60s duración |
| 36 | Winter Spiral | AoE radial | 165 | 48 | 2.0s | `220%` Híbrido | Radio 3 tiles |
| 37 | Cryo Rend | Melee heavy | 210 | 56 | 3.0s | `265%` ATK | **`[CONF-07]`** confirmado: rompe 15% defensa 4s |
| 38 | Blizzard Duel | AoE canal | 255 | 78 | 3.5s | `280%` Híbrido | Pulsa 3 veces |
| 39 | Mirror Blade | Parry/Contra | 295 | 65 | 8.0s | Reduce `50%` próximo golpe + `240%` | Contraataque 1.5s |
| 40 | **Absolute Zero — ULT** | Ultimate AoE | 340 | 140 | 12s | `430%` Híbrido + freeze `0.8s` | **`[CONF-08]`** confirmado: freeze PvP `0.5s`, inmunidad posterior `6s` |

## 5. Viking → Wolf Emperor (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 41 | Cleaver Hew | Melee | 1 | 12 | 0.65s | `155%` ATK | Hacha/maza |
| 42 | Fjord Chain | Barrido | 30 | 22 | 1.3s | `180%` ATK | Radio 3 tiles |
| 43 | Howl of Iron | Buff ATK (Party) | 65 | 52 | 12s | `+20%` daño crit 60s | Sinergia con Lobo mascota |
| 44 | Wolf Pounce | Comando mascota | 100 | 38 | 4.5s | `210%` comando | Requiere Lobo equipado (separado) |
| 45 | Ash Tremor | AoE suelo | 140 | 48 | 2.6s | `230%` ATK | Mini-knockback PvE |
| 46 | Skald's Banner | Buff grupo/clan | 175 | 70 | 15s | `+12%` DEF + `+10%` HP 60s | Solo funciona igual |
| 47 | Runebreaker | Heavy | 220 | 60 | 3.2s | `275%` ATK | Ignora `20%` DEF |
| 48 | Pack Frenzy | AoE + Lobo | 265 | 75 | 5.0s | `260%` + `+40%` vel. Lobo 5s | **`[CONF-09]`** confirmado: bonus solo con Lobo equipado |
| 49 | Northern Slam | Salto AoE | 300 | 82 | 4.8s | `310%` ATK | Radio 4 tiles |
| 50 | **Emperor's Fang — ULT** | Ultimate AoE | 340 | 135 | 11s | `440%` ATK | Aura lobo espectral 3s |

## 6. Orc Brute → Fist Tyrant (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 51 | Iron Jab | Melee rápido | 1 | 9 | 0.45s | `135%` ATK | Puños desnudos o guanteletes |
| 52 | Skull Knuckle | Melee crit | 25 | 18 | 1.1s | `175%` ATK | Empuje corto |
| 53 | War Drum | Buff VIT | 58 | 46 | 12s | `+22%` HP + regen 60s | Party recibe `+15%` HP |
| 54 | Seismic Stomp | AoE radial | 95 | 38 | 2.4s | `210%` ATK | Radio 3.5 tiles |
| 55 | Chain Haymaker | Combo 3 golpes | 135 | 46 | 2.0s | `3× 85%` (`255%`) ATK | Escalado directo con VIT/STR |
| 56 | Blood Roar | Debuff enemigos | 170 | 52 | 7.0s | `-18%` ATK enemigo 6s | **`[CONF-10]`** confirmado: `-12%` en PvP |
| 57 | Meteor Upper | Knock-up | 215 | 58 | 3.5s | `275%` ATK | Stun `0.6s` PvE |
| 58 | Bastion Hide | Buff piel | 255 | 68 | 14s | `-28%` daño recibido 8s | **`[CONF-11]`** confirmado: CD `14s` para balance en arena |
| 59 | Tyrant Flurry | AoE cono | 295 | 78 | 3.8s | `305%` ATK | 4 golpes rápidos |
| 60 | **Titan Breaker — ULT** | Ultimate Melee/AoE | 340 | 130 | 11s | `460%` ATK | Onda expansiva 4.5 tiles |

## 7. Witch → Blood Witch → Void Witch (10 poderes)
| # | Nombre Dripus | Tipo | Nv | Maná | CD | Escalado | Nota / Confirmación |
|---|---|---|---:|---:|---:|---|---|
| 61 | Hex Needle | Proyectil | 1 | 9 | 0.5s | `135%` MAG | Básico maldición |
| 62 | Crimson Leech | Drain vida | 26 | 22 | 1.8s | `160%` MAG, cura `20%` | Excelente para juego solo |
| 63 | Raven Omen | Comando mascota | 60 | 32 | 3.5s | `185%` MAG | Requiere Cuervo equipado (separado) |
| 64 | Blood Chain | Multi-target | 98 | 42 | 2.0s | `195%` MAG (3 blancos) | Rebota 2 veces |
| 65 | Thorned Curse | Reflect/DoT | 138 | 48 | 6.0s | Refleja `14%` daño 8s | **`[CONF-12]`** confirmado: reflejo tope `14%` (antes `30%` abusivo en PvP) |
| 66 | Sanguine Circle | AoE suelo | 178 | 62 | 3.5s | `245%` MAG + sangrado | Radio 3.5 tiles |
| 67 | Night Pact | Buff dmg/HP | 218 | 70 | 14s | `+22%` MAG, `-8%` DEF 45s | Riesgo/recompensa |
| 68 | Void Tether | Slow + DoT | 260 | 74 | 5.0s | `265%` MAG + slow `35%` | Enlace 3s |
| 69 | Eclipse Choir | AoE pulso | 298 | 88 | 4.5s | `310%` MAG | Doble pulso oscuro |
| 70 | **Void Harvest — ULT** | Ultimate AoE+Leech | 340 | 150 | 12s | `435%` MAG, cura `12%` | Máximo 25% HP máximo por casteo |

---

## Árbol Maestro Completo — **70/70 Nodos** (10 nodos por clase)
Al alcanzar nivel **400** (máximo nivel por vuelta de reset), cada clase puede repartir puntos de maestría en **3 ramas × 3 nodos + 1 nodo Ápice** (= **10 nodos × 7 clases = 70/70 nodos**). Los puntos de maestría se conservan tras cada Reset (hasta 50 resets).

Estructura canónica por clase (coste 1–5 pts por nodo; tope 40 pts por personaje para forzar especialización):
- **Rama A (Ofensiva / Crítico):**
  - `A1` Maestría del Poder I–III: `+3%/+6%/+9%` daño de habilidades 1–3.
  - `A2` Filo/Foco Arcano: `+2%/+4%/+6%` probabilidad crítica.
  - `A3` Ruptura de Defensa: `+3%/+6%/+9%` penetración de armadura/resistencia (PvE/PvP).
- **Rama B (Supervivencia / Solo):**
  - `B1` Vitalidad de la Gota: `+4%/+8%/+12%` HP máximo.
  - `B2` Coraza Templar: `+3%/+6%/+9%` defensa total con set equipado completo.
  - `B3` Aliento Resiliente: `+10%/+20%/+30%` regeneración de HP/MP fuera de combate y robo de vida `+1%/+2%/+3%`.
- **Rama C (Utilidad / Grupo / Control):**
  - `C1` Prisa Ritual: `-4%/-8%/-12%` enfriamiento de poderes (no reduce CD de Ultimates por debajo de `8s`).
  - `C2` Eco de la Party/Clan: `+5%/+10%/+15%` efectividad de buffs propios (solo y en party).
  - `C3` Fortuna del Camino: `+8%/+16%/+24%` Oro obtenido y `+3%/+6%/+9%` drop rate PvE.
- **Nodo Ápice (`M10` — desbloquea con 25 pts gastados):**
  - **Shadow Knight:** *Sello del Juramento* — `Ruby Judgment` deja un área ardiente 3s (`+60%` ATK).
  - **Dark Sage:** *Eco Astral* — `Astral Cataclysm` devuelve `25%` de maná si golpea ≥ 3 objetivos.
  - **Elf Huntress:** *Viento Soberano* — `Queen's Horizon` otorga `+12%` evasión por 5s.
  - **Ice Knight:** *Cero Eterno* — `Absolute Zero` añade escudo de hielo (`15%` HP max) 4s.
  - **Viking:** *Colmillo Gemelo* — `Emperor's Fang` activa automáticamente un ataque extra del Lobo mascota (`+120%`).
  - **Orc Brute:** *Furia del Titán* — `Titan Breaker` cura `8%` HP por objetivo derrotado (tope `24%`).
  - **Witch:** *Cosecha del Vacío* — `Void Harvest` extiende `Thorned Curse` y `Void Tether` +2s.

Total confirmado: **70 poderes + 70 nodos maestros (70/70) + 12/12 números críticos cerrados**.
