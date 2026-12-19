#!/usr/bin/env python3
"""Capturas de cliente real Windows DRIPUS para el frente de interfaz.

No contiene credenciales: usa variables de entorno locales
DRIPUS_CAPTURE_ACCOUNT / DRIPUS_CAPTURE_PASSWORD y, opcional,
DRIPUS_CAPTURE_OUT (carpeta de salida). Respeta un solo MuMain/Main.exe.
"""
from __future__ import annotations

import ctypes
import os
import socket
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

from PIL import ImageGrab

ROOT = Path(__file__).resolve().parents[2]
MUMAIN = ROOT / "MuMain"
EXE = MUMAIN / "Main.exe"
OUT = Path(os.environ.get("DRIPUS_CAPTURE_OUT", str(Path(__file__).resolve().parent / "capturas-ui")))
LOG_PATH = Path.home() / "AppData" / "Roaming" / "MuMain" / "MuMain-8c941458" / "MuError.log"

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass


def wait_tcp(host: str, port: int, timeout: float = 15.0) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection((host, port), timeout=1.5):
                return True
        except OSError:
            time.sleep(0.5)
    return False


def main_running() -> bool:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Main.exe", "/NH"], capture_output=True, text=True, errors="ignore")
    return "Main.exe" in out.stdout


def kill_main() -> None:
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


def bring_front(hwnd) -> None:
    user32.ShowWindow(hwnd, 9)
    user32.keybd_event(0x12, 0, 0, 0)
    user32.SetForegroundWindow(hwnd)
    user32.BringWindowToTop(hwnd)
    user32.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.35)


def capture(hwnd, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    bring_front(hwnd)
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    if r.right <= r.left or r.bottom <= r.top or r.left < -10000:
        img = ImageGrab.grab(all_screens=True)
    else:
        img = ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom))
    path = OUT / name
    img.save(path)
    print(f"[CAP] {name} {img.size}", flush=True)
    return path


def click_rel(hwnd, rx: float, ry: float, clicks: int = 1) -> None:
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    rc = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    sx = int(pt.x + (rc.right - rc.left) * rx)
    sy = int(pt.y + (rc.bottom - rc.top) * ry)
    user32.SetCursorPos(sx, sy)
    time.sleep(0.15)
    for _ in range(clicks):
        user32.mouse_event(0x0002, 0, 0, 0, 0)
        time.sleep(0.05)
        user32.mouse_event(0x0004, 0, 0, 0, 0)
        time.sleep(0.09)


def move_cursor_away(hwnd) -> None:
    click_rel(hwnd, 0.05, 0.12, 0)


def key_tap(vk: int, delay: float = 0.07) -> None:
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.04)
    user32.keybd_event(vk, 0, 2, 0)
    time.sleep(delay)


def clear_field() -> None:
    user32.keybd_event(0x11, 0, 0, 0)
    key_tap(0x41, 0.03)
    user32.keybd_event(0x11, 0, 2, 0)
    key_tap(0x08, 0.03)


def type_text(text: str) -> None:
    for ch in text:
        vk = user32.VkKeyScanW(ord(ch)) & 0xFF
        key_tap(vk, 0.025)


def snap(hwnd, name: str, wait: float = 1.1) -> None:
    time.sleep(wait)
    move_cursor_away(hwnd)
    capture(hwnd, name)


def main() -> int:
    account = os.environ.get("DRIPUS_CAPTURE_ACCOUNT")
    password = os.environ.get("DRIPUS_CAPTURE_PASSWORD")
    if not account or not password:
        print("ERROR: define DRIPUS_CAPTURE_ACCOUNT y DRIPUS_CAPTURE_PASSWORD (variables de entorno locales).", file=sys.stderr)
        return 2
    if not EXE.is_file():
        print(f"ERROR: falta {EXE}", file=sys.stderr)
        return 2
    if not wait_tcp("127.127.127.127", 44406, 15.0):
        print("ERROR: OpenMU 44406 no responde", file=sys.stderr)
        return 1
    if main_running():
        print("ERROR: ya hay un Main.exe abierto; se respeta el cliente unico y no se lanza otro.", file=sys.stderr)
        return 1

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
        print("ERROR: no aparecio la ventana DRIPUS", file=sys.stderr)
        return 1
    for _ in range(70):
        if LOG_PATH.exists():
            txt = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace")
            if "Login Scene init success" in txt:
                break
        time.sleep(0.5)
    time.sleep(1.8)
    bring_front(hwnd)
    capture(hwnd, "01-login-espera.png")

    click_rel(hwnd, 0.50, 0.51, 1)
    snap(hwnd, "02-lista-servidor.png", 1.2)

    click_rel(hwnd, 0.62, 0.42, 1)
    time.sleep(1.8)
    move_cursor_away(hwnd)
    capture(hwnd, "03-login-formulario.png")

    click_rel(hwnd, 0.52, 0.46, 1)
    time.sleep(0.25)
    clear_field()
    type_text(account)
    key_tap(0x09)
    clear_field()
    type_text(password)
    key_tap(0x0D)
    time.sleep(6.5)
    move_cursor_away(hwnd)
    capture(hwnd, "04-seleccion-personaje.png")

    click_rel(hwnd, 0.22, 0.68, 2)
    time.sleep(8.0)
    move_cursor_away(hwnd)
    capture(hwnd, "05-mundo-hud.png")

    # El mockup pide stats a la IZQUIERDA e inventario a la DERECHA. El
    # workspace acopla la ventana nueva en el borde derecho y desplaza la
    # anterior a la izquierda: primero stats (C) y luego inventario (I).
    key_tap(0x43, 0.05)  # C: stats
    snap(hwnd, "07-stats.png", 1.6)
    key_tap(0x49, 0.05)  # I: inventario (queda a la derecha de stats)
    snap(hwnd, "06-stats-e-inventario.png", 1.9)
    key_tap(0x43, 0.05)  # cerrar stats -> inventario solo a la derecha
    snap(hwnd, "06b-inventario-solo.png", 1.8)
    key_tap(0x49, 0.05)  # cerrar inventario
    snap(hwnd, "06c-mundo-sin-ventanas.png", 1.2)

    key_tap(0x4D, 0.05)  # M: viaje
    snap(hwnd, "08-ventana-viaje.png", 1.3)
    key_tap(0x4D, 0.05)
    time.sleep(0.5)

    key_tap(0x09, 0.05)  # Tab: mapa
    snap(hwnd, "09-mapa-tab.png", 1.3)
    key_tap(0x09, 0.05)
    time.sleep(0.5)

    key_tap(0x0D, 0.05)  # Enter: chat
    snap(hwnd, "10-chat-abierto.png", 0.8)
    key_tap(0x1B, 0.1)
    time.sleep(0.4)

    # Menu de sistema: boton MENU de la botonera superior derecha.
    click_rel(hwnd, 0.955, 0.03, 1)
    snap(hwnd, "11-menu-sistema.png", 1.2)
    key_tap(0x1B, 0.1)
    time.sleep(0.4)

    kill_main()
    raw = LOG_PATH.read_bytes()[log_start:].decode("utf-8", errors="replace") if LOG_PATH.exists() else ""
    bad = [ln for ln in raw.splitlines() if any(k in ln.lower() for k in ("[error]", "fatal", "tjdecompressheader3", "syntax-error", "unknown property", "could not parse"))]
    print(f"[LOG] errores/fatal/tj/sintaxis: {len(bad)}", flush=True)
    for ln in bad[:25]:
        print("   ", ln, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
