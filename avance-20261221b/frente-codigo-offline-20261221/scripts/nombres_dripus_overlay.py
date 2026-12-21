#!/usr/bin/env python3
"""Nombres Dripus EN en overlay propio (skills + NPC 241), idempotente.

El cliente seguia mostrando plantilla ES (Azote/Ciclon) y 344 duplicaba
"Blood Storm" (41); el globo NPC decia "Lorence Capitan Guardia Real"
desde Data/Monsters/Monsters.json. Este script reescribe SOLO esos
displayName/name en el Data destino que se le pase (overlay o copia
local del cliente), con respaldo *.respaldo-offline21b. No sube Data
ajena a ningun repo: es para aplicar en la corrida serial local.
Uso: nombres_dripus_overlay.py <dir-Data>   (contiene Skills/ y Monsters/)
"""
import json, os, shutil, sys

SKILLS = {19: "Falling Oath", 22: "Cyclone Guard", 23: "Crimson Slash",
          41: "Blood Storm", 42: "Wrath of the Oath", 43: "Death Mark",
          44: "Crescent Eclipse", 48: "Swell of the Drop",
          232: "Sovereign Fall", 344: "Ruby Judgment"}
NPC_241 = "Captain of the Ruby Guard"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save(path, data):
    backup = path + ".respaldo-offline21b"
    if not os.path.exists(backup):
        shutil.copy2(path, backup)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def main(data_dir):
    skills_path = os.path.join(data_dir, "Skills", "Skills.json")
    data = load(skills_path)
    changed = 0
    for skill in data["skills"]:
        name = SKILLS.get(skill.get("number"))
        if name and skill.get("displayName") != {"en": name, "es": name, "pt": name}:
            skill["displayName"] = {"en": name, "es": name, "pt": name}
            changed += 1
    if changed:
        save(skills_path, data)
    print(f"skills renombradas: {changed}")

    monsters_path = os.path.join(data_dir, "Monsters", "Monsters.json")
    data = load(monsters_path)
    changed = 0
    for monster in data["monsters"]:
        numbers = [n.get("number") for n in monster.get("numbers", [])]
        if 241 in numbers and monster.get("name") != {"en": NPC_241, "es": NPC_241, "pt": NPC_241}:
            monster["name"] = {"en": NPC_241, "es": NPC_241, "pt": NPC_241}
            changed += 1
    if changed:
        save(monsters_path, data)
    print(f"npc 241 renombrado: {changed}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
