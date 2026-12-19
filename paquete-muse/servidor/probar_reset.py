#!/usr/bin/env python3
import json, socket, time, os
SOCK='/tmp/dripus-fase3.sock'; CAP='/home/hatch/workspace/openmu-test/reglas/capturas'
os.makedirs(CAP, exist_ok=True)
def cmd(o, timeout=120):
    s=socket.socket(socket.AF_UNIX); s.settimeout(timeout); s.connect(SOCK)
    f=s.makefile('rw'); f.write(json.dumps(o)+'\n'); f.flush()
    line=f.readline(); s.close()
    r=json.loads(line) if line else {}
    print(o['cmd'], json.dumps(r)[:500], flush=True); return r
print(cmd({'cmd':'ping'}))
cmd({'cmd':'login','account':'test400','password':'<clave-cuenta-plantilla-openmu>'}); time.sleep(4)
cmd({'cmd':'screenshot','out':f'{CAP}/reset-01-seleccion.png'})
cmd({'cmd':'select-char','slot':1}); time.sleep(6)
cmd({'cmd':'state'})
cmd({'cmd':'screenshot','out':f'{CAP}/reset-02-mundo-400.png'})
cmd({'cmd':'say','text':'/reset'}); time.sleep(6)
cmd({'cmd':'state'})
cmd({'cmd':'screenshot','out':f'{CAP}/reset-03-tras-reset.png'})
print('FIN')
