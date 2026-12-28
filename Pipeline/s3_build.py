"""4단계: layout_X_Y.json → 칸 FBX. blender -b --factory-startup -P s3_build.py -- 5,5 (환경 변수 YM_MAP=맵 이름)   (맵 02 부품 2_C_lib 재사용, 항상 탑뷰 거리라 중간 단계(lod 1)만 만든다)"""
import sys,os,json,math,random,importlib;W_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/';M_=W_+'Maps/'+os.environ['YM_MAP']+'/';G_=M_+'Gen';sys.path.insert(0,W_+'Scripts')
_l=importlib.import_module('2_C_lib');globals().update({k:v for k,v in _l.__dict__.items() if not k.startswith('__')});PT=importlib.import_module('1b_C_parts')
from mathutils.geometry import tessellate_polygon
C=json.load(open(M_+'map.json',encoding='utf8'));A_=sys.argv[sys.argv.index('--')+1:];T_='_'.join(A_[0].split(','));PI,PN=map(int,(A_[1] if len(A_)>1 else '0/1').split('/'));L_=json.load(open(G_+'/layout_%s.json'%T_,encoding='utf8'));R_=L_['R']
for n in('YM_2B_Ground','YM_Plaza_V2','YM_Walk_V2','YM_Road_V2','YM_Curb_V2','YM_Tactile_V2'):MATS.setdefault(n,dict(tex=n))
UP=[(0,0,1)];OBS=[];rep={}
def tris(loops):
    P=[p for l in loops for p in l];return P,[t if area2([P[i] for i in t])>0 else t[::-1] for t in tessellate_polygon([[Vector((*p,0)) for p in l] for l in loops])]
def cutb(Q,o,d,lo,hi):
    f=lambda p:(p[0]-o[0])*d[0]+(p[1]-o[1])*d[1]
    for v,s in((lo,1),(hi,-1)):
        R=[]
        for i in range(len(Q)):
            a,b=Q[i-1],Q[i];fa,fb=(f(a)-v)*s,(f(b)-v)*s
            if (fa>=0)!=(fb>=0):t=fa/(fa-fb);R.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if fb>=0:R.append(b)
        Q=R
        if len(Q)<3:return []
    return Q
def fill(m,loops,z,mt,uvf,G=60.):
    """평평한 면. 60m 격자로 나눠 너무 긴 삼각형(충돌 계산이 불안정해진다)을 막는다. 이웃 삼각형은 같은 모서리를 같은 자리에서 자르므로 틈이 없다"""
    P,T=tris(loops);a=0
    for t in T:
        q=[P[i] for i in t]
        if abs(area2(q))<1e-5:continue
        for i in range(math.floor(min(p[0] for p in q)/G),math.ceil(max(p[0] for p in q)/G)):
            A=cutb(q,(0,0),(1,0),i*G,(i+1)*G)
            if not A:continue
            for j in range(math.floor(min(p[1] for p in A)/G),math.ceil(max(p[1] for p in A)/G)):
                Q=cutb(A,(0,0),(0,1),j*G,(j+1)*G);Q=[p for k,p in enumerate(Q) if math.dist(p,Q[k-1])>1e-4];F=[(0,k,k+1) for k in range(1,len(Q)-1) if area2([Q[0],Q[k],Q[k+1]])>1e-6]
                if F:m.raw([(*p,z) for p in Q],[list(f) for f in F],[[uvf(*Q[k]) for k in f] for f in F],mt,0,0,UP*len(Q),[1]*len(Q));a+=sum(area2([Q[k] for k in f]) for f in F)
    b=sum(area2(l) for l in loops);assert abs(a-b)<.001*abs(b)+1,('채우기 넓이가 다르다',z,mt,a,b)
