#!/usr/bin/env python3
"""Cliente real serial: login, mundo, teleport plaza NPC, capturas. Credencial por env."""
import json, os, re, socket, subprocess, time
BASE='/home/hatch/workspace/openmu-test'; OUT=f'{BASE}/npc-mazat-piloto/capturas'
SOCK='/tmp/dripus-npc-mazat.sock'
# credencial de prueba local leida del script historico, nunca impresa ni subida
src=open(f'{BASE}/mockups-completos/video-cliente-corregido/grabar.py').read()
acc=re.search(r"'account':'([^']+)'",src).group(1); pw=re.search(r"'password':'([^']+)'",src).group(1)
for p in [SOCK]:
    try: os.unlink(p)
    except FileNotFoundError: pass
xvfb=subprocess.Popen(['Xvfb',':98','-screen','0','1280x960x24'],stdout=open(f'{OUT}/xvfb.log','w'),stderr=subprocess.STDOUT)
time.sleep(2)
env=dict(os.environ,DISPLAY=':98',MU_DATA_OVERLAY=f'{BASE}/npc-mazat-piloto/overlay-npc',
         MU_CONTROL_SOCKET=SOCK,LD_LIBRARY_PATH='/home/hatch/workspace/tools-bin/libs/usr/lib/x86_64-linux-gnu')
client=subprocess.Popen(['./Main'],cwd=f'{BASE}/MuMain/out/build/linux-x64-mueditor/src/Release',
                        env=env,stdout=open(f'{OUT}/cliente.log','w'),stderr=subprocess.STDOUT)
def cmd(o,t=180):
    s=socket.socket(socket.AF_UNIX); s.settimeout(t); s.connect(SOCK)
    f=s.makefile('rw'); f.write(json.dumps(o)+'\n'); f.flush(); line=f.readline(); s.close()
    r=json.loads(line) if line else {}; print(o['cmd'],json.dumps(r)[:400],flush=True); return r
try:
    for i in range(60):
        try:
            if cmd({'cmd':'ping'},5): break
        except Exception: print('esperando cliente',flush=True)
        if client.poll() is not None: raise SystemExit(f'cliente murio rc={client.returncode}')
        time.sleep(5)
    for i in range(40):
        r=cmd({'cmd':'scene'},120); time.sleep(3)
        if 'login' in json.dumps(r): break
    cmd({'cmd':'click-ui','x':640,'y':480},60); time.sleep(3)
    cmd({'cmd':'login','account':acc,'password':pw},180); time.sleep(6)
    cmd({'cmd':'screenshot','out':f'{OUT}/08-cliente-seleccion.png'},60)
    sel=cmd({'cmd':'select-char','slot':1},180); time.sleep(9)
    cmd({'cmd':'screenshot','out':f'{OUT}/09-cliente-mundo.png'},60)
    # plaza Capital cerca NPC herrero (coords usadas en v13)
    cmd({'cmd':'teleport','x':128,'y':112,'map':0},120); time.sleep(8)
    cmd({'cmd':'screenshot','out':f'{OUT}/10-cliente-plaza-npc.png'},60); time.sleep(2)
    cmd({'cmd':'teleport','x':124,'y':108,'map':0},120); time.sleep(8)
    cmd({'cmd':'screenshot','out':f'{OUT}/11-cliente-npc-cerca.png'},60)
    print('STATE',json.dumps(cmd({'cmd':'state'},60))[:600],flush=True)
finally:
    try: cmd({'cmd':'quit'},20)
    except Exception: pass
    time.sleep(3)
    if client.poll() is None: client.terminate()
    xvfb.terminate()
print('FIN')
