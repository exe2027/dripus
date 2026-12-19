#!/usr/bin/env python3
"""Wave 5 completion & live verification:
1) Back up & replace MuMain/Data/Interface/LSBg01..04.OZJ with 800x600 DRIPUS loading splash.
2) Back up & sync Buffs.json and MasterSkills.json from tools/MuMain-src/src/bin/Data/ to clear
   defenseRatePvmIncrease errors.
3) Inspect themes/dripus/loading.rcss vs loading.rml (read-only check; never break LSBg paths).
4) Launch current MuMain/Main.exe, capture 01_carga_dripus.png, 02_login_dripus.png, and
   03_seleccion_test0_sk_v4.png (test0/test0), close cleanly, and verify new MuError.log lines.
"""
import ctypes
from ctypes import wintypes
import io
import json
from pathlib import Path
import shutil
import socket
import subprocess
import time
from PIL import Image, ImageDraw, ImageGrab
import numpy as np

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
DATA = MUMAIN / "Data"
SRC_DATA = ROOT / "tools" / "MuMain-src" / "src" / "bin" / "Data"
BAK = ROOT / "tools" / "backup_chrome"
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(parents=True, exist_ok=True)

BG_LOGIN = ROOT / "paquete-muse" / "cliente-overlay" / "tema-interfaz-dripus" / "art" / "bg-login.png"
IDENT_LOGO = ROOT / "mockups" / "identidad" / "logo-dripus.png"
LOG_PATH = Path.home() / "AppData" / "Roaming" / "MuMain" / "MuMain-8c941458" / "MuError.log"

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        user32.SetProcessDPIAware()
    except Exception:
        pass


def backup_once(p: Path):
    rel = p.relative_to(DATA)
    dst = BAK / rel
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)


def decode_ozj(p: Path) -> Image.Image:
    raw = p.read_bytes()
    return Image.open(io.BytesIO(raw[24:])).convert("RGB")


def encode_ozj(img: Image.Image, quality: int = 92) -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality, subsampling=0)
    jpg = buf.getvalue()
    return jpg[:24] + jpg


def build_lsbg_800x600() -> Image.Image:
    W, H = 800, 600
    if BG_LOGIN.exists():
        bg = Image.open(BG_LOGIN).convert("RGB")
        # Cover-fit 800x600 cleanly without stretching
        scale = max(W / bg.width, H / bg.height)
        nw, nh = int(round(bg.width * scale)), int(round(bg.height * scale))
        bg = bg.resize((nw, nh), Image.LANCZOS)
        left = (nw - W) // 2
        top = (nh - H) // 2
        bg = bg.crop((left, top, left + W, top + H))
    else:
        arr = np.zeros((H, W, 3), dtype=np.uint8)
        yy = np.linspace(0, 1, H)[:, None]
        xx = np.linspace(-1, 1, W)[None, :]
        glow = np.exp(-(xx ** 2 + (yy - 0.42) ** 2) * 3.0)
        arr[..., 0] = np.clip(12 + glow * 44, 0, 255)
        arr[..., 1] = np.clip(14 + glow * 24, 0, 255)
        arr[..., 2] = np.clip(24 + glow * 34, 0, 255)
        bg = Image.fromarray(arr)

    arr = np.asarray(bg, dtype=np.float32)
    yy = np.linspace(-1, 1, H)[:, None]
    xx = np.linspace(-1, 1, W)[None, :]
    vig = np.clip(1.0 - 0.42 * (xx ** 2 + yy ** 2), 0.32, 1.0)[..., None]
    arr = np.clip(arr * vig * 0.88, 0, 255).astype(np.uint8)

    # Darken bottom bar region (y >= 505) smoothly for loading progress bar legibility
    fade = np.ones((H, 1, 1), dtype=np.float32)
    for y in range(470, H):
        t = min(1.0, (y - 470) / 55.0)
        fade[y, 0, 0] = 1.0 - 0.68 * t
    arr = np.clip(arr * fade, 0, 255).astype(np.uint8)

    canvas = Image.fromarray(arr).convert("RGBA")

    # Subtle obsidian/gold inner gothic frame above the bottom bar
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rectangle([14, 14, W - 15, 506], outline=(196, 158, 78, 170), width=2)
    d.rectangle([20, 20, W - 21, 500], outline=(120, 92, 46, 110), width=1)
    # Corner accents
    for cx, cy in [(14, 14), (W - 15, 14), (14, 506), (W - 15, 506)]:
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(212, 172, 86, 220))
    # Subtle horizontal gold rule separating splash from progress bar strip
    d.line([(0, 512), (W, 512)], fill=(182, 142, 68, 180), width=2)
    canvas.alpha_composite(ov)

    # Center DRIPUS logo well above y=512
    if IDENT_LOGO.exists():
        logo = Image.open(IDENT_LOGO).convert("RGBA")
        # Soft dark aura behind logo for strong contrast
        scale = min((W * 0.56) / logo.width, 230 / logo.height)
        nw, nh = int(round(logo.width * scale)), int(round(logo.height * scale))
        l2 = logo.resize((nw, nh), Image.LANCZOS)
        lx = (W - nw) // 2
        ly = 138
        canvas.alpha_composite(l2, (lx, ly))

    return canvas.convert("RGB")


