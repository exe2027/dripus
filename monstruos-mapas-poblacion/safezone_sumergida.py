#!/usr/bin/env python3
"""Ciudad Sumergida: crea safezone en el arrecife sur (llegada + NPC).

Antes: unico mapa de los 8 sin safezone (0 tiles att=1); la llegada
(128,238) y los NPC del arrecife quedaban expuestos a la zona de entrada.
Ahora: circulo centro (128,214) r=25 sobre tiles caminables (att 0 -> 1),
que cubre llegada (128,238) y NPC (128,194), (128,200), (128,210).
La zona de entrada Vepar se reubica fuera (ver generar_poblacion.py).

Toca SOLO datos locales:
- mapas-8/integracion/terrain_map7_server.att (TerrainData servidor)
- EncTerrain8.att en las dos copias Data del cliente (respaldo previo en
  mapas-8/respaldo-antes-safezone-sumergida/, nunca se sube Data al repo)
- genera aplicar-safezone-sumergida.sql / revertir-safezone-sumergida.sql
  (UPDATE de TerrainData del mapa 7, con respaldo de la fila en tabla
  GameMapDefinition_backup_safezone_20261220 antes de tocar).

Idempotente: si la safezone ya esta, no cambia bytes y lo dice.
"""
import hashlib
import math
import os
import shutil

ROOT = os.path.expanduser("~/workspace/openmu-test")
AQUI = os.path.join(ROOT, "monstruos-mapas-poblacion")
SERVER_ATT = os.path.join(ROOT, "mapas-8/integracion/terrain_map7_server.att")
DATA_COPIES = [
    os.path.join(ROOT, "MuMain/src/bin/Data"),
    os.path.join(ROOT, "MuMain/out/build/linux-x64-mueditor/src/Release/Data"),
]
BACKUP = os.path.join(ROOT, "mapas-8/respaldo-antes-safezone-sumergida")
CX, CY, R = 128, 214, 25
WORLD = 8  # mapa servidor 7 -> World8

# cripto .att cliente (misma de mapas-8/integrar_mapas.py)
KEY = [0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
       0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2]


def map_encrypt(plain):
    out = bytearray(len(plain)); k = 0x5E
    for i, b in enumerate(plain):
        out[i] = ((b + k) & 0xFF) ^ KEY[i % 16]
        k = (out[i] + 0x3D) & 0xFF
    return bytes(out)


def map_decrypt(enc):
    out = bytearray(len(enc)); k = 0x5E
    for i, b in enumerate(enc):
        out[i] = ((b ^ KEY[i % 16]) - k) & 0xFF
        k = (b + 0x3D) & 0xFF
    return bytes(out)


def bux(data):
    code = (0xFC, 0xCF, 0xAB)
    return bytes(b ^ code[i % 3] for i, b in enumerate(data))


def aplicar_safezone(att):
    """att: bytearray de 65536. Devuelve tiles cambiados 0->1."""
    cambiados = 0
    for y in range(256):
        for x in range(256):
            i = y * 256 + x
            if att[i] == 0 and math.hypot(x - CX, y - CY) < R:
                att[i] = 1
                cambiados += 1
    return cambiados


