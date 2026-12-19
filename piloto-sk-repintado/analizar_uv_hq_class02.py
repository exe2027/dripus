#!/usr/bin/env python3
"""
DRIPUS — Analiza el mapa UV 3D exacto de la plantilla HQ de Shadow Knight
(MuMain/Data/Player/Updated/{Helm,Armor,Pant,Glove,Boot}Class02.bmd, 1407 tris)
posada con player.bmd Action 1 (PLAYER_STOP_MALE).

Salidas locales en tools/bmd_debug/ (ignoradas por git, NUNCA se suben):
  - uv_guide_hq_class02.png   (wireframe 1024x1024 coloreado por slot + ejes/grilla)
  - uv_maps_hq_class02.npz    (mapas rasterizados world X/Y/Z, normal X/Y/Z, bone, slot)
  - ref_layout_local.png      (solo lectura local de landmarks UV de cabeza/cuerpo)
"""

import io
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parent.parent
UPDATED_DIR = REPO / "MuMain" / "Data" / "Player" / "Updated"
PLAYER_BMD = REPO / "MuMain" / "Data" / "Player" / "player.bmd"
BACKUP_SKIN = REPO / "tools" / "backup_hq_skins" / "skin_hq_class02.OZJ"
OUT_DIR = REPO / "tools" / "bmd_debug"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SLOTS = ("Helm", "Armor", "Pant", "Glove", "Boot")
SLOT_COLORS = {
    "Helm":  (255, 70, 70),
    "Armor": (70, 150, 255),
    "Pant":  (70, 220, 110),
    "Glove": (245, 220, 70),
    "Boot":  (70, 235, 235),
}
XOR_KEY = bytes([0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
                 0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2])


def euler_quat(a):
    sr, sp, sy = math.sin(a[0] / 2), math.sin(a[1] / 2), math.sin(a[2] / 2)
    cr, cp, cy = math.cos(a[0] / 2), math.cos(a[1] / 2), math.cos(a[2] / 2)
    return np.array([
        sr * cp * cy - cr * sp * sy,
        cr * sp * cy + sr * cp * sy,
        cr * cp * sy - sr * sp * cy,
        cr * cp * cy + sr * sp * sy,
    ], dtype=np.float64)


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    ], dtype=np.float64)


