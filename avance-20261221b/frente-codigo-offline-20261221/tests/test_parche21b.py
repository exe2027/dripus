#!/usr/bin/env python3
"""Tests offline parche 21b: gates de casteo, ticker, globo, HUD, nombres.
Sin cliente, sin BD, sin red. Lee la fuente MuMain local y una copia Data."""
import json, os, re, shutil, subprocess, sys, tempfile
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.expanduser("~/workspace/openmu-test")
MU = f"{ROOT}/MuMain"
fallos = []
def check(nombre, cond):
    print(("PASA " if cond else "FALLA ") + nombre)
    if not cond: fallos.append(nombre)
def src(p): return open(f"{MU}/{p}", encoding="utf-8", errors="replace").read()

enum = src("src/source/Core/Globals/_enum.h")
check("344 tiene enum propio", "AT_SKILL_RUBY_JUDGMENT = 344" in enum)
cast = src("src/source/GameLogic/Combat/SkillCast.cpp")
for s in ("AT_SKILL_FALLING_SLASH", "AT_SKILL_CYCLONE", "AT_SKILL_SLASH", "AT_SKILL_RUBY_JUDGMENT"):
    check(f"SkillWarrior rama aprendida {s}", cast.count(s) >= 2)
check("UseSkillWarrior 344 sin overflow de accion",
      "case AT_SKILL_RUBY_JUDGMENT:\n            SetAction(o, PLAYER_ATTACK_RUSH)" in cast)
exe = src("src/source/GameLogic/Combat/SkillExecution.cpp")
mount = exe[exe.index("IsRideableMountModel(c->Helper.Type)"):]
for s in ("AT_SKILL_FALLING_SLASH", "AT_SKILL_CYCLONE", "AT_SKILL_SLASH",
          "AT_SKILL_RUSH", "AT_SKILL_RUBY_JUDGMENT"):
    check(f"gate montura incluye {s}", s in mount[:3000])
opt = src("src/source/GameLogic/Items/CSItemOption.cpp")
check("aprendido cuenta como equipado", "CharacterAttribute->Skill[i] == skill" in opt)
ctl = src("src/source/App/Control/ControlCommandsWorld.cpp")
check("fail-fast NotReady + diagnostico", "MaxConsecutiveNotReady = 12" in ctl
      and '"last_result"' in ctl and '"approaching"' in ctl)
chat = src("src/source/UI/Chat/Chat.cpp")
check("globo clamp referencia 640x480", "REFERENCE_WIDTH - ci->Width - BalloonMargin" in chat
      and "WindowWidth - ci->Width" not in chat)
tick = src("src/source/UI/HUD/SlideTicker.cpp")
check("ticker tips Dripus en fuente", "kDripusTips" in tick)
check("ticker sin plantilla shop/Elveland/Serebis",
      not re.search(r"Elveland|Serebis|shortcut key", tick))
hud = src("src/bin/Data/Interface/RmlUi/themes/dripus/main_frame.rcss")
check("HUD bottom 8dp", "bottom: 8dp" in hud)
for fn in ("chat_log.rcss", "chat_input.rcss"):
    check(f"{fn} left 12dp", "left: 12dp" in src(f"src/bin/Data/Interface/RmlUi/themes/dripus/{fn}"))

with tempfile.TemporaryDirectory() as td:
    os.makedirs(f"{td}/Skills"); os.makedirs(f"{td}/Monsters")
    shutil.copy2(f"{MU}/src/bin/Data/Skills/Skills.json", f"{td}/Skills/")
    shutil.copy2(f"{MU}/src/bin/Data/Monsters/Monsters.json", f"{td}/Monsters/")
    script = f"{B}/scripts/nombres_dripus_overlay.py"
    subprocess.run([sys.executable, script, td], check=True, capture_output=True)
    out = subprocess.run([sys.executable, script, td], check=True, capture_output=True, text=True)
    check("nombres idempotente", "renombradas: 0" in out.stdout and "renombrado: 0" in out.stdout)
    skills = {x["number"]: x["displayName"]["en"]
              for x in json.load(open(f"{td}/Skills/Skills.json"))["skills"]}
    check("19/22/23/44/344 Dripus EN", [skills[n] for n in (19, 22, 23, 44, 344)] ==
          ["Falling Oath", "Cyclone Guard", "Crimson Slash", "Crescent Eclipse", "Ruby Judgment"])
    check("344 no duplica Blood Storm de 41", skills[41] == "Blood Storm" and skills[344] != skills[41])
    monsters = json.load(open(f"{td}/Monsters/Monsters.json"))["monsters"]
    npc = [x["name"]["en"] for x in monsters if 241 in [n["number"] for n in x.get("numbers", [])]]
    check("NPC 241 sin Lorence", npc == ["Captain of the Ruby Guard"])
    check("respaldos creados", os.path.exists(f"{td}/Skills/Skills.json.respaldo-offline21b"))

print("RESULTADO:", "TODO PASA" if not fallos else f"FALLAN {fallos}")
sys.exit(1 if fallos else 0)
