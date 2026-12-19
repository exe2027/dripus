# DRIPUS — Quests de Evolución, Alas al Inventario y Mascotas Separadas

Estado: **Planificación cerrada** (2026-12-19). Todo completable **en solitario** (`DECISIONES-CERRADAS-2026-12-19.md`), sin oficios, con capas siempre separadas.

## 1. Quests Jugables de Evolución (7 Clases × 2 Transiciones)

NPC principal: **Sevina de las Pruebas** — Plaza de Valle de las Quests — Capital `(128, 104)`.

### Etapa 2 (Nv 150) — Todas las clases con 3 etapas
*(Shadow Knight → Blade Warden, Dark Sage → Soul Sage, Elf Huntress → Elf Muse, Witch → Blood Witch)*
- **Paso 1 — El Llamado de la Gota:** hablar con Sevina en la Capital (nv ≥ 150). Recompensa: +50,000 Oro.
- **Paso 2 — Prueba del Bosque y las Dunas:** derrotar `15× Orco de la Selva Negra` (Selva Oscura) + `15× Toro Muerto de las Dunas` (Desierto de Ceniza) — completable solo o en party (los drops cuentan para cada miembro con la quest activa).
- **Paso 3 — El Eco de la Capital:** entregar `Emblema de la Segunda Forma` a Sevina.
- **Recompensa:** evolución permanente a **Etapa 2** (se conserva tras Reset!), **+200 puntos de stat**, y **1× Caja de Alas de Etapa 2 / Alas base en el INVENTARIO SIN AUTO-EQUIPAR**.
  - **Regla innegociable:** si el inventario no tiene espacio `2×3` / `3×3`, la recompensa queda en espera en Sevina (nunca se auto-equipa ni se borra ni se pega al cuerpo base).

### Etapa 3 / Final (Nv 300) — Las 7 clases
*(Blade Sovereign, Archmage, Elf Queen, Frost Duelist, Wolf Emperor, Fist Tyrant, Void Witch)*
- **Paso 1 — La Prueba del Cielo y el Fuego:** derrotar `20×` enemigos de Islas del Cielo y `10×` de Volcán Infernal.
- **Paso 2 — Fragmento del Abismo:** obtener `1× Fragmento de la Gota Rubí` del jefe de Volcán Infernal (**Tirano de la Arena Ígnea**) o de Mazmorra (**Soberano del Pozo Final**); tasa de caída **`100%`** para quien tenga la quest activa en solo o party.
- **Paso 3 — Consagración Final:** volver con Sevina en la Capital.
- **Recompensa:** evolución permanente a **Etapa Final** (conservada en todos los Resets!), desbloqueo de la **Ultimate (poder #10)** al nivel 340, **+500 puntos de stat**, acceso al **Árbol Maestro (nv 400)**, y **1× Alas de Etapa Final entregadas al INVENTARIO SIN AUTO-EQUIPAR**.

## 2. Alas — Reglas Estrictas de Entrega y Equipamiento
- **Nunca pegadas al cuerpo base ni a la evolución.**
- Se entregan como ítem independiente en el inventario (`slot 7` al equipar).
- El jugador decide cuándo equiparlas o quitarlas; quitarlas deja la espalda base completamente limpia.
- **Kits universales (como Despertar Solar):** alas invisibles + aura solar + círculo en el suelo funcionan como ítem independiente en el mismo `slot 7`, nunca activados por defecto.

## 3. Mascotas Separadas — Lobo (Viking) y Cuervo (Witch)
- **Regla innegociable:** ni el Lobo ni el Cuervo van modelados ni pegados al cuerpo base ni a las armaduras.
- Ambos ocupan el **slot de mascota/compañero independiente** (`slot 8` o `slot 1` secundario según tipo plantilla) y pueden equiparse, guardarse en inventario o prestarse/comerciarse.
- **Lobo del Norte (Viking / Wolf Emperor):**
  - *Obtención:* quest introductoria nv 40 con **Runa la Adiestradora** `(112, 128)` en la Capital o drop de jefes de Cumbres Heladas.
  - *Comportamiento IA:* corre a la par del Viking (distancia 1.8–2.5 tiles), ataca al mismo objetivo, prioriza enemigos que golpean al dueño, modo configurable `Agresivo / Defensivo / Pasivo`.
  - *Stats base (+0 → +13):* HP independiente (no muere al bajar a 0; se retira a inventario al 0% y se reanima con Oro en Runa), `+12%` a `+28%` daño físico aliado, sinergia directa con poderes `Wolf Pounce` (#44) y `Pack Frenzy` (#48).
- **Cuervo del Vacío (Witch / Blood Witch / Void Witch):**
  - *Obtención:* quest introductoria nv 40 con **Runa la Adiestradora** `(112, 128)` en la Capital o drop en Selva Oscura.
  - *Comportamiento IA:* sobrevuela el hombro izquierdo/derecho (altura +1.6 tiles, nunca atravesando el cráneo!), dispara pulsos de sombra a rango 4 tiles, aplica mini-debuff `-6%` resistencia mágica (stack 1) en PvE.
  - *Stats base (+0 → +13):* `+10%` a `+26%` poder mágico, `+8%` velocidad de casteo a `+13`, sinergia directa con `Raven Omen` (#63).
- **Cero dependencia obligatoria:** ambos pueden jugar y terminar las 3 evoluciones sin la mascota equipada; la mascota suma identidad y ventaja táctica.
