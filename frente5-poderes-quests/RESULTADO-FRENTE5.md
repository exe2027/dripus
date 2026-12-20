# DRIPUS frente5 — poderes/quests/reset/eventos/PvP/rates/balance/servidor BD
Fecha: 2026-12-20. Sin Neon. Evidencia en esta carpeta (00–09).
Cliente real NO corrido: RAM disponible 0,35–1,5 GB durante la pasada
(cliente ~2,9 GB + servidor); lock /tmp/dripus-client.lock libre pero
sin memoria para turno serial. Nada se afirma de casteo sin downstream.

## Hallazgos defectos exactos (BD viva, no inicializador)
1. **Ultimate 344 no existía en servidor**: `config.Skill` tenía 288 filas
   y hueco 339–346; Ruby Judgment era incasteable aunque el cliente lo trae
   (`masterTreeCast`, delay 10000). El informe previo lo daba por existente
   según inicializador: la BD viva mandó otra cosa.
2. **Quest evolución final rota**: los 7 clones grupo0 núm6 estaban
   calificados por la clase maestra (ya evolucionada); una segunda clase no
   podía tomarla (`PlayerQuestExtensions.cs:48`, `TalkNpcAction.cs:251`
   filtran por QualifiedCharacter). Evolucionar a final era imposible.
3. **Alas evo1 en quest equivocada**: se entregaban en 220 Gain Hero Status,
   no al evolucionar a 150.
4. **Gating por etapa no impuesto**: 41/44 disponibles desde Shadow Knight,
   232 desde Blade Knight nivel 100 (diseño: Warden 41/43/42, Sovereign
   232/44, ultimate solo Sovereign).
5. **Reset no re-aprende**: `ResetCharacterAction.cs` conserva clase/quests
   (✔) pero no limpia `LearnedSkills` (✘ diseño). Parche en
   `reset-reaprende-parche.md`, sin compilar (binario vivo = imagen
   rootfs-openmu, no el clon).
6. **42 nombre de plantilla** «Rageful Blow» en arquitectura aprobada;
   renombrado a **Wrath of the Oath** (propuesto, juicio del dueño).
7. 19/22/23 son skills de arma compartidas con otras clases (plantilla);
   41 sigue calificada también para Magic Gladiator/Duel Master.
   22 Cyclone Guard no es área ni guardia: golpe directo que mueve objetivo.

## Aplicado y verificado downstream (BD + servidor + datos cliente)
SQL `sql/01-aplicar-frente5.sql` (idempotente, 2ª corrida no-op verificado,
respaldos `*_backup_frente5`, revertir `sql/02-revertir-frente5.sql`),
con servidor detenido:
- 9 poderes renombrados EN Dripus; **344 Ruby Judgment creado** (DirectHit
  físico, daño piloto 180, rango 3, maná 87/AG 29 del inicializador,
  requisito nivel 400, solo Blade Master=7) y otorgado a testgmDk.
- Gating: 41→BladeKnight+BladeMaster+MG/Duel, req nivel 150; 44/232 solo
  Blade Master, req 380; 42/43 ya Warden (160/170); 48 base nivel 120.
- Quest final recalificada a segunda clase en los 7 linajes
  (Blade Knight, Soul Master, Muse Elf, Magic Gladiator, Dark Lord,
  Bloody Summoner, Rage Fighter), nivel 400, recompensa evolución+alas igual.
- Alas evo1 movidas a quest 150 Treasures (4 clases con 1ª evolución);
  Hielo/Vikingo/Orco conservan 220 Icarus (nacen 2ª clase); épicas en 400.
  14/14 ítems bound, no trade/drop, recompensa tipo Item = a inventario,
  nunca equipadas por evolucionar (verificado por consulta, 06).
- Instalador poderes aplicado a Data cliente (respaldo
  `Data/_respaldo-dripus-sk/20261220-101242`): nombres EN 10/10 en
  Skills.json (09), iconos/efectos/sonidos propios instalados.
- **Servidor arrancado con la config nueva** bajo flock: panel 127.0.0.1:8080
  HTTP 200, puertos 44405/44406/45901/45906, 0 errores en log (08);
  apagado limpio, puertos libres. Eso prueba carga de config, NO casteo.

## Pasa / no pasa por subfrente
| Subfrente | Estado | Evidencia / defecto |
|---|---|---|
| Piloto Shadow 10 poderes datos/BD | **PASA** (datos) | 10/10 existen, nombres EN cliente+BD, gating etapa, 344 creado |
| Casteo 10 poderes cliente real + video | **NO PASA** (no corrido) | RAM insuficiente; script listo `castear_shadow_knight.py`; 19/23 dependen de arma equipada; efecto/sonido por poder sin enganche C++ (heredado recoloreado no verificado); clips Blender no mapeados en ModelFiles |
| Ultimate solo evolución final | **PASA** BD / **NO** cliente | Solo Blade Master + nivel 400 en BD; cliente `masterTreeCast` puede rechazar sin nodo maestro: sin probar |
| Quests evolución 150 y 380/400 | **PASA** BD / **NO** vivo | Calificación y niveles corregidos por consulta; completar quest en cliente sin probar (nunca se probó) |
| Alas ítem inventario no equipadas | **PASA** BD / **NO** vivo | 14/14 bound, recompensa Item; entrega en inventario sin ver en cliente |
| Reset conserva evolución/lore | **PASA** código | No toca clase ni quests |
| Reset re-aprende poderes | **NO PASA** | No limpia LearnedSkills; parche escrito sin compilar/probar |
| Eventos plantilla renombrados | **PASA** BD / **NO** vivo | 34/34 activos, nombres Dripus (01); entrar a evento sin probar; terrenos de evento heredados fuera de los 8 mapas |
| PvP libre con castigo | **PASA** config / **NO** vivo | PvpEnabled=true 3 canales, plugins karma presentes; matar inocente nunca probado (2 clientes no caben en RAM) |
| Rates generosos XP/drop | **PASA** BD | Exp ×100, master ×50, drop ×2 tope 1, opción máx 4 (01) |
| Balance 1–400 | **PARCIAL** | Curva XP real calculada (07): total 3.822.148.080 calza con prueba reset 18-dic; muro desde nivel 256 (fórmula plantilla), a 380→400 son 69,2 M exp/nivel: ni ×100 lo vuelve rápido sin monstruos de exp alta (máx nivel monstruo en BD: 148). Daño/maná: 43=4,67, 44=4,09, 232=3,67, 42=2,4, 344=2,07 (ultimate caro a propósito); 19/22/23/41 daño 0 = multiplicador de arma, no comparables. Sin playtest no hay balance validado |
| Servidor/BD local SQL respaldo/revertir | **PASA** | Backup+revertir+idempotencia+arranque verificado; sin secretos en archivos nuevos |

## Corrida serial pendiente (cuando RAM ≥ ~3,5 GB libres)
1. flock /tmp/dripus-client.lock; Postgres vivo (ya corre, pgdata-live).
2. Servidor OpenMU (comando FASE0) → panel 200.
3. Xvfb :97 1280×720 + ffmpeg x11grab 25fps → video.
4. Cliente Main con MU_CONTROL_SOCKET=/tmp/dripus-poderes.sock.
5. `python3 castear_shadow_knight.py` → capturas + resultados-casteo.json;
   validar video imagen por imagen (efecto, daño, icono barra) antes de mostrar.
6. Extra en la misma corrida: quest 150 con personaje base (alas a
   inventario sin equipar), reset con skills (confirmar defecto re-aprende),
   PvP solo si caben 2 clientes (hoy no).
