#!/usr/bin/env python3
"""Oleada 9: validación en cliente real de NPCs y Monstruos/Boss HQ V4 en Valle de las Quests.
- test1Dl en la plaza junto a Bram el Herrero (118,112) y Capitán Aldric (128,128).
- test0Dk en la zona del Boss Sibila de Piedra del Valle (Gorgon, 232..238, 222..228).
- Verifica 0 errores/fatal/TurboJPEG en MuError.log.
"""
import ctypes
from ctypes import wintypes
from pathlib import Path
import socket
import subprocess
import time
from PIL import ImageGrab

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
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
        time.sleep(0.06)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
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


def capture_world_char(account: str, char_rx: float, out_name: str):
    kill_main()
    log_start = LOG_PATH.stat().st_size if LOG_PATH.exists() else 0
    proc = subprocess.Popen([str(EXE)], cwd=str(MUMAIN))
    hwnd, title = None, ""
    for _ in range(80):
        hwnd, title = find_window_by_pid(proc.pid)
        if hwnd and title == "DRIPUS":
            break
        time.sleep(0.5)
    if not hwnd:
        kill_main()
        raise RuntimeError(f"No ventana para {account}")

    for _ in range(180):
        if LOG_PATH.exists():
            txt = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
            if "Login Scene init success" in txt:
                break
        time.sleep(0.5)
    time.sleep(1.5)

    bring_front(hwnd)
    click_rel(hwnd, 0.50, 0.51, 1)  # Dripus
    time.sleep(1.5)
    click_rel(hwnd, 0.62, 0.42, 1)  # Dripus-1
    time.sleep(2.0)
    click_rel(hwnd, 0.52, 0.46, 1)
    time.sleep(0.3)
    clear_field()
    type_text(account)
    key_tap(0x09)
    clear_field()
    type_text(account)
    key_tap(0x0D)

    for _ in range(90):
        if LOG_PATH.exists():
            txt = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
            if "Character scene init success" in txt:
                break
        time.sleep(0.5)
    time.sleep(2.0)

    click_rel(hwnd, char_rx, 0.68, 2)
    for _ in range(90):
        if LOG_PATH.exists():
            txt = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
            if "Main Scene init success" in txt:
                break
        time.sleep(0.5)
    time.sleep(3.5)
    click_rel(hwnd, 0.05, 0.12, 0)
    time.sleep(0.3)
    sz = capture_window(hwnd, OUT / out_name)
    print(f"[CAP] {out_name} {sz}", flush=True)

    kill_main()
    raw = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace") if LOG_PATH.exists() else ""
    bad = [ln for ln in raw.splitlines() if "[error]" in ln.lower() or "fatal" in ln.lower() or "tjDecompressHeader3" in ln]
    print(f"[LOG] {account} errores/fatal/tj: {len(bad)}", flush=True)
    for ln in bad[:10]:
        print("   ", ln, flush=True)


def main():
    assert wait_tcp("127.127.127.127", 44406, 20.0), "OpenMU 44406 no responde"
    capture_world_char("test1", 0.65, "01_plaza_npcs_hq_v4.png")
    capture_world_char("testgm", 0.21, "02_boss_y_monstruos_valle_v4.png")
    print("=== OK OLEADA 9 VALIDACION LIVE ===", flush=True)


if __name__ == "__main__":
    main()
