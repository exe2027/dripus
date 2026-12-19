#!/usr/bin/env python3
"""Captura en cliente real Shadow Knight HQ V3 (UseS6PlayerModels=0, SOLO HQ)
y arma comparativas ANTES (V2) vs DESPUÉS (V3) en selección y mundo caminando.
"""
from pathlib import Path
from PIL import Image
import sys

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "out"
V2_DIR = OUT_DIR / "antes_v2"
sys.path.insert(0, str(HERE))
import capturar_comparacion_cliente as c


def wait_and_click_login_ok(bbox):
    """Garantiza que el cliente haya terminado de aparecer el botón Dripus y foco activo."""
    import time
    from PIL import ImageGrab
    c.user32.SetCursorPos(bbox[0] + 640, bbox[1] + 360)
    time.sleep(0.5)
    c.click_client(bbox, 0.5, 0.1)  # enfoca ventana sin tocar botones
    time.sleep(1.0)


def main():
    import os, subprocess, time
    from PIL import ImageGrab
    print("\n=== CORRIDA v3 (UseS6PlayerModels=0, video=True) ===", flush=True)
    c.set_config_s6(0)
    c.reset_test0dk_pos()

    exe = str((c.ROOT / "MuMain" / "Main.exe").resolve())
    cwd = str((c.ROOT / "MuMain").resolve())
    env = os.environ.copy()
    env["MU_DATA_OVERLAY"] = str((c.ROOT / "piloto-shadow-knight" / "overlay_mu").resolve())

    start_sz = c.LOG_PATH.stat().st_size if c.LOG_PATH.exists() else 0
    proc = subprocess.Popen([exe], cwd=cwd, env=env)
    ff_proc = None
    try:
        hwnd, bbox = None, None
        for _ in range(30):
            time.sleep(1.5)
            w = c.find_main_window(proc.pid)
            if w:
                hwnd, bbox = w
                break
        if not hwnd:
            raise RuntimeError("No apareció Main.exe")

        time.sleep(16.0)
        for sec in range(120):
            time.sleep(1.0)
            if proc.poll() is not None:
                raise RuntimeError(f"Main.exe cerró: {proc.returncode}")
            if c.LOG_PATH.exists():
                cur = c.LOG_PATH.stat().st_size
                if cur < start_sz: start_sz = 0
                if cur > start_sz:
                    data = c.LOG_PATH.read_bytes()[start_sz:].decode("utf-8", errors="ignore")
                    if "Success Receive Server List" in data:
                        print(f"[v3] Login 3D listo en t={sec+16}s", flush=True)
                        break

        time.sleep(4.5)
        w = c.find_main_window(proc.pid)
        if w: hwnd, bbox = w
        c.user32.SetForegroundWindow(hwnd)
        time.sleep(1.2)

        ff = c.get_ffmpeg()
        cw, ch = bbox[2] - bbox[0], bbox[3] - bbox[1]
        ff_proc = subprocess.Popen(
            [ff, "-y", "-f", "gdigrab", "-framerate", "20",
             "-offset_x", str(bbox[0]), "-offset_y", str(bbox[1]),
             "-video_size", f"{cw}x{ch}", "-i", "desktop",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
             "-pix_fmt", "yuv420p", str(c.VIDEO_PATH)],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        # Login robusto con pausas largas y clics verificados
        wait_and_click_login_ok(bbox)
        c.click_client(bbox, 0.388, 0.500)
        time.sleep(2.4)
        c.click_client(bbox, 0.55, 0.445)
        time.sleep(2.6)
        c.click_client(bbox, 0.46, 0.492)
        time.sleep(0.45)
        c.type_text("test0")
        time.sleep(0.35)
        c.click_client(bbox, 0.46, 0.540)
        time.sleep(0.45)
        c.type_text("test0")
        time.sleep(0.35)
        c.click_client(bbox, 0.435, 0.692)
        time.sleep(8.5)

        c.user32.SetCursorPos(bbox[0] + 640, bbox[1] + 20)
        time.sleep(0.4)
        ImageGrab.grab(bbox=bbox).save(OUT_DIR / "sel_v3_full.png")

        c.click_client(bbox, 0.22, 0.65)
        time.sleep(1.0)
        c.click_client(bbox, 0.87, 0.91)
        time.sleep(0.5)
        c.press_vk(0x0D)
        time.sleep(9.5)

        c.user32.SetCursorPos(bbox[0] + 640, bbox[1] + 20)
        time.sleep(0.4)
        ImageGrab.grab(bbox=bbox).save(OUT_DIR / "mundo_v3_1.png")

        c.click_client(bbox, 0.62, 0.48)
        time.sleep(2.6)
        c.scroll_zoom_in(bbox, notches=10)
        time.sleep(0.6)
        c.user32.SetCursorPos(bbox[0] + 640, bbox[1] + 20)
        time.sleep(0.4)
        ImageGrab.grab(bbox=bbox).save(OUT_DIR / "mundo_v3_2.png")

        c.click_client(bbox, 0.36, 0.52)
        time.sleep(2.4)
        c.click_client(bbox, 0.58, 0.38)
        time.sleep(2.2)
    finally:
        if ff_proc and ff_proc.poll() is None:
            try:
                ff_proc.stdin.write(b"q\n"); ff_proc.stdin.flush(); ff_proc.wait(timeout=8)
            except Exception:
                ff_proc.kill()
        if proc.poll() is None:
            proc.terminate()
            try: proc.wait(timeout=5)
            except Exception: proc.kill()
        time.sleep(2.0)

    sel_box = (185, 435, 345, 645)
    mun_box = (540, 235, 740, 445)
    Image.open(OUT_DIR / "sel_v3_full.png").crop(sel_box).resize((480, 630), Image.NEAREST).save(OUT_DIR / "zoom_sel_v3.png")
    Image.open(OUT_DIR / "mundo_v3_1.png").crop(mun_box).resize((500, 525), Image.NEAREST).save(OUT_DIR / "zoom_mundo_v3.png")
    Image.open(OUT_DIR / "mundo_v3_2.png").crop(mun_box).resize((500, 525), Image.NEAREST).save(OUT_DIR / "zoom_mundo2_v3.png")

    c.build_comparison_sheet(
        V2_DIR / "zoom_sel_repintado.png",
        OUT_DIR / "zoom_sel_v3.png",
        "ANTES — HQ V2",
        "DESPUES — HQ V3 (PBR relief)",
        "SHADOW KNIGHT HQ — ANTES (V2) vs DESPUES (V3) SELECCION",
        OUT_DIR / "comparacion_sk_v2_vs_v3_seleccion.png",
    )
    c.build_comparison_sheet(
        V2_DIR / "zoom_mundo2_repintado.png",
        OUT_DIR / "zoom_mundo2_v3.png",
        "ANTES — HQ V2",
        "DESPUES — HQ V3 (PBR relief)",
        "SHADOW KNIGHT HQ — ANTES (V2) vs DESPUES (V3) MUNDO",
        OUT_DIR / "comparacion_sk_v2_vs_v3_mundo.png",
    )
    print("[DONE] V3 capturado y comparado contra V2.", flush=True)


if __name__ == "__main__":
    main()
