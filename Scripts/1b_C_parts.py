"""13, 14, 9번 건물과 고가, 역 지붕, 열차. 각 함수는 [(이름, MB)] 를 돌려준다"""
import importlib;_l=importlib.import_module('1b_C_bldg');globals().update({k:v for k,v in _l.__dict__.items() if not k.startswith('__')})
e_='concrete_edge';cp_='concrete_plain';nv='paint_plain_navy'
def planks(m,L,z0,z1,sh,n=5,y=-.02,lod=0):
    pn,pl,cp=SC[sh];pl='paint_yellow' if sh=='Y' else pl;h=(z1-z0)/n
    for i in range(n):tbox(m,(L,.05,h-.004),(L/2,y,z0+h*(i+.5)),pl,.008 if lod==0 else 0,1,L=0,g=.3,drop=((1,1),(0,1),(0,-1)),u0=i*.37)
def doubledoor(m,w,dc,sh='B',dw=2.1,lod=0,zb=.375,top=3.30):
    """가게 양문: 옆 고정창, 문틀, 유리 문 두 짝, 손잡이, 위 창, 디딤돌. dc=문 가운데 x"""
    pn,pl,cp=SC[sh];s2=1;F=zb;zt=F+2.20;a,b=dc-dw/2,dc+dw/2
    tbox(m,(w,.40,zb-.02),(w/2,-.165,(zb-.02)/2),'granite_face',.008,1,L=0,g=.3,drop=((2,-1),(1,1)),ufit=(0,w/2))
    for i,(q,y0,y1,z1) in enumerate(((.42,-1.22,-.36,.19),(.24,-.80,-.36,zb-.01))):tbox(m,(dw+2*q,y1-y0,z1-(0 if i==0 else .19)),(dc,(y0+y1)/2,(z1+(0 if i==0 else .19))/2),'granite_cap',.014,1,L=0,g=.45,ufit=(0,round((dw+2*q)*2)/4),drop=((2,-1),))
    P=[0.035,a-.04,b+.04,w-.035]
    for x in P:tbox(m,(.075,.13,top-F),(x,-.045,(top+F)/2),pl,.010,1,g=.4,drop=((2,-1),(2,1)))
    tbox(m,(w-.08,.13,.075),(w/2,-.05,zt+.03),pl,.010,1,L=0,g=.4,drop=((0,1),(0,-1)));tbox(m,(w-.08,.09,.05),(w/2,-.04,top-.02),pl,.006,1,L=0,g=.2,drop=((0,1),(0,-1)))
    glassq(m,.07,w-.07,zt+.06,top-.04,-.03)
    for x0,x1 in((.07,a-.08),(b+.08,w-.07)):
        if x1-x0>.15:tbox(m,(x1-x0,.10,.40),((x0+x1)/2,-.045,F+.20),pn,.008,1,L=0,g=.3,drop=((2,-1),(0,1),(0,-1)));frame4(m,x0,x1,F+.40,zt,-.045,.03,.06,pl,.005 if lod==0 else 0,1,.2);glassq(m,x0+.03,x1-.03,F+.43,zt-.03,-.03)
    for s in(-1,1):
        x0,x1=(a,dc-.004) if s<0 else (dc+.004,b);frame4(m,x0,x1,F+.02,zt-.012,-.055,.080,.050,pl,.007 if lod==0 else 0,1,.35);tbox(m,(x1-x0-.16,.046,.17),((x0+x1)/2,-.055,F+.185),pl,.006 if lod==0 else 0,1,L=0,g=.25,drop=((0,1),(0,-1)));glassq(m,x0+.08,x1-.08,F+.27,zt-.09,-.045)
        hx=dc+s*.045;ttube(m,[(hx,-.08,F+.80),(hx,-.125,F+.83),(hx,-.125,F+1.42),(hx,-.08,F+1.45)],.013,6 if lod==0 else 4,'metal_brass',.3)
        vq(m,(x0+x1)/2-.11,(x0+x1)/2+.11,F+1.50,F+1.60,-.0475,G(1812,1152,2028,1238),'YM_Graphics') if lod==0 and s>0 else None
def block(lod,P,ang,O,bays,sh,sign,sign_side,awn=False,floor2=None,zroof=4.80):
    pass
def slats(m,x0,x1,y,z0,z1,n,st='paint_slate',d=.16):
    for i in range(n):tbox(m,(x1-x0,d,.022),((x0+x1)/2,y,z0+(z1-z0)*(i+.5)/n),st,0,1,R(28),L=0,g=.2,drop=((0,1),(0,-1)))
    for x in(x0+.3,(x0+x1)/2,x1-.3):tbox(m,(.03,.05,z1-z0+.05),(x,y+.05,(z0+z1)/2),'metal_brushed',0,1,g=.15,drop=((2,1),(2,-1)))
