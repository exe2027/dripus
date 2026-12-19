#!/usr/bin/env python3
"""Oleada 7: validación en cliente real de:
1) Los 10 sonidos SOUND_DRIPUS_SK_* cargando sin error en SoundFiles.json (401 sonidos) tras
   declararlos en DSPlaySound.h / SoundIds.cpp / ZzzOpenData.cpp y engancharlos al casteo en
   WSclient.cpp / ZzzCharacter.cpp.
2) Ingreso con testgmDk (Blade Sovereign 400) en Valle de las Quests, apertura de la lista de
   poderes/skills (con nombres e iconos DRIPUS) y casteo en vivo de poderes SK (Swell of the Drop,
   Blood Storm, Rageful Blow, Sovereign Fall) fuera de zona segura.
"""
import ctypes
from ctypes import wintypes
from pathlib import Path
import shutil
import socket
import subprocess
import time
from PIL import Image, ImageDraw, ImageGrab

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
SRC_EXE = ROOT / "tools" / "MuMain-src" / "out" / "build" / "windows-x64" / "src" / "Release" / "Main.exe"
EXE = MUMAIN / "Main.exe"
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(parents=True, exist_ok=True)
LOG_PATH = Path.home() / "AppData" / "Roaming" / "MuMain" / "MuMain-8c941458" / "MuError.log"

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass


def sync_exe():
    assert SRC_EXE.exists(), f"Falta {SRC_EXE}"
    shutil.copy2(SRC_EXE, EXE)
    print(f"[EXE] Sincronizado Main.exe ({EXE.stat().st_size:,} B)", flush=True)


def wait_tcp(host: str, port: int, timeout: float = 15.0) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection((host, port), timeout=1.5):
                return True
        except OSError:
            time.sleep(0.5)
    return False


def kill_main():
    subprocess.run(["taskkill", "/F", "/IM", "Main.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.9)


def find_window_by_pid(pid: int):
    found = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        p = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
        if p.value == pid:
            r = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            if (r.right - r.left) >= 400 and (r.bottom - r.top) >= 300:
                buf = ctypes.create_unicode_buffer(256)
                user32.GetWindowTextW(hwnd, buf, 256)
                found.append((hwnd, buf.value))
        return True
    user32.EnumWindows(cb, 0)
    return found[0] if found else (None, "")


def bring_front(hwnd):
    user32.ShowWindow(hwnd, 9)
    user32.keybd_event(0x12, 0, 0, 0)
    user32.SetForegroundWindow(hwnd)
    user32.BringWindowToTop(hwnd)
    user32.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.35)


def capture_window(hwnd, out_path: Path):
    bring_front(hwnd)
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    if r.right <= r.left or r.bottom <= r.top or r.left < -10000:
        img = ImageGrab.grab(all_screens=True)
    else:
        img = ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom))
    img.save(out_path)
    return img.size


def click_rel(hwnd, rx: float, ry: float, clicks: int = 1, right: bool = False):
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    rc = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    sx = int(pt.x + (rc.right - rc.left) * rx)
    sy = int(pt.y + (rc.bottom - rc.top) * ry)
    user32.SetCursorPos(sx, sy)
    time.sleep(0.12)
    down, up = (0x0008, 0x0010) if right else (0x0002, 0x0004)
    for _ in range(clicks):
        user32.mouse_event(down, 0, 0, 0, 0)
        time.sleep(0.06)
        user32.mouse_event(up, 0, 0, 0, 0)
        time.sleep(0.08)


def key_tap(vk: int, delay: float = 0.06):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.04)
    user32.keybd_event(vk, 0, 2, 0)
    time.sleep(delay)


def clear_field():
    user32.keybd_event(0x11, 0, 0, 0)
    key_tap(0x41, 0.03)
    user32.keybd_event(0x11, 0, 2, 0)
    key_tap(0x08, 0.03)


