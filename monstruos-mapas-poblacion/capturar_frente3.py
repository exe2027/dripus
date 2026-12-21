#!/usr/bin/env python3
"""Validacion cliente serial frente 3: 8 mapas, llegada/entrada/boss por
mapa + ventana M + portal fisico Capital->Cumbres.

Requiere: servidor OpenMU local arriba y cliente MuMain con
MU_CONTROL_SOCKET=/tmp/dripus-frente3.sock, lanzado bajo
flock /tmp/dripus-client.lock (un cliente a la vez).
Cuenta de prueba por entorno: DRIPUS_TEST_ACCOUNT / DRIPUS_TEST_PASSWORD /
DRIPUS_TEST_CHARACTER (sin literales en el script).
Salida: capturas-frente3/*.png + reporte.json (mapa, posicion, safe_zone,
nearby por vista, latencias). Las capturas se revisan imagen por imagen
aparte; este script solo registra el estado objetivo del cliente.
"""
import json
import os
import socket
import sys
import time

SOCK = os.environ.get("MU_CONTROL_SOCKET", "/tmp/dripus-frente3.sock")
AQUI = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(AQUI, "capturas-frente3")
os.makedirs(CAP, exist_ok=True)
pob = json.load(open(os.path.join(AQUI, "poblacion.json"), encoding="utf-8"))


def cmd(o, t=300):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(t)
    s.connect(SOCK)
    f = s.makefile("rw")
    t0 = time.time()
    f.write(json.dumps(o) + "\n")
    f.flush()
    line = f.readline()
    s.close()
    r = json.loads(line) if line else {}
    r["_latencia_s"] = round(time.time() - t0, 2)
    return r


def state():
    return cmd({"cmd": "state"}, 120).get("result", {})


def wait_scene(scene, tries=45):
    st = {}
    for _ in range(tries):
        st = state()
        if st.get("scene") == scene:
            return st
        time.sleep(4)
    return st


def vista(nombre, mapa, x, y, reporte):
    r = cmd({"cmd": "teleport", "x": x, "y": y, "map": mapa})
    time.sleep(4)
    st = state()
    nearby = st.get("nearby") or []
    shot = os.path.join(CAP, nombre + ".png")
    cmd({"cmd": "screenshot", "out": shot})
    fila = {
        "vista": nombre, "mapa_esperado": mapa, "mapa": st.get("map"),
        "map_name": st.get("map_name"), "position": st.get("position"),
        "safe_zone": st.get("safe_zone"), "alive": st.get("alive"),
        "hp": st.get("hp"),
        "nearby_total": len(nearby),
        "nearby": [{"kind": n.get("kind"), "monster": n.get("monster"),
                    "name": n.get("name"), "position": n.get("position"),
                    "level": n.get("level")} for n in nearby],
        "teleport_ok": r.get("ok"), "captura": shot,
    }
    reporte.append(fila)
    print(nombre, "mapa", fila["mapa"], fila["map_name"], fila["position"],
          "safe", fila["safe_zone"], "nearby", len(nearby), flush=True)
    return fila


def main():
    account = os.environ["DRIPUS_TEST_ACCOUNT"]
    password = os.environ["DRIPUS_TEST_PASSWORD"]
    character = os.environ.get("DRIPUS_TEST_CHARACTER", "")
    reporte = []
    for intento in range(30):
        try:
            print(cmd({"cmd": "ping"}, 20).get("result"))
            break
        except Exception as e:
            print("ping espera", intento, e, flush=True)
            time.sleep(5)
    st = state()
    if st.get("scene") != "world":
        cmd({"cmd": "login", "account": account, "password": password}, 180)
        wait_scene("character_list")
        cmd({"cmd": "select-char", "name": character} if character
            else {"cmd": "select-char", "slot": 1})
    st = wait_scene("world")
    print("en mundo:", st.get("map"), st.get("map_name"), st.get("position"))
    time.sleep(5)

    for slug, m in pob["mapas"].items():
        num = m["numero_servidor"]
        pref = slug[:2]
        lx, ly = m["llegada_segura"]
        vista(f"{pref}-llegada", num, lx, ly, reporte)
        entrada = min((z for z in m["zonas_spawn"] if not z["boss"]),
                      key=lambda z: z["nivel_sugerido"])
        vista(f"{pref}-entrada", num, entrada["x"], entrada["y"], reporte)
        boss = [z for z in m["zonas_spawn"] if z["boss"]][0]
        vista(f"{pref}-boss", num, max(2, boss["x"] - 7), boss["y"], reporte)

    # vistas extra: NPC safezone Sumergida, llegada Mazmorra, boss Cumbres
    vista("03-npc-safezone", 7, 128, 205, reporte)
    vista("08-llegada", 1, 128, 238, reporte)
    vista("02-boss", 2, 143, 38, reporte)

    # ventana M (solo 8 warps) en Capital
    vista("01-capital-antes-m", 0, 128, 126, reporte)
    cmd({"cmd": "hotkey", "key": "m"})
    time.sleep(2)
    cmd({"cmd": "screenshot", "out": os.path.join(CAP, "00-ventana-m.png")})
    cmd({"cmd": "hotkey", "key": "m"})
    time.sleep(1)

    # portal fisico: portal norte Capital (128,8) -> Cumbres
    vista("01-capital-portal-norte", 0, 128, 16, reporte)
    r = cmd({"cmd": "move", "x": 128, "y": 8}, 120)
    time.sleep(5)
    st = state()
    reporte.append({"vista": "portal-capital-cumbres", "move": r.get("ok"),
                    "mapa": st.get("map"), "map_name": st.get("map_name"),
                    "position": st.get("position"),
                    "safe_zone": st.get("safe_zone")})
    cmd({"cmd": "screenshot",
         "out": os.path.join(CAP, "02-cumbres-tras-portal.png")})
    print("portal ->", st.get("map"), st.get("map_name"), st.get("position"))

    json.dump(reporte, open(os.path.join(CAP, "reporte.json"), "w"),
              ensure_ascii=False, indent=1)
    print("FIN", len(reporte), "vistas ->", CAP)


if __name__ == "__main__":
    main()