def b13m(lod=0):
    m=MB();m.T=Matrix.Translation((-8.16,-11.9,0))@Matrix.Rotation(math.radians(42),4,'Z');P=ccw(octa(7.80,5.0,.14));LL=0
    for i in range(8):
        T,L=face(m,P,i);mid=(Vector(P[i])+Vector(P[(i+1)%8]))/2;T0=m.T
        if L<1:continue
        m.T=T;front=mid.y<-4;sw=mid.x<-7
        if (front or sw) and lod==0:
            if front:
                for (a,b,k) in((.30,3.66,0),(3.90,7.68,1),(7.92,11.70,2),(11.94,L-.28,3)):
                    w=b-a;M_=MB()
                    if k==2:doubledoor(M_,w,1.10+.9,'B')
                    else:window(M_,w,'B',1)
                    if k:interiorB(M_,w,21+k)
                    else:I_=MB();interiorB(I_,w-1.0,21);put(M_,I_,T4(1.0))
                    if k!=2:goodsB(M_,w,31+k)
                    put(m,M_,T4(a,.06))
                cs=(3.78,7.80,11.82)
            else:
                q=(L-.56-.24*2)/3
                for k in range(3):M_=MB();window(M_,q,'B',1);interiorB(M_,q,41+k);put(m,M_,T4(.28+k*(q+.24),.06))
                cs=[.28+q+.12+k*(q+.24) for k in range(2)]
            for x in cs:tbox(m,(.24,.30,3.0),(x,-.02,1.80),cp_,.016,1,g=.35,drop=((2,1),(2,-1)));tbox(m,(.30,.42,.40),(x,-.09,.20),'granite_face',.016,1,L=0,g=.35,drop=((2,-1),(1,1)))
            planks(m,L,3.32,4.50,'B',5,-.05);tbox(m,(L-.62,.16,.06),(L/2,-.08,3.33),nv,.012,1,L=0,g=.35)
            M_=MB();uv=KP(4,3,1020,253);signboard(M_,uv,'YM_C_Kit',4.5,1.10,0,'B',3 if front else 2,0 if front else 1,y=0);put(m,M_,T4(L/2+(0 if front else -.0),-.075,3.93))
        else:
            n=round(L/3.9)
            for k in range(n):M_=MB();farbay(M_,L/n,k+i,z0=.26,z1=4.5,sh='B',lod=1 if lod==0 else 2);put(m,M_,T4(k*L/n))
            if front or sw:tbox(m,(4.5,.08,1.10),(L/2,-.13,3.93),nv,0,1,L=0,g=.3,drop=((1,1),(1,-1)));vq(m,L/2-2.25,L/2+2.25,3.38,4.48,-.17,KP(4,3,1020,253),'YM_C_Kit')
        # 2층
        n=4 if front or mid.y>4 else 3;q=L/n;H=2.65;lf=(0 if front else 1) if lod==0 and (front or sw) else 2
        for k in range(n):
            M_=MB();v=('F','A','','AL')[k%4] if front else ('A' if k==1 else '');pic=WIDE[(k*3+i)%8] if front or mid.y>4 else WIDE[(k*2+1+i)%8];bay(M_,q,H,pic,v,lf,ledge=.17,sill=.60,mull=2,pier=.26,tr=.66)
            if lf<2 and front:slats(M_,.28,q-.28,-.10,H-.42,H-.12,3 if lod==0 else 2)
            put(m,M_,T4(k*q,0,4.82))
        if front: # 세로 간판(원래의 남색 기둥 자리)
            M_=MB();tbox(M_,(.62,.16,2.5),(0,-.16,0),nv,.02,1,g=.4);frame4(M_,-.31,.31,-1.25,1.25,-.25,.04,.04,'metal_brushed',.006 if lod==0 else 0,1,.2);cx,cy,r=1926,985,112;nn=24;m2=[(.26*math.cos(2*math.pi*j/nn),-.2445,.80+.26*math.sin(2*math.pi*j/nn)) for j in range(nn)];M_.raw(m2,[list(range(nn))],[[((cx+r*math.cos(2*math.pi*j/nn))/2048,1-(cy-r*math.sin(2*math.pi*j/nn))/2048) for j in range(nn)]],'YM_Graphics',0)
            for j,c_ in enumerate((4,6,7,5)):vq(M_,-.15,.15,.12-j*.33,.40-j*.33,-.2445,KP(c_*128+3,560,c_*128+125,765),'YM_C_Kit')
            put(m,M_,T4(12.42,0,6.18))
        m.T=T0
    corner_col(m,[p for i,p in enumerate(miter(P,-.10)) if i%2==0],0.0,4.5,.30,n=10 if lod==0 else 6)
    corner_col(m,[p for i,p in enumerate(miter(P,-.10)) if i%2==0],4.9,7.47,.27,n=10 if lod==0 else 6)
    ring(m,P,[(.02,4.49,e_),(.12,4.51,e_),(.135,4.525,'granite_cap'),(.135,4.62,e_),(.24,4.65,e_),(.26,4.67,'granite_cap'),(.26,4.77,e_),(.24,4.79,'granite_cap'),(.0,4.83,e_)],.35)
    ring(m,P,[(.25,0,'granite_face'),(.25,.21,'granite_cap'),(.23,.235,'granite_cap'),(-.1,.262,e_)],.3,faces=[i for i in range(8) if lod or not((Vector(P[i])+Vector(P[(i+1)%8])).y/2<-4 or (Vector(P[i])+Vector(P[(i+1)%8])).x/2<-7)])
    roofedge(m,P,7.46,lod if lod==0 else 1,rails=lod==0);penthouse(m,-6.6,.88,-1.19,3.67,7.86,9.30,lod)
    for y in(-1.4,.9,3.2):ac(m,3.8,y,7.95,1,1.0,.5,.75)
    return m
