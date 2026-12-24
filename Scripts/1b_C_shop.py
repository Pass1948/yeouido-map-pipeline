"""1층 상점 V2 모듈. 좌표 규칙은 b_shop 과 같다: x=폭, -Y=거리 쪽, 원점=왼쪽 아래(벽면 y=0)"""
import importlib;_l=importlib.import_module('1b_C_lib');globals().update({k:v for k,v in _l.__dict__.items() if not k.startswith('__')})
SC=dict(A=('paint_panel_mint','paint_plain_mint','cap_mint'),B=('paint_panel_navy','paint_plain_navy','cap_navy'),Y=('paint_yellow','paint_slate','cap_white'))
SUN=.42
def fascia(m,w,sh,lod=0):
    pn,pl,cp=SC[sh]
    tbox(m,(w,.28,.96),(w/2,-.09,3.83),pl,.006,1,L=0,g=.2,drop=((1,1),(2,1),(2,-1)))
    for i in range(4):tbox(m,(w,.030,.2235),(w/2,-.235,3.5145+i*.2255),pl,.007,1,L=0,g=.3,drop=((1,1),),u0=i*.37)
    if lod==0:
        for x in [.09,w-.09]+([w/2-.03,w/2+.03] if w>3 else []):
            for i in range(4):bolt(m,(x,-.250,3.5145+i*.2255),.0085,cp,n=6)
    s=2 if lod==0 else 1
    tbox(m,(w,.36,.045),(w/2,-.13,3.3475),pl,.012,s,L=0,g=.35);tbox(m,(w,.325,.030),(w/2,-.1125,3.383),pl,.008,1,L=0,g=.2);tbox(m,(w,.34,.045),(w/2,-.12,4.3525),pl,.012,s,L=0,g=.35);tbox(m,(w,.315,.028),(w/2,-.1075,4.318),pl,.008,1,L=0,g=.2)
    tbox(m,(w,.30,.028),(w/2,-.10,3.312),pl,.006,1,L=0,g=.2,drop=((2,1),))
def window(m,w,sh,lod=0,zb=.375,k=None,zt=2.62,top=3.30):
    """받침, 하부 판, 창턱, 창틀, 유리. 실내와 간판 띠는 따로"""
    pn,pl,cp=SC[sh];s2=2 if lod==0 else 1;n=2 if w<3 else 4;k=k or (1 if w<3 else 3)
    tbox(m,(w,.40,zb-.05),(w/2,-.165,(zb-.05)/2),'granite_face',.008,s2,L=0,g=.3,drop=((2,-1),(2,1),(1,1)),ufit=(0,w/2));tbox(m,(w,.42,.05),(w/2,-.175,zb-.025),'granite_cap',.010,s2,L=0,g=.45,ufit=(0,w/2),faces={1:'concrete_edge'},drop=((1,1),))
    # 하부 판: 바탕, 위아래 가로대, 칸마다 눌린 판과 몰딩
    zp0,zp1=zb,.775;h=zp1-zp0;tbox(m,(w,.11,h),(w/2,-.045,(zp0+zp1)/2),pl,.004,1,L=0,g=.2,drop=((1,1),(2,-1),(2,1)))
    for z,hh in((zp0+.035,.07),(zp1-.030,.06)):tbox(m,(w,.045,hh),(w/2,-.118,z),pl,.007,s2,L=0,g=.35,drop=((1,1),))
    pw=w/n
    for i in range(n+1):
        wd=.075 if 0<i<n else .055;x=min(max(i*pw,wd/2),w-wd/2);tbox(m,(wd,.045,h-.128),(x,-.118,(zp0+zp1)/2+.005),pl,.006,1,g=.3,drop=((1,1),(2,1),(2,-1)))
    for i in range(n):
        a=i*pw+(.0375 if i else .055);b=(i+1)*pw-(.0375 if i<n-1 else .055);z0,z1=zp0+.070,zp1-.060;tbox(m,(b-a,.012,z1-z0),((a+b)/2,-.103,(z0+z1)/2),pn,0,1,L=0,g=0,ufit=(.5*(i%2),.5*(i%2)+.5) if sh!='Y' else None,drop=((1,1),(0,1),(0,-1),(2,1),(2,-1)))
        if lod==0:frame4(m,a,b,z0,z1,-.112,.016,.020,pl,.005,1,.15)
    # 창턱 두 단
    tbox(m,(w,.23,.026),(w/2,-.085,.799),'metal_brushed' if sh!='A' else pl,.008,s2,L=0,g=.35);tbox(m,(w,.17,.022),(w/2,-.070,.776),pl,.006,1,L=0,g=.2)
    z0=.812;fw=.070
    if lod==0:
        for i in range(int(w)*2):tbox(m,(.028,.006,.007),(.25+i*.5,-.197,.806),'rubber_ribbed',0,1,L=0,g=0,drop=((1,1),))  # 물 빠짐 구멍
    P=[0]+[w*i/k for i in range(1,k)]+[w]
    for i,x in enumerate(P):
        e=i in(0,k);wd=fw if e else .055;xc=min(max(x,wd/2),w-wd/2);tbox(m,(wd,.12 if e else .10,top-z0),(xc,-.05,(z0+top)/2),pl,.010,s2,g=.4,drop=((2,-1),(2,1)))
        if lod==0:
            tbox(m,(wd*.42,.012,top-z0-.30),(xc,(-.115 if e else -.105),(z0+top)/2),pl,.005,1,g=.15,drop=((1,1),))
            tbox(m,(wd+.014,.135 if e else .115,.10),(xc+(.007 if i==0 else -.007 if i==k else 0),-.05,z0+.05),pl,.007,1,g=.3,drop=((2,-1),))
            for z in(z0+.13,zt+.10,top-.06):bolt(m,(xc,(-.1125 if e else -.1025)+(.0 if z>z0+.2 else 0),z),.0065,'cross_steel',n=6)
    tbox(m,(w-.02,.115,.055),(w/2,-.052,zt),pl,.009,s2,L=0,g=.4);
    if lod==0:tbox(m,(w-.04,.05,.016),(w/2,-.118,zt+.032),pl,.005,1,L=0,g=.2)
    for i in range(k):
        a=P[i]+(fw if i==0 else .0275);b=P[i+1]-(fw if i==k-1 else .0275)
        for q0,q1 in((z0,zt-.0275),(zt+.0275,top)):
            if lod==0:
                frame4(m,a,b,q0,q1,-.052,.026,.050,pl,.006,1);frame4(m,a+.026,b-.026,q0+.026,q1-.026,-.036,.011,.026,'plastic_cream',0,1,0);glassq(m,a+.026,b-.026,q0+.026,q1-.026,-.032)
            else:glassq(m,a,b,q0,q1,-.032)
