#!/usr/bin/env python3
"""
DRIPUS — Exportador nativo BMD v10 para MuMain v1.51.0 (sin recompilar Main.exe):
  - Respalda los 15 archivos originales *Class{02,202,302}.bmd en tools/backup_bmd/.
  - Descifra MuMain/Data/Player/player.bmd (BMD\\x0c) para obtener los frames exactos Bip01
    de Action 1 (PLAYER_STOP_MALE) y alinear nuestra malla A-pose con swing-alignment sin torsión.
  - Exporta las 3 evoluciones (Shadow Knight -> Class02, Blade Warden -> Class202,
    Blade Sovereign -> Class302) a los 5 slots nativos Helm/Armor/Pant/Glove/Boot.
  - Convierte el atlas 1024x1024 a .OZJ con encabezado exacto de 24 bytes (jpeg[:24] + jpeg)
    y V invertida (v_bmd = 1 - v_blender, verificado matemáticamente contra HelmClass02.bmd).
  - Genera un render de prevalidación Z-buffer usando las matrices REALES de player.bmd Action 1
    (frente, perfil, espalda) en piloto-shadow-knight/out/renders/prevalidacion_bmd_action1.png.
"""

import io
import json
import math
import os
import shutil
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
PLAYER_DIR = REPO / "MuMain" / "Data" / "Player"
BACKUP_DIR = REPO / "tools" / "backup_bmd"
SLOTS_DIR = REPO / "tools" / "bmd_debug"
RAW_DIR = HERE / "out" / "triposr"
RENDER_DIR = HERE / "out" / "renders"

SLOTS = ("Helm", "Armor", "Pant", "Glove", "Boot")
XOR_KEY = bytes([0xD1, 0x73, 0x52, 0xF6, 0xD2, 0x9A, 0xCB, 0x27,
                 0x3E, 0xAF, 0x59, 0x31, 0x37, 0xB3, 0xE7, 0xA2])

# Mapeo evolución -> (sufijo BMD, nombre textura sin extensión, plantilla huesos)
EVOLUTIONS = [
    ("shadow_knight_base", "02",  "dripus_sk_01", "02"),
    ("blade_warden_base",  "202", "dripus_bw_01", "202"),
    ("blade_sovereign_base", "302", "dripus_bs_01", "02"),
]

# Huesos Bip01 permitidos por slot (exactos en Class02, Class202 y player.bmd 0..50)
SLOT_BONES = {
    "Helm":  [19, 20],
    "Armor": [17, 18, 19, 26, 35],
    "Pant":  [2, 3, 4, 10, 11],
    "Glove": [26, 27, 28, 35, 36, 37],
    "Boot":  [4, 5, 11, 12],
}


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


def qinv(q):
    n2 = float(np.dot(q, q))
    return np.array([-q[0], -q[1], -q[2], q[3]], dtype=np.float64) / max(n2, 1e-12)


def qrot(q, v):
    x, y, z, w = q
    v = np.asarray(v, dtype=np.float64)
    qv = np.array([x, y, z], dtype=np.float64)
    t = 2.0 * np.cross(qv, v)
    return v + w * t + np.cross(qv, t)


def q_between(v_from, v_to):
    u = np.asarray(v_from, dtype=np.float64)
    v = np.asarray(v_to, dtype=np.float64)
    u = u / max(np.linalg.norm(u), 1e-9)
    v = v / max(np.linalg.norm(v), 1e-9)
    dot = float(np.clip(np.dot(u, v), -1.0, 1.0))
    if dot > 0.99999:
        return np.array([0.0, 0.0, 0.0, 1.0], dtype=np.float64)
    if dot < -0.99999:
        axis = np.cross(np.array([1.0, 0.0, 0.0]), u)
        if np.linalg.norm(axis) < 1e-4:
            axis = np.cross(np.array([0.0, 1.0, 0.0]), u)
        axis = axis / np.linalg.norm(axis)
        return np.array([axis[0], axis[1], axis[2], 0.0], dtype=np.float64)
    c = np.cross(u, v)
    q = np.array([c[0], c[1], c[2], 1.0 + dot], dtype=np.float64)
    return q / np.linalg.norm(q)


