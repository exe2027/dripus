#!/usr/bin/env python3
"""Montaje serial Dripus: GLB pintado -> overlay cliente (ModelFiles.json).
NO lanza cliente ni servidor. Un solo lock /tmp/dripus-client.lock (el mismo
de sets-cliente/corrida_sets.py) para no pisar una corrida en curso.
Uso:
  python3 montaje.py --listar
  python3 montaje.py --dry-run --montar viking5
  python3 montaje.py --montar viking5            # 5 piezas -> slots 7/8/9/10/11 _29
  python3 montaje.py --serie objetos-mapa,alas   # en serie, un lock
  python3 montaje.py --montar lote30-cliente:shadow-knight-03
Grupos: viking5, viking5-solo-ropa, piloto-corregido10, lote30, lote30-cliente,
        sets-cliente13, objetos-mapa, alas
Los GLB sin skin (fusionados/piezas) se RECHAZAN salvo --forzar: primero
skinning sobre plantilla shadow_pecho_v3 (sets-cliente/skinning_all.py).
Tras montar, la captura la hace la corrida serial existente:
  python3 sets-cliente/corrida_sets.py <set>   (con OVERLAY apuntando aqui)
OJO conocido: en lote30, set_actual.glb (MODEL_ITEM_8_29) NO se vio en cliente;
depurar eso antes de dar por bueno cualquier montaje de set fusionado.
"""
import argparse, fcntl, hashlib, json, os, shutil, struct, sys, time
BASE='/home/hatch/workspace/openmu-test'
OUT=f'{BASE}/reemplazo-continuo'; OV=f'{OUT}/overlay'
PIEZA={'casco':'MODEL_ITEM_7_29','armadura':'MODEL_ITEM_8_29','pantalon':'MODEL_ITEM_9_29',
       'guantes':'MODEL_ITEM_10_29','botas':'MODEL_ITEM_11_29'}
ALAS=[('mago_oscuro','MODEL_ITEM_12_1','MODEL_ITEM_12_37'),('caballero_oscuro','MODEL_ITEM_12_2','MODEL_ITEM_12_36'),
      ('elfa','MODEL_ITEM_12_0','MODEL_ITEM_12_38'),('caballero','MODEL_ITEM_12_6','MODEL_ITEM_12_39'),
      ('vikingo','MODEL_ITEM_13_30','MODEL_ITEM_12_40'),('bruja','MODEL_ITEM_12_41','MODEL_ITEM_12_43'),
      ('orco','MODEL_ITEM_12_49','MODEL_ITEM_12_50')]
OBJ=[40,44,45,46,50,51,52,59,90,91,96,97,98,99,140,141,150,151,152,153]
PILOTO10=['shadow-knight-01','shadow-knight-02','dark-sage-01','dark-sage-02','elf-huntress-01',
          'elf-huntress-02','ice-knight-01','viking-01','orc-brute-01','witch-01']
def E(id_,src,modelo,dest,estado): return dict(id=id_,src=src,modelo=modelo,dest=dest,estado=estado)
def manifest():
    m={}
    m['viking5']=[E(f'viking5:{p}',f'{BASE}/sets-masa/ropa-sola/proceso-3d/piloto-pintado/glb-pintado/viking-01-{p}.glb',
                    mod,f'Item/viking01_{p}.glb','requiere_skinning') for p,mod in PIEZA.items()]
    m['viking5-solo-ropa']=[E(f'viking5-solo-ropa:{p}',f'{BASE}/sets-masa/viking01-solo-ropa/piezas/viking01-{p}.glb',
                    mod,f'Item/viking01_{p}.glb','requiere_skinning') for p,mod in PIEZA.items()]
    m['piloto-corregido10']=[E(f'piloto-corregido10:{s}',f'{BASE}/sets-masa/piloto-corregido/glb-pintado/{s}.glb',
                    'MODEL_ITEM_8_29','Item/set_actual.glb','requiere_skinning') for s in PILOTO10]
    lote=PILOTO10+[f'shadow-knight-{i:02d}' for i in range(3,23)]
    m['lote30']=[E(f'lote30:{s}',f'{BASE}/sets-masa/lote30-pintado/glb-pintado/{s}.glb',
                    'MODEL_ITEM_8_29','Item/set_actual.glb','requiere_skinning') for s in lote]
    m['lote30-cliente']=[E(f'lote30-cliente:{s}',f'{BASE}/sets-masa/lote30-pintado/glb-cliente/{s}.glb',
                    'MODEL_ITEM_8_29','Item/set_actual.glb','listo_cliente') for s in
                    ('shadow-knight-03','shadow-knight-15','shadow-knight-22')]
    m['sets-cliente13']=[E(f'sets-cliente13:{s}',f'{BASE}/sets-cliente/glb-cliente/{s}.glb',
                    'MODEL_ITEM_8_29','Item/set_actual.glb','listo_cliente') for s in
                    PILOTO10+['negro-dorado','marfil-carmesi','adamantine']]
    m['objetos-mapa']=[E(f'objetos-mapa:{n}',f'{BASE}/handpainted-mapas-v2/overlay/Data/Object/objeto-{n}.glb',
                    f'MODEL_OBJECT_{n}',f'Object/objeto-{n}.glb','listo_objeto') for n in OBJ]
    m['alas']=[E(f'alas:{c}-{t}',f'{BASE}/fase3-capas/overlay/Data/Item/{c}_alas_{t}.glb',mod,
                    f'Item/{c}_alas_{t}.glb','listo_cliente')
               for c,evo,epi in ALAS for t,mod in (('evo1',evo),('epico',epi))]
    return m
