#!/usr/bin/env python3
"""Corrida serial Dripus casco Tripo 2026-12-21. Un cliente, flock.
Shadow set29 + MODEL_ITEM_7_29 casco Tripo, sin alas/arma/escudo.
Credencial generada en entorno, nunca impresa/guardada; hash/equipo/
posicion/texturas/nombres restaurados y verificados al final.
"""
import fcntl, hashlib, json, math, os, re, secrets, shutil, socket, subprocess, sys, time
sys.path.insert(0, '/tmp/pylibs')
import bcrypt
BASE = '/home/hatch/workspace/openmu-test'
OUT = f'{BASE}/viking01-cliente-plus13'; CAP = f'{OUT}/capturas'
SOCK = '/tmp/dripus-viking01.sock'; RUN = f'{BASE}/monstruos-mapas-poblacion/cliente-run'
OVERLAY = f'{BASE}/viking01-cliente-plus13/overlay'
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

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]

# --- respaldo BD + credencial temporal ---
psql("""
DROP TABLE IF EXISTS data."Account_backup_vik";
DROP TABLE IF EXISTS data."Item_backup_vik";
DROP TABLE IF EXISTS data."Character_backup_vik";
DROP TABLE IF EXISTS data."ItemOptionLink_backup_vik";
CREATE TABLE data."Account_backup_vik" AS
  SELECT a.* FROM data."Account" a JOIN data."Character" c ON c."AccountId"=a."Id"
  WHERE c."Name"='testgmDk';
CREATE TABLE data."Item_backup_vik" AS
  SELECT i.* FROM data."Item" i JOIN data."Character" c ON c."InventoryId"=i."ItemStorageId"
  WHERE c."Name"='testgmDk';
CREATE TABLE data."ItemOptionLink_backup_vik" AS
  SELECT l.* FROM data."ItemOptionLink" l JOIN data."Item" i ON i."Id"=l."ItemId"
  JOIN data."Character" c ON c."InventoryId"=i."ItemStorageId" WHERE c."Name"='testgmDk';
CREATE TABLE data."Character_backup_vik" AS
  SELECT * FROM data."Character" WHERE "Name"='testgmDk';
""")
pw = ''.join(secrets.choice('abcdefghjkmnpqrstuvwxyzABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(14))
h = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
acc = psql("""UPDATE data."Account" a SET "PasswordHash"='%s'
  FROM data."Character" c WHERE c."AccountId"=a."Id" AND c."Name"='testgmDk'
  RETURNING a."LoginName";""" % h, tuples=True).splitlines()[0]
print('BD respaldo ok', flush=True)

# --- servidor ---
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
else:
    raise SystemExit('servidor no arranco')
time.sleep(5); print('servidor listo', flush=True)

# --- cliente parche21b instalado + nombres overlay + OZJ head/lower ---
new = f'{BASE}/MuMain/out/build/linux-x64-mueditor/src/Release/Main'
res['main_sha_antes'] = sha(f'{RUN}/Main'); res['main_sha_nuevo'] = sha(new)
if res['main_sha_antes'] != res['main_sha_nuevo']:
    shutil.copy2(f'{RUN}/Main', f'{RUN}/Main-previo-vik'); shutil.copy2(new, f'{RUN}/Main')
    print('Main parche21b instalado', flush=True)
nombres_antes = {f: sha(f'{RUN}/Data/{f}') for f in ('Skills/Skills.json', 'Monsters/Monsters.json')}
r = subprocess.run(['python3', f'{BASE}/frente-codigo-offline-20261221/scripts/nombres_dripus_overlay.py',
                    f'{RUN}/Data'], capture_output=True, text=True)
print('nombres overlay:', r.stdout.strip(), r.stderr[:200], flush=True)
res['nombres_overlay'] = r.stdout.strip()
tex_bak = []
for f in ('blackdrager_head.OZJ', 'blackdrager_lower.OZJ'):
    dst = f'{RUN}/Data/Player/{f}'; bak = dst + '.respaldo-vik'
    if os.path.exists(dst) and not os.path.exists(bak):
        shutil.copy2(dst, bak)
    shutil.copy2(f'{BASE}/piloto-shadow-plantilla-v3/texturas-locales-NO-SUBIR/{f}', dst)
    tex_bak.append((dst, bak))
print('OZJ head/lower instalados', flush=True)
shutil.copy2(f'{BASE}/monstruos-mapas-poblacion/config-frente3.ini', f'{RUN}/config.ini')

def set_equipo(slots_fuera, nivel=None):
    """slots_fuera -> storage temporal; resto del equipo original vuelve."""
    psql(f"""
    INSERT INTO data."ItemStorage" ("Id","Money") VALUES ('11111111-2222-3333-4444-555555555555',0)
      ON CONFLICT ("Id") DO NOTHING;
    UPDATE data."Item" i SET "ItemStorageId"=b."ItemStorageId", "ItemSlot"=b."ItemSlot"
      FROM data."Item_backup_vik" b WHERE i."Id"=b."Id";
    UPDATE data."Item" i SET "ItemStorageId"='11111111-2222-3333-4444-555555555555',
      "ItemSlot"=12+i."ItemSlot"
      FROM data."Character" c
      WHERE c."Name"='testgmDk' AND i."ItemStorageId"=c."InventoryId"
        AND i."ItemSlot" IN ({','.join(map(str, slots_fuera)) or '-1'});
    """)
    if nivel is not None:
        psql(f"""UPDATE data."Item" i SET "Level"={nivel} FROM data."Character" c
          WHERE c."Name"='testgmDk' AND i."ItemStorageId"=c."InventoryId"
            AND i."ItemSlot" BETWEEN 0 AND 8;""")

def set_excelente():
    psql("""
    INSERT INTO data."ItemOptionLink" ("Id","ItemOptionId","ItemId","Index","Level")
      SELECT gen_random_uuid(), ('00000088-0012-000'||n||'-0000-000000000000')::uuid, i."Id", n, 0
      FROM data."Item" i JOIN data."Character" c ON c."InventoryId"=i."ItemStorageId"
      CROSS JOIN (VALUES (3),(6)) v(n)
      WHERE c."Name"='testgmDk' AND i."ItemSlot" IN (2,3,4,5,6)
      AND NOT EXISTS (SELECT 1 FROM data."ItemOptionLink" l WHERE l."ItemId"=i."Id"
        AND l."ItemOptionId"=('00000088-0012-000'||n||'-0000-000000000000')::uuid);
    """)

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

def lanzar(fase):
    global client, xvfb
    try: os.unlink(SOCK)
    except FileNotFoundError: pass
    xvfb = subprocess.Popen(['Xvfb', ':97', '-screen', '0', '1280x720x24'],
                            stdout=open(f'{OUT}/xvfb-{fase}.log', 'w'), stderr=subprocess.STDOUT)
    time.sleep(2)
    env = dict(os.environ, DISPLAY=':97', MU_CONTROL_SOCKET=SOCK,
               MU_DATA_OVERLAY=OVERLAY,
               LD_LIBRARY_PATH='/home/hatch/workspace/tools-bin/libs/usr/lib/x86_64-linux-gnu',
               VK_ICD_FILENAMES='/home/hatch/workspace/tools-bin/libs/usr/share/vulkan/icd.d/lvp_icd.json')
    client = subprocess.Popen(['./Main'], cwd=RUN, env=env,
                              stdout=open(f'{OUT}/cliente-{fase}.log', 'w'), stderr=subprocess.STDOUT)
    for i in range(60):
        try:
            if cmd({'cmd': 'ping'}, 15): break
        except Exception: print('esperando cliente', flush=True)
        if client.poll() is not None: raise SystemExit(f'cliente murio rc={client.returncode}')
        time.sleep(5)
    time.sleep(6)
    shot(f'{fase}-00-inicio'); cmd({'cmd': 'click-ui', 'x': 640, 'y': 360}, 240); time.sleep(3); shot(f'{fase}-01-login')
    r = cmd({'cmd': 'login', 'account': acc, 'password': pw}, 300); time.sleep(6); shot(f'{fase}-02-seleccion')
    assert r.get('ok'), f"login fallo fase {fase}: {r}"
    cmd({'cmd': 'select-char', 'name': 'testgmDk'}, 600)
    for i in range(45):
        st = state()
        if st.get('scene') == 'world' and st.get('hp', 0) > 0 and st.get('position') not in ([0, 0], None):
            break
        time.sleep(4)
    assert st.get('hp', 0) > 0, f"mundo no cargo fase {fase}: {st}"
    time.sleep(5)
    return st

def cerrar():
    global client, xvfb
    try: cmd({'cmd': 'quit'}, 20)
    except Exception: pass
    time.sleep(3)
    if client and client.poll() is None: client.terminate()
    if xvfb: xvfb.terminate()
    time.sleep(2)

def buscar_monstruo():
    """Campo Lorencia: teletransporta en grilla hasta ver monstruo vivo."""
    for x, y in [(185, 125), (195, 135), (175, 140), (205, 120), (165, 125),
                 (190, 110), (215, 140), (160, 150), (200, 155), (180, 165)]:
        cmd({'cmd': 'teleport', 'x': x, 'y': y, 'map': 0}, 120); time.sleep(4)
        vivos = [o for o in nearby() if o.get('kind') == 'monster' and o.get('alive')]
        if vivos:
            return vivos
    return []

def castear(fase):
    POD = [(19, 'Falling Oath', 3), (23, 'Crimson Slash', 2), (22, 'Cyclone Guard', 2),
           (44, 'Crescent Eclipse', 4), (344, 'Ruby Judgment', 3)]
    out = {}
    for num, nombre, rango in POD:
        vivos = buscar_monstruo()
        if not vivos:
            out[str(num)] = {'nombre': nombre, 'error': 'sin monstruos vivos'}; continue
        st = state(); pos = st['position']
        obj = min(vivos, key=lambda o: math.hypot(pos[0]-o['position'][0], pos[1]-o['position'][1]))
        tx, ty = obj['position']
        cmd({'cmd': 'teleport', 'x': int(tx) + max(1, rango - 1), 'y': int(ty), 'map': 0}, 120)
        time.sleep(3)
        vivos = [o for o in nearby() if o.get('kind') == 'monster' and o.get('alive')]
        st = state(); pos = st['position']
        if not vivos:
            out[str(num)] = {'nombre': nombre, 'error': 'objetivo desaparecio'}; continue
        obj = min(vivos, key=lambda o: math.hypot(pos[0]-o['position'][0], pos[1]-o['position'][1]))
        d = math.hypot(pos[0]-obj['position'][0], pos[1]-obj['position'][1])
        antes = {k: st.get(k) for k in ('mana', 'ag', 'hp')}
        ev0 = cmd({'cmd': 'events'}, 60)
        try:
            r = cmd({'cmd': 'skill', 'skill': num, 'target': obj['id']}, 60)
        except Exception as e:
            r = {'error': str(e)}
        time.sleep(2); shot(f'09-{fase}-casteo-{num:03d}')
        st2 = state()
        ev = cmd({'cmd': 'events'}, 60).get('result', {}).get('events', [])
        hits = [e for e in ev if e.get('event') == 'hit' and e.get('direction') == 'dealt']
        out[str(num)] = {'nombre': nombre, 'distancia': round(d, 2), 'rango': rango,
                         'objetivo': obj.get('name'), 'respuesta': r,
                         'mana_ag_hp_antes': antes,
                         'mana_ag_hp_despues': {k: st2.get(k) for k in ('mana', 'ag', 'hp')},
                         'hits_dealt': hits[-5:]}
        time.sleep(11 if num == 344 else 4)  # delay 344 = 10 s
    return out

def set_modelos(smith):
    mf=f'{OVERLAY}/Data/Models/ModelFiles.json'
    d=json.load(open(mf))
    for m in d['models']:
        if m['model']=='MODEL_SMITH': m['file']=smith
    json.dump(d,open(mf,'w'),indent=1)
    print('modelos',smith,flush=True)

def paseo(prefijo):
    cmd({'cmd':'teleport','x':124,'y':114,'map':0},120); time.sleep(7)
    shot(f'{prefijo}-01-plaza')
    for n,(x,y) in enumerate([(120,116),(118,113),(121,110),(125,112),(124,116)],2):
        cmd({'cmd':'move','x':x,'y':y},120)
        for k in range(3):
            time.sleep(1.2); shot(f'{prefijo}-v{n}{k}')
        shot(f'{prefijo}-0{n}-cerca')

try:
    fase='mas0'
    set_equipo([0,1,7,8], nivel=0)
    st=lanzar(fase)
    cmd({'cmd':'teleport','x':124,'y':114,'map':0},120); time.sleep(8)
    shot(f'{fase}-plaza'); time.sleep(2); shot(f'{fase}-plaza-b')
    # +0 desde lejos, cámara 3D orbital varios ángulos
    try: cmd({'cmd':'console','text':'$details on'},60)
    except Exception: pass
    time.sleep(2)
    cmd({'cmd':'hotkey','key':'f9'},60); time.sleep(3); shot(f'{fase}-orbital-0-frente-lejos')
    for i,(x1,x2) in enumerate([(640,900),(640,900),(640,900),(640,900)],1):
        cmd({'cmd':'drag-ui','x':x1,'y':360,'to_x':x2,'to_y':360,'button':'middle'},60); time.sleep(2); shot(f'{fase}-orbital-{i}-giro-lejos')
    cmd({'cmd':'drag-ui','x':640,'y':500,'to_x':640,'to_y':220,'button':'middle'},60); time.sleep(2); shot(f'{fase}-orbital-5-inclinada-lejos')
    cmd({'cmd':'hotkey','key':'f11'},60); time.sleep(2)
    paseo(fase)
    st=state(); res[fase]={k:st.get(k) for k in ('scene','map_name','position','hp','equipment')}
    cerrar(); time.sleep(3)

finally:
    json.dump(res, open(f'{OUT}/resultados.json', 'w'), indent=1, ensure_ascii=False)
    cerrar()
    srv.terminate()
    try: srv.wait(timeout=20)
    except Exception: srv.kill()
    for dst, bak in tex_bak:
        if os.path.exists(bak): shutil.copy2(bak, dst)
    for f, antes in nombres_antes.items():
        bak = f'{RUN}/Data/{f}.respaldo-offline21b'
        if os.path.exists(bak): shutil.copy2(bak, f'{RUN}/Data/{f}')
    print('texturas+nombres restaurados',
          {f: sha(f'{RUN}/Data/{f}') == v for f, v in nombres_antes.items()},
          [sha(d) == sha(b) for d, b in tex_bak], flush=True)
    psql(f"""
    UPDATE data."Item" i SET "ItemSlot"=b."ItemSlot", "Level"=b."Level", "ItemStorageId"=b."ItemStorageId"
      FROM data."Item_backup_vik" b WHERE i."Id"=b."Id";
    UPDATE data."Character" c SET "PositionX"=b."PositionX","PositionY"=b."PositionY",
      "CurrentMapId"=b."CurrentMapId" FROM data."Character_backup_vik" b WHERE c."Id"=b."Id";
    DELETE FROM data."ItemOptionLink" l USING data."Item" i, data."Character" c
      WHERE l."ItemId"=i."Id" AND c."InventoryId"=i."ItemStorageId" AND c."Name"='testgmDk'
      AND l."Id" NOT IN (SELECT "Id" FROM data."ItemOptionLink_backup_vik");
    UPDATE data."Account" a SET "PasswordHash"=b."PasswordHash"
      FROM data."Account_backup_vik" b WHERE a."Id"=b."Id";
    """)
    ok = psql("""SELECT (SELECT a."PasswordHash"=b."PasswordHash" FROM data."Account" a
      JOIN data."Account_backup_vik" b ON a."Id"=b."Id"),
      (SELECT count(*) FROM data."Item" i JOIN data."Item_backup_vik" b ON i."Id"=b."Id"
       WHERE i."ItemSlot"<>b."ItemSlot" OR i."Level"<>b."Level" OR i."ItemStorageId"<>b."ItemStorageId"),
      (SELECT c."PositionX"||','||c."PositionY" FROM data."Character" c WHERE c."Name"='testgmDk');""", tuples=True)
    print('restaurado hash_igual|items_distintos|posicion =', ok, flush=True)
print('FIN')
