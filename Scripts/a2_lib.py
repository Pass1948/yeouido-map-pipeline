"""A2 모델 도구: ymlib(MB)에 재질판 상자와 새 재질을 더한다"""
import sys;sys.path.insert(0,'C:/Users/user/Documents/YeouidoMap_Work/Scripts')
from ymlib import *
import json
from mathutils import noise as mn
LAY=json.load(open(W+'Export/trim_layout.json',encoding='utf-8'));ST={s['name']:(k,s['v_min'],s['v_max'],s['height_m']) for k,v in LAY['sheets'].items() for s in v['strips']}
BOLT={n:i for i,n in enumerate([s for s in LAY['sheets']['YM_TrimA']['strips'] if s['name']=='bolts'][0]['cell_names'])}
for n in('YM_TrimA','YM_TrimB','YM_Road_V2','YM_Walk_V2','YM_Plaza_V2','YM_Curb_V2','YM_Tactile_V2','YM_Bark_V2','YM_Soil_V2'):MATS[n]=dict(tex=n)
for n in('YM_Blossom_V2','YM_Plants_V2','YM_GroundDecal_V2'):MATS[n]=dict(tex=n,cutout=1)
DEC=json.load(open(W+'Scripts/a2_tmp/decals.json'))
def strip_uv(q,lo,hi,Lx,Vx,st,u0=0.,ufit=None,part=None):
    """q: 면 꼭짓점 좌표. Lx=긴 축, Vx=짧은 축. 규칙은 trim_layout.json 'how' 와 같다"""
    _,v0,v1,hm=ST[st];sh=hi[Vx]-lo[Vx];o=[]
    if part:v0,v1=v0+(v1-v0)*part[0],v0+(v1-v0)*part[1];hm*=part[1]-part[0]
    if sh>=.45*hm:s=hm/max(sh,1e-5);fv=lambda p:v0+(p[Vx]-lo[Vx])/max(sh,1e-5)*(v1-v0)
    else:s=1.;fv=lambda p:v1-(hi[Vx]-p[Vx])/hm*(v1-v0)
    if s<1:s=max(s,.45)
    for p in q:
        u=(ufit[0]+(p[Lx]-lo[Lx])/max(hi[Lx]-lo[Lx],1e-5)*(ufit[1]-ufit[0])) if ufit else p[Lx]*s/2+u0
        o.append((u,fv(p)))
    return o
_u=[0.]
def tbox(m,size,c,st,r=.008,seg=2,rot=None,L=None,u0=None,ufit=None,g=.45,faces=None,taper=None,part=None,drop=()):
    """재질판 상자. L=긴 축(0,1,2). faces={축:띠} 로 축별 띠를 바꾼다. drop=[(축,부호)] 안 보이는 면 삭제"""
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        v.co=Vector([v.co[i]*size[i] for i in range(3)])
        if taper and v.co.z>0:v.co.x*=taper[0];v.co.y*=taper[1]
    r=min(r,min(size)*.45)
    if drop:
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if any(f.normal[a]*s>.9 for a,s in drop)],context='FACES_ONLY')
    if r>0:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if len(e.link_faces)==2],offset=r,segments=seg,profile=.5,affect='EDGES')
    bm.normal_update();bm.verts.index_update();vs=[v.co.copy() for v in bm.verts];hi=[s/2 for s in size];lo=[-s/2 for s in size];L=int(np.argmax(size)) if L is None else L
    if u0 is None:_u[0]=(_u[0]+.382)%1;u0=_u[0]
    by={}
    for f in bm.faces:
        n=[abs(x) for x in f.normal];n[L]*=1.02;k=n.index(max(n));ax=[a for a in range(3) if a!=k]
        if L in ax:Lx=L;Vx=[a for a in ax if a!=L][0]
        else:Lx,Vx=(ax if size[ax[0]]>=size[ax[1]] else ax[::-1])
        s=(faces or {}).get(k,st);uf=ufit if (k!=L and s==st) else None;by.setdefault(ST[s][0],[]).append(([v.index for v in f.verts],strip_uv([v.co for v in f.verts],lo,hi,Lx,Vx,s,u0+k*.21,uf,part if s==st else None)))
    bm.free();M=rot or Matrix.Identity(3);c=Vector(c);P=[M@v+c for v in vs]
    if len(by)==1:
        k,l=next(iter(by.items()));m.raw(P,[a for a,_ in l],[b for _,b in l],k,g)
    else:
        first=True;o=len(m.v)
        for k,l in by.items():
            if first:m.raw(P,[a for a,_ in l],[b for _,b in l],k,g);first=False
            else:
                mi=m.mi(k)
                for a,b in l:m.f.append([o+i for i in a]);m.uv.append(b);m.m.append(mi)
