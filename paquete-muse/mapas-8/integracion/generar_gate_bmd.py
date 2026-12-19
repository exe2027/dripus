#!/usr/bin/env python3
"""Escribe los 20 portales Dripus (indices 400-419) en Data/gate.bmd de ambas copias.
El cliente envia el indice de gate.bmd; el servidor busca EnterGate.Number = indice."""
import json, os, shutil, struct
MAPS={"01-valle-quests-capital":0,"02-cumbres-heladas":2,"03-ciudad-sumergida":7,
"04-selva-oscura":33,"05-desierto-ceniza":8,"06-islas-del-cielo":10,
"07-volcan-infernal":38,"08-mazmorra-inframundo":1}
DEST={"01-valle-quests-capital":["02-cumbres-heladas","04-selva-oscura","05-desierto-ceniza","03-ciudad-sumergida"],
"02-cumbres-heladas":["01-valle-quests-capital","03-ciudad-sumergida","06-islas-del-cielo"],
"03-ciudad-sumergida":["01-valle-quests-capital","04-selva-oscura"],
"04-selva-oscura":["01-valle-quests-capital","05-desierto-ceniza","08-mazmorra-inframundo"],
"05-desierto-ceniza":["01-valle-quests-capital","07-volcan-infernal","06-islas-del-cielo"],
"06-islas-del-cielo":["01-valle-quests-capital","07-volcan-infernal"],
"07-volcan-infernal":["01-valle-quests-capital","08-mazmorra-inframundo"],
"08-mazmorra-inframundo":["01-valle-quests-capital"]}
sp=json.load(open(os.path.join(os.path.dirname(__file__),'..','spawns.json')))
entries=[]; no=399
for slug,dests in DEST.items():
    for portal,dest in zip(sp[slug]["portales"],dests):
        no+=1; entries.append((no,MAPS[slug],portal["x"],portal["y"],portal["nivel_requerido"],dest))
# Target: primer gate del mapa destino (para que gt->Map sea el destino)
first={}
for no,mp,x,y,lvl,dest in entries: first.setdefault(mp,no)
code=bytes([0xFC,0xCF,0xAB])
def bux(b): return bytes(v^code[i%3] for i,v in enumerate(b))
for base in ("$DRIPUS_DATA",
             "$DRIPUS_DATA"):
    path=os.path.join(os.path.expanduser(base),"gate.bmd")
    data=bytearray(open(path,'rb').read())
    bak=os.path.expanduser("~/workspace/openmu-test/mapas-8/respaldo-antes-integracion/gate.bmd")
    if not os.path.exists(bak): shutil.copy(path,bak)
    for no,mp,x,y,lvl,dest in entries:
        rec=struct.pack('<6BHBxHH',1,mp,max(x-1,0),max(y-1,0),min(x+1,255),min(y+1,255),
                        first[MAPS[dest]],0,lvl,400)
        assert len(rec)==14
        data[no*14:(no+1)*14]=bux(rec)
    open(path,'wb').write(data); print(path,'ok')
print(entries)