def backup_originals():
    if BACKUP_DIR.exists() and len(list(BACKUP_DIR.glob("*.bmd"))) >= 15:
        print("[BACKUP] Originales ya respaldados en tools/backup_bmd/.", flush=True)
        return
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for _, suf, _, _ in EVOLUTIONS:
        for slot in SLOTS:
            src = PLAYER_DIR / f"{slot}Class{suf}.bmd"
            dst = BACKUP_DIR / f"{slot}Class{suf}.bmd"
            if src.exists() and not dst.exists():
                shutil.copy2(src, dst)
    print(f"[BACKUP] Respaldados {len(list(BACKUP_DIR.glob('*.bmd')))} BMDs originales.", flush=True)


def decrypt_bmd12(path: Path) -> bytes:
    raw = path.read_bytes()
    if raw[:4] == b"BMD\x0a":
        return raw
    assert raw[:4] == b"BMD\x0c", f"Magic inesperado: {raw[:4]!r}"
    enc_size = struct.unpack_from("<I", raw, 4)[0]
    src = raw[8:8 + enc_size]
    dec = bytearray(enc_size)
    map_key = 0x5E
    for i in range(enc_size):
        dec[i] = ((src[i] ^ XOR_KEY[i % 16]) - map_key) & 0xFF
        map_key = (src[i] + 0x3D) & 0xFF
    return b"BMD\x0a" + bytes(dec)


def parse_player_action_fk(player_bmd_path: Path, action_idx: int = 1):
    d = decrypt_bmd12(player_bmd_path)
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
            bones.append({"dummy": True, "parent": -2, "name": f"dummy{b}", "pos": None, "rot": None})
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


