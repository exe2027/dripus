#!/usr/bin/env python3
"""
DRIPUS — Grabación real de cliente MuMain (1280x720) con FFmpeg gdigrab:
  entrar (login DRIPUS) -> seleccionar servidor Dripus -> ingresar cuenta de prueba ->
  seleccionar personaje Shadow Knight -> entrar al mundo -> caminar visiblemente.
Luego extrae fotogramas clave para validación obligatoria imagen por imagen.

Regla de seguridad:
  NO imprime ni registra contraseñas en consola ni logs.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from PIL import ImageGrab

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "out"
FRAMES_DIR = OUT_DIR / "frames_validacion"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR.mkdir(parents=True, exist_ok=True)

VIDEO_PATH = OUT_DIR / "video_piloto_shadow_knight_cliente.mp4"
FFMPEG_EXE = _find_ffmpeg = None

def get_ffmpeg() -> str:
    import shutil
    ff = shutil.which("ffmpeg")
    if ff:
        return ff
    # Winget Gyan.FFmpeg ruta típica cuando la sesión no recargó PATH
    local = Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    for p in local.rglob("ffmpeg.exe"):
        return str(p)
    raise FileNotFoundError("ffmpeg.exe no encontrado en PATH ni WinGet")


user32 = ctypes.windll.user32
user32.SetProcessDPIAware()

MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_ABSOLUTE = 0x8000
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004


def click_client(bbox, fx: float, fy: float, double: bool = False):
    x = int(bbox[0] + (bbox[2] - bbox[0]) * fx)
    y = int(bbox[1] + (bbox[3] - bbox[1]) * fy)
    user32.SetCursorPos(x, y)
    time.sleep(0.18)
    clicks = 2 if double else 1
    for _ in range(clicks):
        user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(0.08)
        user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        if double:
            time.sleep(0.12)


def press_vk(vk: int, hold: float = 0.06):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(hold)
    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
    time.sleep(0.08)


def type_text_unicode(text: str):
    """Escribe caracteres usando VkKeyScanW + keybd_event para máxima compatibilidad con SDL3/RmlUi."""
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


def get_test_credentials(account_name: str = "test0") -> tuple[str, str]:
    """Lee credenciales locales de prueba desde variable de entorno o AccountInitializerBase sin loguearlas."""
    env_pw = os.environ.get("DRIPUS_TEST_PW")
    if env_pw:
        return account_name, env_pw
    # En OpenMU las cuentas de prueba test0..test9 usan la contraseña igual al loginName por plantilla
    init_file = ROOT / "OpenMU/src/Persistence/Initialization/VersionSeasonSix/TestAccounts/AccountInitializerBase.cs"
    if init_file.exists():
        txt = init_file.read_text(encoding="utf-8", errors="ignore")
        if "PasswordHash" in txt and "this.AccountName" in txt:
            return account_name, account_name
    return account_name, account_name


def find_main_window(pid: int):
    found = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cb(hwnd, lp):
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


def main():
    ffmpeg = get_ffmpeg()
    print(f"[VIDEO] Usando ffmpeg: {ffmpeg}", flush=True)
    account, secret = get_test_credentials("test0")

    exe = str((ROOT / "MuMain" / "Main.exe").resolve())
    cwd = str((ROOT / "MuMain").resolve())
    env = os.environ.copy()
    env["MU_DATA_OVERLAY"] = str((ROOT / "piloto-shadow-knight" / "overlay_mu").resolve())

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
            raise RuntimeError("No apareció la ventana de Main.exe")

        # Esperar a que termine la carga inicial (~75s en MuMain Release mirando MuError.log NUEVO)
        log_path = Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/MuError.log"
        start_sz = log_path.stat().st_size if log_path.exists() else 0
        print(f"[VIDEO] Esperando 'Success Receive Server List' tras byte {start_sz}...", flush=True)
        time.sleep(15.0)
        ready = False
        for sec in range(130):
            time.sleep(1.0)
            if proc.poll() is not None:
                raise RuntimeError(f"Main.exe cerró prematuramente: code={proc.returncode}")
            if log_path.exists():
                cur_sz = log_path.stat().st_size
                if cur_sz < start_sz:
                    # MuMain truncó el log al iniciar
                    start_sz = 0
                if cur_sz > start_sz:
                    data = log_path.read_bytes()[start_sz:].decode("utf-8", errors="ignore")
                    if "Success Receive Server List" in data:
                        ready = True
                        print(f"[VIDEO] Login 3D listo en t={sec+15}s", flush=True)
                        break
        if not ready:
            print("[WARN] Timeout esperando log de login; iniciando captura igual.", flush=True)

        time.sleep(2.5)
        w = find_main_window(proc.pid)
        if w:
            hwnd, bbox = w
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.8)

        cw, ch = bbox[2] - bbox[0], bbox[3] - bbox[1]
        print(f"[VIDEO] Grabando {cw}x{ch} en ({bbox[0]},{bbox[1]}) -> {VIDEO_PATH.name}", flush=True)

        # Iniciar FFmpeg gdigrab sobre el rectángulo exacto de la ventana cliente
        ff_cmd = [
            ffmpeg, "-y",
            "-f", "gdigrab",
            "-framerate", "20",
            "-offset_x", str(bbox[0]),
            "-offset_y", str(bbox[1]),
            "-video_size", f"{cw}x{ch}",
            "-i", "desktop",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "24",
            "-pix_fmt", "yuv420p",
            str(VIDEO_PATH),
        ]
        ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # FASE 1: Pantalla Login con logo DRIPUS
        time.sleep(2.5)
        ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / "01_login_dripus.png")

        # Clic en botón de grupo servidor "Dripus" (0.388, 0.500 verificado en 02_servidores.png)
        click_client(bbox, 0.388, 0.500)
        time.sleep(1.5)
        ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / "02_servidores.png")

        # Clic en canal "Dripus-1 (no PvP Oro)" (0.55, 0.445 verificado en 03_dialogo_login.png)
        click_client(bbox, 0.55, 0.445)
        time.sleep(2.0)
        ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / "03_dialogo_login.png")

        # Clic directo en campo Cuenta (0.46, 0.492 verificado en 04_seleccion_personaje.png)
        click_client(bbox, 0.46, 0.492)
        time.sleep(0.4)
        type_text_unicode(account)
        time.sleep(0.3)
        # Clic directo en campo Contraseña (0.46, 0.540 verificado en 04_seleccion_personaje.png)
        click_client(bbox, 0.46, 0.540)
        time.sleep(0.3)
        type_text_unicode(secret)
        time.sleep(0.3)
        # Clic en botón OK / DE ACUERDO (0.435, 0.692) + Enter
        click_client(bbox, 0.435, 0.692)
        time.sleep(7.0)
        ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / "04_seleccion_personaje.png")

        # FASE 2: Selección de personaje -> seleccionar test0Dk (Shadow Knight, slot izquierdo ~0.22, 0.65)
        click_client(bbox, 0.22, 0.65)
        time.sleep(1.0)
        ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / "04b_test0Dk_seleccionado.png")
        click_client(bbox, 0.87, 0.91)
        time.sleep(0.5)
        press_vk(0x0D)
        time.sleep(9.0)
        ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / "05_mundo_inicio.png")

        # FASE 3: Caminar visiblemente por la plaza abierta de Valle de las Quests (134, 127)
        walk_points = [
            (0.66, 0.46),
            (0.56, 0.66),
            (0.34, 0.56),
            (0.40, 0.36),
            (0.64, 0.48),
        ]
        for idx, (fx, fy) in enumerate(walk_points, 1):
            click_client(bbox, fx, fy)
            time.sleep(2.6)
            if idx in (1, 3, 5):
                ImageGrab.grab(bbox=bbox).save(FRAMES_DIR / f"{5+idx:02d}_caminando_{idx}.png")

        time.sleep(1.5)
        print("[VIDEO] Grabación finalizada. Deteniendo FFmpeg...", flush=True)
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

    if VIDEO_PATH.exists():
        mb = VIDEO_PATH.stat().st_size / (1024 * 1024)
        print(f"[OK] Video guardado: {VIDEO_PATH} ({mb:.2f} MB)", flush=True)
        # Extraer metadata básica
        frames = sorted(FRAMES_DIR.glob("*.png"))
        print(f"[OK] Fotogramas clave guardados: {len(frames)}", flush=True)
    else:
        print("[ERR] No se generó el archivo de video.", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
