import struct
def parse_bmd(path):
    d=open(path,'rb').read(); assert d[:3]==b'BMD'; ver=d[3]; assert ver==10, ver
    name=d[4:36].split(b'\0')[0].decode('latin1')
    nm,nb,na=struct.unpack_from('<hhh',d,36); p=42; meshes=[]
    for i in range(nm):
        nv,nn,nt,ntr,tex=struct.unpack_from('<hhhhh',d,p); p+=10
        verts=[]
        for j in range(nv):
            node,=struct.unpack_from('<h',d,p); pos=struct.unpack_from('<3f',d,p+4); verts.append((node,pos)); p+=16
        p+=nn*20+nt*8+ntr*64
        texname=d[p:p+32].split(b'\0')[0].decode('latin1'); p+=32
        meshes.append(dict(verts=verts,texname=texname,nv=nv,nn=nn,nt=nt,ntr=ntr))
    acts=[]
    for i in range(na):
        keys,lock=struct.unpack_from('<hB',d,p); p+=3
        pos=[]
        if lock and keys>0:
            pos=[struct.unpack_from('<3f',d,p+k*12) for k in range(keys)]; p+=keys*12
        acts.append(dict(keys=keys,lock=lock,positions=pos))
    bones=[]
    for i in range(nb):
        dummy=d[p]; p+=1
        if dummy:
            bones.append(dict(name=f'dummy{i}',parent=-2,dummy=True,actions=[])); continue
        bname=d[p:p+32].split(b'\0')[0].decode('latin1'); p+=32
        parent,=struct.unpack_from('<h',d,p); p+=2
        bacts=[]
        for a in acts:
            k=a['keys']
            if k>0:
                pos=[struct.unpack_from('<3f',d,p+j*12) for j in range(k)]; p+=k*12
                rot=[struct.unpack_from('<3f',d,p+j*12) for j in range(k)]; p+=k*12
            else: pos=rot=[]
            bacts.append(dict(pos=pos,rot=rot))
        bones.append(dict(name=bname,parent=parent,dummy=False,actions=bacts))
    assert p==len(d),(p,len(d))
    return dict(name=name,meshes=meshes,bones=bones,actions=acts)

import math
def euler_quat(a):
    # AngleQuaternion: R = Rz(z) * Ry(y) * Rx(x)
    sr,sp,sy=math.sin(a[0]/2),math.sin(a[1]/2),math.sin(a[2]/2)
    cr,cp,cy=math.cos(a[0]/2),math.cos(a[1]/2),math.cos(a[2]/2)
    return (sr*cp*cy-cr*sp*sy, cr*sp*cy+sr*cp*sy, cr*cp*sy-sr*sp*cy, cr*cp*cy+sr*sp*sy)
