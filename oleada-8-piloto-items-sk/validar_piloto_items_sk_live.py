#!/usr/bin/env python3
"""Oleada 8: validación en cliente real del Piloto de Ítems Shadow Knight (125 ítems):
- Pantalla de selección de `test1` con 5 configuraciones A PIE (cero Fenrir, cero cosas pegadas):
  * test1Dk  (slot 0): Parcial +0 (solo Oathbound Armor + Oathbound Pants; cabeza, manos y botas base visibles -> prueba capas separadas).
  * test1Dw  (slot 1): Oathbound Set completo +0 + Oathbound Blade +0 + Oathbound Shield +0 (sin alas).
  * test1Elf (slot 2): Crownless King Set +11 + Crownless King Blade +11 + Crownless King Shield +11 + Dragon Wings +11.
  * test1Dl  (slot 3): Eternal Oath Set +13 + Eternal Oath Blade +13 + Eternal Oath Shield +13 + Eternal Dragon Wings +13 (brillo +13 animado).
  * skW09    (slot 4): Ruby Vanguard Set +9 + Ruby Vanguard Blade +9 + Ruby Vanguard Shield +9 (sin alas -> brillo +9 de armadura puro).
- Ingreso al mundo en Valle de las Quests con `test1Dl` (+13 Eternal Oath Set), apertura de inventario ('I') con tooltip del set/espada DRIPUS y verificación de banner superior sin menciones a Elveland/Lorencia/MU.
"""
import ctypes
from ctypes import wintypes
from pathlib import Path
import socket
import subprocess
import time
from PIL import Image, ImageDraw, ImageGrab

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


def wait_tcp(host: str, port: int, timeout: float = 25.0) -> bool:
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


def main():
    assert wait_tcp("127.127.127.127", 44406, 25.0), "OpenMU 44406 no responde"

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
    type_text("test1")
    key_tap(0x09)
    clear_field()
    type_text("test1")
    key_tap(0x0D)
    time.sleep(6.2)

    click_rel(hwnd, 0.05, 0.12, 0)
    time.sleep(0.3)
    p_sel = OUT / "01_seleccion_sk_capas_y_brillo_0_a_13.png"
    sz1 = capture_window(hwnd, p_sel)
    print(f"[CAP] {p_sel.name} {sz1}", flush=True)

    # Entrar con test1Dl (slot 3, Eternal Oath +13 + Eternal Oath Blade +13 + Shield +13 + Eternal Dragon Wings +13)
    click_rel(hwnd, 0.65, 0.68, 2)
    time.sleep(7.0)

    click_rel(hwnd, 0.05, 0.12, 0)
    time.sleep(0.3)
    p_world = OUT / "02_valle_eternal_oath_plus13_en_vivo.png"
    sz2 = capture_window(hwnd, p_world)
    print(f"[CAP] {p_world.name} {sz2}", flush=True)

    # Abrir inventario ('I' = 0x49) y posar cursor sobre el pecho equipado para mostrar tooltip DRIPUS +13
    key_tap(0x49, 0.9)
    click_rel(hwnd, 0.875, 0.245, 0)  # hover armor/helm area in right inventory panel
    time.sleep(0.6)
    p_inv = OUT / "03_inventario_eternal_oath_plus13.png"
    sz3 = capture_window(hwnd, p_inv)
    print(f"[CAP] {p_inv.name} {sz3}", flush=True)

    kill_main()

    # Armar hoja zoom de cerca de los 5 personajes en seleccion
    im = Image.open(p_sel).convert("RGB")
    w, h = im.size
    crop = im.crop((int(w * 0.12), int(h * 0.41), int(w * 0.89), int(h * 0.88)))
    zoom = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    z_out = OUT / "04_zoom_5_etapas_capas_0_9_11_13.png"
    zoom.save(z_out)
    print(f"[ZOOM] {z_out.name} {zoom.size}", flush=True)

    raw = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace") if LOG_PATH.exists() else ""
    bad = [ln for ln in raw.splitlines() if "[error]" in ln.lower() or "fatal" in ln.lower() or "tjDecompressHeader3" in ln]
    print(f"[LOG] Lineas error/fatal/tj: {len(bad)}", flush=True)
    for ln in bad[:15]:
        print("   ", ln, flush=True)


if __name__ == "__main__":
    main()