# ---------- 실내 (모두 L: 띠, 재질 YM_C_KitLit 하나)
Lw,Ld,LW,LS,LM,LT,LC,LH='L:shelf_wood','L:shelf_dark','L:wall_cream','L:wall_sage','L:in_mint','L:in_terra','L:in_char','L:in_white'
KX='YM_C_KitLit'
def boards(m,x0,x1,z0,z1,y,st,bw=.1875,seed=0):
    """세로 널판 벽. 판 하나가 띠 한 폭"""
    _,v0,v1,_h=ST[st];n=max(1,round((x1-x0)/bw));d=(x1-x0)/n
    for i in range(n):a=x0+i*d;u=((i*.377+seed)%1);m.quad([(a,y,z0),(a+d,y,z0),(a+d,y,z1),(a,y,z1)],[(u,v1),(u,v0),(u+(z1-z0)/2,v0),(u+(z1-z0)/2,v1)],KX,0,ao=[.74,.74,.88,.88])
def label(m,x,y,z,w,h,d,cell,side=LH,rot=0):
    """앞면에 그림이 있는 상자(봉투, 통조림 상자). 바닥 z"""
    T0=m.T;m.T=T0@T4(x,y,z,rot);bx(m,-w/2,w/2,-d/2,d/2,0,h,side,drop=((1,-1),(2,-1),(1,1)));vq(m,-w/2,w/2,0,h,-d/2,KP(cell*128+3,515,cell*128+125,765),KX);m.T=T0
def jar(m,x,y,z,s,st,lid=Lw,n=6):tlathe(m,[(.040*s,0),(.046*s,.006*s),(.046*s,.095*s),(.036*s,.110*s)],n,(x,y,z),st,g=.15,capt=False);tlathe(m,[(.040*s,.108*s),(.041*s,.128*s),(.030*s,.134*s)],n,(x,y,z),lid,g=0)
def cup(m,x,y,z,st,s=1.,n=6):
    tlathe(m,[(.026*s,0),(.040*s,.018*s),(.045*s,.072*s),(.040*s,.074*s),(.030*s,.022*s)],n,(x,y,z),st,g=.2,capt=True);ttube(m,[(x+.040*s,y,z+.058*s),(x+.066*s,y,z+.054*s),(x+.064*s,y,z+.026*s),(x+.038*s,y,z+.020*s)],.0055*s,5,st,0,False)
def plant(m,x,y,z,s,seed=0):
    r=random.Random(seed);tlathe(m,[(.050*s,0),(.068*s,.10*s),(.076*s,.104*s),(.076*s,.124*s),(.066*s,.124*s),(.060*s,.108*s)],10,(x,y,z),LT if seed%2 else LH,g=.2)
    for k in range(9):
        a=k*2.4;q=r.uniform(.55,1.)*s;t=r.uniform(.35,1.);dx,dy=math.cos(a)*t,math.sin(a)*t;b=Vector((x,y,z+.11*s));p1=b+Vector((dx*.07*q,dy*.05*q,.13*q));p2=b+Vector((dx*.17*q,dy*.11*q,(.24-.12*t)*q));sd=Vector((-math.sin(a),math.cos(a),0))*.030*s
        _,v0,v1,_h=ST[LS if k%3 else LM];v=[b,p1-sd,p1+sd,p2];up=Vector((dx*.3,dy*.3,1)).normalized();uv=[(.1,v0+.002),(.13,v1-.004),(.13,v0+.004),(.2,v0+.004)]
        m.raw(v,[[0,1,2],[1,3,2]],[[uv[0],uv[1],uv[2]],[uv[1],uv[3],uv[2]]],KX,0);m.raw(v,[[2,1,0],[2,3,1]],[[uv[2],uv[1],uv[0]],[uv[2],uv[3],uv[1]]],KX,0)