def b13():return [('SM_YM_Block13_V2',b13m())]
def b14m(lod=0):
    m=MB();m.T=Matrix.Translation((12.58,-2.04,0));P=ccw(octa(4.53,3.96,.15))
    for i in range(8):
        T,L=face(m,P,i);mid=(Vector(P[i])+Vector(P[(i+1)%8]))/2;T0=m.T
        if L<1:continue
        m.T=T;front=mid.y<-3
        if front:
            f=lambda a,b,k,s:(lambda M_:(farbay(M_,b-a,k,z0=.26,z1=4.5,sh=s,lod=lod+1),put(m,M_,T4(a))))(MB());f(0,2.14,0,'Y');f(2.14,4.28,1,'Y');f(6.70,L,1,'Y');M_=MB();w=2.42;doubledoor(M_,w,w/2,'B',1.9,1,.26,3.2);vq(M_,.05,w-.05,.27,3.2,.10,cut(FARSHOP,.2,.75,0,1),'YM_C_Glass',ao=[.9]*4);put(m,M_,T4(4.28));planks(m,L,3.20,4.50,'Y',4,-.13,lod)
            M_=MB();signboard(M_,KP(1028,3,2044,253),'YM_C_Kit',4.4,1.08,0,'Y',2 if lod==0 else 0,1,y=0);put(m,M_,T4(L/2,-.155,3.97));M_=MB();awning(M_,L-.1,'Y',1);put(m,M_,T4(.05,.02,-.02))
        else:
            n=round(L/2.6)
            for k in range(n):M_=MB();farbay(M_,L/n,k+i,z0=.26,z1=4.5,sh='Y',lod=lod+1);put(m,M_,T4(k*L/n))
            if mid.x<-4:tbox(m,(2.6,.06,.72),(L/2,-.13,3.62),'paint_yellow',.01,1,L=0,g=.3,drop=((1,1),(1,-1)));vq(m,L/2-1.3,L/2+1.3,3.26,3.98,-.16,KP(1028,3,2044,253),'YM_C_Kit')
        m.T=T0
    corner_col(m,[p for i,p in enumerate(miter(P,-.10)) if i%2==0],0.,4.5,.29,n=8 if lod==0 else 6)
    ring(m,P,[(.02,4.49,e_),(.12,4.51,e_),(.135,4.525,'granite_cap'),(.135,4.62,e_),(.24,4.65,e_),(.26,4.67,'granite_cap'),(.26,4.77,e_),(.24,4.79,'granite_cap'),(.0,4.83,e_)],.35)
    ring(m,P,[(.25,0,'granite_face'),(.25,.21,'granite_cap'),(.23,.235,'granite_cap'),(-.1,.262,e_)],.3)
    roofedge(m,P,4.72,1,rails=False);penthouse(m,-3.88,.51,-.94,2.91,5.12,6.68,1 if lod else 0)
    for y in(.55,2.9):ac(m,2.3,y,5.22,1,1.,.5,.75)
    # 원통 간판(원래의 노란 통)
    c=(-4.11,-5.56);tlathe(m,[(.40,2.80),(.46,2.84),(.46,2.95)],12,(*c,0),'metal_brushed',g=.35,capb=True,capt=False);tlathe(m,[(.44,2.95),(.44,3.55)],12,(*c,0),'paint_yellow',g=.35,capt=False);tlathe(m,[(.46,3.55),(.46,3.64),(.38,3.70)],12,(*c,0),'metal_brushed',g=.35);ttube(m,[(c[0],c[1]+.3,3.62),(c[0],-3.9,3.62)],.04,6,'metal_brushed',.3)
    return m