def bands(m,loops,z,mt,v0,v1,h,ul,ang=0.,alt=True,g=0):
    """띠 그림(세로로 이어지지 않는 텍스처)을 h 폭 줄로 나눠 깐다"""
    u=(math.cos(ang),math.sin(ang));n=(-u[1],u[0]);P,T=tris(loops);ds=[p[0]*n[0]+p[1]*n[1] for p in P]
    for k in range(math.floor(min(ds)/h),math.ceil(max(ds)/h)):
        for t in T:
            Q=cutb([P[i] for i in t],(0,0),n,k*h,(k+1)*h)
            if Q and area2(Q)>1e-4:
                def uv(p):f=(p[0]*n[0]+p[1]*n[1])/h-k;f=1-f if alt and k%2 else f;return((p[0]*u[0]+p[1]*u[1])/ul+(k*.37)%1,v0+(v1-v0)*f)
                Q=[p for i,p in enumerate(Q) if math.dist(p,Q[i-1])>1e-4];F=[(0,i,i+1) for i in range(1,len(Q)-1) if area2([Q[0],Q[i],Q[i+1]])>1e-6] # 삼각형으로 내보내 Unity가 가는 다각형을 버리지 않게
                if F:m.raw([(*p,z) for p in Q],[list(f) for f in F],[[uv(Q[i]) for i in f] for f in F],mt,g,0,UP*len(Q),[1]*len(Q))
def edge(p,q):return any(abs(p[i]-s*R_)<.6 and abs(q[i]-s*R_)<.6 for i in(0,1) for s in(1,-1))
def dense(l,g=60.):
    """긴 변을 g 이하로 나눈다"""
    o=[]
    for i in range(len(l)):
        a,b=l[i],l[(i+1)%len(l)];n=max(1,math.ceil(math.dist(a,b)/g));o+=[tuple(a[k]+(b[k]-a[k])*j/n for k in(0,1)) for j in range(n)]
    return o