def cake(m,x,y,z,top,n=12):
    tlathe(m,[(.075,0),(.030,.014),(.018,.030),(.018,.085),(.130,.104),(.140,.110),(.136,.116)],n,(x,y,z),LH,g=.2);tlathe(m,[(.098,0),(.100,.004),(.100,.068),(.090,.080)],n,(x,y,z+.116),top,g=.2)
    for k in range(5):a=k*1.2566;tlathe(m,[(.015,0),(.012,.014),(.003,.022)],5,(x+math.cos(a)*.066,y+math.sin(a)*.066,z+.195),LH,g=0)
    tlathe(m,[(.012,0),(.017,.012),(.010,.026)],8,(x,y,z+.196),LT,g=0)
def books(m,x0,x1,y0,z,h,seed,lit=True,d=.17):
    """책꽂이 한 칸: 묶음마다 높이와 깊이가 다르다. 책등 그림은 늘리지 않고 가로 길이에 맞춘다"""
    r=random.Random(seed);x=x0
    while x<x1-.05:
        w=min(r.uniform(.12,.34),x1-x);hh=h*r.uniform(.78,1.);dd=r.uniform(0,.035);st='books_a' if r.random()<.5 else 'books_b';u=r.uniform(0,1);_,v0,v1,_h=ST[st];T0=m.T
        lean=r.random()<.16 and w<.2
        if lean:m.T=T0@Matrix.Translation((x,0,z))@Matrix.Rotation(math.radians(9),4,'Y')@Matrix.Translation((-x,0,-z))
        vq(m,x,x+w,z,z+hh,y0+dd,[(u,v0),(u+w/2,v0),(u+w/2,v1),(u,v1)],KX,ao=[.8,.8,1,1]);bx(m,x,x+w,y0+dd,y0+d,z,z+hh,LW,drop=((1,-1),(1,1),(2,-1)),L=0);m.T=T0
        x+=w+(.045 if lean else r.choice([0,0,0,.05,.11]))
def lampA(m,x,y,z1,z):
    """갓등: 줄, 갓, 전구"""
    ttube(m,[(x,y,z1),(x,y,z+.17)],.006,5,LC,0,False);tlathe(m,[(.165,0),(.160,.012),(.120,.075),(.050,.125),(.030,.150),(.022,.178)],12,(x,y,z),LM,g=.25);tlathe(m,[(.150,.006),(.050,.110)],12,(x,y,z),LH,g=0,capt=False);m.lathe([(.012,.062),(.045,.040),(.055,.010),(.040,-.020),(.004,-.034)][::-1],10,(x,y,z),mt='YM_Glow',sw='lamp',g=0,capb=False,capt=False)
def room(m,w,sh,d=1.,z0=.37,z1=3.355):
    bx(m,0,w,-.01,d,z0-.03,z0,Lw,drop=((2,-1),(0,1),(0,-1),(1,1),(1,-1)),L=0)
    for i in range(4):bx(m,0,w,-.01+i*(d+.01)/4,-.01+(i+1)*(d+.01)/4,z1,z1+.03,LW,drop=((2,1),(0,1),(0,-1),(1,1),(1,-1)),L=0)
    if sh=='A':boards(m,0,w,1.42,z1,d,LW);boards(m,0,w,z0,1.42,d,LS,seed=.3);bx(m,0,w,d-.03,d,1.40,1.46,Lw,drop=((1,1),(0,1),(0,-1)),L=0);bx(m,0,w,d-.02,d,z1-.07,z1,Lw,drop=((1,1),(0,1),(0,-1),(2,1)),L=0)
    else:boards(m,0,w,z0,z1,d,Ld,.125)
