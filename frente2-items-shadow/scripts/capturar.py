#!/usr/bin/env python3
"""Captura cliente real Frente 2: set Ruby Sovereign por capas.
Clave de la cuenta de prueba por variable de entorno (nunca en el repo).
Uso: DRIPUS_TEST_PW=... capturar.py <fase: base|glow9|glow13exc>
"""
import json
import os
import socket
import sys
import time

SOCK = "/tmp/dripus-frente2.sock"
CAP = os.path.join(os.path.dirname(__file__), "..", "capturas")
FASE = sys.argv[1] if len(sys.argv) > 1 else "base"
LOG = []


def cmd(o, t=120):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(t)
    s.connect(SOCK)
    f = s.makefile("rw")
    f.write(json.dumps(o) + "\n")
    f.flush()
    line = f.readline()
    s.close()
    r = json.loads(line) if line else {}
    LOG.append({"cmd": {k: v for k, v in o.items() if k != "password"},
                "result": r})
    print(o["cmd"], json.dumps(r)[:400], flush=True)
    return r


def shot(name):
    cmd({"cmd": "screenshot", "out": os.path.abspath(f"{CAP}/{name}.jpg")})
    time.sleep(1)


def state_eq():
    st = cmd({"cmd": "state"})
    eq = st.get("result", st).get("equipment", [])
    print("EQUIPMENT", json.dumps(eq)[:1200], flush=True)
    return st


for _ in range(240):
    try:
        if cmd({"cmd": "ping"}, 5):
            break
    except Exception as e:
        print("esperando cliente", e, flush=True)
        time.sleep(2)
time.sleep(3)
shot(f"{FASE}-01-login")
cmd({"cmd": "login", "account": os.environ.get("DRIPUS_TEST_ACCOUNT", "test400"),
     "password": os.environ["DRIPUS_TEST_PW"]})
time.sleep(5)
shot(f"{FASE}-02-seleccion")
cmd({"cmd": "select-char", "name": os.environ.get("DRIPUS_TEST_CHAR", "test400Dk")})
time.sleep(8)
shot(f"{FASE}-03-mundo")
st = state_eq()

if FASE == "base":
    # tooltips: +0/+6/+9/+13, excelente y opcion adicional (datos cliente)
    tips = {}
    for lvl in (0, 6, 9, 13):
        tips[f"armor+{lvl}"] = cmd({"cmd": "tooltip", "group": 8, "number": 29,
                                    "level": lvl})
    tips["armor+13-excelente-opcion"] = cmd(
        {"cmd": "tooltip", "group": 8, "number": 29, "level": 13,
         "excellent": 0b101000, "option": 4, "luck": True})
    tips["sword+13-excelente"] = cmd(
        {"cmd": "tooltip", "group": 0, "number": 19, "level": 13,
         "excellent": 0b101000, "option": 4, "skill": True, "luck": True})
    tips["wings+13"] = cmd({"cmd": "tooltip", "group": 12, "number": 36,
                            "level": 13, "option": 4})
    json.dump(tips, open(os.path.join(CAP, "tooltips.json"), "w"),
              indent=1, ensure_ascii=False)
    # inventario abierto: iconos del set equipado
    cmd({"cmd": "hotkey", "key": "i"})
    time.sleep(2)
    shot("base-04-inventario")
    cmd({"cmd": "hotkey", "key": "i"})
    time.sleep(1)
    # desequipar/equipar pieza a pieza (slots equipo: 0 arma,1 escudo,
    # 2 casco,3 pecho,4 pantalon,5 guantes,6 botas,7 alas)
    libre = 120
    for slot, nombre in [(2, "casco"), (7, "alas"), (0, "arma"),
                         (1, "escudo")]:
        cmd({"cmd": "equip", "slot": slot, "target_slot": libre})
        time.sleep(2)
        shot(f"base-05-sin-{nombre}")
        state_eq()
        cmd({"cmd": "equip", "slot": libre, "target_slot": slot})
        time.sleep(2)
        shot(f"base-06-con-{nombre}")
    # sin set completo: base con ropa por defecto, manos/pies visibles
    slots = [(2, 120), (3, 124), (4, 128), (5, 132), (6, 136),
             (0, 140), (1, 144), (7, 148)]
    for slot, inv in slots:
        cmd({"cmd": "equip", "slot": slot, "target_slot": inv})
        time.sleep(1)
    shot("base-07-sin-set")
    state_eq()
    for slot, inv in slots:
        cmd({"cmd": "equip", "slot": inv, "target_slot": slot})
        time.sleep(1)
    shot("base-08-set-completo")
    state_eq()

# caminata corta desde la posicion actual
pos = st.get("result", st).get("position") or {}
print("POS", pos, flush=True)
try:
    x, y = int(pos.get("x", 132)), int(pos.get("y", 132))
    cmd({"cmd": "move", "x": x + 6, "y": y + 3}, 60)
except Exception as e:
    print("move fallo", e, flush=True)
time.sleep(2)
shot(f"{FASE}-09-caminando")
state_eq()
json.dump(LOG, open(os.path.join(CAP, f"log-{FASE}.json"), "w"),
          indent=1, ensure_ascii=False)
print("FIN", FASE)