def b14():return [('SM_YM_Block14_V2',b14m())]
def b09m(lod=1):
    m=MB();m.T=Matrix.Translation((46.58,15.98,0));P=ccw(octa(6.47,12.24,.31));rd='paint_red'
    for i in range(8):
        T,L=face(m,P,i);mid=(Vector(P[i])+Vector(P[(i+1)%8]))/2;T0=m.T
        if L<1:continue
        m.T=T;n=round(L/3.0);q=L/n
        for f in range(3):
            for k in range(n):M_=MB();bay(M_,q,3.,BLUE if (k*2+f)%5 else cut(WIDE[(k+f)%8],.05,.95,0,1),'',2,ledge=.10,sill=.36,pier=.05,wall='paint_slate',mull=1);put(m,M_,T4(k*q,0,5.1+f*3))
        for k in range(n):M_=MB();farbay(M_,q,k+i,sh='B',lod=2);put(m,M_,T4(k*q))
        if abs(mid.x)>6: # 붉은 꺾임 띠
            for a,b,z0,z1 in((.7,L/2,5.1,8.35),(L/2,L-.7,8.35,5.1)):d=Vector((b-a,0,z1-z0));tbox(m,(d.length+.2,.30,.42),((a+b)/2,-.22,(z0+z1)/2),rd,0,1,R(0,-math.degrees(math.atan2(z1-z0,b-a))),L=0,g=.4,drop=((1,1),))
        else:
            for x in(2.9,L-2.9):tbox(m,(.24,.2,9.),(x,-.16,9.6),'paint_plain_neutral',0,1,g=.3,drop=((1,1),))
        tbox(m,(L-.5,.62,.60),(L/2,-.02,15.18),rd,.03,1,L=0,g=.45);m.T=T0
    for sx in(-1,1):
        for sy in(-1,1):
            tbox(m,(.98,.98,4.15),(sx*6.2,sy*11.98,2.40),rd,.10,1,g=.45)
            for k in range(3):tbox(m,(.98,.98,3.44),(sx*6.2,sy*11.98,5.12+3.48*(k+.5)),rd,.10,1,g=.45)
    ring(m,P,[(.04,4.44,e_),(.30,4.47,e_),(.35,4.52,'granite_cap'),(.35,5.02,e_),(.33,5.06,'granite_cap'),(-.1,5.1,e_)],.35);ring(m,P,[(.41,0,'granite_face'),(.41,.31,'granite_cap'),(.39,.34,'granite_cap'),(-.1,.365,e_)],.3);roofedge(m,P,14.10,1,rails=False)
    tbox(m,(8.3,2.8,.16),(0,-12.7,3.55),rd,.03,1,L=0,g=.45);tbox(m,(8.1,2.6,.10),(0,-12.7,3.43),e_,.02,1,L=0,g=.2);penthouse(m,-4.33,4.33,-7.35,7.35,14.55,15.75,2)
    return m
def b09():return [('SM_YM_Block09_V2',b09m())]
# ---------- 고가, 지붕, 열차 (좌표: x=선로 방향, y=가로, 원점 (15.84,-38.35), 41.1도)
RT=Matrix.Translation((15.84,-38.35,0))@Matrix.Rotation(math.radians(41.1),4,'Z')
def ext(m,prof,x0,x1,caps=True,g=.3,seg=1,u0=0.):
    """단면 [(y,z,띠)] 를 x 방향으로 뽑는다. 앞(-y) 아래에서 위로, 위를 지나 +y 로"""
    Q_=[]
    for j,a in enumerate(prof): # 넓은 면은 0.6m 줄로 나눠 무늬가 늘어나지 않게
        b=prof[(j+1)%len(prof)];h=math.dist(a[:2],b[:2]);k=max(1,round(h/.6)) if h>1. and a[2] else 1
        Q_+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k,a[2]) for i in range(k)]
    CP_=prof;prof=Q_;n=len(prof);L=x1-x0;ys=[p[0] for p in prof]
    for j in range(n):
        a,b=prof[j],prof[(j+1)%n];st=a[2]
        if st is None:continue
        mt,v0,v1,hm=ST[st];h=math.dist(a[:2],b[:2]);s=max(hm/h,.40) if h>.45*hm else 1.;dn=(b[1]-a[1])<0;hf=min(1,h/hm) if h<.45*hm else 1.
        va,vb=(v1-(v1-v0)*hf,v1) if not dn else (v1,v1-(v1-v0)*hf)
        for k in range(seg):X0,X1=x0+L*k/seg,x0+L*(k+1)/seg;U0,U1=u0+j*.23+(X0-x0)*s/2,u0+j*.23+(X1-x0)*s/2;m.raw([(X0,a[0],a[1]),(X1,a[0],a[1]),(X1,b[0],b[1]),(X0,b[0],b[1])],[[0,1,2,3]],[[(U0,va),(U1,va),(U1,vb),(U0,vb)]],mt,g)
    if caps:
        mt,v0,v1,hm=ST[e_];lo=min(p[1] for p in prof);hh=max(p[1] for p in prof)-lo
        if len(CP_)>20:CP_=[(-2.7,5.32),(-3.35,5.74),(-4.7,5.95),(-4.7,6.10),(4.7,6.10),(4.7,5.95),(3.35,5.74),(2.7,5.32)]
        prof=CP_;n=len(prof)
        for x,r in((x0,1),(x1,0)):
            q=[(x,p[0],p[1]) for p in prof];uv=[(p[0]/2,v0+(v1-v0)*(p[1]-lo)/hh) for p in prof]
            if not r:q=q[::-1];uv=uv[::-1]
            m.raw(q,[list(range(n))],[uv],mt,g)
