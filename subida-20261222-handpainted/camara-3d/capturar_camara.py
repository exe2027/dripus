#!/usr/bin/env python3
"""Captura 8 mapas Dripus en cliente real tras aplicar v2+minimapas.
Servidor+cliente local, credencial temporal generada, BD restaurada al final.
Sin overlay: usa Data permanente de cliente-run."""
import fcntl, json, os, re, secrets, shutil, socket, subprocess, sys, time
sys.path.insert(0, '/tmp/pylibs')
import bcrypt
BASE = '/home/hatch/workspace/openmu-test'
OUT = f'{BASE}/camara-3d'; CAP = f'{OUT}/capturas'
SOCK = '/tmp/dripus-camara.sock'; RUN = f'{BASE}/monstruos-mapas-poblacion/cliente-run'
os.makedirs(CAP, exist_ok=True)
lock = open('/tmp/dripus-client.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
print('flock ok', flush=True)
res = {}

def psql(sql, tuples=False):
    args = ['su', 'postgres', '-c',
            'LD_LIBRARY_PATH=/home/hatch/workspace/tools-bin/pgserver.libs '
            '/home/hatch/workspace/tools-bin/pginstall/bin/psql -h '
            '/home/hatch/workspace/openmu-test/pgrun-live -p 5432 -d openmu '
            '-v ON_ERROR_STOP=1 ' + ('-At ' if tuples else '')]
    r = subprocess.run(args, input=sql, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'psql fallo: {r.stderr[:500]}')
    return r.stdout.strip()

# postgres puede estar detenido: arrancar si hace falta
r = subprocess.run(['ss', '-tln'], capture_output=True, text=True)
if ':5432' not in r.stdout:
    print('arrancando postgres', flush=True)
    subprocess.run(['su', 'postgres', '-c',
                    'LD_LIBRARY_PATH=/home/hatch/workspace/tools-bin/pgserver.libs '
                    '/home/hatch/workspace/tools-bin/pginstall/bin/pg_ctl -D '
                    '/home/hatch/workspace/openmu-test/pgdata-live -o "-k /home/hatch/workspace/openmu-test/pgrun-live -p 5432" '
                    '-l /home/hatch/workspace/openmu-test/pg-live2.log start'],
                   capture_output=True, text=True)
    time.sleep(5)

psql("""
DROP TABLE IF EXISTS data."Account_backup_uinueva22";
DROP TABLE IF EXISTS data."Character_backup_uinueva22";
CREATE TABLE data."Account_backup_uinueva22" AS
  SELECT a.* FROM data."Account" a JOIN data."Character" c ON c."AccountId"=a."Id"
  WHERE c."Name"='testgmDk';
CREATE TABLE data."Character_backup_uinueva22" AS
  SELECT * FROM data."Character" WHERE "Name"='testgmDk';
""")
pw = secrets.token_urlsafe(12)
h = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
acc = psql("""UPDATE data."Account" a SET "PasswordHash"='%s'
  FROM data."Character" c WHERE c."AccountId"=a."Id" AND c."Name"='testgmDk'
  RETURNING a."LoginName";""" % h, tuples=True).splitlines()[0]
print('BD respaldo ok', flush=True)

src = open(f'{BASE}/FASE0-RESULTADO.md').read()
dbpw = re.search(r'DB_ADMIN_PW=([^ ]+)', src).group(1)
env_srv = dict(os.environ, RESOLVE_IP='loopback', DB_HOST='127.0.0.1',
               DB_ADMIN_USER='postgres', DB_ADMIN_PW=dbpw,
               ASPNETCORE_URLS='http://127.0.0.1:8080')
srv = subprocess.Popen([f'{BASE}/tools/dotnet/dotnet', 'MUnique.OpenMU.Startup.dll', '-autostart'],
                       cwd=f'{BASE}/rootfs-openmu/app', env=env_srv,
                       stdout=open(f'{OUT}/servidor.log', 'w'), stderr=subprocess.STDOUT)
for i in range(90):
    r = subprocess.run(['ss', '-tln'], capture_output=True, text=True)
    if ':44406' in r.stdout:
        break
    if srv.poll() is not None:
        raise SystemExit(f'servidor murio rc={srv.returncode}')
    time.sleep(2)
time.sleep(5); print('servidor listo', flush=True)
shutil.copy2(f'{BASE}/monstruos-mapas-poblacion/config-frente3.ini', f'{RUN}/config.ini')

client = None; xvfb = None
def cmd(o, t=180):
    for intento in range(6):
        try:
            s = socket.socket(socket.AF_UNIX); s.settimeout(t); s.connect(SOCK); break
        except BlockingIOError:
            time.sleep(5)
    else:
        raise
    f = s.makefile('rw'); f.write(json.dumps(o) + '\n'); f.flush()
    line = f.readline(); s.close()
    r = json.loads(line) if line else {}
    print(o['cmd'], json.dumps(r)[:280], flush=True); return r
def shot(n): cmd({'cmd': 'screenshot', 'out': f'{CAP}/{n}.png'}, 60)
def state(): return cmd({'cmd': 'state'}, 60).get('result', {})
def nearby(): return cmd({'cmd': 'nearby'}, 60).get('result', {}).get('nearby', [])

VIEWS = [
    ("01-capital-plaza", 0, 128, 126),
    ("02-cumbres-aldea", 2, 128, 212),
    ("03-sumergida-plaza", 7, 140, 160),
    ("04-selva-aldea", 33, 62, 128),
    ("05-desierto-campamento", 8, 64, 210),
    ("06-islas-llegada", 10, 128, 212),
    ("07-volcan-fortaleza", 38, 212, 230),
    ("08-mazmorra-entrada", 1, 128, 232),
]

try:
    try: os.unlink(SOCK)
    except FileNotFoundError: pass
    xvfb = subprocess.Popen(['Xvfb', ':98', '-screen', '0', '1280x720x24'],
                            stdout=open(f'{OUT}/xvfb.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(2)
    env = dict(os.environ, DISPLAY=':98', MU_CONTROL_SOCKET=SOCK,
               LD_LIBRARY_PATH='/home/hatch/workspace/tools-bin/libs/usr/lib/x86_64-linux-gnu',
               VK_ICD_FILENAMES='/home/hatch/workspace/tools-bin/libs/usr/share/vulkan/icd.d/lvp_icd.json')
    client = subprocess.Popen(['./Main'], cwd=RUN, env=env,
                              stdout=open(f'{OUT}/cliente.log', 'w'), stderr=subprocess.STDOUT)
    for i in range(60):
        try:
            if cmd({'cmd': 'ping'}, 15): break
        except Exception: print('esperando cliente', flush=True)
        if client.poll() is not None: raise SystemExit(f'cliente murio rc={client.returncode}')
        time.sleep(5)
    time.sleep(6)
    time.sleep(2); shot('01-servidor')
    cmd({'cmd': 'click-ui', 'x': 640, 'y': 360}, 240); time.sleep(3); shot('02-login')
    r = cmd({'cmd': 'login', 'account': acc, 'password': pw}, 300); time.sleep(6); shot('03-seleccion')
    assert r.get('ok'), f"login fallo: {r}"
    cmd({'cmd': 'select-char', 'name': 'testgmDk'}, 600)
    for i in range(45):
        st = state()
        if st.get('scene') == 'world' and st.get('hp', 0) > 0:
            break
        time.sleep(4)
    assert st.get('hp', 0) > 0, f"mundo no cargo: {st}"
    time.sleep(5)
    cmd({'cmd': 'teleport', 'x': 124, 'y': 114, 'map': 0}, 180); time.sleep(7)
    shot('01-default')
    cmd({'cmd':'console','text':'$details on'},60); time.sleep(2)
    cmd({'cmd':'hotkey','key':'f9'},60); time.sleep(3); shot('02-orbital-frente')
    for i,(x1,x2) in enumerate([(640,900),(640,900),(640,380),(640,380)],3):
        cmd({'cmd':'drag-ui','x':x1,'y':360,'to_x':x2,'to_y':360,'button':'middle'},60); time.sleep(2); shot(f'0{i}-orbital-giro{i-2}')
    cmd({'cmd':'drag-ui','x':640,'y':500,'to_x':640,'to_y':220,'button':'middle'},60); time.sleep(2); shot('07-orbital-inclinada')
    cmd({'cmd':'hotkey','key':'f12'},60); time.sleep(3); shot('08-mueditor-f12')
    res['hud'] = {'map_name': state().get('map_name'), 'hp': state().get('hp')}
finally:
    json.dump(res, open(f'{OUT}/resultados-captura.json', 'w'), indent=1, ensure_ascii=False)
    try: cmd({'cmd': 'quit'}, 20)
    except Exception: pass
    time.sleep(3)
    if client and client.poll() is None: client.terminate()
    if xvfb: xvfb.terminate()
    srv.terminate()
    try: srv.wait(timeout=20)
    except Exception: srv.kill()
    psql("""
    UPDATE data."Character" c SET "PositionX"=b."PositionX","PositionY"=b."PositionY",
      "CurrentMapId"=b."CurrentMapId" FROM data."Character_backup_uinueva22" b WHERE c."Id"=b."Id";
    UPDATE data."Account" a SET "PasswordHash"=b."PasswordHash"
      FROM data."Account_backup_uinueva22" b WHERE a."Id"=b."Id";
    """)
    ok = psql("""SELECT (SELECT a."PasswordHash"=b."PasswordHash" FROM data."Account" a
      JOIN data."Account_backup_uinueva22" b ON a."Id"=b."Id"),
      (SELECT c."PositionX"||','||c."PositionY" FROM data."Character" c WHERE c."Name"='testgmDk');""", tuples=True)
    print('restaurado hash_igual|posicion =', ok, flush=True)
print('FIN')
