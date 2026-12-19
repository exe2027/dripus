#!/usr/bin/env python3
"""
DRIPUS — Captura comparativa en cliente real MuMain (1280x720, un cliente a la vez):
  - Corrida A (UseS6PlayerModels=0): Shadow Knight REPINTADO sobre plantilla HQ
    (Data/Player/Updated/*Class02.bmd + skin_hq_class02.OZJ 1024x1024) + video MP4.
  - Corrida B (UseS6PlayerModels=1): Shadow Knight TRIPOSR actual
    (Data/Player/*Class02.bmd + dripus_sk_01.OZJ) en las mismas coordenadas (134, 127).
  - Genera recortes de cerca (rostro/torso/manos/pantalón/botas/pies) y 2 láminas
    comparativas lado a lado:
      * comparacion_seleccion_triposr_vs_repintado.png
      * comparacion_mundo_triposr_vs_repintado.png
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageGrab

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_INI = Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/config.ini"
LOG_PATH = Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/MuError.log"
VIDEO_PATH = OUT_DIR / "video_sk_repintado_cliente.mp4"

user32 = ctypes.windll.user32
user32.SetProcessDPIAware()
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_WHEEL = 0x0800
KEYEVENTF_KEYUP = 0x0002


def get_ffmpeg() -> str:
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    local = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    for p in local.rglob("ffmpeg.exe"):
        return str(p)
    raise FileNotFoundError("ffmpeg.exe no encontrado")


def set_config_s6(value: int):
    txt = CONFIG_INI.read_text(encoding="utf-8")
    if re.search(r"^UseS6PlayerModels=\d+", txt, flags=re.M):
        txt = re.sub(r"^UseS6PlayerModels=\d+", f"UseS6PlayerModels={value}", txt, flags=re.M)
    else:
        txt += f"\nUseS6PlayerModels={value}\n"
    CONFIG_INI.write_text(txt, encoding="utf-8")
    print(f"[CFG] UseS6PlayerModels={value}", flush=True)


def reset_test0dk_pos():
    sql = 'UPDATE data."Character" SET "PositionX" = 134, "PositionY" = 127 WHERE "Name" = \'test0Dk\';'
    subprocess.check_output(
        ["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu"],
        input=sql.encode("utf-8"),
        stderr=subprocess.DEVNULL,
    )


def click_client(bbox, fx: float, fy: float):
    x = int(bbox[0] + (bbox[2] - bbox[0]) * fx)
    y = int(bbox[1] + (bbox[3] - bbox[1]) * fy)
    user32.SetCursorPos(x, y)
    time.sleep(0.18)
    user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    time.sleep(0.08)
    user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)


def scroll_zoom_in(bbox, notches: int = 12):
    cx = int(0.5 * (bbox[0] + bbox[2]))
    cy = int(0.5 * (bbox[1] + bbox[3]))
    user32.SetCursorPos(cx, cy)
    for _ in range(notches):
        user32.mouse_event(MOUSEEVENTF_WHEEL, 0, 0, 120, 0)
        time.sleep(0.08)


def press_vk(vk: int):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.06)
    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
    time.sleep(0.08)


def type_text(text: str):
    VK_SHIFT = 0x10
    for ch in text:
        res = user32.VkKeyScanW(ord(ch))
        if res == -1:
            continue
        vk = res & 0xFF
        shift = (res >> 8) & 1
        if shift:
            user32.keybd_event(VK_SHIFT, 0, 0, 0)
            time.sleep(0.02)
        user32.keybd_event(vk, 0, 0, 0)
        time.sleep(0.03)
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
        if shift:
            time.sleep(0.02)
            user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
        time.sleep(0.03)


def find_main_window(pid: int):
    found = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cb(hwnd, _):
        wpid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid and user32.IsWindowVisible(hwnd):
            rc = wt.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            if rc.right - rc.left >= 640:
                pt = wt.POINT(0, 0)
                user32.ClientToScreen(hwnd, ctypes.byref(pt))
                found.append((hwnd, (pt.x, pt.y, pt.x + rc.right, pt.y + rc.bottom)))
        return True
    user32.EnumWindows(cb, 0)
    return found[0] if found else None


def run_capture(tag: str, use_s6: int, record_video: bool = False):
    print(f"\n=== CORRIDA {tag} (UseS6PlayerModels={use_s6}, video={record_video}) ===", flush=True)
    set_config_s6(use_s6)
    reset_test0dk_pos()

    exe = str((ROOT / "MuMain" / "Main.exe").resolve())
    cwd = str((ROOT / "MuMain").resolve())
    env = os.environ.copy()
    env["MU_DATA_OVERLAY"] = str((ROOT / "piloto-shadow-knight" / "overlay_mu").resolve())

    start_sz = LOG_PATH.stat().st_size if LOG_PATH.exists() else 0
    proc = subprocess.Popen([exe], cwd=cwd, env=env)
    ff_proc = None
    try:
        hwnd, bbox = None, None
        for _ in range(30):
            time.sleep(1.5)
            w = find_main_window(proc.pid)
            if w:
                hwnd, bbox = w
                break
        if not hwnd:
            raise RuntimeError("No apareció Main.exe")

        time.sleep(14.0)
        for sec in range(120):
            time.sleep(1.0)
            if proc.poll() is not None:
                raise RuntimeError(f"Main.exe cerró prematuramente: {proc.returncode}")
            if LOG_PATH.exists():
                cur = LOG_PATH.stat().st_size
                if cur < start_sz:
                    start_sz = 0
                if cur > start_sz:
                    data = LOG_PATH.read_bytes()[start_sz:].decode("utf-8", errors="ignore")
                    if "Success Receive Server List" in data:
                        print(f"[{tag}] Login 3D listo en t={sec+14}s", flush=True)
                        break

        time.sleep(2.0)
        w = find_main_window(proc.pid)
        if w:
            hwnd, bbox = w
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.8)

        if record_video:
            ff = get_ffmpeg()
            cw, ch = bbox[2] - bbox[0], bbox[3] - bbox[1]
            ff_proc = subprocess.Popen(
                [
                    ff, "-y", "-f", "gdigrab", "-framerate", "20",
                    "-offset_x", str(bbox[0]), "-offset_y", str(bbox[1]),
                    "-video_size", f"{cw}x{ch}", "-i", "desktop",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                    "-pix_fmt", "yuv420p", str(VIDEO_PATH),
                ],
                stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )

        # Login Dripus -> Dripus-1 -> test0
        time.sleep(2.0)
        click_client(bbox, 0.388, 0.500)
        time.sleep(1.5)
        click_client(bbox, 0.55, 0.445)
        time.sleep(2.0)
        click_client(bbox, 0.46, 0.492)
        time.sleep(0.35)
        type_text("test0")
        time.sleep(0.25)
        click_client(bbox, 0.46, 0.540)
        time.sleep(0.35)
        type_text("test0")
        time.sleep(0.25)
        click_client(bbox, 0.435, 0.692)
        time.sleep(7.0)

        # Selección (SIN cursor encima del personaje para comparación limpia!)
        user32.SetCursorPos(bbox[0] + 640, bbox[1] + 50)
        time.sleep(0.4)
        ImageGrab.grab(bbox=bbox).save(OUT_DIR / f"sel_{tag}_full.png")

        # Clic test0Dk y entrar al mundo
        click_client(bbox, 0.22, 0.65)
        time.sleep(0.9)
        click_client(bbox, 0.87, 0.91)
        time.sleep(0.4)
        press_vk(0x0D)
        time.sleep(8.5)

        # Captura mundo vista normal
        user32.SetCursorPos(bbox[0] + 640, bbox[1] + 50)
        time.sleep(0.4)
        ImageGrab.grab(bbox=bbox).save(OUT_DIR / f"mundo_{tag}_1.png")

        # Caminar un paso adelante y otro lateral (evita quedar quieto) + zoom
        click_client(bbox, 0.62, 0.48)
        time.sleep(2.2)
        scroll_zoom_in(bbox, notches=10)
        time.sleep(0.6)
        user32.SetCursorPos(bbox[0] + 640, bbox[1] + 50)
        time.sleep(0.4)
        ImageGrab.grab(bbox=bbox).save(OUT_DIR / f"mundo_{tag}_2.png")

        if record_video:
            click_client(bbox, 0.36, 0.52)
            time.sleep(2.2)
            click_client(bbox, 0.58, 0.38)
            time.sleep(2.2)
            click_client(bbox, 0.48, 0.62)
            time.sleep(2.0)

    finally:
        if ff_proc and ff_proc.poll() is None:
            try:
                ff_proc.stdin.write(b"q\n")
                ff_proc.stdin.flush()
                ff_proc.wait(timeout=8)
            except Exception:
                ff_proc.kill()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
        time.sleep(2.5)


def make_zoom_crops():
    # Selección: test0Dk está en el slot izquierdo (~x: 185..345, y: 445..645 en 1280x720)
    # Mundo: test0Dk centrado (~x: 540..740, y: 245..455 en 1280x720)
    sel_box = (185, 435, 345, 645)
    mun_box = (540, 235, 740, 445)
    for tag in ("repintado", "triposr"):
        im_s = Image.open(OUT_DIR / f"sel_{tag}_full.png")
        im_s.crop(sel_box).resize((480, 630), Image.NEAREST).save(OUT_DIR / f"zoom_sel_{tag}.png")
        im_m = Image.open(OUT_DIR / f"mundo_{tag}_1.png")
        im_m.crop(mun_box).resize((500, 525), Image.NEAREST).save(OUT_DIR / f"zoom_mundo_{tag}.png")
        im_m2 = Image.open(OUT_DIR / f"mundo_{tag}_2.png")
        im_m2.crop(mun_box).resize((500, 525), Image.NEAREST).save(OUT_DIR / f"zoom_mundo2_{tag}.png")


def build_comparison_sheet(left_path: Path, right_path: Path, left_label: str, right_label: str, title: str, out_path: Path):
    l_im = Image.open(left_path).convert("RGB")
    r_im = Image.open(right_path).convert("RGB")
    # Normalizar mismo tamaño
    w, h = 560, int(560 * l_im.height / l_im.width)
    l_im = l_im.resize((w, h), Image.LANCZOS)
    r_im = r_im.resize((w, h), Image.LANCZOS)

    pad = 24
    hdr = 64
    canvas = Image.new("RGB", (w * 2 + pad * 3, h + hdr + pad), (18, 16, 22))
    dr = ImageDraw.Draw(canvas)
    try:
        font_t = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 22)
        font_l = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
    except Exception:
        font_t = font_l = ImageFont.load_default()

    dr.text((pad, 14), title, font=font_t, fill=(238, 204, 132))
    canvas.paste(l_im, (pad, hdr))
    canvas.paste(r_im, (pad * 2 + w, hdr))
    dr.rectangle([pad, hdr, pad + w, hdr + h], outline=(160, 120, 80), width=2)
    dr.rectangle([pad * 2 + w, hdr, pad * 2 + w * 2, hdr + h], outline=(218, 178, 102), width=3)
    dr.text((pad + 12, hdr + 10), left_label, font=font_l, fill=(255, 190, 140))
    dr.text((pad * 2 + w + 12, hdr + 10), right_label, font=font_l, fill=(195, 255, 195))
    canvas.save(out_path)
    print(f"[SHEET] {out_path.name} ({out_path.stat().st_size // 1024} KB)", flush=True)


def main():
    run_capture("repintado", use_s6=0, record_video=True)
    run_capture("triposr", use_s6=1, record_video=False)
    set_config_s6(0)  # Dejar repintado HQ como predeterminado

    make_zoom_crops()
    build_comparison_sheet(
        OUT_DIR / "zoom_sel_triposr.png",
        OUT_DIR / "zoom_sel_repintado.png",
        "TRIPOSR (anterior)",
        "PLANTILLA HQ REPINTADA (DRIPUS)",
        "COMPARACION SELECCION — Shadow Knight (cliente real 1280x720)",
        OUT_DIR / "comparacion_seleccion_triposr_vs_repintado.png",
    )
    build_comparison_sheet(
        OUT_DIR / "zoom_mundo_triposr.png",
        OUT_DIR / "zoom_mundo_repintado.png",
        "TRIPOSR (anterior)",
        "PLANTILLA HQ REPINTADA (DRIPUS)",
        "COMPARACION MUNDO — Shadow Knight en plaza (cliente real 1280x720)",
        OUT_DIR / "comparacion_mundo_triposr_vs_repintado.png",
    )
    if VIDEO_PATH.exists():
        print(f"[VIDEO] {VIDEO_PATH.name} ({VIDEO_PATH.stat().st_size / (1024*1024):.2f} MB)", flush=True)
    print("[DONE] Comparación completa.", flush=True)


if __name__ == "__main__":
    main()