def viaduct(lod=0):
    m=MB();m.T=RT;piers=[-72+15*i for i in range(10)];sl='paint_slate';pr='paint_purple';E=[-76.1]+[p for p in piers]+[76.1];nn=1
    for a,b in zip(E,E[1:]):
        a+=.03;b-=.03
        prof=[(-2.7,5.32,sl),(-3.05,5.42,sl),(-3.35,5.74,cp_),(-4.45,5.93,e_),(-4.70,5.95,cp_),(-4.70,6.21,None),(-4.70,6.54,cp_),(-4.70,6.80,e_),(-4.76,6.815,e_),(-4.76,6.875,e_),(-4.26,6.875,cp_),(-4.26,6.10,cp_),(4.26,6.10,cp_),(4.26,6.875,e_),(4.76,6.875,e_),(4.76,6.815,e_),(4.70,6.80,cp_),(4.70,6.54,None),(4.70,6.21,cp_),(4.70,5.95,e_),(4.45,5.93,cp_),(3.35,5.74,sl),(3.05,5.42,sl),(2.7,5.32,cp_)]
        ext(m,prof,a,b,True,.35)
        for s in(-1,1): # 보라 띠
            pf=[(4.68,6.54,pr),(4.80,6.525,pr),(4.80,6.225,pr),(4.68,6.21,None)] if s>0 else [(-4.68,6.21,pr),(-4.80,6.225,pr),(-4.80,6.525,pr),(-4.68,6.54,None)];ext(m,pf,a,b,False,.3)
        for y in(-2.85,-1.15,1.15,2.85):ext(m,[(y-.07,6.10,'metal_brushed'),(y-.07,6.32,'metal_brushed'),(y+.07,6.32,'metal_brushed'),(y+.07,6.10,None)],a,b,False,0)
        # 거더 옆 세로 보강재와 이음판, 난간
        n=int((b-a)/2.5)
        for k in range(1,n):
            x=a+(b-a)*k/n
            for s in(-1,1):
                if lod==0 or s>0:tbox(m,(.09,.10,.30),(x,s*3.23,5.60),sl,.0,1,R(-35*s),g=.2,drop=((2,1),(2,-1)));tbox(m,(.05,.012,.30),(x,s*4.702,6.67),e_,0,1,g=.1,drop=((1,-s),(2,1),(2,-1)))
        for s in((-1,1) if lod==0 else (1,)):
            y=s*4.52;tbox(m,(b-a,.05,.05),((a+b)/2,y,7.28),'metal_brushed',0,1,L=0,g=.3);tbox(m,(b-a,.03,.03),((a+b)/2,y,7.08),'metal_brushed',0,1,L=0,g=.2)
            for k in range(n+1):tbox(m,(.05,.05,.42),(min(max(a+(b-a)*k/n,a+.03),b-.03),y,7.08),'metal_brushed',0,1,g=.25,drop=((2,-1),(2,1)))
    for x in piers:
        # 머리보(아래가 비스듬한), 둥근 기둥, 받침, 물받이 관
        w=2.6;P=[(-2.1,4.50),(-4.15,4.92),(-4.2,4.98),(-4.2,5.20),(-4.12,5.26),(4.12,5.26),(4.2,5.20),(4.2,4.98),(4.15,4.92),(2.1,4.50)];ext(m,[(a,b,cp_ if i in(0,8) else e_) for i,(a,b) in enumerate(P)],x-w/2,x+w/2,True,.4)
        for y in(-2.3,2.3):
            for q in(-.6,.6):tbox(m,(.5,.5,.09),(x+q,y,5.30),'rubber_ribbed',0,1,g=.2,drop=((2,1),(2,-1)))
        R_=ccw(roundpoly([(-1.03,-1.88),(1.03,-1.88),(1.03,1.88),(-1.03,1.88)],.42,4 if lod==0 else 2));R_=[(x+a,b) for a,b in R_];hs=[.92,2.10,3.28,4.52]
        for a,b in zip(hs,hs[1:]):ring(m,R_,[(-.03,a,e_),(0,a+.03,cp_),(0,b-.03,e_),(-.03,b,e_)],.35)
        ring(m,R_,[(.20,.0,'granite_face'),(.20,.78,e_),(.16,.84,e_),(-.05,.93,e_)],.4)
        tbox(m,(.16,.16,3.9),(x+.2,1.98,2.9),'plastic_cream',.03,1,g=.35);[tbox(m,(.24,.08,.06),(x+.2,1.93,z),'metal_brushed',0,1,g=.2) for z in(1.4,2.7,4.0)]
    # 전차선 기둥
    for x in(-75,-62,-49,-36.1,-23.1,28.8,41.8,54.8,67.8):
        for y in(4.0,-4.0):tlathe(m,[(.13,6.10),(.13,6.2),(.085,6.25),(.07,11.35)],8 if lod==0 else 6,(x,y,0),nv,g=.35)
        tbox(m,(.12,8.4,.10),(x,0,11.25),nv,.0,1,L=1,g=.35);tbox(m,(.07,8.0,.05),(x,0,10.85),nv,0,1,L=1,g=.25)
        for k in range(8):tbox(m,(.04,.04,.46),(x,-3.5+k,11.05),nv,0,1,R(38 if k%2 else -38),g=.2,drop=((2,1),(2,-1)))
    for y in(-1.9,1.9):tbox(m,(152,.03,.03),(0,y,10.75),nv,0,1,L=0,g=.1)
    return m