def tlathe(m,prof,n,c,st,rot=None,g=.4,turns=None,capb=False,capt=True):
    k,v0,v1,hm=ST[st];Ls=[0]
    for a,b in zip(prof,prof[1:]):Ls.append(Ls[-1]+math.dist(a,b))
    R_=max(p[0] for p in prof);tu=turns or max(.03,2*math.pi*R_/2);vs=[];fs=[];uv=[];M=rot or Matrix.Identity(3);c=Vector(c)
    for r,z in prof:
        for i in range(n):a=2*math.pi*i/n;vs.append(M@Vector((r*math.cos(a),r*math.sin(a),z))+c)
    f=lambda i,j:(i/n*tu,v0+(v1-v0)*(.06+.88*Ls[j]/Ls[-1]))
    for j in range(len(prof)-1):
        for i in range(n):q=(i+1)%n;fs.append([j*n+i,j*n+q,(j+1)*n+q,(j+1)*n+i]);uv.append([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)])
    for ok,j,rev in((capb,0,1),(capt,len(prof)-1,0)):
        if ok:
            q=[j*n+i for i in range(n)];w=[(tu*.5+.02*math.cos(2*math.pi*i/n),v0+(v1-v0)*(.5+.3*math.sin(2*math.pi*i/n))) for i in range(n)];fs.append(q[::-1] if rev else q);uv.append(w[::-1] if rev else w)
    m.raw(vs,fs,uv,k,g)
def ttube(m,pts,rad,n,st,g=.35,cap=True):
    a=len(m.f);k,v0,v1,hm=ST[st];m.tube(pts,rad,n,k,g=g,cap=cap,us=1,vs_=.5)
    for i in range(a,len(m.f)):m.uv[i]=[(q[1],v0+(v1-v0)*(.12+.76*abs(((q[0]*2)%2)-1) if q[0]<=1 else .5)) for q in m.uv[i]]
def bolt(m,c,r,kind,nrm=(0,-1,0),h=None,n=10,g=0):
    """볼트 머리: 낮은 원뿔대 + 윗면에 그린 홈"""
    i=BOLT[kind];_,v0,v1,_=ST['bolts'];vc=(v0+v1)/2;uc=(i+.5)/16;h=h or r*.35;z=Vector(nrm).normalized();x=z.orthogonal().normalized()
    if abs(z.y)>.9:x=Vector((1,0,0))
    y=z.cross(x);R_=38/2048;vs=[];fs=[];uv=[];c=Vector(c)
    for rr,hh in((1.,0),(.92,.7),(.66,1.)):
        for j in range(n):a=2*math.pi*j/n;vs.append(c+(x*math.cos(a)+y*math.sin(a))*r*rr+z*h*hh)
    U=lambda j,rr:(uc+R_*rr*math.cos(2*math.pi*j/n),vc+R_*rr*math.sin(2*math.pi*j/n))
    for a,(p,q) in enumerate(((1.,.92),(.92,.66))):
        for j in range(n):k=(j+1)%n;fs.append([a*n+j,a*n+k,(a+1)*n+k,(a+1)*n+j]);uv.append([U(j,p),U(j+1,p),U(j+1,q),U(j,q)])
    fs.append([2*n+j for j in range(n)]);uv.append([U(j,.66) for j in range(n)]);m.raw(vs,fs,uv,'YM_TrimA',g)
def decal(m,name,c,rot=0.,scale=1.,z=.002,size=None,n=1,hfun=None,mt='YM_GroundDecal_V2'):
    d=DEC[name];u0,v0,u1,v1=d['uv'];w,h=size or d['size_m'];w*=scale;h*=scale;ca,sa=math.cos(rot),math.sin(rot);vs=[];uv=[];fs=[]
    for j in range(n+1):
        for i in range(n+1):
            a,b=(i/n-.5)*w,(j/n-.5)*h;x,y=c[0]+a*ca-b*sa,c[1]+a*sa+b*ca;vs.append((x,y,(hfun(x,y) if hfun else c[2])+z));uv.append((u0+(u1-u0)*i/n,v0+(v1-v0)*j/n))
    for j in range(n):
        for i in range(n):a=j*(n+1)+i;fs.append([a,a+1,a+n+2,a+n+1])
    m.raw(vs,fs,[[uv[i] for i in f] for f in fs],mt,0,0,[(0,0,1)]*len(vs),[1]*len(vs))
def tris(ob):return sum(len(p.vertices)-2 for p in ob.data.polygons)