def build_apose_bind_frames(wpos_act1, wrot_act1, mesh_verts_all: np.ndarray):
    """Construye los frames mundiales W_bind[node] en la A-pose simétrica exacta de nuestro
    personaje (altura 186, pies en Z=0, frente -Y, +Z arriba), alineando cada eje +X del hueso
    con swing mínimo desde player.bmd Action 1 para eliminar cualquier torsión al animar.
    """
    xs, zs = mesh_verts_all[:, 0], mesh_verts_all[:, 2]
    # Medir posición real de manos/codos/hombros del GLB para precisión milimétrica
    def mean_pt(cond, fallback):
        sel = mesh_verts_all[cond]
        if len(sel) >= 8:
            return sel.mean(axis=0)
        return np.array(fallback, dtype=np.float64)

    # Estimar articulaciones simétricas en la malla escalada (Z in [0, 186])
    r_hand = mean_pt((xs < -34) & (zs > 74) & (zs < 94), (-44, -2, 84))
    l_hand = np.array([-r_hand[0], r_hand[1], r_hand[2]])
    r_elbow = mean_pt((xs < -26) & (zs > 106) & (zs < 122), (-33, -1, 114))
    l_elbow = np.array([-r_elbow[0], r_elbow[1], r_elbow[2]])
    r_sh = np.array([-18.5, 0.0, 146.0])
    l_sh = np.array([+18.5, 0.0, 146.0])

    # Articulaciones de piernas medidas
    r_foot_pts = mesh_verts_all[(xs < -4) & (zs < 16)]
    l_foot_pts = mesh_verts_all[(xs > 4) & (zs < 16)]
    leg_rx = float(r_foot_pts[:, 0].mean()) if len(r_foot_pts) else -13.0
    leg_lx = float(l_foot_pts[:, 0].mean()) if len(l_foot_pts) else +13.0
    leg_x = 0.5 * (abs(leg_rx) + abs(leg_lx))
    leg_x = max(9.5, min(16.5, leg_x))

    bind_pos = {
        2:  np.array([0.0, 0.0, 96.0]),    # Pelvis
        17: np.array([0.0, 0.0, 108.0]),   # Spine
        18: np.array([0.0, 0.0, 128.0]),   # Spine1
        19: np.array([0.0, 0.0, 152.0]),   # Neck
        20: np.array([0.0, 0.0, 160.0]),   # Head
        3:  np.array([+leg_x * 0.85, 0.0, 96.0]),  # L Thigh
        4:  np.array([+leg_x * 0.95, 0.0, 52.0]),  # L Calf
        5:  np.array([+leg_x, 0.0, 11.0]),         # L Foot
        10: np.array([-leg_x * 0.85, 0.0, 96.0]),  # R Thigh
        11: np.array([-leg_x * 0.95, 0.0, 52.0]),  # R Calf
        12: np.array([-leg_x, 0.0, 11.0]),         # R Foot
        26: r_sh,                                  # R UpperArm
        27: r_elbow,                               # R Forearm
        28: r_hand,                                # R Hand
        35: l_sh,                                  # L UpperArm
        36: l_elbow,                               # L Forearm
        37: l_hand,                                # L Hand
    }

    # Segmentos (nodo -> dirección deseada +X en la A-pose)
    bind_dir = {
        2:  np.array([0.0, 0.0, 1.0]),
        17: np.array([0.0, 0.0, 1.0]),
        18: np.array([0.0, 0.0, 1.0]),
        19: np.array([0.0, 0.0, 1.0]),
        20: np.array([0.0, 0.0, 1.0]),
        3:  bind_pos[4] - bind_pos[3],
        4:  bind_pos[5] - bind_pos[4],
        5:  np.array([0.0, 0.0, -1.0]),
        10: bind_pos[11] - bind_pos[10],
        11: bind_pos[12] - bind_pos[11],
        12: np.array([0.0, 0.0, -1.0]),
        26: bind_pos[27] - bind_pos[26],
        27: bind_pos[28] - bind_pos[27],
        28: (bind_pos[28] - bind_pos[27]),
        35: bind_pos[36] - bind_pos[35],
        36: bind_pos[37] - bind_pos[36],
        37: (bind_pos[37] - bind_pos[36]),
    }

    # Swing mínimo desde el +X real en Action 1 al +X de nuestra A-pose
    # Para piernas (3,4,5,10,11,12) y torso/cabeza, usar +X exacto de Action 1; para brazos igual!
    bind_rot = {}
    for nid, d_target in bind_dir.items():
        x_act1 = qrot(wrot_act1[nid], (1.0, 0.0, 0.0))
        q_sw = q_between(x_act1, d_target)
        # Mantener la orientación de frente (-Y) para cabeza/torso/pelvis/piernas:
        if nid in (2, 17, 18, 19, 20, 3, 4, 5, 10, 11, 12):
            # Como el personaje en Action 1 mira ligeramente girado, construimos el giro limpio con +Y = (0,-1,0)
            y_act1 = qrot(wrot_act1[nid], (0.0, 1.0, 0.0))
            # Primero swing +X, luego ajustar alrededor de d_target para que +Y apunte a (0,-1,0)
            q_tmp = qmul(q_sw, wrot_act1[nid])
            y_now = qrot(q_tmp, (0.0, 1.0, 0.0))
            dn = d_target / np.linalg.norm(d_target)
            y_now_p = y_now - np.dot(y_now, dn) * dn
            y_des_p = np.array([0.0, -1.0, 0.0]) - np.dot(np.array([0.0, -1.0, 0.0]), dn) * dn
            if np.linalg.norm(y_now_p) > 1e-4 and np.linalg.norm(y_des_p) > 1e-4:
                q_tw = q_between(y_now_p, y_des_p)
                bind_rot[nid] = qmul(q_tw, q_tmp)
            else:
                bind_rot[nid] = q_tmp
        else:
            # Brazos: swing directo desde la dirección Action 1, evitando giro antinatural de codos/manos
            bind_rot[nid] = qmul(q_sw, wrot_act1[nid])

    # Segmentos (head, tail) para asignar cada vértice al hueso más cercano de su slot
    bone_segs = {
        2:  (bind_pos[2],  bind_pos[2] + np.array([0, 0, 8])),
        17: (bind_pos[17], bind_pos[18]),
        18: (bind_pos[18], bind_pos[19]),
        19: (bind_pos[19], bind_pos[20]),
        20: (bind_pos[20], np.array([0, 0, 186.0])),
        3:  (bind_pos[3],  bind_pos[4]),
        4:  (bind_pos[4],  bind_pos[5]),
        5:  (bind_pos[5],  np.array([leg_x, -12.0, 0.0])),
        10: (bind_pos[10], bind_pos[11]),
        11: (bind_pos[11], bind_pos[12]),
        12: (bind_pos[12], np.array([-leg_x, -12.0, 0.0])),
        26: (bind_pos[26], bind_pos[27]),
        27: (bind_pos[27], bind_pos[28]),
        28: (bind_pos[28], bind_pos[28] + np.array([-3, -2, -10])),
        35: (bind_pos[35], bind_pos[36]),
        36: (bind_pos[36], bind_pos[37]),
        37: (bind_pos[37], bind_pos[37] + np.array([+3, -2, -10])),
    }
    return bind_pos, bind_rot, bone_segs