def roof(lod=0):
    m=MB();m.T=RT;N=28 if lod==0 else 14;cy,hw,h0,hh=-1.15,5.62,11.12,3.78;ng='paint_plain_neutral';A=lambda t,r=0:(cy-(hw+r)*math.cos(t),h0+(hh+r)*math.sin(t));X=[-8+4*i for i in range(9)]
    for a,b in zip(X,X[1:]):
        for sg in(1,-1):
            vs=[];ns=[];uv=[];(u0,v0),(u1,_),(_,v1)=ROOFP[0],ROOFP[1],ROOFP[2]
            for j in range(N+1):
                t=math.pi*j/N;y,z=A(t,0 if sg>0 else -.05);nr=Vector((0,-math.cos(t)*hh,math.sin(t)*hw)).normalized()*sg
                for x in(a,b):vs.append((x,y,z));ns.append(nr)
            fs=[];U=[]
            for j in range(N):
                k=j%7 if lod==0 else (j%7);f=[2*j,2*j+1,2*j+3,2*j+2];q=[(u0,v0+(v1-v0)*k/7),(u1,v0+(v1-v0)*k/7),(u1,v0+(v1-v0)*(k+1)/7),(u0,v0+(v1-v0)*(k+1)/7)];f,q=(f,q) if sg>0 else (f[::-1],q[::-1]);fs.append(f);U.append(q)
            m.raw(vs,fs,U,'YM_C_Glass',0,0,ns,[1 if sg>0 else .82]*len(vs))
        for k in range(1,8): # 가로 도리
            y,z=A(math.pi*k/8,-.02);tbox(m,(b-a,.09,.10),((a+b)/2,y,z),ng,.0,1,R(-90+180*k/8),L=0,g=.25,drop=((0,1),(0,-1)))
    for i,x in enumerate(X): # 아치 갈비: 네모 단면을 곡선으로
        w=.13 if 0<i<8 else .20;d=.16 if 0<i<8 else .24;mt,v0,v1,_h=ST[ng];vs=[]
        for j in range(N+1):
            t=math.pi*j/N
            for q in((-w,-d),(w,-d),(w,.07),(-w,.07)):y,z=A(t,q[1]);vs.append((x+q[0],y,z))
        fs=[];uv=[]
        for j in range(N):
            for q in range(4):p=(q+1)%4;fs.append([4*j+q,4*j+p,4*j+4+p,4*j+4+q][::-1]);uv.append([(j*.25,v0+.002),(j*.25,v1-.002),(j*.25+.25,v1-.002),(j*.25+.25,v0+.002)][::-1])
        m.raw(vs,fs,uv,mt,.4)
        for y,s in((-6.62,1),(4.32,-1)): # 기둥: 받침판, 몸통, 고리, 버팀대
            tbox(m,(.62,.62,.07),(x,y,6.90),'metal_brushed',.012,1,L=0,g=.35);tlathe(m,[(.19,6.93),(.19,7.12),(.15,7.18),(.15,10.55),(.19,10.60),(.19,10.72),(.15,10.77),(.15,11.15)],12 if lod==0 else 7,(x,y,0),ng,g=.4,capt=False)
            for q in(-1,1):
                if -8<=x+q*1.05<=24:ttube(m,[(x+q*.10,y,10.45),(x+q*1.05,y,11.10)],.055,6,ng,.3)
            ttube(m,[(x,y+s*.1,10.4),(x,y+s*1.0,A(math.acos((cy-(y+s*1.0))/hw))[1]-.12)],.055,6,ng,.3)
            for a_ in range(4):bolt(m,(x+(.22 if a_%2 else -.22),y+(.22 if a_>1 else -.22),6.935),.035,'hex_steel',(0,0,1),n=6) if lod==0 else None
    for y,s in((-6.80,-1),(4.50,1)): # 처마 홈통과 물받이
        ext(m,[(y-.13,11.02,ng),(y-.16,11.22,ng),(y+.16,11.22,ng),(y+.13,11.02,ng)],-8.3,24.3,True,.4)
        for x in(-7.8,8.2,23.8):ttube(m,[(x,y,11.05),(x,y-s*.12,10.8),(x,y-s*.02,10.6),(x,y-s*.02,6.95)],.05,6,'metal_brushed',.25)
    for x in np.arange(-6,24,4.):tbox(m,(1.8,.14,.08),(x,cy,14.62),'plastic_cream',.01,1,L=0,g=.2);ttube(m,[(x,cy,14.65),(x,cy,14.85)],.02,4,'metal_brushed',0)
    # 역 몸통(고가 아래)
    P=ccw([(-8,-8.7),(24,-8.7),(24,-3.0),(-8,-3.0)])
    for i in range(4):
        T,L=face(m,P,i);T0=m.T;m.T=T;n=round(L/3.2)
        for k in range(n):M_=MB();farbay(M_,L/n,k+i,z0=.0,z1=5.65,sh='B',lod=1 if lod==0 else 2);put(m,M_,T4(k*L/n))
        m.T=T0
    B=ccw([(-8.1,-9.0),(24.1,-9.0),(24.1,-1.75),(-8.1,-1.75)]);ring(m,B,[(-1.2,5.58,cp_),(-.05,5.62,e_),(0,5.67,'paint_slate'),(0,6.25,'paint_plain_navy'),(0,6.36,e_),(.06,6.40,cp_),(.06,6.80,e_),(.04,6.88,'granite_cap'),(-1.2,6.90,e_)],.3)
    k,v0,v1,_h=ST[cp_];m.raw([(-7,-7.9,6.89),(23,-7.9,6.89),(23,-2.9,6.89),(-7,-2.9,6.89)],[[0,1,2,3]],[[(0,v0),(15,v0),(15,v1),(0,v1)]],k,0)
    return m
