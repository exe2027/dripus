#!/usr/bin/env python3
"""Fixes the WebzenScene loading screen so it renders ONE seamless DRIPUS castle splash
instead of repeated logo tiles, then re-captures 01_carga_dripus.png live.

Exact WebzenScene tile geometry:
  - Panorama 1280x735 split into 6 tiles:
      im01 (0,0,512,512), im02 (512,0,1024,512), im03 (1024,0,1280,512)
      im04 (0,512,512,735), im05 (512,512,1024,735), im06 (1024,512,1280,735)
    Applied to: lo_back_im01..06.OZJ, lo_back_im01..06_Blue.OZJ, lo_back_s5_im01..06.OZJ
  - Classic 800x478 split into 2 tiles:
      lo_back_01.OZJ (0,0,512,478), lo_back_02.OZJ (512,0,800,478)
  - Top bar 800x69 split into 2 tiles: New_lo_back_01.OZJ, New_lo_back_02.OZJ (400x69 each)
  - Bottom bar 800x100 split into 2 tiles: lo_back_s5_03.OZJ, lo_back_s5_04.OZJ (400x100 each)
  - Progress bar fill 4x15: lo_lo.OZJ (GL_REPEAT ruby-gold bar)
  - Legacy badges (transparent): lo_121518.OZT, lo_webzen_logo*.OZT, New_lo_webzen_logo.OZT,
      lo_mu_logo.OZT, New_lo_mu_logo.OZT
"""
import ctypes
from ctypes import wintypes
import io
from pathlib import Path
import struct
import subprocess
import time
import numpy as np
from PIL import Image, ImageDraw, ImageGrab

ROOT = Path(r"c:\Users\2026\Desktop\dripus")
MUMAIN = ROOT / "MuMain"
DATA = MUMAIN / "Data"
IFC = DATA / "Interface"
BAK = ROOT / "tools" / "backup_chrome" / "Interface"
OUT = Path(__file__).resolve().parent / "out"
OUT.mkdir(parents=True, exist_ok=True)

BG_LOGIN = ROOT / "paquete-muse" / "cliente-overlay" / "tema-interfaz-dripus" / "art" / "bg-login.png"
IDENT_LOGO = ROOT / "mockups" / "identidad" / "logo-dripus.png"
LOG_PATH = Path.home() / "AppData" / "Roaming" / "MuMain" / "MuMain-8c941458" / "MuError.log"

user32 = ctypes.windll.user32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass


def encode_ozj(img: Image.Image, quality: int = 92) -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="JPEG", quality=quality, subsampling=0)
    jpg = buf.getvalue()
    return jpg[:24] + jpg


def encode_ozt(img: Image.Image) -> bytes:
    rgba = np.asarray(img.convert("RGBA"), dtype=np.uint8)
    h, w = rgba.shape[:2]
    bgra = rgba[..., [2, 1, 0, 3]]
    hdr = bytes([0, 0, 2]) + b"\x00" * 9 + struct.pack("<HHBB", w, h, 32, 8)
    tga = hdr + bgra[::-1].tobytes()
    return tga[:4] + tga


