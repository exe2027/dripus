#!/usr/bin/env python3
"""BFS desde llegada segura a cada spawn/NPC/portal usando .att servidor final."""
import json, numpy as np
from collections import deque
MAPS=[("01-valle-quests-capital",0,(128,130)),("02-cumbres-heladas",2,(128,228)),
("03-ciudad-sumergida",7,(128,238)),("04-selva-oscura",33,(48,128)),
("05-desierto-ceniza",8,(60,215)),("06-islas-del-cielo",10,(128,218)),
("07-volcan-infernal",38,(215,235)),("08-mazmorra-inframundo",1,(128,238))]
sp=json.load(open('spawns.json')); out={}
for slug,mid,start in MAPS:
    att=np.frombuffer(open(f'integracion/terrain_map{mid}_server.att','rb').read()[3:],dtype=np.uint8).reshape(256,256)
    walk=(att==0)|(att==1)
    seen=np.zeros((256,256),bool); dq=deque([start]); seen[start[1],start[0]]=True
    while dq:
        x,y=dq.popleft()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny=x+dx,y+dy
            if 0<=nx<256 and 0<=ny<256 and walk[ny,nx] and not seen[ny,nx]:
                seen[ny,nx]=True; dq.append((nx,ny))
    d=sp[slug]; bad=[]
    for kind in ('zonas_spawn','npc','portales'):
        for z in d[kind]:
            x,y=z['x'],z['y']
            # alcanzable si centro o algun tile caminable en radio 4 visto
            ok=any(seen[yy,xx] for yy in range(max(0,y-4),min(256,y+5)) for xx in range(max(0,x-4),min(256,x+5)))
            if not ok: bad.append((kind,z.get('zona') or z.get('nombre') or z.get('destino'),x,y))
    total=sum(len(d[k]) for k in ('zonas_spawn','npc','portales'))
    out[slug]={'map_id':mid,'objetivos':total,'inalcanzables':bad,
               'caminable_alcanzable_pct':round(100*seen.sum()/max(1,walk.sum()),1)}
    print(slug,mid,f"{total-len(bad)}/{total} objetivos", 'inalcanzables=',bad,
          'caminable alcanzado %=',out[slug]['caminable_alcanzable_pct'])
json.dump(out,open('integracion/conectividad.json','w'),ensure_ascii=False,indent=1)
