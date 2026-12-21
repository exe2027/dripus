#!/usr/bin/env python3
"""Capas: mover a zona abierta, desequipar/equipar con clic derecho."""
import json
import os
import socket
import time

SOCK = "/tmp/dripus-frente2.sock"
CAP = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "capturas"))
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
    print(o["cmd"], json.dumps(r)[:350], flush=True)
    return r


def shot(n):
    cmd({"cmd": "screenshot", "out": f"{CAP}/{n}.jpg"})
    time.sleep(1)


def eq():
    st = cmd({"cmd": "state"}).get("result", {})
    print("POS", st.get("position"), "EQ",
          [(e["slot"], e["name"]) for e in st.get("equipment", [])],
          flush=True)
    return st


for _ in range(240):
    try:
        if cmd({"cmd": "ping"}, 5):
            break
    except Exception as e:
        print("esperando", e, flush=True)
        time.sleep(2)
cmd({"cmd": "login", "account": "test400",
     "password": os.environ["DRIPUS_TEST_PW"]})
time.sleep(4)
cmd({"cmd": "select-char", "name": "test400Dk"})
time.sleep(7)
st = eq()
# salir de bajo el toldo: probar destinos hasta cambiar de posicion
for x, y in [(132, 132), (128, 140), (145, 145), (150, 135), (140, 150)]:
    cmd({"cmd": "move", "x": x, "y": y}, 60)
    time.sleep(2)
    st = eq()
    if st.get("position") not in ([138, 135], [138.0, 135.0]):
        break
shot("capas-01-mundo-abierto")
# inventario + clic derecho en casco equipado (desequipar)
cmd({"cmd": "hotkey", "key": "i"})
time.sleep(2)
shot("capas-02-inventario")
for slot, nombre in [(2, "casco"), (7, "alas"), (0, "arma"), (1, "escudo")]:
    px = cmd({"cmd": "slot-pixel", "grid": "equipment", "slot": slot})
    p = px.get("result", {})
    if "x" in p:
        cmd({"cmd": "click-ui", "x": p["x"], "y": p["y"], "button": "right"})
        time.sleep(2)
    st = eq()
    shot(f"capas-03-sin-{nombre}")
    # re-equipar: buscar la pieza en inventario y equipar por comando
    inv = st.get("inventory", [])
    print("INV tras desequipar", nombre,
          [(i["slot"], i["name"]) for i in inv if i["slot"] >= 57],
          flush=True)
    json.dump(LOG, open(os.path.join(CAP, "log-capas.json"), "w"),
              indent=1, ensure_ascii=False)
shot("capas-04-final")
eq()
json.dump(LOG, open(os.path.join(CAP, "log-capas.json"), "w"),
          indent=1, ensure_ascii=False)
print("FIN capas")