def interiorA(m,w,seed=1,shelf=True,counter=True):
    r=random.Random(seed);room(m,w,'A');d=1.
    if counter: # 뒤쪽 조리대
        a,b=.15,w-.15;y0,y1=.62,.97;z=1.22
        n=max(2,round((b-a)/.5));bx(m,a,b,y0+.03,y1,.37,z,LH,drop=((2,-1),(1,1),(2,1)),L=0)
        for i in range(n):x0=a+(b-a)*i/n;x1=a+(b-a)*(i+1)/n;frame4(m,x0+.03,x1-.03,.47,z-.06,y0+.024,.035,.014,LM,.003,1,0)
        bx(m,a-.03,b+.03,y0-.02,y1,z,z+.045,Lw,.008,1,.2,L=0,drop=((1,1),))
        zz=z+.045;x=a+.40
        if w>3: # 에스프레소 기계
            bx(m,x-.30,x+.30,.70,.95,zz+.04,zz+.42,LH,.015,2,.3,drop=((1,-1),));vq(m,x-.29,x+.29,zz+.05,zz+.41,.701,KP(2,770,510,1022),KX);bx(m,x-.28,x+.28,.63,.70,zz+.03,zz+.075,LC,.006,1,.2);bx(m,x-.32,x+.32,.67,.96,zz+.42,zz+.45,LC,.008,1,.2)
            for q in(-1,1):tlathe(m,[(.030,0),(.034,.01),(.034,.03),(.02,.04)],10,(x+q*.13,.665,zz+.20),LC,g=0);ttube(m,[(x+q*.13,.665,zz+.21),(x+q*.13,.60,zz+.19)],.010,6,Ld,0);cup(m,x+q*.13,.665,zz+.075,LH,.8)
            for q in range(5):cup(m,x-.22+q*.11,.80,zz+.45,(LH,LM,LT)[q%3],.9,8)
            for q in(.23,-.23):tlathe(m,[(.02,0),(.02,.04)],6,(x+q,.90,zz),LC,g=0)
        x=b-.35;bx(m,x-.13,x+.13,.72,.90,zz,zz+.07,LC,.008,1,.2);m2=MB();bx(m2,-.12,.12,-.02,.02,0,.24,LH,.006,1,.2,drop=((1,-1),));vq(m2,-.115,.115,.005,.235,-.02,KP(515,771,765,1021),KX);put(m,m2,T4(x,.76,zz+.07)@Matrix.Rotation(math.radians(-14),4,'X'))
        if w>3:cake(m,(a+b)/2+.25,.80,zz,LT);jar(m,(a+b)/2+.55,.82,zz,1.4,LS);jar(m,(a+b)/2-.12,.82,zz,1.2,LT)
    if shelf: # 벽 선반 두 단
        for lv,z in enumerate((1.86,2.24)):
            a,b=.22,w-.22
            if w>3:b=w-1.42
            bx(m,a,b,.76,d,z,z+.028,Lw,.004,1,.15,L=0,drop=((1,1),))
            for q in np.linspace(a+.12,b-.12,max(2,round((b-a)/1.0)+1)):bx(m,q-.012,q+.012,.80,d,z-.14,z,Ld,drop=((1,1),(2,1)));
            x=a+.10
            while x<b-.10:
                t=r.random();zz=z+.028
                if t<.32:
                    c0=r.randrange(4)
                    for k in range(r.randint(2,3)):
                        if x<b-.08:label(m,x,.88,zz,.115,.20,.075,(c0+k)%4,LH);x+=.135
                elif t<.58:
                    for k in range(r.randint(2,3)):
                        if x<b-.06:jar(m,x,.88,zz,r.uniform(1.0,1.45),(LM,LT,LS,LH)[r.randrange(4)]);x+=.14
                elif t<.75:label(m,x,.88,zz,.15,.21,.10,4+r.randrange(4),LH);x+=.19
                elif t<.88:plant(m,x+.03,.88,zz,.85,r.randrange(99));x+=.25
                else:
                    for k in range(2):cup(m,x,.86,zz,(LH,LM,LT)[r.randrange(3)],1.1,8);cup(m,x,.86,zz+.079,(LH,LM,LT)[r.randrange(3)],1.1,8);x+=.15
                x+=.05
        if w>3:
            X=w-.78;bx(m,X-.56,X+.56,.965,.995,1.74,2.34,Ld,.008,1,.2,drop=((1,1),(1,-1)));vq(m,X-.56,X+.56,1.74,2.34,.965,KP(1539,259,2045,509),KX)
    for i in range(max(1,int(w/1.9))):lampA(m,w*(i+.5)/max(1,int(w/1.9)),.34,3.355,2.62)
def interiorB(m,w,seed=1):
    r=random.Random(seed);room(m,w,'B');n=max(1,round(w/1.));q=w/n;y0=.72;lv=[.46,.86,1.24,1.60,1.96,2.32,2.66]
    for i in range(n+1):bx(m,min(max(i*q-.02,0),w-.04),min(max(i*q+.02,.04),w),y0-.01,1.,.37,2.98,Lw,.004,1,.15,drop=((2,-1),(1,1)))
    bx(m,0,w,y0-.03,1.,2.96,3.06,Lw,.012,1,.3,L=0,drop=((1,1),));bx(m,.01,w-.01,y0-.004,1.,.37,.44,Ld,L=0,drop=((1,1),(2,-1),(2,1)))
    for j,z in enumerate(lv):
        bx(m,.01,w-.01,y0,1.,z-.022,z,Lw,L=0,drop=((1,1),(0,1),(0,-1)))
        for i in range(n):
            a,b=i*q+.03,(i+1)*q-.03;h=(lv[j+1] if j<len(lv)-1 else 2.96)-z-.022;t=r.random()
            if t<.80:books(m,a,b,y0+.02,z,min(.27,h*.90),seed*97+i*13+j)
            elif t<.90:
                for k in range(3):x=a+.13+k*.28;m2=MB();vq(m2,-.09,.09,0,.25,0,G((r.randrange(16))*128+4,1404,0,1596),'YM_Graphics') if 0 else None;label(m,x,y0+.10,z,.17,min(.25,h*.85),.03,4+r.randrange(4),LW)
            else:plant(m,a+.15,y0+.14,z,.75,r.randrange(99));books(m,a+.34,b,y0+.02,z,min(.26,h*.88),seed*31+i+j)
    for i in range(max(1,int(w/1.9))):lampA(m,w*(i+.5)/max(1,int(w/1.9)),.36,3.355,2.70)
