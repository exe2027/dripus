#!/usr/bin/env python3
"""Oleada 4: captura en cliente real (1600x900) la pantalla de seleccion con
los nuevos nombres oficiales DRIPUS y las texturas HQ V4 de las 6 clases + SK,
y entra al mundo con test0Dk para verificar los nuevos spawns/NPC y errores de log.
"""
import ctypes
from ctypes import wintypes
from pathlib import Path
import shutil
import socket
import subprocess
import time
from PIL import ImageGrab

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
SRC_EXE = ROOT / "tools" / "MuMain-src" / "out" / "build" / "windows-x64" / "src" / "Release" / "Main.exe"
DST_EXE = MUMAIN / "Main.exe"
BAK_EXE = ROOT / "tools" / "backup_main_exe"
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


def copy_built_exe():
    if SRC_EXE.exists():
        BAK_EXE.mkdir(parents=True, exist_ok=True)
        bak = BAK_EXE / f"Main.exe.pre-oleada4"
        if not bak.exists() and DST_EXE.exists():
            shutil.copy2(DST_EXE, bak)
        if DST_EXE.stat().st_mtime < SRC_EXE.stat().st_mtime or DST_EXE.stat().st_size != SRC_EXE.stat().st_size:
            shutil.copy2(SRC_EXE, DST_EXE)
            print(f"[EXE] Copiado nuevo Main.exe ({DST_EXE.stat().st_size:,} B)")
        else:
            print(f"[EXE] Ya actualizado ({DST_EXE.stat().st_size:,} B)")
    else:
        print(f"[WARN] No existe SRC_EXE en {SRC_EXE}, usando actual {DST_EXE}")


def wait_tcp(host: str, port: int, timeout: float = 20.0) -> bool:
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
    time.sleep(0.8)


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
        print(f"[WARN] Rect invalido {r.left},{r.top},{r.right},{r.bottom} -> capturando pantalla completa")
        img = ImageGrab.grab(all_screens=True)
    else:
        w = r.right - r.left
        h = r.bottom - r.top
        img = ImageGrab.grab(bbox=(r.left, r.top, r.left + w, r.top + h))
    img.save(out_path)
    return img.size


def click_rel(hwnd, rx: float, ry: float, clicks: int = 1):
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    rc = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    sx = int(pt.x + (rc.right - rc.left) * rx)
    sy = int(pt.y + (rc.bottom - rc.top) * ry)
    user32.SetCursorPos(sx, sy)
    time.sleep(0.12)
    for _ in range(clicks):
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        time.sleep(0.05)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
        time.sleep(0.08)


def key_tap(vk: int, delay: float = 0.06):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.04)
    user32.keybd_event(vk, 0, 2, 0)
    time.sleep(delay)


def type_text(s: str):
    for ch in s:
        vk = user32.VkKeyScanW(ord(ch)) & 0xFF
        key_tap(vk, 0.025)


def login_and_capture():
    assert wait_tcp("127.127.127.127", 44406, 15.0), "OpenMU 44406 no responde"
    kill_main()
    log_start = LOG_PATH.stat().st_size if LOG_PATH.exists() else 0

    proc = subprocess.Popen([str(DST_EXE)], cwd=str(MUMAIN))
    hwnd, title = None, ""
    for _ in range(80):
        hwnd, title = find_window_by_pid(proc.pid)
        if hwnd and title == "DRIPUS":
            break
        time.sleep(0.5)
    if not hwnd:
        kill_main()
        raise RuntimeError("Ventana Main.exe no aparecio")

    # Esperar a que termine de cargar el mapa de login (World 74)
    print(f"[WIN] hwnd={hwnd} title={title!r} -> esperando Login Scene...")
    for _ in range(60):
        if LOG_PATH.exists():
            txt = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
            if "Login Scene init success" in txt:
                break
        time.sleep(0.5)
    time.sleep(2.0)

    bring_front(hwnd)
    # Click boton Dripus y luego Dripus-1
    click_rel(hwnd, 0.50, 0.51, 1)
    time.sleep(1.2)
    click_rel(hwnd, 0.62, 0.42, 1)
    time.sleep(1.8)
    # Login test0 / test0 (el foco suele estar en password o user; probamos user->tab->pass->enter)
    click_rel(hwnd, 0.52, 0.46, 1)
    time.sleep(0.3)
    user32.keybd_event(0x11, 0, 0, 0); key_tap(0x41, 0.03); user32.keybd_event(0x11, 0, 2, 0); key_tap(0x08, 0.03)
    type_text("test0")
    key_tap(0x09)  # Tab
    user32.keybd_event(0x11, 0, 0, 0); key_tap(0x41, 0.03); user32.keybd_event(0x11, 0, 2, 0); key_tap(0x08, 0.03)
    type_text("test0")
    key_tap(0x0D)  # Enter
    time.sleep(6.0)

    p_sel = OUT / "01_seleccion_4_clases_v4.png"
    sz = capture_window(hwnd, p_sel)
    print(f"[CAP] {p_sel.name} {sz}")

    # Doble clic en test0Dk para entrar al Valle de las Quests con nuevos spawns/NPC
    click_rel(hwnd, 0.22, 0.68, 2)
    time.sleep(7.0)
    p_mun = OUT / "02_valle_poblacion_v2.png"
    sz2 = capture_window(hwnd, p_mun)
    print(f"[CAP] {p_mun.name} {sz2}")

    kill_main()
    if LOG_PATH.exists():
        raw = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
        bad = [ln for ln in raw.splitlines() if "[error]" in ln.lower() or "fatal" in ln.lower() or "tjDecompressHeader3" in ln]
        print(f"[LOG] Nuevas lineas error/fatal/tj: {len(bad)}")
        for ln in bad[:15]:
            print("  ", ln)


def main():
    copy_built_exe()
    login_and_capture()


if __name__ == "__main__":
    main()