def qrot(q, v):
    qv = np.asarray(q[:3], dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    t = 2.0 * np.cross(qv, v)
    return v + q[3] * t + np.cross(qv, t)


def decrypt_bmd12(path: Path) -> bytes:
    raw = path.read_bytes()
    if raw[:4] == b"BMD\x0a":
        return raw
    assert raw[:4] == b"BMD\x0c", f"Magic inesperado: {raw[:4]!r}"
    enc_size = struct.unpack_from("<I", raw, 4)[0]
    src = raw[8:8 + enc_size]
    dec = bytearray(enc_size)
    mk = 0x5E
    for i in range(enc_size):
        dec[i] = ((src[i] ^ XOR_KEY[i % 16]) - mk) & 0xFF
        mk = (src[i] + 0x3D) & 0xFF
    return b"BMD\x0a" + bytes(dec)


def parse_player_action_fk(path: Path, action_idx: int = 1):
    d = decrypt_bmd12(path)
    nm, nb, na = struct.unpack_from("<hhh", d, 36)
    p = 42
    for _ in range(nm):
        nv, nn, nt, ntr, _ = struct.unpack_from("<hhhhh", d, p)
        p += 10 + nv * 16 + nn * 20 + nt * 8 + ntr * 64 + 32
    acts = []
    for _ in range(na):
        keys, lock = struct.unpack_from("<hB", d, p)
        p += 3
        if lock and keys > 0:
            p += keys * 12
        acts.append((keys, lock))
    bones = []
    for b in range(nb):
        dummy = d[p]; p += 1
        if dummy:
            bones.append({"dummy": True, "parent": -2, "name": f"dummy{b}"})
            continue
        bname = d[p:p + 32].split(b"\x00", 1)[0].decode("latin1")
        parent, = struct.unpack_from("<h", d, p + 32)
        p += 34
        pos0 = np.zeros(3); rot0 = np.zeros(3)
        for ai, (k, _) in enumerate(acts):
            if k > 0:
                if ai == action_idx:
                    pos0 = np.array(struct.unpack_from("<3f", d, p), dtype=np.float64)
                    rot0 = np.array(struct.unpack_from("<3f", d, p + k * 12), dtype=np.float64)
                p += k * 24
        bones.append({"dummy": False, "parent": parent, "name": bname, "pos": pos0, "rot": rot0})

    wpos = [np.zeros(3) for _ in range(nb)]
    wrot = [np.array([0.0, 0.0, 0.0, 1.0]) for _ in range(nb)]
    for i, bn in enumerate(bones):
        if bn["dummy"]:
            continue
        lr = euler_quat(bn["rot"])
        par = bn["parent"]
        if par < 0:
            wpos[i] = bn["pos"].copy()
            wrot[i] = lr
        else:
            wpos[i] = wpos[par] + qrot(wrot[par], bn["pos"])
            wrot[i] = qmul(wrot[par], lr)
    return bones, wpos, wrot


def parse_bmd_mesh(path: Path):
    d = decrypt_bmd12(path)
    nm, nb, na = struct.unpack_from("<hhh", d, 36)
    off = 42
    nv, nn, nt, ntr, _ = struct.unpack_from("<hhhhh", d, off)
    off += 10
    verts = [struct.unpack_from("<hh3f", d, off + i * 16) for i in range(nv)]
    off += nv * 16
    norms = [struct.unpack_from("<hh3fi", d, off + i * 20) for i in range(nn)]
    off += nn * 20
    uvs = [struct.unpack_from("<2f", d, off + i * 8) for i in range(nt)]
    off += nt * 8
    tris = [struct.unpack_from("<BB4h4h4h", d, off + i * 64) for i in range(ntr)]
    off += ntr * 64
    tex = d[off:off + 32].split(b"\x00", 1)[0].decode("latin1")
    return verts, norms, uvs, tris, tex


def main():
    bones, wpos, wrot = parse_player_action_fk(PLAYER_BMD, action_idx=1)

    S = 1024
    # Rasterizar mapas 3D en espacio UV
    pos_map = np.zeros((S, S, 3), dtype=np.float32)
    nrm_map = np.zeros((S, S, 3), dtype=np.float32)
    slot_map = np.full((S, S), -1, dtype=np.int16)
    bone_map = np.full((S, S), -1, dtype=np.int16)

    wire = Image.new("RGB", (S, S), (18, 18, 22))
    dr = ImageDraw.Draw(wire)
    # Grilla cada 128 px
    for g in range(0, S, 128):
        dr.line([(g, 0), (g, S)], fill=(38, 38, 46), width=1)
        dr.line([(0, g), (S, g)], fill=(38, 38, 46), width=1)

    for si, slot in enumerate(SLOTS):
        p = UPDATED_DIR / f"{slot}Class02.bmd"
        verts, norms, uvs, tris, tex = parse_bmd_mesh(p)
        col = SLOT_COLORS[slot]
        vw = []
        vnodes = []
        for node, _, x, y, z in verts:
            vw.append(wpos[node] + qrot(wrot[node], (x, y, z)))
            vnodes.append(node)
        nw = []
        for node, _, nx, ny, nz, _ in norms:
            nv = qrot(wrot[node], (nx, ny, nz))
            l = np.linalg.norm(nv)
            nw.append(nv / l if l > 1e-6 else np.array([0.0, -1.0, 0.0]))

        # Rango 3D por slot y mapa por hueso
        bone_uv = {}
        for tr in tris:
            _, _, v0, v1, v2, _, n0, n1, n2, _, t0, t1, t2, _ = tr
            pts2 = [(uvs[t][0] * (S - 1), uvs[t][1] * (S - 1)) for t in (t0, t1, t2)]
            # Dibujar wireframe
            dr.polygon(pts2, outline=col)
            # Guardar stats por hueso
            for vi, ti in ((v0, t0), (v1, t1), (v2, t2)):
                nd = vnodes[vi]
                bone_uv.setdefault(nd, []).append((uvs[ti][0], uvs[ti][1], vw[vi][2]))

            # Rasterizar pos/nrm/slot/bone en UV
            xs = [pts2[k][0] for k in range(3)]
            ys = [pts2[k][1] for k in range(3)]
            x0 = max(0, int(math.floor(min(xs)))); x1 = min(S - 1, int(math.ceil(max(xs))))
            y0 = max(0, int(math.floor(min(ys)))); y1 = min(S - 1, int(math.ceil(max(ys))))
            if x0 > x1 or y0 > y1:
                continue
            denom = (pts2[1][1] - pts2[2][1]) * (pts2[0][0] - pts2[2][0]) + (pts2[2][0] - pts2[1][0]) * (pts2[0][1] - pts2[2][1])
            if abs(denom) < 1e-4:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            w0 = ((pts2[1][1] - pts2[2][1]) * (gx - pts2[2][0]) + (pts2[2][0] - pts2[1][0]) * (gy - pts2[2][1])) / denom
            w1 = ((pts2[2][1] - pts2[0][1]) * (gx - pts2[2][0]) + (pts2[0][0] - pts2[2][0]) * (gy - pts2[2][1])) / denom
            w2 = 1.0 - w0 - w1
            m = (w0 >= -0.002) & (w1 >= -0.002) & (w2 >= -0.002)
            if not m.any():
                continue
            ys_m = gy[m]; xs_m = gx[m]
            cw0 = w0[m, None]; cw1 = w1[m, None]; cw2 = w2[m, None]
            pos_map[ys_m, xs_m] = cw0 * vw[v0] + cw1 * vw[v1] + cw2 * vw[v2]
            nrm_map[ys_m, xs_m] = cw0 * nw[n0] + cw1 * nw[n1] + cw2 * nw[n2]
            slot_map[ys_m, xs_m] = si
            # Hueso dominante
            bone_map[ys_m, xs_m] = vnodes[v0]

        print(f"=== {slot} (tex={tex}, tris={len(tris)}) ===")
        for nd in sorted(bone_uv):
            arr = np.array(bone_uv[nd])
            print(f"  bone {nd:2d} ({bones[nd]['name']:18s}) U:[{arr[:,0].min():.3f},{arr[:,0].max():.3f}] V:[{arr[:,1].min():.3f},{arr[:,1].max():.3f}] Z:[{arr[:,2].min():.1f},{arr[:,2].max():.1f}]")

    # Etiquetas en la guía wireframe
    for si, slot in enumerate(SLOTS):
        m = slot_map == si
        if m.any():
            ys, xs = np.where(m)
            dr.text((int(xs.mean()) - 18, int(ys.mean()) - 6), slot.upper(), fill=SLOT_COLORS[slot])

    guide_path = OUT_DIR / "uv_guide_hq_class02.png"
    wire.save(guide_path)
    np.savez_compressed(
        OUT_DIR / "uv_maps_hq_class02.npz",
        pos=pos_map, nrm=nrm_map, slot=slot_map, bone=bone_map,
    )
    print(f"[SAVED] {guide_path}")

    # Guardar copia local de referencia (NO subir a git) solo para leer landmarks anatómicos
    if BACKUP_SKIN.exists():
        im_ref = Image.open(io.BytesIO(BACKUP_SKIN.read_bytes()[24:])).convert("RGB").resize((S, S), Image.LANCZOS)
        ref_path = OUT_DIR / "ref_layout_local.png"
        im_ref.save(ref_path)
        print(f"[SAVED] {ref_path} (solo lectura local)")


if __name__ == "__main__":
    main()