def dist_point_segment(p, a, b):
    ab = b - a
    denom = float(np.dot(ab, ab))
    if denom < 1e-8:
        return float(np.linalg.norm(p - a))
    t = float(np.clip(np.dot(p - a, ab) / denom, 0.0, 1.0))
    proj = a + t * ab
    return float(np.linalg.norm(p - proj))


def choose_bone_for_vertex(p, slot: str, bone_segs):
    candidates = SLOT_BONES[slot]
    # Reglas anatómicas estrictas para no mezclar izquierda/derecha ni torso/brazos
    if slot == "Boot":
        candidates = [4, 5] if p[0] >= 0 else [11, 12]
        return 5 if (p[2] < 24.0 and p[0] >= 0) else (12 if p[2] < 24.0 else (4 if p[0] >= 0 else 11))
    if slot == "Pant":
        if p[2] >= 90.0:
            return 2
        if p[0] >= 0:
            return 4 if p[2] < 60.0 else 3
        else:
            return 11 if p[2] < 60.0 else 10
    if slot == "Glove":
        if p[0] >= 0:
            return 37 if p[2] < 95.0 else (36 if p[2] < 126.0 else 35)
        else:
            return 28 if p[2] < 95.0 else (27 if p[2] < 126.0 else 26)
    if slot == "Helm":
        return 20 if p[2] >= 157.0 else 19
    # Armor: brazos superiores si |x| > 20, sino espina/cuello
    if abs(p[0]) > 21.0:
        return 35 if p[0] >= 0 else 26
    if p[2] >= 149.0:
        return 19
    if p[2] >= 122.0:
        return 18
    return 17


def extract_bmd_tail(template_bmd_path: Path):
    d = template_bmd_path.read_bytes()
    assert d[:4] == b"BMD\x0a", f"Plantilla no es BMD v10: {template_bmd_path}"
    hdr_name = d[4:36]
    nm, nb, na = struct.unpack_from("<hhh", d, 36)
    off = 42
    for _ in range(nm):
        nv, nn, nt, ntr, _ = struct.unpack_from("<hhhhh", d, off)
        off += 10 + nv * 16 + nn * 20 + nt * 8 + ntr * 64 + 32
    tail = d[off:]
    return hdr_name, nb, na, tail


def write_bmd_v10(out_path: Path, hdr_name: bytes, nb: int, na: int, tail: bytes,
                  slot_data: dict, slot: str, bind_pos, bind_rot, bone_segs, texname_jpg: str):
    verts_w = slot_data["verts"]
    norms_w = slot_data["normals"]
    uvs = slot_data["uvs"]
    tris = slot_data["tris"]

    nv = len(verts_w)
    nn = len(verts_w)
    nt = len(uvs)
    ntr = len(tris)
    assert nv < 8000 and ntr < 10000, f"{slot}: demasiado grande nv={nv} ntr={ntr}"

    buf = bytearray()
    buf += b"BMD\x0a"
    buf += hdr_name[:32].ljust(32, b"\x00")
    buf += struct.pack("<hhh", 1, nb, na)
    buf += struct.pack("<hhhhh", nv, nn, nt, ntr, 0)

    nodes = []
    for vw in verts_w:
        p = np.array(vw, dtype=np.float64)
        nid = choose_bone_for_vertex(p, slot, bone_segs)
        nodes.append(nid)
        pl = qrot(qinv(bind_rot[nid]), p - bind_pos[nid])
        buf += struct.pack("<hh3f", nid, 0, float(pl[0]), float(pl[1]), float(pl[2]))

    for idx, nw in enumerate(norms_w):
        nid = nodes[idx]
        nl = qrot(qinv(bind_rot[nid]), np.array(nw, dtype=np.float64))
        nlen = float(np.linalg.norm(nl))
        if nlen > 1e-6:
            nl /= nlen
        else:
            nl = np.array([0.0, -1.0, 0.0])
        buf += struct.pack("<hh3fi", nid, 0, float(nl[0]), float(nl[1]), float(nl[2]), idx)

    for u, v_blender in uvs:
        # En MuMain BMD v10, V=0 es ARRIBA de la imagen (verificado en HelmClass02.bmd)
        buf += struct.pack("<2f", float(np.clip(u, 0.002, 0.998)), float(np.clip(1.0 - v_blender, 0.002, 0.998)))

    pad38 = b"\x00" * 38
    for v0, v1, v2, t0, t1, t2 in tris:
        buf += struct.pack("<BB4h4h4h", 3, 0, v0, v1, v2, 0, v0, v1, v2, 0, t0, t1, t2, 0)
        buf += pad38

    buf += texname_jpg.encode("ascii")[:32].ljust(32, b"\x00")
    buf += tail

    out_path.write_bytes(buf)
    return nv, ntr, len(buf)