def glb_info(p):
    d=open(p,'rb').read(); ln=struct.unpack('<I',d[12:16])[0]
    j=json.loads(d[20:20+ln])
    return dict(bytes=len(d),skins=len(j.get('skins',[])),anims=len(j.get('animations',[])),
                imgs=len(j.get('images',[])),sha=hashlib.sha256(d).hexdigest()[:12])
def seed_modelfiles():
    dst=f'{OV}/Data/Models/ModelFiles.json'
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst),exist_ok=True)
        shutil.copy2(f'{BASE}/sets-cliente/overlay/Data/Models/ModelFiles.json',dst)
    return dst
def montar(entradas,dry,forzar):
    mf=None if dry else seed_modelfiles()
    datos=json.load(open(mf)) if mf else {'models':[]}
    por={x['model']:x for x in datos['models']}
    hecho=[]
    for e in entradas:  # en serie, uno tras otro, bajo el mismo lock
        if not os.path.exists(e['src']): print('FALTA',e['id'],e['src']); continue
        info=glb_info(e['src'])
        if e['estado']=='requiere_skinning' and not forzar:
            print('RECHAZADO sin skin (usar skinning_all.py o --forzar):',e['id'],info); continue
        print(('DRY ' if dry else 'MONTA ')+f"{e['id']} -> {e['modelo']} = {e['dest']} {info}",flush=True)
        if dry: hecho.append({**e,**info,'dry':True}); continue
        dst=f"{OV}/Data/{e['dest']}"; os.makedirs(os.path.dirname(dst),exist_ok=True)
        shutil.copy2(e['src'],dst)
        if e['modelo'] in por: por[e['modelo']]['file']=e['dest']
        else: datos['models'].append({'model':e['modelo'],'file':e['dest'],'actions':{}})
        hecho.append({**e,**info})
    if not dry:
        json.dump(datos,open(mf,'w'),indent=1)
        est=f'{OUT}/estado.json'; prev=json.load(open(est)) if os.path.exists(est) else []
        json.dump(prev+hecho,open(est,'w'),indent=1,ensure_ascii=False)
    return hecho
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--listar',action='store_true')
    ap.add_argument('--dry-run',action='store_true'); ap.add_argument('--forzar',action='store_true')
    ap.add_argument('--montar'); ap.add_argument('--serie')
    a=ap.parse_args(); m=manifest()
    if a.listar or not (a.montar or a.serie):
        for g,es in m.items():
            ok=sum(os.path.exists(e['src']) for e in es)
            print(f"{g}: {ok}/{len(es)} en disco, estado={es[0]['estado']}, modelo={es[0]['modelo']}")
        return
    grupos=(a.serie or a.montar).split(',')
    entradas=[]
    for g in grupos:
        if ':' in g:
            grp,sid=g.split(':',1); entradas+=[e for e in m[grp] if e['id']==g]
        else: entradas+=m[g]
    lock=open('/tmp/dripus-client.lock','w')
    for _ in range(120):
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB); break
        except BlockingIOError: print('esperando flock cliente...',flush=True); time.sleep(15)
    else: raise SystemExit('flock cliente ocupado 30 min')
    print('flock ok; montaje serial de',len(entradas),'entradas (sin lanzar cliente)')
    montar(entradas,a.dry_run,a.forzar)
    print('FIN montaje. Overlay:',OV)
if __name__=='__main__': main()