def replace_lsbg_tiles():
    print("\n=== [1/4] Reemplazando LSBg01..04.OZJ (loading.rml) ===")
    canvas = build_lsbg_800x600()
    specs = [
        ("LSBg01.OZJ", (0, 0, 400, 512)),
        ("LSBg02.OZJ", (400, 0, 800, 512)),
        ("LSBg03.OZJ", (0, 512, 400, 600)),
        ("LSBg04.OZJ", (400, 512, 800, 600)),
    ]
    decoded_quads = {}
    for fn, box in specs:
        p = DATA / "Interface" / fn
        backup_once(p)
        orig_bak = BAK / "Interface" / fn
        orig_im = decode_ozj(orig_bak)
        ow, oh = orig_im.size
        crop = canvas.crop(box)
        tile = Image.new("RGB", (ow, oh), (10, 11, 16))
        tile.paste(crop, (0, 0))
        # Clamp edges slightly if padded to avoid bilinear seam bleed
        cw, ch = crop.size
        if ow > cw:
            edge = crop.crop((cw - 1, 0, cw, ch)).resize((min(4, ow - cw), ch))
            tile.paste(edge, (cw, 0))
        if oh > ch:
            edge = tile.crop((0, ch - 1, ow, ch)).resize((ow, min(4, oh - ch)))
            tile.paste(edge, (0, ch))
        raw = encode_ozj(tile, quality=92)
        p.write_bytes(raw)
        # Round-trip verify
        check = decode_ozj(p)
        assert check.size == (ow, oh), f"{fn} size mismatch {check.size} vs {(ow, oh)}"
        decoded_quads[fn] = check.crop((0, 0, cw, ch))
        print(f"  OK {fn}: orig={ow}x{oh}, rect_crop={cw}x{ch}, bytes={len(raw):,}")

    # Assemble 800x600 preview from decoded OZJ files
    preview = Image.new("RGB", (800, 600))
    preview.paste(decoded_quads["LSBg01.OZJ"], (0, 0))
    preview.paste(decoded_quads["LSBg02.OZJ"], (400, 0))
    preview.paste(decoded_quads["LSBg03.OZJ"], (0, 512))
    preview.paste(decoded_quads["LSBg04.OZJ"], (400, 512))
    out_prev = OUT / "preview_lsbg_800x600.png"
    preview.save(out_prev)
    print(f"  Preview guardado: {out_prev}")