def type_text(s: str):
    for ch in s:
        vk = user32.VkKeyScanW(ord(ch)) & 0xFF
        key_tap(vk, 0.025)


def main():
    sync_exe()
    assert wait_tcp("127.127.127.127", 44406, 15.0), "OpenMU 44406 no responde"

    kill_main()
    log_start = LOG_PATH.stat().st_size if LOG_PATH.exists() else 0
    proc = subprocess.Popen([str(EXE)], cwd=str(MUMAIN))
    hwnd, title = None, ""
    for _ in range(80):
        hwnd, title = find_window_by_pid(proc.pid)
        if hwnd:
            break
        time.sleep(0.5)
    if not hwnd or title != "DRIPUS":
        kill_main()
        raise RuntimeError(f"Ventana inesperada: hwnd={hwnd} title={title!r}")

    for _ in range(70):
        if LOG_PATH.exists():
            txt = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
            if "Login Scene init success" in txt:
                break
        time.sleep(0.5)
    time.sleep(1.8)

    bring_front(hwnd)
    click_rel(hwnd, 0.50, 0.51, 1)  # Dripus
    time.sleep(1.2)
    click_rel(hwnd, 0.62, 0.42, 1)  # Dripus-1
    time.sleep(1.8)
    click_rel(hwnd, 0.52, 0.46, 1)
    time.sleep(0.25)
    clear_field()
    type_text("testgm")
    key_tap(0x09)
    clear_field()
    type_text("testgm")
    key_tap(0x0D)
    time.sleep(6.0)

    # Doble clic en testgmDk (slot 0, izquierda) para entrar al mundo
    click_rel(hwnd, 0.21, 0.68, 2)
    time.sleep(7.0)

    # Abrir bandeja de skills (clic en el slot de skill activa en el HUD inferior, rx=0.677, ry=0.925)
    click_rel(hwnd, 0.677, 0.925, 1)
    time.sleep(1.0)
    sz1 = capture_window(hwnd, OUT / "01_testgmDk_barra_skills_sk.png")
    print(f"[CAP] 01_testgmDk_barra_skills_sk.png {sz1}", flush=True)

    # Seleccionar un poder de la bandeja o castear con clic derecho (testgmDk esta en x=178,y=126 fuera de safezone)
    click_rel(hwnd, 0.677, 0.925, 1)  # cerrar bandeja
    time.sleep(0.4)
    # Clic derecho cerca del personaje para castear el poder activo y capturar en medio de la animacion/efecto
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    rc = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    sx = int(pt.x + (rc.right - rc.left) * 0.53)
    sy = int(pt.y + (rc.bottom - rc.top) * 0.48)
    user32.SetCursorPos(sx, sy)
    time.sleep(0.1)
    user32.mouse_event(0x0008, 0, 0, 0, 0)  # RIGHTDOWN
    time.sleep(0.35)
    sz2 = capture_window(hwnd, OUT / "02_testgmDk_casteo_en_vivo.png")
    user32.mouse_event(0x0010, 0, 0, 0, 0)  # RIGHTUP
    print(f"[CAP] 02_testgmDk_casteo_en_vivo.png {sz2}", flush=True)

    # Abrir arbol maestro ('A') para verificar visualmente tambien
    key_tap(0x41, 0.8)  # 'A'
    sz3 = capture_window(hwnd, OUT / "03_testgmDk_master_tree.png")
    print(f"[CAP] 03_testgmDk_master_tree.png {sz3}", flush=True)

    kill_main()
    raw = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace") if LOG_PATH.exists() else ""
    bad = [ln for ln in raw.splitlines() if "[error]" in ln.lower() or "fatal" in ln.lower() or "tjDecompressHeader3" in ln or "sound_dripus_sk" in ln.lower()]
    print(f"[LOG] Lineas error/fatal/tj/sound_dripus_sk: {len(bad)}", flush=True)
    for ln in bad[:15]:
        print("   ", ln, flush=True)


if __name__ == "__main__":
    main()
