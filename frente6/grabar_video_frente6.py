#!/usr/bin/env python3
"""Video prueba Dripus: entrar -> seleccionar -> caminar, personaje visible.
Cliente serial con flock /tmp/dripus-client.lock. Credenciales SOLO por
entorno DRIPUS_TEST_ACCOUNT / DRIPUS_TEST_PASSWORD (sin literal en archivo).
Requiere servidor OpenMU local ya levantado (44406) y RAM libre >= 3,5 GB.
"""
import fcntl, json, os, signal, socket, subprocess, sys, time

BASE = os.path.expanduser('~/workspace/openmu-test')
OUT = os.path.join(BASE, 'frente6-interfaz-audio-lore/video')
SOCK = '/tmp/dripus-frente6.sock'
os.makedirs(OUT, exist_ok=True)

lockf = open('/tmp/dripus-client.lock', 'w')
print('esperando lock cliente...', flush=True)
fcntl.flock(lockf, fcntl.LOCK_EX)
print('lock cliente tomado', flush=True)

avail = int(open('/proc/meminfo').read().split('MemAvailable:')[1].split()[0]) // 1024
print(f'MemAvailable={avail} MB', flush=True)
if avail < 3500:
    print('SIN RAM suficiente para cliente (~3 GB): no se fuerza, se aborta')
    sys.exit(2)
if subprocess.run(['pgrep', '-x', 'Main'], capture_output=True).returncode == 0:
    print('ya hay un Main corriendo: aborta (serial)')
    sys.exit(3)

acc = os.environ.get('DRIPUS_TEST_ACCOUNT'); pwd = os.environ.get('DRIPUS_TEST_PASSWORD')
if not acc or not pwd:
    print('faltan DRIPUS_TEST_ACCOUNT/DRIPUS_TEST_PASSWORD en entorno')
    sys.exit(4)

for p in [SOCK]:
    try: os.unlink(p)
    except FileNotFoundError: pass
xvfb = subprocess.Popen(['Xvfb', ':96', '-screen', '0', '1024x576x24'],
                        stdout=open(f'{OUT}/xvfb.log', 'w'), stderr=subprocess.STDOUT)
time.sleep(2)
env = dict(os.environ, DISPLAY=':96', MU_CONTROL_SOCKET=SOCK,
           MU_CONFIG_PATH=f'{OUT}/config.ini')
client = subprocess.Popen(['./Main'],
    cwd=f'{BASE}/MuMain/out/build/linux-x64-mueditor/src/Release', env=env,
    stdout=open(f'{OUT}/cliente.log', 'w'), stderr=subprocess.STDOUT)

def cmd(o, t=180):
    s = socket.socket(socket.AF_UNIX); s.settimeout(t); s.connect(SOCK)
    f = s.makefile('rw'); f.write(json.dumps(o) + '\n'); f.flush()
    line = f.readline(); s.close()
    r = json.loads(line) if line else {}
    print(o['cmd'], json.dumps(r)[:500], flush=True)
    return r

def shot(n):
    try: cmd({'cmd': 'screenshot', 'out': f'{OUT}/{n}.jpg'}, 60)
    except Exception as e: print('shot fallo', n, e, flush=True)
    time.sleep(1)

ff = None
try:
    for i in range(90):
        try:
            if cmd({'cmd': 'ping'}, 5): break
        except Exception as e: print('esperando cliente', e, flush=True)
        if client.poll() is not None:
            raise SystemExit(f'cliente murio rc={client.returncode}')
        time.sleep(5)
    for i in range(60):
        r = cmd({'cmd': 'scene'}, 120); time.sleep(3)
        if 'login' in json.dumps(r): break
    ff = subprocess.Popen(['ffmpeg', '-y', '-f', 'x11grab', '-video_size',
        '1024x576', '-framerate', '20', '-i', ':96', '-stream_loop', '-1',
        '-i', f'{BASE}/audio/demo-ingreso-a-plaza.mp3', '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p', '-crf', '24', '-preset', 'ultrafast',
        '-c:a', 'aac', '-b:a', '128k', '-shortest',
        f'{OUT}/video-frente6-entrar-seleccionar-caminar.mp4'],
        stdout=open(f'{OUT}/ffmpeg.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(4); shot('01-ingreso'); time.sleep(3)
    cmd({'cmd': 'click-ui', 'x': 512, 'y': 288}, 60); time.sleep(3); shot('02-canales')
    cmd({'cmd': 'click-ui', 'x': 640, 'y': 228}, 60); time.sleep(4); shot('03-login')
    cmd({'cmd': 'login', 'account': acc, 'password': pwd}, 180)
    time.sleep(6); shot('04-seleccion')
    print('STATE_SEL', json.dumps(cmd({'cmd': 'state'}, 60))[:1200], flush=True)
    time.sleep(3)
    sel = cmd({'cmd': 'select-char', 'slot': 1}, 180)
    time.sleep(9); shot('05-mundo')
    print('STATE_MUNDO', json.dumps(cmd({'cmd': 'state'}, 60))[:1500], flush=True)
    x, y = sel['result']['position']; print('pos', x, y, flush=True)
    cmd({'cmd': 'move', 'x': x + 7, 'y': y + 4}, 120); time.sleep(2); shot('06-caminando')
    cmd({'cmd': 'move', 'x': x, 'y': y}, 120); time.sleep(2); shot('07-regreso')
    time.sleep(3)
finally:
    try: cmd({'cmd': 'quit'}, 20)
    except Exception: pass
    time.sleep(3)
    if ff and ff.poll() is None:
        ff.send_signal(signal.SIGINT)
        try: ff.wait(20)
        except Exception: ff.kill()
    if client.poll() is None: client.terminate()
    xvfb.terminate()
print('FIN')