def write_ozj_from_png(src_png: Path, dst_ozj: Path, quality: int = 92):
    im = Image.open(src_png).convert("RGB")
    if im.size != (1024, 1024):
        im = im.resize((1024, 1024), Image.LANCZOS)
    bio = io.BytesIO()
    im.save(bio, format="JPEG", quality=quality, optimize=True)
    jpg = bio.getvalue()
    # Prefijo exacto de 24 bytes requerido por MuMain (igual que parchear_logo_dripus.py)
    dst_ozj.write_bytes(jpg[:24] + jpg)
    # Verificar leyendo desde offset 24
    chk = Image.open(io.BytesIO(dst_ozj.read_bytes()[24:]))
    assert chk.size == (1024, 1024), f"OZJ corrupto: {dst_ozj}"
    print(f"[OZJ] {dst_ozj.name} ({dst_ozj.stat().st_size // 1024} KB, verified 24B hdr)", flush=True)


def render_prevalidation(bmd_prefix_suf: str, ozj_path: Path, wpos_act1, wrot_act1, out_png: Path):
    """Proyecta los 5 BMDs exportados usando las matrices REALES de player.bmd Action 1
    y genera un render rápido Z-buffer (frente, perfil, espalda) para validar antes de abrir Main.exe.
    """
    tex = np.asarray(Image.open(io.BytesIO(ozj_path.read_bytes()[24:])).convert("RGB"), dtype=np.float32) / 255.0
    th, tw, _ = tex.shape

    all_tris = []
    for slot in SLOTS:
        d = (PLAYER_DIR / f"{slot}Class{bmd_prefix_suf}.bmd").read_bytes()
        nv, nn, nt, ntr, _ = struct.unpack_from("<hhhhh", d, 42)
        off = 52
        vw = []
        for _ in range(nv):
            node, _, x, y, z = struct.unpack_from("<hh3f", d, off)
            off += 16
            vw.append(wpos_act1[node] + qrot(wrot_act1[node], (x, y, z)))
        off += nn * 20
        uvs = [struct.unpack_from("<2f", d, off + i * 8) for i in range(nt)]
        off += nt * 8
        for i in range(ntr):
            _, _, v0, v1, v2, _, _, _, _, _, t0, t1, t2, _ = struct.unpack_from("<BB4h4h4h", d, off + i * 64)
            all_tris.append((vw[v0], vw[v1], vw[v2], uvs[t0], uvs[t1], uvs[t2], slot))

    # 3 paneles 420x520: frente (-Y mirando +Y), perfil (+X), espalda (+Y)
    pw, ph = 420, 520
    canvas = np.full((ph, pw * 3, 3), (0.09, 0.085, 0.11), dtype=np.float32)
    views = [("FRENTE (Action 1 real)", 0.0), ("PERFIL (Action 1 real)", 90.0), ("ESPALDA (Action 1 real)", 180.0)]
    scale = 2.30
    cy_screen = ph - 45

    for vi, (title, ang_deg) in enumerate(views):
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        zbuf = np.full((ph, pw), -1e9, dtype=np.float32)
        img_v = np.full((ph, pw, 3), (0.09, 0.085, 0.11), dtype=np.float32)

        def proj(p):
            rx = p[0] * ca - p[1] * sa
            ry = p[0] * sa + p[1] * ca
            return (pw * 0.5 + rx * scale, cy_screen - p[2] * scale, -ry)

        for p0, p1, p2, uv0, uv1, uv2, _ in all_tris:
            s0, s1, s2 = proj(p0), proj(p1), proj(p2)
            minx = max(0, int(math.floor(min(s0[0], s1[0], s2[0]))))
            maxx = min(pw - 1, int(math.ceil(max(s0[0], s1[0], s2[0]))))
            miny = max(0, int(math.floor(min(s0[1], s1[1], s2[1]))))
            maxy = min(ph - 1, int(math.ceil(max(s0[1], s1[1], s2[1]))))
            if minx > maxx or miny > maxy:
                continue
            denom = (s1[1] - s2[1]) * (s0[0] - s2[0]) + (s2[0] - s1[0]) * (s0[1] - s2[1])
            if abs(denom) < 1e-4:
                continue
            # Muestreo barycentric vectorizado por bounding box
            gx, gy = np.meshgrid(np.arange(minx, maxx + 1), np.arange(miny, maxy + 1))
            w0 = ((s1[1] - s2[1]) * (gx - s2[0]) + (s2[0] - s1[0]) * (gy - s2[1])) / denom
            w1 = ((s2[1] - s0[1]) * (gx - s2[0]) + (s0[0] - s2[0]) * (gy - s2[1])) / denom
            w2 = 1.0 - w0 - w1
            inside = (w0 >= -0.001) & (w1 >= -0.001) & (w2 >= -0.001)
            if not inside.any():
                continue
            z = w0 * s0[2] + w1 * s1[2] + w2 * s2[2]
            ys = gy[inside]; xs = gx[inside]; zs = z[inside]
            upd = zs > zbuf[ys, xs]
            if not upd.any():
                continue
            ys = ys[upd]; xs = xs[upd]; zs = zs[upd]
            uw0 = w0[inside][upd]; uw1 = w1[inside][upd]; uw2 = w2[inside][upd]
            uu = np.clip((uw0 * uv0[0] + uw1 * uv1[0] + uw2 * uv2[0]) * (tw - 1), 0, tw - 1).astype(np.int32)
            vv = np.clip((uw0 * uv0[1] + uw1 * uv1[1] + uw2 * uv2[1]) * (th - 1), 0, th - 1).astype(np.int32)
            zbuf[ys, xs] = zs
            img_v[ys, xs] = tex[vv, uu]

        canvas[:, vi * pw:(vi + 1) * pw, :] = img_v

    im = Image.fromarray((np.clip(canvas, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for vi, (title, _) in enumerate(views):
        dr.text((vi * pw + 16, 12), title, fill=(235, 200, 120))
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    im.save(out_png)
    print(f"[PREVAL] {out_png.name} ({out_png.stat().st_size // 1024} KB)", flush=True)


def main():
    backup_originals()
    _, wpos_act1, wrot_act1 = parse_player_action_fk(PLAYER_DIR / "player.bmd", action_idx=1)

    for slug, suf, tex_base, tmpl_suf in EVOLUTIONS:
        slots_json = SLOTS_DIR / f"{slug}_slots.json"
        data = json.loads(slots_json.read_text(encoding="utf-8"))
        all_v = np.concatenate([np.array(data["slots"][s]["verts"], dtype=np.float64) for s in SLOTS], axis=0)
        bind_pos, bind_rot, bone_segs = build_apose_bind_frames(wpos_act1, wrot_act1, all_v)

        atlas_png = RAW_DIR / f"{slug}_atlas.png"
        ozj_path = PLAYER_DIR / f"{tex_base}.OZJ"
        write_ozj_from_png(atlas_png, ozj_path, quality=92)

        print(f"=== Exportando {slug} -> *Class{suf}.bmd (tex={tex_base}.jpg, template=Class{tmpl_suf}) ===", flush=True)
        for slot in SLOTS:
            hdr_name, nb, na, tail = extract_bmd_tail(BACKUP_DIR / f"{slot}Class{tmpl_suf}.bmd")
            out_bmd = PLAYER_DIR / f"{slot}Class{suf}.bmd"
            nv, ntr, sz = write_bmd_v10(
                out_bmd, hdr_name, nb, na, tail,
                data["slots"][slot], slot, bind_pos, bind_rot, bone_segs, f"{tex_base}.jpg"
            )
            print(f"  {out_bmd.name:20s} nv={nv:4d} ntr={ntr:4d} sz={sz:6d} B (bones={nb})", flush=True)

    render_prevalidation("02", PLAYER_DIR / "dripus_sk_01.OZJ", wpos_act1, wrot_act1,
                         RENDER_DIR / "prevalidacion_bmd_action1.png")
    print("[DONE] Exportación BMD v10 nativa completada.", flush=True)


if __name__ == "__main__":
    main()
