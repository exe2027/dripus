# Oleada 8 — Piloto completo de ítems Shadow Knight (125 ítems HQ V4) + Limpieza de `slide_*.bmd`

Rama: `gemini/oleada-8-piloto-items-sk` (sobre `origin/main`, sin tocar `main`).

## Cambios aplicados

### 1. Limpieza completa del banner superior (`slide_spn.bmd`, `slide_eng.bmd`, `slide_por.bmd`)
- Se identificó que el mensaje periódico `Elveland tiene un soldado Fantasma de las Sombras...` provenía de los archivos cifrados con XOR `BUX` (`0xFC, 0xCF, 0xAB`) en `MuMain/Data/Local/{Spn,Eng,Por}/slide_*.bmd` (`41,008 B`).
- Se respaldaron en `tools/backup_bmd/slide_bmd/` y se regeneraron con **consejos 100% DRIPUS** (los 8 mapas, evoluciones, joyas, alas equipables separadas y reset 400→1).
- Verificación round-trip: **`0` menciones** a `Elveland`, `Lorencia`, `Devias`, `Noria`, `Webzen` o `zen`.

### 2. Piloto completo Shadow Knight: 15 sets + 15 espadas + 15 escudos + 5 alas (`generar_piloto_items_sk.py`)
- Respaldo de originales en `tools/backup_sk_pilot_items/` y `tools/backup_sk_pilot_jsons/`.
- **139 texturas repintadas en HQ V4** (`1024×1024 MUX\x02` en `.OZJ` y `.OZT` con alfa intacto) siguiendo las paletas multicolor de 4 tonos de `sets-kits-produccion/sets.csv` y `armas-escudos-alas-joyas-otros.csv`.
- **110 entradas equipables renombradas** (= las 90 piezas de set + 15 armas + 15 escudos + 5 alas del catálogo piloto de 125 ítems) tanto en `MuMain/Data/Items/Group{00,06,07,08,09,10,11,12}_*.json` como en `config."ItemDefinition"` de `dripus-db` (`aplicar_items_sk_piloto.sql`, con respaldo `ItemDefinition_backup_sk_pilot`).
- `dripus-openmu` reiniciado.

## Validación en cliente real (`test1`, 5 personajes a pie, `1618×947`, `0` errores/fatal/TurboJPEG)

- **`01_seleccion_sk_capas_y_brillo_0_a_13.png`** y **`04_zoom_5_etapas_capas_0_9_11_13.png`**:
  1. **`test1Dk` (Parcial `+0`):** solo `Oathbound Armor +0` y `Oathbound Pants +0`; cabeza/rostro, manos y botas base visibles → **prueba real de capas separadas**.
  2. **`test1Dw` (Set completo `+0` sin alas):** `Oathbound Set +0` (casco, pecho, pantalón, guantes, botas) + `Oathbound Blade +0` + `Oathbound Shield +0`, sin alas pegadas.
  3. **`test1Elf` (`+11` con alas):** `Crownless King Set +11` + `Crownless King Blade +11` + `Crownless King Shield +11` + `Dragon Wings +11` con brillo metálico azul/acero sobre la armadura.
  4. **`test1Dl` (`+13` épico con alas):** `Eternal Oath Set +13` + `Eternal Oath Blade +13` + `Eternal Oath Shield +13` + `Eternal Dragon Wings +13` con brillo `+13` animado.
  5. **`skW09` (`+9` sin alas):** `Ruby Vanguard Set +9` + `Ruby Vanguard Blade +9` + `Ruby Vanguard Shield +9` → brillo dorado `+9` directamente en la armadura, sin alas ni aura externa pegada.
- **`02_valle_eternal_oath_plus13_en_vivo.png`:** `test1Dl` en la plaza de `Valle de las Quests (130, 128)` junto al NPC guardia (`Capitán Aldric`), con icono de poder DRIPUS en la barra inferior y **cero avisos MU/Elveland** en el banner superior.
- **`03_inventario_eternal_oath_plus13.png`:** inventario abierto mostrando las piezas 3D equipadas por separado y el tooltip **`Eternal Oath Blade +13`** (`Puede ser equipado con Blade Warden`).
