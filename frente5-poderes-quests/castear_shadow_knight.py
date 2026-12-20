#!/usr/bin/env python3
"""Corrida serial frente5: castear los 10 poderes Shadow Knight en cliente real.

Precondiciones (ver RESULTADO-FRENTE5.md): Postgres vivo, servidor OpenMU
arrancado, UN cliente con MU_CONTROL_SOCKET=/tmp/dripus-poderes.sock,
lock /tmp/dripus-client.lock tomado por quien lanza servidor+cliente,
RAM libre >= ~3,5 GB. Grabar video Xvfb aparte (ffmpeg x11grab).
Salida: JSON por poder + capturas en capturas/ + eventos hit.
19/23 son skills de arma: si testgmDk no trae arma que las dé, el socket
responde no_such_skill y queda registrado como defecto, no se inventa.
"""
import json, os, socket, time

SOCK = "/tmp/dripus-poderes.sock"
CAP = os.path.expanduser("~/workspace/openmu-test/frente5-poderes-quests/capturas")
os.makedirs(CAP, exist_ok=True)

def cmd(o, t=120):
    s = socket.socket(socket.AF_UNIX); s.settimeout(t); s.connect(SOCK)
    f = s.makefile("rw"); f.write(json.dumps(o) + "\n"); f.flush()
    line = f.readline(); s.close()
    r = json.loads(line) if line else {}
    print(o["cmd"], json.dumps(r)[:400], flush=True)
    return r

def wait_world(tries=60):
    for _ in range(tries):
        st = cmd({"cmd": "state"}, 60)
        if st.get("result", {}).get("scene") == "world":
            return st
        time.sleep(4)
    return {}

print(cmd({"cmd": "ping"}))
st = cmd({"cmd": "state"}, 60)
if st.get("result", {}).get("scene") != "world":
    cmd({"cmd": "login", "account": "testgm", "password": "testgm"})
    time.sleep(5)
    cmd({"cmd": "select-char", "name": "testgmDk"})
st = wait_world(); time.sleep(5)
res = st.get("result", {})
print("clase/nivel/skills:", res.get("class_name"), res.get("level"), res.get("skills"))
cmd({"cmd": "screenshot", "out": f"{CAP}/00-mundo.png"})
# Zona con monstruos fuera de zona segura (Volcán, mapa 38 según capturas arte)
cmd({"cmd": "teleport", "x": 214, "y": 228, "map": 38}); time.sleep(6)
nb = cmd({"cmd": "nearby"})
monsters = [o for o in nb.get("result", {}).get("objects", nb.get("result", []))
            if isinstance(o, dict) and o.get("kind") == "monster" and o.get("alive")]
print("monstruos cerca:", len(monsters), monsters[:3])

PODERES = [(23,"Crimson Slash",True),(19,"Falling Oath",True),(22,"Cyclone Guard",True),
           (48,"Swell of the Drop",False),(41,"Blood Storm",False),(43,"Death Mark",True),
           (42,"Wrath of the Oath",False),(232,"Sovereign Fall",False),
           (44,"Crescent Eclipse",True),(344,"Ruby Judgment",True)]
resultados = {}
for numero, nombre, con_target in PODERES:
    o = {"cmd": "skill", "skill": numero}
    if con_target and monsters:
        o["target"] = monsters[0]["id"]
    r = cmd(o)
    resultados[numero] = {"nombre": nombre, "respuesta": r}
    time.sleep(3)
    cmd({"cmd": "screenshot", "out": f"{CAP}/{numero:03d}-{nombre.replace(' ','-').lower()}.png"})
    time.sleep(8 if numero == 344 else 2)  # delay cliente 344 = 10 s
print("eventos:", json.dumps(cmd({"cmd": "events"}))[:2000])
with open(os.path.join(CAP, "resultados-casteo.json"), "w") as fh:
    json.dump(resultados, fh, indent=1, ensure_ascii=False)
print("FIN")
