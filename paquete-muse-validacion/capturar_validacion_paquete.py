#!/usr/bin/env python3
"""Captura validación real del paquete Muse en el nuevo Main.exe DRIPUS (1600x900 Enhanced).

Captura ventana COMPLETA (con barra de título Win32 via GetWindowRect):
  - out/01_login_dripus.png (server list sobre fondo catedral DRIPUS)
  - out/01b_login_modal.png (ventana Cuenta/Clave DRIPUS)
  - out/02_seleccion_sk_hq_v3.png (selección de personaje)
  - out/03_mundo_valle_plaza_nocturna.png (Valle de las Quests plaza nocturna + minimapa circular)
  - out/04_inventario_oro.png (inventario abierto: verificar Oro en vez de ZEN)
  - out/05_ventana_m_8_mapas.png (ventana M: solo 8 mapas Dripus)
  - out/06_minimapa_tab.png (minimapa Tab)
"""
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import re
import subprocess
import time
from PIL import ImageGrab

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
EXE = MUMAIN / "Main.exe"
OUT_DIR = Path(__file__).resolve().parent / "out"
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_CANDIDATES = [
    Path.home() / "AppData/Roaming/MuMain/MuMain-8c941458/MuError.log",
    Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/MuError.log",
]

user32 = ctypes.windll.user32
user32.SetProcessDPIAware()


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


def latest_log_path() -> Path:
    existing = [p for p in LOG_CANDIDATES if p.exists()]
    return max(existing, key=lambda p: p.stat().st_mtime) if existing else LOG_CANDIDATES[0]


def read_log_since(offset: int) -> tuple[str, int]:
    p = latest_log_path()
    if not p.exists():
        return "", offset
    sz = p.stat().st_size
    if sz < offset:
        offset = 0
    if sz == offset:
        return "", offset
    return p.read_bytes()[offset:].decode("utf-8", errors="ignore"), sz


def wait_log_token(token: str, start_off: int, timeout_s: int = 60) -> bool:
    t0 = time.time()
    off = start_off
    acc = ""
    while time.time() - t0 < timeout_s:
        chunk, off = read_log_since(off)
        if chunk:
            acc += chunk
            if token in acc:
                return True
        time.sleep(0.5)
    return False


def find_main_window(pid: int):
    found = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def enum_cb(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        wpid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid:
            r = RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(r))
            if r.right - r.left >= 400 and r.bottom - r.top >= 300:
                buf = ctypes.create_unicode_buffer(256)
                user32.GetWindowTextW(hwnd, buf, 256)
                found.append((hwnd, (r.left, r.top, r.right, r.bottom), buf.value))
        return True

    user32.EnumWindows(enum_cb, 0)
    return found[0] if found else None


def client_rect_screen(hwnd):
    r = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    pt_tl = wintypes.POINT(0, 0)
    pt_br = wintypes.POINT(r.right, r.bottom)
    user32.ClientToScreen(hwnd, ctypes.byref(pt_tl))
    user32.ClientToScreen(hwnd, ctypes.byref(pt_br))
    return (pt_tl.x, pt_tl.y, pt_br.x, pt_br.y)


def click_rel(hwnd, rx: float, ry: float, btn="left"):
    user32.SetForegroundWindow(hwnd)
    cx0, cy0, cx1, cy1 = client_rect_screen(hwnd)
    x = int(cx0 + (cx1 - cx0) * rx)
    y = int(cy0 + (cy1 - cy0) * ry)
    user32.SetCursorPos(x, y)
    time.sleep(0.25)
    down, up = (0x0002, 0x0004) if btn == "left" else (0x0008, 0x0010)
    user32.mouse_event(down, 0, 0, 0, 0)
    time.sleep(0.12)
    user32.mouse_event(up, 0, 0, 0, 0)
    print(f"  CLICK ({rx:.3f}, {ry:.3f}) -> screen ({x}, {y}) client=({cx0},{cy0},{cx1},{cy1})", flush=True)


def press_vk(vk: int, hold: float = 0.08):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(hold)
    user32.keybd_event(vk, 0, 2, 0)