def train(lod=0):
    m=MB();m.T=RT;kt='YM_C_Kit';y0,y1=.10,3.66;cy=(y0+y1)/2;hw=(y1-y0)/2;zs0,zs1=7.02,10.02;v=lambda z:1-(TY+512*(1-(z-zs0)/(zs1-zs0)))/KH;ng='paint_plain_neutral'
    for ci,xc in enumerate((-34.,-19.5,-5.1,9.4,23.8)):
        x0,x1=xc-7.05,xc+7.05;K=8 if lod==0 else 4
        pr=[(y0+.06,6.95)]+[(y0,zs0+.06),(y0,zs1-.12)]+[(cy-hw*math.cos(math.pi/2*j/K)**.75 if j else y0,zs1-.12+.86*math.sin(math.pi/2*j/K)) for j in range(1,K+1)];pr=pr+[(2*cy-a,b) for a,b in pr[::-1][1:]]
        def V(z):return (v(min(max(z,zs0),zs1-.01)))
        n=len(pr);sx=[x0,x0+.22,x1-.22,x1];ins=[.12,0,0,.12];vs=[];uv=[]
        for x,i_ in zip(sx,ins):
            for a,b in pr:vs.append((x,a+(cy-a)*i_*.6,b-(i_*.5 if b>zs1 else 0)))
        fs=[];uvs=[];kr,r0,r1,_h=ST[ng]
        for s in range(3):
            for j in range(n-1):
                f=[s*n+j,(s+1)*n+j,(s+1)*n+j+1,s*n+j+1];z=[pr[j][1],pr[j+1][1]];side=max(z)<=zs1+.05
                if side:
                    q=[((x-x0)/(x1-x0)*(2047/2048)+.0002,V(pr[p][1])) for x,p in((sx[s],j),(sx[s+1],j),(sx[s+1],j+1),(sx[s],j+1))]
                    if j>n/2:q=[(1-a,b) for a,b in q]
                else:q=[((x-x0)/2,r0+(r1-r0)*abs(((pr[p][0]-y0)/(y1-y0)*3)%1.)*.0+(r0+(r1-r0)*(.15+.7*(pr[p][0]-y0)/(y1-y0))-r0)) for x,p in((sx[s],j),(sx[s+1],j),(sx[s+1],j+1),(sx[s],j+1))]
                fs.append(f);uvs.append((q,side))
        for side,mt in((True,kt),(False,kr)):
            F_=[f for f,(q,s) in zip(fs,uvs) if s==side];U=[q for q,s in uvs if s==side];us=sorted({i for f in F_ for i in f});mp={a:b for b,a in enumerate(us)};m.raw([vs[i] for i in us],[[mp[i] for i in f] for f in F_],U,mt,.35)
        k,a0,a1,_h=ST[nv]
        for s,r in((0,1),(3,0)):q=[s*n+j for j in range(n)];w=[(vs[i][1]/2,a0+(a1-a0)*(vs[i][2]-6.9)/4.) for i in q];q,w=(q,w) if r else (q[::-1],w[::-1]);m.raw([vs[i] for i in q],[list(range(n))],[w],k,.3)
        # 문: 앞으로 1.5cm 나온 판, 문턱, 위 레일 / 창 아래 몰딩
        for D in(250,762,1286,1798):
            for s in(-1,1):
                xd=x0+(D/2048 if s<0 else 1-D/2048)*(x1-x0);y=y0 if s<0 else y1;tbox(m,(.92,.05,.045),(xd,y+s*.02,zs0+.30),'metal_brushed',0,1,L=0,g=.25,drop=((1,-s),));tbox(m,(1.0,.05,.05),(xd,y+s*.02,9.60),ng,0,1,L=0,g=.25,drop=((1,-s),))
        for s in(-1,1):tbox(m,(x1-x0-.5,.03,.035),(xc,(y0 if s<0 else y1)+s*.012,8.20),ng,0,1,L=0,g=.2,drop=((1,-s),(0,1),(0,-1)))
        for q in(-2.9,2.9): # 지붕 냉방기
            tbox(m,(2.8,1.7,.24),(xc+q,cy,10.90),ng,.05,1,L=0,g=.35,drop=((2,-1),),faces={1:'metal_vent'})
            for w in(-.7,.7):tlathe(m,[(.34,0),(.34,.03),(.28,.035)],12,(xc+q+w,cy,11.02),'metal_vent',g=.2)
        if ci<4: # 연결 주름막
            for j in range(4):tbox(m,(.055,2.7,2.75),(x1+.04+j*.085,cy,8.55),'rubber_ribbed',.0,1,L=2,g=.2)
    # 앞뒤 유선형 머리
    for xe,s in((-41.05,-1),(30.85,1)):
        L_=[(0,1.,0),(.45,.985,.02),(.85,.93,.10),(1.10,.84,.30),(1.22,.72,.55)];S_=[];z0,z1=7.02,10.60
        P_=roundpoly([(-hw,z0),(hw,z0),(hw,z1),(-hw,z1)],[.12,.12,.75,.75],3)
        for d,k_,dz in L_:S_.append([(xe+s*d,cy+a*k_,z0+(b-z0)*(1-dz*.35)) for a,b in P_])
        n=len(P_);vs=[q for r_ in S_ for q in r_];st=ng;mt,v0,v1,_h=ST[st];F_=[];U=[]
        for i in range(len(S_)-1):
            for j in range(n):p=(j+1)%n;f=[i*n+j,i*n+p,(i+1)*n+p,(i+1)*n+j];f=f if s>0 else f[::-1];F_.append(f);U.append([((vs[k_][1])/2,v0+(v1-v0)*min(max((vs[k_][2]-7)/3.7,0),1)) for k_ in f])
        f=[(len(S_)-1)*n+j for j in range(n)];f=f if s>0 else f[::-1];F_.append(f);U.append([((vs[k_][1])/2,v0+(v1-v0)*(vs[k_][2]-7)/3.7) for k_ in f]);m.raw(vs,F_,U,mt,.4)
        T0=m.T;m.T=T0@Matrix.Translation((xe+s*1.225,cy,0))@Matrix.Rotation(math.radians(90*s),4,'Z');vq(m,-1.0,1.0,8.45,9.25,-.02,cut(BLUE,0,1,.5,.95),'YM_C_Glass');frame4(m,-1.04,1.04,8.41,9.29,-.02,.06,.05,nv,0,1,.2);tbox(m,(2.3,.04,.16),(0,-.02,8.02),'paint_orange',0,1,L=0,g=.2,drop=((1,1),));tbox(m,(2.3,.04,.13),(0,-.02,7.86),'paint_purple',0,1,L=0,g=.2,drop=((1,1),))
        for q in(-.8,.8):tlathe(m,[(.12,0),(.12,.04),(.09,.05)],10,(q,-.02,7.62),'plastic_cream',R(90),.2)
        m.T=T0
    return m
def rail(lod=0):return [('SM_YM_Viaduct_V2',viaduct(lod)),('SM_YM_StationRoof_V2',roof(lod)),('SM_YM_YouthLine_V2',train(lod))]