def sync_schema_jsons():
    print("\n=== [2/4] Sincronizando Buffs.json y MasterSkills.json ===")
    for rel in ("Buffs/Buffs.json", "Skills/MasterSkills.json"):
        src = SRC_DATA / rel
        dst = DATA / rel
        if not src.exists():
            print(f"  SKIP (falta src): {src}")
            continue
        backup_once(dst)
        old_size = dst.stat().st_size if dst.exists() else 0
        shutil.copy2(src, dst)
        new_size = dst.stat().st_size
        # Sanity check JSON parse & defenseRatePvmIncrease absent
        txt = dst.read_text(encoding="utf-8-sig")
        json.loads(txt)
        hits = txt.count("defenseRatePvmIncrease")
        print(f"  OK {rel}: {old_size:,} -> {new_size:,} B | defenseRatePvmIncrease={hits}")

    # Read-only check of themes/dripus/loading.rcss vs loading.rml
    lr_theme = DATA / "Interface" / "RmlUi" / "themes" / "dripus" / "loading.rcss"
    print(f"\n  [check] themes/dripus/loading.rcss exists={lr_theme.exists()} size={lr_theme.stat().st_size if lr_theme.exists() else 0}")
    if lr_theme.exists():
        print("  ", repr(lr_theme.read_text(encoding="utf-8-sig", errors="replace")[:240]))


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
    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
    # Alt-key nudge lets SetForegroundWindow succeed reliably from background shells
    user32.keybd_event(0x12, 0, 0, 0)
    user32.SetForegroundWindow(hwnd)
    user32.BringWindowToTop(hwnd)
    user32.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.35)


def get_client_screen_rect(hwnd):
    pt = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(pt))
    rc = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    return pt.x, pt.y, rc.right - rc.left, rc.bottom - rc.top


def capture_window(hwnd, out_path: Path, full_window: bool = True):
    bring_front(hwnd)
    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    bbox = (r.left, r.top, r.right, r.bottom)
    if not full_window:
        cx, cy, cw, ch = get_client_screen_rect(hwnd)
        bbox = (cx, cy, cx + cw, cy + ch)
    img = ImageGrab.grab(bbox=bbox, all_screens=True)
    img.save(out_path)
    return img.size


def click_rel(hwnd, rx: float, ry: float, clicks: int = 1):
    cx, cy, cw, ch = get_client_screen_rect(hwnd)
    sx, sy = int(cx + cw * rx), int(cy + ch * ry)
    user32.SetCursorPos(sx, sy)
    time.sleep(0.12)
    for _ in range(clicks):
        user32.mouse_event(0x0002, 0, 0, 0, 0)  # LEFTDOWN
        time.sleep(0.05)
        user32.mouse_event(0x0004, 0, 0, 0, 0)  # LEFTUP
        time.sleep(0.08)


def type_text(s: str):
    for ch in s:
        vk = user32.VkKeyScanW(ord(ch)) & 0xFF
        shift = bool((user32.VkKeyScanW(ord(ch)) >> 8) & 1)
        if shift:
            user32.keybd_event(0x10, 0, 0, 0)
        user32.keybd_event(vk, 0, 0, 0)
        time.sleep(0.025)
        user32.keybd_event(vk, 0, 2, 0)
        if shift:
            user32.keybd_event(0x10, 0, 2, 0)
        time.sleep(0.025)


def clear_field():
    user32.keybd_event(0x11, 0, 0, 0)  # CTRL
    user32.keybd_event(0x41, 0, 0, 0)  # A
    time.sleep(0.03)
    user32.keybd_event(0x41, 0, 2, 0)
    user32.keybd_event(0x11, 0, 2, 0)
    time.sleep(0.03)
    user32.keybd_event(0x08, 0, 0, 0)  # BACKSPACE
    time.sleep(0.03)
    user32.keybd_event(0x08, 0, 2, 0)
    time.sleep(0.05)


def read_new_log(start_line: int) -> list[str]:
    if not LOG_PATH.exists():
        return []
    lines = LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines()
    return lines[start_line:]


def wait_log_token(start_line: int, token: str, timeout: float = 40.0) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout:
        for l in read_new_log(start_line):
            if token in l:
                return True
        time.sleep(0.35)
    return False