def main():
    # --- servidor (.att plano [0,255,255]+attr)
    raw = open(SERVER_ATT, "rb").read()
    assert len(raw) == 65539 and raw[:3] == bytes([0, 255, 255]), raw[:3]
    att = bytearray(raw[3:])
    antes_safe = att.count(1)
    cambiados = aplicar_safezone(att)
    nuevo_server = bytes([0, 255, 255]) + bytes(att)
    if cambiados:
        os.makedirs(BACKUP, exist_ok=True)
        bak = os.path.join(BACKUP, "terrain_map7_server.att")
        if not os.path.exists(bak):
            shutil.copy2(SERVER_ATT, bak)
        with open(SERVER_ATT, "wb") as f:
            f.write(nuevo_server)
    print(f"servidor: safezone {antes_safe} -> {att.count(1)} tiles "
          f"({cambiados} nuevos) sha256={hashlib.sha256(nuevo_server).hexdigest()[:16]}")

    # verificaciones de cobertura
    for nombre, x, y in [("llegada", 128, 238), ("herrero", 128, 194),
                         ("guardia", 128, 200), ("mercader", 128, 210)]:
        assert att[y * 256 + x] == 1, (nombre, att[y * 256 + x])
    print("cobertura OK: llegada + herrero/guardia/mercader en safezone")

    # --- cliente (EncTerrain8.att cifrado, dos copias Data)
    for data in DATA_COPIES:
        path = os.path.join(data, f"World{WORLD}", f"EncTerrain{WORLD}.att")
        enc = open(path, "rb").read()
        plain = bux(map_decrypt(enc))
        assert plain[:4] == bytes([0, WORLD, 255, 255]), plain[:4]
        catt = bytearray(plain[4:])
        assert len(catt) == 65536
        c_antes = catt.count(1)
        c_cambiados = aplicar_safezone(catt)
        # el cliente y el servidor deben coincidir tile a tile
        assert bytes(catt) == bytes(att), f"{path}: att cliente != servidor"
        if c_cambiados:
            os.makedirs(BACKUP, exist_ok=True)
            bak = os.path.join(BACKUP, f"EncTerrain{WORLD}.att."
                               + hashlib.sha256(path.encode()).hexdigest()[:8])
            if not os.path.exists(bak):
                shutil.copy2(path, bak)
            nuevo = map_encrypt(bux(bytes([0, WORLD, 255, 255]) + bytes(catt)))
            # ida y vuelta exacta antes de escribir
            assert bux(map_decrypt(nuevo))[4:] == bytes(catt)
            with open(path, "wb") as f:
                f.write(nuevo)
        print(f"cliente {path}: safezone {c_antes} -> {catt.count(1)} "
              f"({c_cambiados} nuevos)")

    # --- SQL servidor (TerrainData mapa 7) + reversion
    hex_nuevo = nuevo_server.hex()
    aplicar = f"""-- Dripus: safezone Ciudad Sumergida (mapa 7), centro ({CX},{CY}) r={R}.
-- Generado por safezone_sumergida.py. Una transaccion, respaldo previo.
BEGIN;
CREATE TABLE IF NOT EXISTS config."GameMapDefinition_backup_safezone_20261220"
    AS TABLE config."GameMapDefinition";
DO $$
BEGIN
    IF (SELECT count(*) FROM config."GameMapDefinition" WHERE "Number"=7) <> 1 THEN
        RAISE EXCEPTION 'Mapa 7 no resuelve unico';
    END IF;
END $$;
UPDATE config."GameMapDefinition"
SET "TerrainData"=decode('{hex_nuevo}','hex')
WHERE "Number"=7;
DO $$
DECLARE n int;
BEGIN
    SELECT octet_length("TerrainData") INTO n
    FROM config."GameMapDefinition" WHERE "Number"=7;
    IF n <> 65539 THEN RAISE EXCEPTION 'TerrainData mapa 7: % bytes', n; END IF;
END $$;
COMMIT;
"""
    revertir = """-- Reversion safezone Sumergida: restaura TerrainData del mapa 7 desde
-- config."GameMapDefinition_backup_safezone_20261220".
BEGIN;
DO $$
BEGIN
    IF to_regclass('config."GameMapDefinition_backup_safezone_20261220"') IS NULL THEN
        RAISE EXCEPTION 'No existe respaldo safezone; nada que revertir';
    END IF;
END $$;
UPDATE config."GameMapDefinition" m
SET "TerrainData"=b."TerrainData"
FROM config."GameMapDefinition_backup_safezone_20261220" b
WHERE b."Id"=m."Id" AND m."Number"=7;
COMMIT;
-- Cliente: restaurar EncTerrain8.att desde mapas-8/respaldo-antes-safezone-sumergida/
-- y terrain_map7_server.att desde el mismo respaldo.
"""
    open(os.path.join(AQUI, "aplicar-safezone-sumergida.sql"), "w").write(aplicar)
    open(os.path.join(AQUI, "revertir-safezone-sumergida.sql"), "w").write(revertir)
    print("SQL: aplicar-safezone-sumergida.sql / revertir-safezone-sumergida.sql")


if __name__ == "__main__":
    main()
