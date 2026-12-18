#!/usr/bin/env python3
"""
Validador offline del paquete DRIPUS: lore, poderes (70) y quests de evolución.
Comprueba todas las decisiones cerradas por el dueño sin redondear ni omitir fallos.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MAPAS_CERRADOS_8 = {
    "Valle de las Quests — Capital",
    "Cumbres Heladas",
    "Ciudad Sumergida",
    "Selva Oscura",
    "Desierto de Ceniza",
    "Islas del Cielo",
    "Volcán Infernal",
    "Mazmorra del Inframundo",
}

TERMINOS_PROHIBIDOS = [
    "Lorencia",
    "Devias",
    "Noria",
    "Atlans",
    "Tarkan",
    "Icarus",
    "Kanturu",
    "Kundun",
    "Webzen",
    "MU Online",
    "Dark Knight",
    "Dark Wizard",
    "Fairy Elf",
    "Magic Gladiator",
    "Dark Lord",
    "Rage Fighter",
    "Summoner",
    "Blade Knight",
    "Soul Master",
    "Muse Elf",
    "Blood Castle",
    "Devil Square",
    "Dragon Ball",
    "Saiyan",
    "Goku",
    "Drippy",
    "DRIPPZY",
]


def load_json(name: str) -> dict:
    path = BASE_DIR / name
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def scan_forbidden_terms(data: object, source: str, errors: list[str]) -> None:
    raw = json.dumps(data, ensure_ascii=False)
    raw_lower = raw.lower()
    for term in TERMINOS_PROHIBIDOS:
        if term.lower() in raw_lower:
            errors.append(f"[{source}] Término prohibido detectado: '{term}'")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    clases_doc = load_json("clases-y-evoluciones.json")
    poderes_doc = load_json("poderes-70.json")
    quests_doc = load_json("quests-evolucion.json")
    lore_doc = load_json("lore-mundo.json")

    for fname, doc in [
        ("clases-y-evoluciones.json", clases_doc),
        ("poderes-70.json", poderes_doc),
        ("quests-evolucion.json", quests_doc),
        ("lore-mundo.json", lore_doc),
    ]:
        scan_forbidden_terms(doc, fname, errors)

    # 1. Validar 8 mapas cerrados en lore-mundo.json
    mapas = lore_doc.get("mapas_8", [])
    nombres_mapas = {m["nombre"] for m in mapas}
    if len(mapas) != 8 or nombres_mapas != MAPAS_CERRADOS_8:
        errors.append(
            f"[lore-mundo] Se esperaban exactamente los 8 mapas cerrados; encontrados={len(mapas)}"
        )

    # 2. Validar 7 clases y 18 etapas visuales
    clases = clases_doc.get("clases", [])
    if len(clases) != 7:
        errors.append(f"[clases] Total clases debe ser 7, encontrado={len(clases)}")

    clases_por_id = {}
    etapas_por_clase = {}
    total_etapas = 0
    for c in clases:
        cid = c["id"]
        clases_por_id[cid] = c
        etapas = c["etapas"]
        total_etapas += len(etapas)
        etapas_por_clase[cid] = {e["nombre"] for e in etapas}

        esperado_etapas = c["evoluciones_total"] + 1
        if len(etapas) != esperado_etapas:
            errors.append(
                f"[clases:{cid}] Etapas={len(etapas)} no coincide con evoluciones_total+1={esperado_etapas}"
            )
        if etapas[-1]["nombre"] != c["etapa_final"]:
            errors.append(
                f"[clases:{cid}] etapa_final='{c['etapa_final']}' != última etapa '{etapas[-1]['nombre']}'"
            )

        reglas = c["reglas_modelo_base"]
        for k, esperado in [
            ("alas_en_modelo_base", False),
            ("arma_pegada", False),
            ("escudo_fusionado", False),
            ("set_pegado", False),
            ("mascota_en_modelo", False),
            ("sin_tunica_larga", True),
            ("pantalon_y_botas_visibles", True),
            ("rostro_y_raza_visibles", True),
        ]:
            if reglas.get(k) is not esperado:
                errors.append(f"[clases:{cid}] Regla '{k}' debe ser {esperado}")

        for m in c["mapas_ligados"]:
            if m not in MAPAS_CERRADOS_8:
                errors.append(f"[clases:{cid}] Mapa no permitido: '{m}'")

        mascota = c.get("mascota_exclusiva_separada")
        if cid in ("viking", "witch"):
            if not mascota or not mascota.get("es_item_separado") or mascota.get("aparece_por_defecto") is not False:
                errors.append(f"[clases:{cid}] Mascota exclusiva debe ser ítem separado y no aparecer por defecto")
        elif mascota is not None:
            errors.append(f"[clases:{cid}] No debería tener mascota exclusiva asignada")

    if total_etapas != 18:
        errors.append(f"[clases] Total etapas visuales debe ser 18 (4x3 + 3x2), encontrado={total_etapas}")

    # 3. Validar 70 poderes (10 por clase, distribución exacta, ultimate solo etapa final)
    poderes = poderes_doc.get("poderes", [])
    if len(poderes) != 70:
        errors.append(f"[poderes] Total poderes debe ser 70, encontrado={len(poderes)}")

    poderes_ids = set()
    por_clase: dict[str, list[dict]] = {cid: [] for cid in clases_por_id}
    pendientes_confirmacion_num = 0

    for p in poderes:
        pid = p["id"]
        if pid in poderes_ids:
            errors.append(f"[poderes] ID duplicado: '{pid}'")
        poderes_ids.add(pid)

        cid = p["clase_id"]
        if cid not in clases_por_id:
            errors.append(f"[poderes:{pid}] clase_id desconocida: '{cid}'")
            continue
        por_clase[cid].append(p)

        if p["etapa_requerida"] not in etapas_por_clase[cid]:
            errors.append(
                f"[poderes:{pid}] etapa_requerida='{p['etapa_requerida']}' no pertenece a '{cid}'"
            )

        if p["es_ultimate"]:
            if p["etapa_requerida"] != clases_por_id[cid]["etapa_final"]:
                errors.append(
                    f"[poderes:{pid}] Ultimate exige etapa '{p['etapa_requerida']}', debe exigir etapa final '{clases_por_id[cid]['etapa_final']}'"
                )
            if p["tier_etapa"] != "ultimate":
                errors.append(f"[poderes:{pid}] Ultimate debe tener tier_etapa='ultimate'")

        if p.get("requiere_confirmacion_numero_en_codigo"):
            pendientes_confirmacion_num += 1

    for cid, plist in por_clase.items():
        if len(plist) != 10:
            errors.append(f"[poderes:{cid}] Debe tener 10 poderes, encontrados={len(plist)}")
        tiers = {}
        ultimates = 0
        for p in plist:
            tiers[p["tier_etapa"]] = tiers.get(p["tier_etapa"], 0) + 1
            if p["es_ultimate"]:
                ultimates += 1
        if ultimates != 1:
            errors.append(f"[poderes:{cid}] Debe tener exactamente 1 ultimate, encontrados={ultimates}")
        if clases_por_id[cid]["evoluciones_total"] == 2:
            esperado_tiers = {"base": 4, "evo1": 3, "evo2": 2, "ultimate": 1}
        else:
            esperado_tiers = {"base": 6, "evo1": 3, "ultimate": 1}
        if tiers != esperado_tiers:
            errors.append(f"[poderes:{cid}] Distribución de tiers {tiers} != {esperado_tiers}")

    # 4. Validar quests de evolución, quest 220 y regla de alas solo como ítem en inventario
    q220 = quests_doc.get("quest_madurez_220", {})
    if q220.get("evoluciona_clase") is not False or q220.get("genera_etapa_visual") is not False:
        errors.append("[quests] Quest 220 NO puede evolucionar clase ni generar etapa visual")

    npcs_mentores = {n["mentor"]["id"] for n in lore_doc.get("npcs_estirpe_capital", [])}

    q150_list = quests_doc.get("quests_evolucion_150", [])
    if len(q150_list) != 4:
        errors.append(f"[quests] Deben existir 4 quests 150 (clases de 2 evoluciones), encontradas={len(q150_list)}")

    for q in q150_list:
        cid = q["clase_id"]
        if clases_por_id[cid]["evoluciones_total"] != 2:
            errors.append(f"[quests:{q['id']}] Quest 150 asignada a clase sin 2 evoluciones: '{cid}'")
        if q["npc_mentor_id"] not in npcs_mentores:
            errors.append(f"[quests:{q['id']}] Mentor desconocido: '{q['npc_mentor_id']}'")
        for m in q["mapas_prueba"]:
            if m not in MAPAS_CERRADOS_8:
                errors.append(f"[quests:{q['id']}] Mapa no permitido: '{m}'")
        for pid in q["poderes_desbloqueados"]:
            if pid not in poderes_ids:
                errors.append(f"[quests:{q['id']}] Poder desconocido: '{pid}'")
        alas = q["recompensa_alas"]
        if not alas.get("entrega_alas_como_item_en_inventario") or alas.get("auto_equipa_alas") is not False or not alas.get("bound_to_character"):
            errors.append(f"[quests:{q['id']}] Regla de alas violada (debe entregarse solo al inventario, sin auto-equipar, ligada)")

    q400_list = quests_doc.get("quests_evolucion_380_400", [])
    if len(q400_list) != 7:
        errors.append(f"[quests] Deben existir 7 cadenas 380/400 (una por clase), encontradas={len(q400_list)}")

    for q in q400_list:
        cid = q["clase_id"]
        if q["etapa_destino"] != clases_por_id[cid]["etapa_final"]:
            errors.append(f"[quests:{q['id']}] etapa_destino='{q['etapa_destino']}' != etapa_final='{clases_por_id[cid]['etapa_final']}'")
        if q["npc_mentor_id"] not in npcs_mentores:
            errors.append(f"[quests:{q['id']}] Mentor desconocido: '{q['npc_mentor_id']}'")
        for m in q["mapas_prueba"]:
            if m not in MAPAS_CERRADOS_8:
                errors.append(f"[quests:{q['id']}] Mapa no permitido: '{m}'")
        for pid in q["poderes_desbloqueados"]:
            if pid not in poderes_ids:
                errors.append(f"[quests:{q['id']}] Poder desconocido: '{pid}'")
        alas = q["recompensa_alas"]
        if not alas.get("entrega_alas_como_item_en_inventario") or alas.get("auto_equipa_alas") is not False or not alas.get("bound_to_character"):
            errors.append(f"[quests:{q['id']}] Regla de alas violada (debe entregarse solo al inventario, sin auto-equipar, ligada)")

    evo1_1evo = quests_doc.get("recompensa_alas_evo1_clases_1_evolucion", [])
    if len(evo1_1evo) != 3:
        errors.append(f"[quests] Deben existir 3 recompensas alas/capa evo1 para clases de 1 evolución, encontradas={len(evo1_1evo)}")
    for item in evo1_1evo:
        if not item.get("entrega_alas_como_item_en_inventario") or item.get("auto_equipa_alas") is not False or not item.get("bound_to_character"):
            errors.append(f"[quests:{item['clase_id']}] Regla de alas evo1 violada")

    # 5. Verificar presencia de SQL offline
    sql_dir = BASE_DIR / "sql"
    for sql_name in [
        "01_respaldo_previo_skills_quests.sql",
        "02_renombrado_skills_y_verificacion_offline.sql",
    ]:
        sql_path = sql_dir / sql_name
        if not sql_path.exists():
            errors.append(f"[sql] Archivo faltante: {sql_name}")

    # Reporte honesto
    print("=== DRIPUS — Validación offline lore / poderes / quests ===")
    print(f"Clases verificadas: {len(clases)} / 7")
    print(f"Etapas visuales verificadas: {total_etapas} / 18")
    print(f"Poderes principales verificados: {len(poderes)} / 70")
    print(f"Quests 150: {len(q150_list)} / 4 | Cadenas 380/400: {len(q400_list)} / 7")
    print(f"Mapas cerrados: {len(mapas)} / 8 | NPCs de estirpe en Capital: {len(lore_doc.get('npcs_estirpe_capital', [])) * 3} / 21")
    print(f"Números de skill marcados para confirmar en código OpenMU (*): {pendientes_confirmacion_num}")
    print(f"Errores: {len(errors)} | Advertencias: {len(warnings)}")

    if errors:
        print("\nERRORES ENCONTRADOS:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nOK — Validación offline sin errores. Pendiente: verificación en servidor OpenMU y cliente MuMain real.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