def type_text(s: str):
    for ch in s:
        vk = user32.VkKeyScanW(ord(ch)) & 0xFF
        press_vk(vk, 0.04)
        time.sleep(0.04)


def scroll_zoom(hwnd, notches: int = 8):
    cx0, cy0, cx1, cy1 = client_rect_screen(hwnd)
    user32.SetCursorPos((cx0 + cx1) // 2, (cy0 + cy1) // 2)
    time.sleep(0.15)
    for _ in range(abs(notches)):
        user32.mouse_event(0x0800, 0, 0, 120 if notches > 0 else -120, 0)
        time.sleep(0.08)


def ensure_configs():
    for cfg in [
        MUMAIN / "config.ini",
        Path.home() / "AppData/Roaming/MuMain/MuMain-8c941458/config.ini",
        Path.home() / "AppData/Roaming/MuMain/MuMain-94271f78/config.ini",
    ]:
        if not cfg.exists():
            continue
        txt = cfg.read_text(encoding="utf-8", errors="ignore")
        for k, v in [
            ("Width", "1600"),
            ("Height", "900"),
            ("UseS6PlayerModels", "0"),
            ("Look", "Enhanced"),
            ("Anisotropy", "16"),
            ("Antialiasing", "8"),
            ("EdgeSmoothing", "1"),
            ("RenderScale", "100"),
            ("Sharpness", "0"),
            ("EnhancedLighting", "1"),
            ("DynamicLights", "1"),
            ("LightMood", "1"),
            ("PostProcessing", "1"),
            ("Bloom", "1"),
            ("AmbientOcclusion", "1"),
            ("Language", "Spn"),
            ("Locale", "es"),
            ("RmlTheme", "dripus"),
            ("ServerIP", "127.127.127.127"),
            ("ServerPort", "44406"),
        ]:
            if re.search(rf"^{k}=.*$", txt, flags=re.M):
                txt = re.sub(rf"^{k}=.*$", f"{k}={v}", txt, flags=re.M)
        cfg.write_text(txt, encoding="utf-8")


def reset_test0dk_pos():
    sql = """
    UPDATE data."Character"
    SET "PositionX" = 134, "PositionY" = 127,
        "CurrentMapId" = (SELECT "Id" FROM config."GameMapDefinition" WHERE "Number" = 0 LIMIT 1)
    WHERE "Name" = 'test0Dk';
    """
    subprocess.run(
        ["docker", "exec", "-i", "dripus-db", "psql", "-U", "postgres", "-d", "openmu"],
        input=sql.encode("utf-8"),
        capture_output=True,
        check=False,
    )


def kill_existing():
    subprocess.run(["taskkill", "/F", "/IM", "Main.exe"], capture_output=True, check=False)
    time.sleep(1.0)


def grab_full(hwnd, out_path: Path):
    if not user32.IsWindow(hwnd):
        print(f"WARN: ventana cerrada antes de {out_path.name}", flush=True)
        return False
    user32.ShowWindow(hwnd, 9)
    user32.BringWindowToTop(hwnd)
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.4)
    r = RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    if (r.right - r.left) < 200 or (r.bottom - r.top) < 200:
        print(f"WARN: bbox vacío {out_path.name}", flush=True)
        return False
    bbox = (max(0, r.left), max(0, r.top), r.right, r.bottom)
    buf = ctypes.create_unicode_buffer(256)
    user32.GetWindowTextW(hwnd, buf, 256)
    ImageGrab.grab(bbox=bbox).save(out_path)
    print(f"CAPTURED {out_path.name} bbox={bbox} title='{buf.value}'", flush=True)
    return True