def live_test():
    print("\n=== [3/4] Prueba en cliente real (MuMain/Main.exe) ===")
    if not wait_tcp("127.127.127.127", 44406, timeout=15.0):
        raise RuntimeError("dripus-openmu no responde en 127.127.127.127:44406")
    print("  OK servidor 127.127.127.127:44406 escuchando")

    kill_main()
    start_line = len(LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines()) if LOG_PATH.exists() else 0
    print(f"  Log baseline lines: {start_line}")

    proc = subprocess.Popen([str(MUMAIN / "Main.exe")], cwd=str(MUMAIN))
    hwnd = None
    title = ""
    t0 = time.time()
    while time.time() - t0 < 25.0:
        hwnd, title = find_window_by_pid(proc.pid)
        if hwnd:
            break
        time.sleep(0.15)
    if not hwnd:
        kill_main()
        raise RuntimeError("No se encontró ventana de Main.exe")

    print(f"  Ventana detectada: hwnd={hwnd} title={title!r}")
    # Esperar hasta ~3s a que RmlUi pinte la pantalla de carga y traer al frente
    time.sleep(2.2)
    _, title_after = find_window_by_pid(proc.pid)
    if title_after:
        title = title_after
    sz1 = capture_window(hwnd, OUT / "01_carga_dripus.png", full_window=True)
    print(f"  01_carga_dripus.png: {sz1} title={title!r}")

    # Capturar segunda muestra de carga si aún no cargó World 74 (para asegurar splash visible)
    if not wait_log_token(start_line, "World 74 loaded", timeout=3.0):
        sz1b = capture_window(hwnd, OUT / "01_carga_dripus.png", full_window=True)
        print(f"  01_carga_dripus.png (refresh): {sz1b}")

    # Esperar pantalla login (World 74 loaded)
    ok_world = wait_log_token(start_line, "World 74 loaded", timeout=50.0)
    print(f"  World 74 loaded: {ok_world}")
    time.sleep(2.0)
    sz2 = capture_window(hwnd, OUT / "02_login_dripus.png", full_window=True)
    print(f"  02_login_dripus.png: {sz2}")

    # Login test0 / test0
    connected = False
    for gx, gy in [(0.50, 0.515), (0.40, 0.515)]:
        click_rel(hwnd, gx, gy)
        time.sleep(0.9)
        click_rel(hwnd, 0.61, 0.415)
        if wait_log_token(start_line, "[ReceiveServerConnect]", timeout=10.0):
            connected = True
            break
    print(f"  [ReceiveServerConnect]: {connected}")
    if connected:
        time.sleep(0.8)
        click_rel(hwnd, 0.50, 0.600)
        clear_field()
        type_text("test0")
        time.sleep(0.2)
        click_rel(hwnd, 0.50, 0.648)
        clear_field()
        type_text("test0")
        time.sleep(0.2)
        click_rel(hwnd, 0.468, 0.778)
        ok_char = wait_log_token(start_line, "Character scene init success.", timeout=25.0)
        print(f"  Character scene init success: {ok_char}")
        time.sleep(2.5)
        # Colocar cursor dentro de la ventana de selección
        cx, cy, cw, ch = get_client_screen_rect(hwnd)
        user32.SetCursorPos(int(cx + cw * 0.52), int(cy + ch * 0.56))
        time.sleep(0.2)
        sz3 = capture_window(hwnd, OUT / "03_seleccion_test0_sk_v4.png", full_window=True)
        print(f"  03_seleccion_test0_sk_v4.png: {sz3}")
    else:
        print("  WARN: No llegó a ReceiveServerConnect; se omite 03_seleccion_test0_sk_v4.png")

    kill_main()

    print("\n=== [4/4] Auditoría de líneas nuevas en MuError.log ===")
    new_lines = read_new_log(start_line)
    print(f"  Líneas nuevas agregadas: {len(new_lines)}")
    checks = [
        "Loaded 157 monster sound sets",
        "Sounds.json",
        "MU-logo",
        "TurboJPEG",
        "LoadBitmap Failed",
        "Look profile: fatal",
        "lucky_coin.rcss",
        "Buffs error",
        "MasterSkills error",
        "RmlTheme",
    ]
    for tok in checks:
        matches = [l for l in new_lines if tok in l]
        print(f"  [{len(matches):2d}] {tok}")
        for m in matches[:3]:
            print(f"       {m[:170]}")
    print(f"\n  Window title final: {title!r}")
    all_errs = [l for l in new_lines if "[error]" in l or "fatal:" in l]
    print(f"  Total [error]/fatal líneas nuevas: {len(all_errs)}")
    for e in all_errs[:10]:
        print(f"    ERR: {e[:170]}")


def main():
    replace_lsbg_tiles()
    sync_schema_jsons()
    live_test()


if __name__ == "__main__":
    main()