def rim(m,loop,prof):loop=dense(loop);ring(m,loop,prof,.3,faces=[i for i in range(len(loop)) if not edge(loop[i],loop[(i+1)%len(loop)])])
def tile(x,y):
    N=L_['nt'];f=lambda v,q:q+min(N-1,max(0,int((v+L_['half'])//L_['tile_m'])));return f(x,L_['tile'][0]),f(-y,L_['tile'][1])
def split(m,n):
    """바닥은 구역 전체를 한 번에 만든 뒤 면을 칸별로 나눈다. 면을 자르지 않으므로 칸 사이가 벌어질 수 없다"""
    by={}
    for i,f in enumerate(m.f):c=sum((m.v[j] for j in f),Vector())/len(f);by.setdefault(tile(c.x,c.y),[]).append(i)
    tot=0
    for (x,y),I in sorted(by.items()):
        q=MB();q.mats=list(m.mats);mp={}
        for i in I:
            for j in m.f[i]:
                if j not in mp:mp[j]=len(q.v);q.v.append(m.v[j]);q.g.append(m.g[j]);q.b.append(m.b[j]);q.n.append(m.n[j]);q.ao.append(m.ao[j])
            q.f.append([mp[j] for j in m.f[i]]);q.uv.append(m.uv[i]);q.m.append(m.m[i])
        tot+=len(q.f);add(q,'%s_%d_%d'%(n,x,y),ao=False)
    assert tot==len(m.f)
def add(m,n,**k):
    o=m.build('SM_YP_%s_%s'%(T_,n),**k);OBS.append(o);rep[n]=sum(len(p.vertices)-2 for p in o.data.polygons)
rt=L_['route'][0]['p'];A0=math.atan2(rt[2][1]-rt[1][1],rt[2][0]-rt[1][0]);ca,sa=math.cos(A0),math.sin(A0);rot=lambda x,y:(x*ca+y*sa,-x*sa+y*ca)
Zp,Zw,Zg,Zt=.15,.165,.20,.225;vb=lambda a,b:(1-(b-2)/2048,1-(a+2)/2048)
def ground():
    m=MB();n=int(2*R_/15)
    for i in range(n):
        for j in range(n):
            a=2*R_/n;x,y=-R_+i*a,-R_+j*a;m.raw([(x,y,0),(x+a,y,0),(x+a,y+a,0),(x,y+a,0)],[[0,1,2,3]],[[(q[0]/4,q[1]/4) for q in((x,y),(x+a,y),(x+a,y+a),(x,y+a))]],'YM_Road_V2',0,0,UP*4,[1]*4)
    split(m,'Road');m=MB()
    for l in L_['raised']:
        fill(m,l,Zp,'YM_Plaza_V2',lambda x,y:tuple(v/3 for v in rot(x,y)))
        for q in l:rim(m,q,[(0,-.02,'granite_face'),(0,.19,'granite_cap'),(-.03,.215,'granite_cap'),(-.32,.215,'granite_cap'),(-.34,.14,'granite_cap')])
        for q in l: # 노란 점자띠: 맵 02 와 같은 경계 표시
            q=dense(q);A,B=miter(q,-.75),miter(q,-1.35)
            for i in range(len(q)):
                k=(i+1)%len(q);d=math.dist(q[i],q[k])
                if edge(q[i],q[k]) or d<.05:continue
                m.raw([(*B[i],Zw+.02),(*A[i],Zw+.02),(*A[k],Zw+.02),(*B[k],Zw+.02)],[[0,1,2,3]],[[(.25,0),(.75,0),(.75,d/1.2),(.25,d/1.2)]],'YM_Tactile_V2',0,0,UP*4,[1]*4)
    for l in L_['walk']:fill(m,l,Zw,'YM_Walk_V2',lambda x,y:tuple(v/4 for v in rot(x,y)))
    split(m,'Pave');m=MB();v0,v1=vb(32,800);w0,w1=vb(912,1136)
    for l in L_['park']:
        bands(m,l,Zg,'YM_2B_Ground',v0,v1,3.,8.)
        for q in l:rim(m,q,[(.12,.13,'concrete_edge'),(.12,.27,'granite_cap'),(-.10,.27,'granite_cap'),(-.10,.16,'granite_cap')])
    for l in L_['path']:
        bands(m,l,Zt,'YM_2B_Ground',w0,w1,1.9,8.,.55)
        for q in l:rim(m,q,[(.10,.18,'concrete_edge'),(.10,.27,'granite_cap'),(-.08,.27,'granite_cap'),(-.08,.2,'granite_cap')])
    split(m,'Park')
STY=dict(office=[dict(wall=pp_,edge=pw_,fr='paint_slate',pn='paint_slate',aw=None),dict(wall='paint_blue',edge=pw_,fr='paint_slate',pn='paint_blue',aw=None)],
 stone=[dict(wall='wall_cream',edge='concrete_edge',fr='paint_slate',pn='paint_plain_navy',aw='B'),dict(wall='concrete_plain',edge='concrete_edge',fr='paint_plain_navy',pn='paint_green',aw='A')],
 brown=[dict(wall='brick',edge='concrete_edge',fr='paint_slate',pn='paint_plain_mint',aw='Y')])
if 'brick' not in ST:
    b=[k for k in ST if 'brick' in k or 'terra' in k];STY['brown'][0]['wall']=b[0] if b else 'paint_orange'
def bld(b,k):
    rng=random.Random(b['id']+str(C['seed']));P=[tuple(p) for p in b['poly']];S=STY[b['type']];s=S[k%len(S)];H=C['types'][b['type']]['H'];nf=b['floors'];m=MB();z0=4.6;zt=z0+H*nf;n=len(P);D=((0,1),(0,-1),(1,1));pics=SKY if b['type']=='office' else PANE
    for i in range(n):
        L=math.dist(P[i],P[(i+1)%n])
        # 카메라 방향이 0도로 고정이라(가로 시야 ±31도) 북쪽을 보는 벽은 화면에 나올 수 없다. shortcut: 카메라를 돌리게 되면 이 조건을 뺀다
        north=(P[i][0]-P[(i+1)%n][0])/L>.55
        if L<2.2 or north:on(m,P,i,0,lambda M,L:tbox(M,(L,.1,zt),(L/2,.02,zt/2),s['wall'],0,1,g=.2,drop=((2,-1),(1,1))));continue
        def f0(M,L):
            q=max(1,round((L-1)/3.6));shopfar(M,.5,L-.5,q,WIDE[(i*3+k)%8],s['pn'],pw_,1,.30,3.3,mt='YM_C_Glass');rows(M,.5,L-.5,3.28,4.5,s['pn'],3,-.03,.06,1)
            if s['aw'] and L>8:
                for j in range(0,q,2):
                    M_=MB();awning(M_,(L-1)/q-.3,s['aw'],1);put(M,M_,T4(.65+j*(L-1)/q,0,0))
        on(m,P,i,0,f0)
        if b['type']=='office':on(m,P,i,z0,lambda M,L:cw(M,.4,L-.4,H,nf,max(1,round((L-.8)/3.3)),pics,1,wall=s['wall'],fr=s['fr'],edge=s['edge'],seed=i*3+k,vent=False,sill=False))
        else:
            def f1(M,L):
                q=max(1,round((L-.8)/3.4));w=(L-.8)/q
                for f in range(nf):
                    for j in range(q):M_=MB();bay(M_,w,H,pics[(j*3+f*5+i)%8],'',2,wall=s['wall'],fr=s['fr'],pier=.45,ledge=.18);put(M,M_,T4(.4+j*w,0,f*H))
                    # 발코니 난간판: 아파트로 읽히게
                    for j in range(0,q,2):
                        if b['type']=='stone' and f:tbox(M,(w-.5,.75,.10),(.4+(j+.5)*w,-.42,f*H+.16),'concrete_edge',0,1,L=0,g=.3);tbox(M,(w-.5,.06,.85),(.4+(j+.5)*w,-.78,f*H+.62),pw_,0,1,L=0,g=.35)
            on(m,P,i,z0,f1)
    col=s['edge'] if b['type']!='brown' else s['wall']
    corner_col(m,miter(P,-.18),0,zt,.42,col,8)
    ring(m,P,[(.3,0,'granite_face'),(.3,.32,'granite_cap'),(-.1,.36,e_)],.3);ring(m,P,[(0,4.42,pw_),(.34,4.45,pw_),(.34,4.62,pw_),(-.2,4.66,pw_)],.35)
    ring(m,P,[(0,zt-.1,s['edge']),(.3,zt-.05,s['edge']),(.3,zt+.32,pw_),(.12,zt+.35,pw_),(.12,zt+1.0,pw_),(-.38,zt+1.0,s['edge']),(-.38,zt+.3,s['edge'])],.45)
    # 옥상
    I=miter(P,-.3);c=[sum(p[a] for p in P)/n for a in(0,1)];e=max(range(n),key=lambda i:math.dist(P[i],P[(i+1)%n]));an=math.atan2(P[(e+1)%n][1]-P[e][1],P[(e+1)%n][0]-P[e][0]);mt,v0,v1,hm=ST['wood_planks' if b['type']=='brown' else 'concrete_plain'];zr=zt+.34;(bands(m,[I],zr,mt,v0,v1,2.,4.,an) if b['type']=='brown' else fill(m,[I],zr,'YM_Plaza_V2',lambda x,y:((x*math.cos(an)+y*math.sin(an))/5,(-x*math.sin(an)+y*math.cos(an))/5)))
    u=(math.cos(an),math.sin(an));v=(-u[1],u[0]);X=[(p[0]-c[0])*u[0]+(p[1]-c[1])*u[1] for p in I];Y=[(p[0]-c[0])*v[0]+(p[1]-c[1])*v[1] for p in I];wp=lambda x,y:(c[0]+x*u[0]+y*v[0],c[1]+x*u[1]+y*v[1]);use=[];gard=[]
    def free(x,y,w,d,g=.9):
        if not all(inside(wp(x+a*(w/2+g),y+q*(d/2+g)),I) for a in(-1,0,1) for q in(-1,0,1)):return False
        if any(abs(x-a)<(w+w2)/2+.8 and abs(y-q)<(d+d2)/2+.8 for a,q,w2,d2 in use):return False
        use.append((x,y,w,d));return True
    def spot(w,d,tries=60):
        for _ in range(tries):
            x,y=rng.uniform(min(X),max(X)),rng.uniform(min(Y),max(Y))
            if free(x,y,w,d):return x,y
    T0=m.T;m.T=T4(*c,0,an);A=b['area'];num=lambda q:max(1,round(A/q))
    for _ in range(num(900)):
        w,d=(7.5,5.) if A>800 else (3.8,3.);p=spot(w,d)
        if p:SB.append([b['id'],*[round(t,3) for t in (*wp(*p),w,d,an,zr,zr+2.9)]]);penthouse(m,p[0]-w/2,p[0]+w/2,p[1]-d/2,p[1]+d/2,zr,zr+2.8,1)
    for _ in range(num(520)): # 옥상 정원: 화단 틀 + 잔디
        w,d=rng.uniform(5,9),rng.uniform(3.5,6);p=spot(w,d) if A>300 else None
        if p:
            x,y=p;tbox(m,(w,d,.42),(x,y,zr+.21),'granite_face',0,1,L=0,g=.35,drop=((2,-1),(2,1)));Q=[wp(x+a*w/2,y+q*d/2) for a,q in((-1,-1),(1,-1),(1,1),(-1,1))];m.T=T0;g0,g1=vb(32,800);bands(m,[Q],zr+.40,'YM_2B_Ground',g0,g1,3.,8.,an);m.T=T4(*c,0,an)
            for _ in range(int(w*d/7)):gard.append([*[round(t,2) for t in wp(x+rng.uniform(-.38,.38)*w,y+rng.uniform(-.36,.36)*d)],round(zr+.38,2),round(rng.uniform(.9,1.5),2)])
    for _ in range(num(420)): # 나무 데크와 파라솔 자리
        w,d=rng.uniform(4,7),rng.uniform(3,5);p=spot(w,d) if A>300 else None
        if p:
            kw=max(1,round(d/.5))
            for j in range(kw):tbox(m,(w,d/kw-.04,.12),(p[0],p[1]-d/2+(j+.5)*d/kw,zr+.08),'wood_planks',0,1,L=0,g=.2,drop=((2,-1),))
    for _ in range(num(230)): # 실외기 줄
        q=rng.choice((3,4,5));p=spot(q*1.5,1.3)
        if p:
            SB.append([b['id'],*[round(t,3) for t in (*wp(*p),q*1.5-.3,1.,an,zr,zr+1.03)]])
            for j in range(q):x=p[0]-(q-1)*.75+j*1.5;tbox(m,(1.2,1.0,.95),(x,p[1],zr+.55),pw_,0,1,L=0,g=.35,drop=((2,-1),),faces={2:'metal_vent'})
            tbox(m,(q*1.5,.18,.12),(p[0],p[1]+.75,zr+.1),'metal_brushed',0,1,L=0,g=.2)
    m.T=T0;clean_(m);add(m,b['id'],ao=True,ground=False,aodist=1.2);return gard
def clean_(m): # 넓이 0 면 제거
    keep=[i for i,f in enumerate(m.f) if sum((m.v[f[j]]-m.v[f[0]]).cross(m.v[f[j+1]]-m.v[f[0]]).length for j in range(1,len(f)-1))>2e-5]
    if len(keep)<len(m.f):m.f=[m.f[i] for i in keep];m.uv=[m.uv[i] for i in keep];m.m=[m.m[i] for i in keep]
def deck(d,no):
    """보행교: 양 끝은 땅, 도로 위는 6.2m. 공원 쪽에서 완만하게 오른다"""
    a,b=Vector(d['a']),Vector(d['b']);L=(b-a).length;an=math.atan2(b.y-a.y,b.x-a.x);wd=d['w'];top=6.2;ru=62.;rd=58.
    sm=lambda t:t*t*(3-2*t);h=lambda s:Zg+.03+(top-Zg)*(sm(min(1,max(0,s/ru)))*sm(min(1,max(0,(L-s)/rd))))
    m=MB();m.T=T4(*a,0,an);N=int(L/1.0);mt,v0,v1,hm=ST['wood_planks'];col=MB();ss=[L*i/N for i in range(N+1)];hw=wd/2
    keep=lambda s:all(abs(q)<R_ for q in a+(b-a)*(s/L))
    for i in range(N): # 가로 널
        s,t=ss[i],ss[i+1]
        if not(keep(s) and keep(t)):continue
        for q in range(4):
            y0,y1=-hw+wd*q/4,-hw+wd*(q+1)/4;m.raw([(s,y0,h(s)),(t,y0,h(t)),(t,y1,h(t)),(s,y1,h(s))],[[0,1,2,3]],[[(y0/2+i*.37,v0),(y0/2+i*.37,v1),(y1/2+i*.37,v1),(y1/2+i*.37,v0)]],mt,.1)
        for sg in(-1,1): # 옆보, 난간
            y=sg*hw;pt=lambda s,y,z:(s,y,h(s)+z)
            def sq(y0,z0,y1,z1,st):
                k,a0,a1,_=ST[st];q=[pt(s,y0,z0),pt(t,y0,z0),pt(t,y1,z1),pt(s,y1,z1)];n=(Vector(q[1])-Vector(q[0])).cross(Vector(q[2])-Vector(q[1]));u=[(s/2,a0),(t/2,a0),(t/2,a1),(s/2,a1)];return q,u,k,n
            for y0,z0,y1,z1,st,wt in((y,-.75 if h(s)>1.2 else -min(h(s),.75)-.02,y,.30,pw_,(0,sg,0)),(y-sg*.30,.30,y-sg*.30,-.02,pw_,(0,-sg,0)),(y,.30,y-sg*.30,.30,pw_,(0,0,1)),(y-sg*.05,1.12,y-sg*.25,1.12,'paint_plain_navy',(0,0,1)),(y-sg*.05,1.02,y-sg*.05,1.12,'paint_plain_navy',(0,sg,0)),(y-sg*.25,1.02,y-sg*.25,1.12,'paint_plain_navy',(0,-sg,0))):
                q,u,k,n=sq(y0,z0,y1,z1,st)
                if n.dot(Vector(wt))<0:q=q[::-1];u=u[::-1]
                m.raw(q,[[0,1,2,3]],[u],k,.35)
            if i%2==0:tbox(m,(.09,.09,.78),(s+.05,y-sg*.15,h(s)+.68),'paint_plain_navy',0,1,g=.3,drop=((2,-1),(2,1)))
        if h(s)>.9:m.raw([(s,-hw,h(s)-.75),(s,hw,h(s)-.75),(t,hw,h(t)-.75),(t,-hw,h(t)-.75)],[[0,1,2,3]],[[(s/2,0),(s/2+1,0),(s/2+1,.02),(s/2,.02)]],ST['concrete_plain'][0],0)
    # 기둥: 차도·산책로를 피해 둔다
    ln=[(dict(road=9.3,path=3.6,street=6.)[l['kind']],[Vector(p) for p in l['p']]) for l in L_['route'] if l['kind']!='deck']
    def dist(p):
        r=99
        for w_,l in ln:
            for x,y in zip(l,l[1:]):t=max(0,min(1,(p-x).dot(y-x)/(y-x).length_squared));r=min(r,(p-x-(y-x)*t).length-w_)
        return r
    np_=0;s=14.
    while s<L-10:
        c=a+(b-a)*(s/L);nr=(b-a).normalized();nr=Vector((-nr.y,nr.x))
        if h(s)>1.6 and keep(s) and min(dist(c+nr*q*(hw-1.4)) for q in(-1,1))>0:
            for q in(-1,1):tlathe(m,[(.62,0),(.62,.35),(.45,.45),(.42,h(s)-1.1),(.7,h(s)-.72)],10,(s,q*(hw-1.4),.1),'concrete_plain',g=.4)
            tbox(m,(1.0,wd-1.2,.45),(s,0,h(s)-.95),'concrete_edge',0,1,g=.35);np_+=1;s+=13
        else:s+=1.
    clean_(m);add(m,'Deck%d'%no,ao=True,ground=False,aodist=.8);print('MOD 보행교 기둥',np_,'길이',round(L))
    pr=[];s=9.;i=0
    while s<L-9: # 양옆 화단과 벤치: 넓은 다리가 비어 보이지 않게
        for q in(-1,1):
            c=a+(b-a)*(s/L)+Vector((-math.sin(an),math.cos(an)))*q*(hw-1.55)
            if keep(s) and all(abs(v)<R_-3 for v in c) and abs(h(s+1.5)-h(s-1.5))<.12:pr.append(dict(n='2D_Bench' if (i+(q>0))%2 else 'FlowerBed_Large_V2',p=[round(c.x,2),round(c.y,2),round(h(s),3)],rot=round(math.degrees(an)+(180 if q>0 else 0),1),s=1.,col=0))
        s+=11;i+=1
    return dict(props=pr,a=list(a),ang=an,L=L,w=wd,h=[[round(s,2),round(h(s),3)] for s in ss if keep(s)])
# 조각 PI/PN: 0번은 바닥·보행교, 나머지는 건물을 넓이 순으로 나눠 맡는다. 서로 독립이라 동시에 돌린다
gd=[];dk=[];SB=[];BL=sorted(enumerate(L_['buildings']),key=lambda q:-q[1]['area']*(q[1]['floors']+2))
if PI==0:ground();dk=[deck(d,k) for k,d in enumerate(L_['deck'])]
for i,(k,b) in enumerate(BL):
    if PN==1 or i%(PN-1)+1==PI:gd+=bld(b,k)
# 검사: 뒤집힌 윗면·넓이 0
bad=[o.name for o in OBS for p in o.data.polygons if p.area<1e-6]
for n in('Road','Pave','Park') if PI==0 else ():
    bad+=[n+' 뒤집힘' for o in OBS if '_'+n+'_' in o.name for p in o.data.polygons if p.normal.z<-.5]
s=bpy.context.scene
for o in list(bpy.data.objects):
    if o not in OBS:bpy.data.objects.remove(o)
for o in OBS:s.collection.objects.link(o)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in OBS];bpy.context.view_layer.objects.active=OBS[0] if OBS else None
if OBS:bpy.ops.export_scene.fbx(filepath=G_+'/YP_%s_p%d.fbx'%(T_,PI),use_selection=True,object_types={'MESH'},axis_forward='Z',axis_up='Y',apply_unit_scale=True,apply_scale_options='FBX_SCALE_ALL',bake_space_transform=True,use_mesh_modifiers=False,mesh_smooth_type='OFF',colors_type='SRGB',use_tspace=False,add_leaf_bones=False,bake_anim=False,path_mode='STRIP')
bpy.ops.wm.save_as_mainfile(filepath=G_+'/YP_%s_p%d.blend'%(T_,PI),compress=True)
json.dump(dict(trees=L_['trees'] if PI==0 else [],props=(L_['props'] if PI==0 else [])+[q for d in dk for q in d['props']],shrubs=[dict(p=[x,y,Zg],s=a,rot=r) for x,y,a,r in (L_['shrubs'] if PI==0 else [])]+[dict(p=[x,y,z],s=a,rot=i*77%360) for i,(x,y,z,a) in enumerate(gd)],decks=dk,shadow_boxes=SB,z=dict(park=Zg,pave=Zp)),open(G_+'/place_%s_p%d.json'%(T_,PI),'w'))
print('MOD 삼각형',sum(rep.values()),len(rep),'개');print('MOD 재질',sorted({x.name for o in OBS for x in o.data.materials}));print('MOD 불량',len(bad),bad[:5]);print('MOD 벽돌 후보',[k for k in ST if 'brick' in k],STY['brown'][0]['wall'])