def main():
    ensure_configs()
    reset_test0dk_pos()
    kill_existing()

    log_p = latest_log_path()
    start_off = log_p.stat().st_size if log_p.exists() else 0
    proc = subprocess.Popen([str(EXE)], cwd=str(MUMAIN), env=os.environ.copy())
    try:
        info = None
        for _ in range(40):
            time.sleep(1.0)
            info = find_main_window(proc.pid)
            if info:
                break
        if not info:
            raise RuntimeError("No apareció ventana Main.exe")
        hwnd, bbox, title = info
        print(f"Ventana: hwnd={hwnd} bbox={bbox} title='{title}'", flush=True)

        if not wait_log_token("Success Receive Server List", start_off, timeout_s=60):
            raise RuntimeError("No se recibió server list")
        print("Server list OK -> esperando fade-in de UI (3.5s)...", flush=True)
        time.sleep(3.5)

        # 1) Login server list screen
        grab_full(hwnd, OUT_DIR / "01_login_dripus.png")

        # Clic exacto en grupo Dripus -> canal Dripus-1 (con espera de paquete ReceiveServerConnect)
        off_conn = latest_log_path().stat().st_size
        click_rel(hwnd, 0.40, 0.515)
        time.sleep(1.5)
        click_rel(hwnd, 0.61, 0.415)
        if not wait_log_token("[ReceiveServerConnect]", off_conn, timeout_s=10):
            print("  Retry click Dripus-1 at (0.61, 0.42)...", flush=True)
            click_rel(hwnd, 0.61, 0.42)
            wait_log_token("[ReceiveServerConnect]", off_conn, timeout_s=10)
        time.sleep(2.5)
        grab_full(hwnd, OUT_DIR / "01b_login_modal.png")

        # Escribir test0 / test0 en Cuenta (0.50, 0.600) y Clave (0.50, 0.648), luego ENTRAR (0.468, 0.778)
        off_login = latest_log_path().stat().st_size
        click_rel(hwnd, 0.50, 0.600)
        time.sleep(0.4)
        type_text("test0")
        time.sleep(0.3)
        click_rel(hwnd, 0.50, 0.648)
        time.sleep(0.4)
        type_text("test0")
        time.sleep(0.35)
        click_rel(hwnd, 0.468, 0.778)
        time.sleep(1.5)
        press_vk(0x0D)
        ok_cs = wait_log_token("Character scene init success.", off_login, timeout_s=45)
        print(f"Character scene ready: {ok_cs}", flush=True)
        time.sleep(3.5)

        # 2) Character select
        grab_full(hwnd, OUT_DIR / "02_seleccion_sk_hq_v3.png")

        # Seleccionar primer slot (test0Dk) y entrar (botón Conectar + Enter)
        off_world = latest_log_path().stat().st_size
        click_rel(hwnd, 0.22, 0.65)
        time.sleep(1.2)
        click_rel(hwnd, 0.87, 0.91)
        time.sleep(0.5)
        press_vk(0x0D)
        ok_w1 = wait_log_token("World 1 loaded", off_world, timeout_s=45)
        print(f"World 1 loaded: {ok_w1}", flush=True)
        time.sleep(3.5)

        if proc.poll() is not None:
            print(f"WARN: Main.exe salió después de Enter con rc={proc.returncode}", flush=True)
            return

        # 3) Mundo Valle de las Quests plaza nocturna + zoom (NO pulsar Enter para no abrir chat)
        click_rel(hwnd, 0.58, 0.50)
        time.sleep(1.8)
        scroll_zoom(hwnd, 8)
        time.sleep(0.8)
        grab_full(hwnd, OUT_DIR / "03_mundo_valle_plaza_nocturna.png")

        # 4) Inventario: clic directo en botón INV arriba-derecha (0.842, 0.068)
        click_rel(hwnd, 0.842, 0.068)
        time.sleep(1.2)
        grab_full(hwnd, OUT_DIR / "04_inventario_oro.png")
        click_rel(hwnd, 0.842, 0.068)
        time.sleep(0.8)

        # 5) Ventana M (8 mapas) - pulsar Escape primero para garantizar sin chat
        press_vk(0x1B)
        time.sleep(0.4)
        press_vk(0x4D)
        time.sleep(1.2)
        grab_full(hwnd, OUT_DIR / "05_ventana_m_8_mapas.png")
        press_vk(0x4D)
        time.sleep(0.7)

        # 6) Minimapa Tab
        press_vk(0x09)
        time.sleep(1.0)
        grab_full(hwnd, OUT_DIR / "06_minimapa_tab.png")
        press_vk(0x09)
        print("OK capturas Wave 1 terminadas.", flush=True)
    finally:
        time.sleep(0.8)
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    main()