def goodsA(m,w,seed):
    """창가 진열대"""
    r=random.Random(seed);bx(m,.03,w-.03,.01,.44,.775,.805,Lw,.004,1,.1,L=0);z=.805;x=.28
    while x<w-.22:
        t=r.random();y=r.uniform(.14,.30)
        if t<.30:cake(m,x,y,z,(LT,LW,LM)[r.randrange(3)]);x+=.42
        elif t<.60:cup(m,x-.06,y,z,(LH,LM,LT)[r.randrange(3)],1.15);cup(m,x+.09,y+.05,z,(LH,LM,LT)[r.randrange(3)],1.15);x+=.36
        elif t<.82:plant(m,x,y,z,1.25,r.randrange(99));x+=.42
        else:label(m,x-.07,y,z,.13,.21,.08,r.randrange(4),LH,.15);label(m,x+.09,y+.03,z,.13,.21,.08,r.randrange(4),LH,-.12);x+=.40
def goodsB(m,w,seed):
    """세워 둔 책과 쌓은 책"""
    r=random.Random(seed);bx(m,.03,w-.03,.01,.44,.775,.805,Lw,.004,1,.1,L=0);z=.805;x=.20
    while x<w-.20:
        t=r.random();y=r.uniform(.13,.26)
        if t<.62:
            i=r.randrange(16);W_,H=.19,.27;rc=Matrix.Rotation(math.radians(-13),4,'X');T0=m.T;m.T=T0@T4(x,y,z,r.uniform(-.12,.12))@rc;bx(m,-W_/2,W_/2,-.014,.014,0,H,LW,.003,1,.15,drop=((1,-1),));vq(m,-W_/2+.003,W_/2-.003,.003,H-.003,-.0141,G(i*128+3,1403,i*128+125,1597),'YM_Graphics')
            m.T=T0;x+=.265
        else:
            h=0
            for k in range(r.randint(3,4)):
                t_=r.uniform(.028,.045);T0=m.T;m.T=T0@T4(x+.05,y+.03,z+h,r.uniform(-.16,.16));bx(m,-.12,.12,-.085,.085,0,t_,(LM,LT,LH,LC,LW)[r.randrange(5)],.004,1,.1,drop=((2,-1),));m.T=T0;h+=t_
            if r.random()<.5:cup(m,x+.05,y+.03,z+h,LH,1.,8)
            x+=.36