def make_cover_splash(W: int, H: int, logo_ratio: float = 0.36, logo_y_ratio: float = 0.22) -> Image.Image:
    bg = Image.open(BG_LOGIN).convert("RGB")
    scale = max(W / bg.width, H / bg.height)
    nw, nh = int(round(bg.width * scale)), int(round(bg.height * scale))
    bg = bg.resize((nw, nh), Image.LANCZOS)
    left = (nw - W) // 2
    top = (nh - H) // 2
    bg = bg.crop((left, top, left + W, top + H))

    arr = np.asarray(bg, dtype=np.float32)
    yy = np.linspace(-1, 1, H)[:, None]
    xx = np.linspace(-1, 1, W)[None, :]
    vig = np.clip(1.0 - 0.38 * (xx ** 2 + yy ** 2), 0.38, 1.0)[..., None]
    arr = np.clip(arr * vig * 0.92, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(arr).convert("RGBA")

    if IDENT_LOGO.exists():
        logo = Image.open(IDENT_LOGO).convert("RGBA")
        ls = min((W * logo_ratio) / logo.width, (H * 0.38) / logo.height)
        lw, lh = int(round(logo.width * ls)), int(round(logo.height * ls))
        lx = (W - lw) // 2
        ly = int(round(H * logo_y_ratio))
        canvas.alpha_composite(logo.resize((lw, lh), Image.LANCZOS), (lx, ly))
    return canvas.convert("RGB")


def make_obsidian_bar(W: int, H: int, border_side: str) -> Image.Image:
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    # Subtle vertical obsidian stone gradient
    yy = np.linspace(0, 1, H)[:, None]
    if border_side == "bottom":
        base = 10 + 14 * (1 - yy)
    else:
        base = 10 + 14 * yy
    arr[..., 0] = np.clip(base * 0.95, 0, 255)
    arr[..., 1] = np.clip(base * 1.00, 0, 255)
    arr[..., 2] = np.clip(base * 1.25, 0, 255)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    if border_side == "bottom":
        d.line([(0, H - 2), (W, H - 2)], fill=(188, 148, 72), width=2)
        d.line([(0, H - 4), (W, H - 4)], fill=(78, 58, 30), width=1)
    else:
        d.line([(0, 1), (W, 1)], fill=(188, 148, 72), width=2)
        d.line([(0, 3), (W, 3)], fill=(78, 58, 30), width=1)
    return im


def write_all_loading_tiles():
    print("=== [1/2] Generando mosaico panorámico continuo DRIPUS ===")
    pano = make_cover_splash(1280, 735, logo_ratio=0.38, logo_y_ratio=0.14)
    pano.save(OUT / "preview_loading_pano_1280x735.png")

    grid = [
        ("01", (0, 0, 512, 512)),
        ("02", (512, 0, 1024, 512)),
        ("03", (1024, 0, 1280, 512)),
        ("04", (0, 512, 512, 735)),
        ("05", (512, 512, 1024, 735)),
        ("06", (1024, 512, 1280, 735)),
    ]
    for prefix, suffix in [("lo_back_im", ""), ("lo_back_im", "_Blue"), ("lo_back_s5_im", "")]:
        for idx, box in grid:
            fn = f"{prefix}{idx}{suffix}.OZJ"
            p = IFC / fn
            if p.exists():
                p.write_bytes(encode_ozj(pano.crop(box), quality=93))
        print(f"  OK {prefix}01..06{suffix}.OZJ (1280x735 continuo)")

    # Classic 800x478
    classic = make_cover_splash(800, 478, logo_ratio=0.42, logo_y_ratio=0.16)
    (IFC / "lo_back_01.OZJ").write_bytes(encode_ozj(classic.crop((0, 0, 512, 478)), quality=93))
    (IFC / "lo_back_02.OZJ").write_bytes(encode_ozj(classic.crop((512, 0, 800, 478)), quality=93))
    print("  OK lo_back_01..02.OZJ (800x478 continuo)")

    # Top & bottom dark obsidian bars
    top_bar = make_obsidian_bar(800, 69, "bottom")
    (IFC / "New_lo_back_01.OZJ").write_bytes(encode_ozj(top_bar.crop((0, 0, 400, 69)), quality=94))
    (IFC / "New_lo_back_02.OZJ").write_bytes(encode_ozj(top_bar.crop((400, 0, 800, 69)), quality=94))

    bot_bar = make_obsidian_bar(800, 100, "top")
    (IFC / "lo_back_s5_03.OZJ").write_bytes(encode_ozj(bot_bar.crop((0, 0, 400, 100)), quality=94))
    (IFC / "lo_back_s5_04.OZJ").write_bytes(encode_ozj(bot_bar.crop((400, 0, 800, 100)), quality=94))
    print("  OK barras obsidiana/oro New_lo_back_01..02 y lo_back_s5_03..04")

    # Progress bar fill: 4x15 rich ruby->crimson->gold horizontal highlight
    bar = Image.new("RGB", (4, 15))
    bd = ImageDraw.Draw(bar)
    for y in range(15):
        t = y / 14.0
        # Bright gold specular near top, deep ruby-crimson core, dark burgundy bottom
        if t < 0.25:
            r, g, b = (242, 204, 118)
        elif t < 0.55:
            r, g, b = (196, 42, 58)
        elif t < 0.85:
            r, g, b = (138, 22, 38)
        else:
            r, g, b = (82, 14, 24)
        bd.line([(0, y), (3, y)], fill=(r, g, b))
    (IFC / "lo_lo.OZJ").write_bytes(encode_ozj(bar, quality=98))
    print("  OK lo_lo.OZJ (4x15 barra rubí/oro)")

    # Make old Webzen/MU/age-rating loading badges fully transparent so zero clutter shows
    for fn in ["lo_121518.OZT", "lo_mu_logo.OZT", "lo_webzen_logo.OZT", "lo_webzen_logo_Eng.OZT", "New_lo_mu_logo.OZT", "New_lo_webzen_logo.OZT"]:
        p = IFC / fn
        bp = BAK / fn
        if p.exists() and bp.exists():
            raw = bp.read_bytes()
            w, h = struct.unpack_from("<HH", raw, 4 + 12)
            p.write_bytes(encode_ozt(Image.new("RGBA", (w, h), (0, 0, 0, 0))))
    print("  OK insignias heredadas limpiadas (transparentes)")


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


def capture_loading_live():
    print("\n=== [2/2] Capturando 01_carga_dripus.png en vivo ===")
    subprocess.run(["taskkill", "/F", "/IM", "Main.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    start_line = len(LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines()) if LOG_PATH.exists() else 0

    proc = subprocess.Popen([str(MUMAIN / "Main.exe")], cwd=str(MUMAIN))
    hwnd = None
    title = ""
    t0 = time.time()
    while time.time() - t0 < 20.0:
        hwnd, title = find_window_by_pid(proc.pid)
        if hwnd:
            break
        time.sleep(0.1)
    if not hwnd:
        subprocess.run(["taskkill", "/F", "/IM", "Main.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raise RuntimeError("No apareció ventana Main.exe")

    user32.ShowWindow(hwnd, 9)
    user32.keybd_event(0x12, 0, 0, 0)
    user32.SetForegroundWindow(hwnd)
    user32.BringWindowToTop(hwnd)
    user32.keybd_event(0x12, 0, 2, 0)
    time.sleep(2.4)

    r = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    img = ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom), all_screens=True)
    img.save(OUT / "01_carga_dripus.png")
    print(f"  OK 01_carga_dripus.png: {img.size} title={title!r}")

    subprocess.run(["taskkill", "/F", "/IM", "Main.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    new_lines = LOG_PATH.read_text(encoding="utf-8", errors="replace").splitlines()[start_line:]
    errs = [l for l in new_lines if "[error]" in l or "fatal:" in l]
    print(f"  Nuevas líneas log: {len(new_lines)} | [error]/fatal: {len(errs)}")
    for e in errs[:5]:
        print("   ERR:", e[:160])


if __name__ == "__main__":
    write_all_loading_tiles()
    capture_loading_live()