def awning(m,w,sh,lod=0):
    """천은 줄마다 가운데가 살짝 처지고, 살대 3~5개가 천을 밀어 올린다"""
    y0,z0,y1,z1=-.24,3.30,-1.18,2.80;cl=dict(A='cloth_mint',B='cloth_coral',Y='cloth_yellow')[sh];N=int(w*4);xa,xb=.02,w-.02;q=(xb-xa)/N;ns=4 if lod==0 else 2;nc=2 if lod==0 else 1;rib=[i for i in range(0,N+1,4)]
    def P(x,t):
        i=(x-xa)/q;k=min(abs(i-a) for a in rib)/2;s=.050+.026*min(k,1)**.8;return (x,y0+(y1-y0)*t,z0+(z1-z0)*t-s*math.sin(math.pi*t)-(.007*math.sin(math.pi*(i%1)) if nc>1 else 0)*(.3+.7*t))
    for i in range(N):
        st=cl if i%2==0 else 'cloth_cream';k,v0,v1,_=ST[st];u0=(i*.311)%1;xs=[xa+q*(i+j/nc) for j in range(nc+1)]
        NS=ns;NC=nc
        for sg,dz in((1,0),(-1,-.018)):
            ns,nc=(NS,NC) if sg>0 else (NS,1);xs=[xa+q*(i+j/nc) for j in range(nc+1)]
            vs=[Vector(P(x,j/ns))+Vector((0,.003 if sg<0 else 0,dz)) for j in range(ns+1) for x in xs];fs=[];uv=[]
            for j in range(ns):
                for c in range(nc):
                    f=[(j,c),(j+1,c),(j+1,c+1),(j,c+1)];f=f if sg>0 else f[::-1];fs.append([a*(nc+1)+b for a,b in f]);uv.append([(u0+a/ns*.53,v0+(v1-v0)*b/nc) for a,b in f])
            m.raw(vs,fs,uv,k,.3 if sg>0 else 0)
        ns,nc=NS,NC
        # 물결 술
        n=4 if lod==0 else 2;sc=lambda t:.150+.045*math.sin(math.pi*t)
        for sg,dy in((1,0),(-1,.008)):
            vs=[];fs=[];uv=[]
            for r_ in range(3):
                for c in range(n+1):t=c/n;x,_,zz=P(xs[0]+q*t,1);L=sc(t);vs.append((x,y1+dy-(.012 if r_==1 else .006 if r_==2 else 0)-.006*math.sin(t*6.28)*(r_/2),zz-(0,.5,1)[r_]*L))
            for a in range(2):
                for c in range(n):f=[(a,c),(a+1,c),(a+1,c+1),(a,c+1)];f=f if sg>0 else f[::-1];fs.append([a_*(n+1)+b for a_,b in f]);uv.append([(u0+.55+a_*.05,v0+(v1-v0)*b/n) for a_,b in f])
            m.raw(vs,fs,uv,k,.3 if sg>0 else 0)
    gs='metal_brushed';nn=8 if lod==0 else 5
    ttube(m,[(xa,y1+.020,z1-.022),(xb,y1+.020,z1-.022)],.015,nn,gs,.25);ttube(m,[(xa,y0+.0,z0-.018),(xb,y0+.0,z0-.018)],.014,nn,gs,.1)
    for a in rib:
        x=min(max(xa+q*a,xa+.03),xb-.03)
        if lod==0:ttube(m,[tuple(Vector(P(x,t))-Vector((0,0,.022))) for t in(0,.3,.65,1)],.0085,5,gs,.1)
        if a in(0,rib[-1]) or (len(rib)>3 and a==rib[len(rib)//2]):
            ttube(m,[(x,-.115,2.74),(x,-.62,2.735),(x,y1+.03,z1-.03)],.0125,nn,gs,.2)
            if lod==0:
                tlathe(m,[(.019,-.02),(.022,-.014),(.022,.014),(.019,.02)],10,(x,-.62,2.735),gs,R(0,90),.15,capb=True);tbox(m,(.050,.012,.13),(x,-.116,2.74),gs,.004,1,g=.25)
                for z in(2.70,2.78):bolt(m,(x,-.122,z),.007,'hex_steel',n=6)
def signboard(m,uv,mt,w=3.98,h=.73,z=3.835,sh='A',lamps=3,lod=0,y=-.250):
    pn,pl,cp=SC[sh];s=2 if lod==0 else 1;tbox(m,(w,.045,h),(0,y-.0225,z),pl,.008,1,L=0,g=.3,drop=((1,1),(1,-1)));frame4(m,-w/2-.010,w/2+.010,z-h/2-.010,z+h/2+.010,y-.034,.048,.068,'metal_brass' if sh=='A' else pl,.009,s,.4)
    vq(m,-w/2+.036,w/2-.036,z-h/2+.036,z+h/2-.036,y-.045,uv,mt)
    if lod==0:
        for x in(-w/2+.014,w/2-.014):
            for q in(-1,1):bolt(m,(x,y-.068,z+q*(h/2-.014)),.010,'slot_brass' if sh=='A' else 'slot_steel',n=6)
    for i in range(lamps): # 거위목 조명
        x=(i-(lamps-1)/2)*w/lamps;zt=z+h/2+.075;yy=y-.045;ttube(m,[(x,-.20,zt),(x,yy-.14,zt+.13),(x,yy-.30,zt+.15),(x,yy-.40,zt+.08),(x,yy-.42,zt+.02)],.011,8 if lod==0 else 5,'paint_plain_navy',.3)
        Rl=R(-24);tlathe(m,[(.085,-.075),(.082,-.066),(.060,-.018),(.026,.012),(.016,.036)],14 if lod==0 else 8,(x,yy-.420,zt+.0),'paint_plain_navy',Rl,.35)
        c=Vector((x,yy-.420,zt));m.lathe([(.001,-.070),(.074,-.066)],12,c,Rl,mt='YM_Glow',sw='lamp',g=0,capb=False,capt=False);tlathe(m,[(.038,0),(.038,.006),(.022,.012)],10,(x,-.250,zt),'paint_plain_navy',R(90),.2) if lod==0 else None
def blade(m,sh,x=0):
    c=(x,-.62,2.98);M=R(0,90);g='metal_brushed';tbox(m,(.075,.014,.20),(x,-.112,3.42),g,.005,2,g=.3)
    for z in(3.355,3.485):bolt(m,(x,-.119,z),.011,'hex_steel',n=6)
    ttube(m,[(x,-.11,3.42),(x,-.96,3.42)],.013,8,'paint_plain_navy',.3);tlathe(m,[(.013,0),(.022,.012),(.013,.030),(.004,.036)],10,(x,-.955,3.42),'metal_brass',R(90),.2)
    ttube(m,[(x,-.115,3.36),(x,-.20,3.34),(x,-.27,3.36),(x,-.30,3.405)],.008,6,'paint_plain_navy',.2)
    for y in(-.47,-.77):ttube(m,[(x,y,3.415),(x,y,3.275-.0)],.006,6,g,0);tlathe(m,[(.013,-.008),(.013,.008)],8,(x,y,3.405),'metal_brass',g=0,capb=True)
    tlathe(m,[(.286,-.030),(.300,-.036),(.318,-.030),(.318,.030),(.300,.036),(.286,.030)],32,c,'metal_brass' if sh=='A' else 'metal_brushed',M,.4,capb=False,capt=False);cx,cy,r=(1680,985,116) if sh=='A' else (1926,985,112);n=32
    for sg in(-1,1):
        vs=[(c[0]+sg*.0295,c[1]+.292*math.cos(2*math.pi*i/n),c[2]+.292*math.sin(2*math.pi*i/n)) for i in range(n)];uv=[((cx+sg*r*math.cos(2*math.pi*i/n))/2048,1-(cy-r*math.sin(2*math.pi*i/n))/2048) for i in range(n)];f=list(range(n))
        if sg<0:f=f[::-1];uv=uv[::-1]
        m.raw(vs,[f],[uv],'YM_Graphics',0)
def pillar(m,w=.88,d=.98,y0=-.40,lod=0):
    """돌기둥: 받침 2단, 줄눈이 있는 판석 6단, 띠, 머리. 벽등"""
    yc=y0+d/2;xc=w/2;tbox(m,(w+.10,d+.02,.34),(xc,yc,.17),'granite_face',.018,2,L=0,g=.4,drop=((2,-1),(1,1)));tbox(m,(w+.07,d+.005,.06),(xc,yc,.37),'granite_cap',.014,2,L=0,g=.4,drop=((1,1),))
    z=.40;hs=[.52]*5+[.33]
    bx(m,.02,w-.02,y0+.04,y0+d-.02,.4,4.36,'concrete_edge',g=0,drop=((2,1),(2,-1),(1,1)))
    for i,h in enumerate(hs):tbox(m,(w,d-.04,h-.014),(xc,yc,z+h/2),'granite_cap' if i%2 else 'concrete_plain',.016,2 if lod==0 else 1,L=0,g=.35,drop=((1,1),));z+=h
    tbox(m,(w+.06,d,.07),(xc,yc,z+.035),'granite_cap',.016,2,L=0,g=.4,drop=((1,1),));z+=.07;tbox(m,(w+.02,d-.02,.03),(xc,yc,z+.015),'concrete_edge',.008,1,L=0,g=.2,drop=((1,1),));z+=.03
    tbox(m,(w,d-.04,4.31-z),(xc,yc,(z+4.31)/2),'concrete_plain',.012,2,L=0,g=.35,drop=((1,1),));tbox(m,(w-.22,.02,4.31-z-.24),(xc,y0+.018,(z+4.31)/2),'granite_face',.008,1,L=0,g=.2,drop=((1,1),))
    tbox(m,(w+.05,d,.075),(xc,yc,4.345),'granite_cap',.016,2,L=0,g=.4,drop=((1,1),))
    if lod==0: # 벽등
        zz=2.35;tbox(m,(.12,.02,.24),(xc,y0+.012,zz),'paint_plain_navy',.006,2,g=.3);ttube(m,[(xc,y0,zz+.05),(xc,y0-.10,zz+.09),(xc,y0-.14,zz+.06)],.010,8,'paint_plain_navy',.2);tlathe(m,[(.080,-.02),(.076,-.01),(.05,.03),(.02,.05),(.012,.06)],12,(xc,y0-.14,zz+.01),'paint_plain_navy',g=.3)
        m.lathe([(.004,-.20),(.040,-.18),(.060,-.10),(.055,-.02)],12,(xc,y0-.14,zz+.01),mt='YM_Glow',sw='lamp',g=.2,capt=False)
        for q in(-1,1):bolt(m,(xc,y0+.002,zz+q*.095),.009,'slot_brass',n=6)
def easel(m,c,rot,g):
    T0=m.T;m.T=T0@Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z');rc=R(-10);o=Vector((0,0,.55));f=lambda p:rc@Vector(p)+o;W_='wood_frame'
    for x in(-.265,.265):tbox(m,(.045,.034,1.02),f((x,0,-.03)),W_,.007,2,rc,g=.4)
    for z,h in((.445,.05),(-.405,.05)):tbox(m,(.50,.030,h),f((0,0,z)),W_,.006,2,rc,L=0,g=.35)
    tbox(m,(.49,.012,.81),f((0,.002,.02)),'wood_planks',0,1,rc,g=0,drop=((1,-1),));m.quad([f((-.243,-.006,-.382)),(f((.243,-.006,-.382))),f((.243,-.006,.422)),f((-.243,-.006,.422))],g,'YM_Graphics')
    for x in(-.235,.235):tbox(m,(.040,.026,1.00),(x,.185,.49),W_,.006,1,R(13),g=.35)
    tbox(m,(.46,.022,.05),(0,.225,.30),W_,.005,1,R(13),L=0,g=.3)
    for x in(-.265,.265):tlathe(m,[(.012,-.03),(.012,.03)],8,f((x,.028,.47)),'metal_brass',R(0,90),.1,capb=True)
    for x in(-.265,.265):
        for z in(.445,-.405):bolt(m,f((x,-.0175,z)),.008,'slot_brass',rc@Vector((0,-1,0)),n=6)
    m.T=T0
def full_window(w,sh,seed,lod=0,shelf=True):
    m=MB();window(m,w,sh,lod);fascia(m,w,sh,lod)
    (interiorA if sh=='A' else interiorB)(m,w,seed);(goodsA if sh=='A' else goodsB)(m,w,seed+1);return m
def full_door(sh,seed):
    m=door_mb(sh=sh)
    if sh=='A':interiorA(m,2.,seed,counter=False)
    else:interiorB(m,2.,seed)
    return m
def sgn(sh):return G(*((20,876,1516,1100) if sh=='A' else (20,1146,1516,1370)))
def bl(f,*a,**k):m=MB();f(m,*a,**k);return m
PROTO={'SM_YM_Shop_Window4m_V2':lambda:full_window(4.,'A',5),'SM_YM_Shop_Window2m_V2':lambda:full_window(2.,'A',3),'SM_YM_Shop_Window4m_Navy_V2':lambda:full_window(4.,'B',7),'SM_YM_Shop_Door2m_Mint_V2C':lambda:full_door('A',2),'SM_YM_Shop_Door2m_Navy_V2':lambda:full_door('B',9),'SM_YM_Shop_Awning4m_V2':lambda:bl(awning,4.,'A'),'SM_YM_Shop_Awning2m_V2':lambda:bl(awning,2.,'A'),'SM_YM_Shop_Pillar_V2':lambda:bl(pillar),'SM_YM_Shop_SignBoard_V2':lambda:bl(signboard,sgn('A'),'YM_Graphics'),'SM_YM_Shop_BladeSign_V2':lambda:bl(blade,'A')}
def corner():
    """b_shop.corner 와 같은 자리, 같은 순서"""
    m=MB();a=math.atan2(.6428,.7660);u=Vector((math.cos(a),math.sin(a),0));n=Vector((u.y,-u.x,0));o=Vector((-26.522,-18.701,0))+n*6.252;B=Matrix.Translation(o)@Matrix.Rotation(a,4,'Z');m.T=B
    at=lambda x,f,*q,**k:put(m,f(*q,**k),T4(x))
    at(-9,full_window,2.,'A',3);at(-7,full_door,'A',2);at(-5,full_window,4.,'A',5);at(-1,full_window,4.,'B',7);at(3,full_door,'B',9);at(5,full_window,4.,'B',11)
    # 두 가게 사이 기둥
    tbox(m,(.20,.20,2.90),(-1,-.10,1.86),'concrete_plain',.012,2,g=.4,drop=((2,-1),));tbox(m,(.24,.44,.055),(-1,-.18,.405),'granite_cap',.010,2,L=0,g=.3);tbox(m,(.23,.30,1.03),(-1,-.17,3.845),'concrete_plain',.012,2,g=.4,drop=((1,1),))
    for x in(-9.86,8.98):at(x,bl,pillar)
    for x,w,s in((-5,4.,'A'),(-1,4.,'B'),(5,4.,'B'),(-9,2.,'A')):at(x,bl,awning,w,s)
    at(-5,bl,signboard,sgn('A'),'YM_Graphics',sh='A');at(4,bl,signboard,sgn('B'),'YM_Graphics',sh='B');at(-6.80,bl,blade,'A');at(3.20,bl,blade,'B')
    for x,s in((-8.99,1),(-1.,1),(-1.0,-1),(8.99,-1)):
        z0,z1=.37,3.355;_,v0,v1,_h=ST[LW]
        for i in range(5):a_,b_=-.01+i*.202,-.01+(i+1)*.202;p=[(x+s*.012,b_,z0),(x+s*.012,a_,z0),(x+s*.012,a_,z1),(x+s*.012,b_,z1)];uv=[(0,v0),(0,v1),(1.49,v1),(1.49,v0)];p,uv=(p,uv) if s>0 else (p[::-1],uv[::-1]);m.quad(p,uv,KX,0,ao=[.8]*4)
    easel(m,(-5.15,-.95,0),.25,G(942,422,1238,838))  # 카페 앞 입간판. D 는 서점 앞 것만 둔다
    for x,g in((-8.35,G(1262,422,1558,838)),(8.45,G(1582,422,1878,838))):vq(m,x-.24,x+.24,1.35,2.02,-.0335,g,'YM_Graphics')
    return m
