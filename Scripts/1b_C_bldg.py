"""건물 위층과 블록 상점. 층 모듈: x=폭, -Y=바깥, 벽면 y=0, z=0 이 층 바닥띠 아래"""
import importlib;_l=importlib.import_module('1b_C_shop');globals().update({k:v for k,v in _l.__dict__.items() if not k.startswith('__')})
def octa(hu,hv,c):return [(-hu,-hv+c),(-hu+c,-hv),(hu-c,-hv),(hu,-hv+c),(hu,hv-c),(hu-c,hv),(-hu+c,hv),(-hu,hv-c)]
def ring(m,P,prof,g=.3,closed=True,faces=None):
    """고리 P(CCW)를 따라 단면 [(바깥거리,z,띠)] 를 훑는다. 띠는 그 점에서 다음 점까지의 면에 쓴다. 아래->위(바깥면이 보임)"""
    n=len(P);RR=[miter(P,d) for d,*_ in prof];E_=range(n) if faces is None else faces
    for i in E_:
        k=(i+1)%n;L=math.dist(P[i],P[k]);ns=1
        for j in range(len(prof)-1):
            st=prof[j][2];mt,v0,v1,hm=ST[st];h=math.dist(prof[j][:2],prof[j+1][:2]);A,B=RR[j],RR[j+1];z0,z1=prof[j][1],prof[j+1][1];s=max(hm/h,.45) if h>.45*hm else 1.;va=v0 if h>=.45*hm else v1-(v1-v0)*h/hm;u0=i*.37+j*.21;t0=Vector((*A[i],z0));t1=Vector((*A[k],z0));b0=Vector((*B[i],z1));b1=Vector((*B[k],z1));u1=u0+L*s/2
            m._ring=getattr(m,'_ring',None);m.raw([t0,t1,b1,b0],[[0,1,2,3]],[[(u0,va),(u1,va),(u1,v1),(u0,v1)]],mt,g)
def face(m,P,i,z=0):
    """고리의 i 번째 변 위에 모듈을 놓는 변환과 길이"""
    a,b=Vector(P[i]),Vector(P[(i+1)%len(P)]);d=b-a;return m.T@Matrix.Translation((a.x,a.y,z))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'),d.length
def ac(m,x,y,z,lod=0,w=.80,d=.30,h=.58,face_=True):
    """실외기: 몸통, 팬 그릴(둥근 테두리, 동심원, 살), 옆 통풍구, 받침대, 배관. y=뒷면"""
    st='paint_plain_neutral';tbox(m,(w,d,h),(x,y-d/2,z+h/2),st,.018,2 if lod==0 else 1,L=0,g=.35,faces={0:'metal_vent'});fx=x-w*.14;fy=y-d-.001;n=20 if lod==0 else 10
    tlathe(m,[(.235,0),(.235,.018),(.215,.024),(.205,.014)],n,(fx,fy,z+h/2),st,R(90),.3,capt=False);tlathe(m,[(.205,.004),(.02,.0045)],n,(fx,fy,z+h/2),'rubber_ribbed',R(90),0,turns=1.2,capt=False)
    if lod==0:
        for r in(.07,.12,.165):tlathe(m,[(r-.005,.012),(r-.005,.018),(r+.005,.018),(r+.005,.012)],16,(fx,fy,z+h/2),st,R(90),0,capt=False)
        for k in range(8):a=k*math.pi/4;c,s=math.cos(a),math.sin(a);tbox(m,(.20,.006,.008),(fx+c*.105,fy-.014,z+h/2+s*.105),st,0,1,R(0,-math.degrees(a)),g=0,L=0,drop=((1,1),))
        tlathe(m,[(.034,.012),(.030,.022),(.01,.024)],10,(fx,fy,z+h/2),st,R(90),0);tbox(m,(.13,.006,.20),(x+w*.36,y-d-.003,z+h*.62),'plastic_cream',.002,1,g=.1)
        for q in(-1,1):
            for zz in(.05,h-.05):bolt(m,(x+q*(w/2-.035),y-d-.0005,z+zz),.010,'cross_steel',n=8)
        ttube(m,[(x+w/2-.02,y-.10,z+.14),(x+w/2+.07,y-.10,z+.12),(x+w/2+.09,y-.08,z+.30),(x+w/2+.09,y+.02,z+.42)],.020,6,'plastic_cream',.2)
    for q in(-1,1):
        tbox(m,(.045,d+.10,.035),(x+q*w*.32,y-d/2-.01,z-.018),'metal_brushed',.005,1,g=.25)
        if lod==0:tbox(m,(.035,.035,.30),(x+q*w*.32,y-.13,z-.13),'metal_brushed',.004,1,R(-48),g=.2)
def rail(m,x0,x1,y,z,h=.92,lod=0,st='paint_plain_navy'):
    w=x1-x0;tbox(m,(w,.045,.035),((x0+x1)/2,y,z+h),st,.010,2 if lod==0 else 1,L=0,g=.35)
    for q in(.10,):tbox(m,(w,.028,.024),((x0+x1)/2,y,z+q),st,.004,1,L=0,g=.2)
    n=max(2,round(w/(.125 if lod==0 else .25)))
    for i in range(n+1):
        x=x0+.02+(w-.04)*i/n;p=i in(0,n) or i%8==0
        if p:tbox(m,(.038,.038,h),(x,y,z+h/2),st,.005,1,g=.3,drop=((2,1),(2,-1)))
        else:tbox(m,(.015,.015,h-.12),(x,y,z+h/2+.04),st,0,1,g=.12,drop=((2,1),(2,-1)))
def bay(m,w,H,pic,var='',lod=0,wall='concrete_plain',fr='paint_plain_navy',ledge=.29,sill=.62,mull=1,pier=.15,tr=.72,rec=.16):
    """위층 창 한 칸. pic=유리 그림 uv, var: A 실외기, R 난간, O 열린 창, F 화분 상자. lod 0 자세히, 1 간단히, 2 유리와 큰 틀만"""
    s2=2 if lod==0 else 1;z0,z1=sill,H-.15;x0,x1=pier,w-pier
    if lod<2: # 층 사이 띠: 슬래브 끝, 물끊기, 눌린 판
        tbox(m,(w,ledge+.10,.17),(w/2,-ledge/2+.05,.085),'concrete_edge',.018,s2,L=0,g=.4,drop=((0,1),(0,-1),(1,1)));tbox(m,(w,ledge+.05,.045),(w/2,-ledge/2+.0,.192),'granite_cap',.010,1,L=0,g=.25,ufit=(0,w/2),drop=((0,1),(0,-1),(1,1),(2,-1)))
        tbox(m,(x1-x0,.05,z0-.21),(w/2,.015,(z0+.21)/2),wall,.0,1,L=0,g=0,drop=((1,1),(0,1),(0,-1),(2,-1),(2,1)))
        if lod==0:frame4(m,x0+.06,x1-.06,.285,z0-.075,-.014,.030,.024,wall if wall!='concrete_plain' else 'concrete_edge',.006,1,.15)
    else:tbox(m,(w,ledge+.1,.23),(w/2,-ledge/2+.05,.115),'concrete_edge',0,1,L=0,g=.3,drop=((0,1),(0,-1),(1,1)));tbox(m,(w,.05,z0-.21),(w/2,.015,(z0+.21)/2),wall,0,1,L=0,g=0,drop=((1,1),(0,1),(0,-1),(2,-1),(2,1)))
    # 기둥과 인방
    for x in(pier/2,w-pier/2):
        tbox(m,(pier,.26,H-.21),(x,.07,(H+.21)/2),wall,.012 if lod==0 else 0,s2,g=.35 if lod<2 else .2,drop=((2,1),(2,-1),(1,1)))
        if lod==0:tbox(m,(pier*.42,.016,H-.80),(x,-.064,(H+.21)/2+.02),'concrete_edge',.005,1,g=.15,drop=((1,1),))
    tbox(m,(x1-x0,.22,H-z1),(w/2,.09,(H+z1)/2),wall,.010 if lod==0 else 0,1,L=0,g=.25,drop=((0,1),(0,-1),(2,1),(1,1)))
    # 유리(그림 한 장이 살 뒤로 이어진다)
    vq(m,x0,x1,z0,z1,rec,pic,'YM_C_Glass',ao=[.86,.86,.78,.78])
    fw,fd=.055,.085;zt=z0+(z1-z0)*tr;Y=rec-fd/2+.004
    if lod<2:
        frame4(m,x0,x1,z0,z1,Y,fw,fd,fr,.007 if lod==0 else 0,s2,.35)
        if lod==0:frame4(m,x0+fw,x1-fw,z0+fw,z1-fw,Y+.018,.016,.05,'plastic_cream',0,1,0)
        for i in range(1,mull+1):tbox(m,(.045,fd-.01,z1-z0-.1),(x0+(x1-x0)*i/(mull+1),Y,(z0+z1)/2),fr,.006 if lod==0 else 0,1,g=.3,drop=((2,1),(2,-1),(1,1)))
        tbox(m,(x1-x0-.1,fd-.004,.045),(w/2,Y-.003,zt),fr,.006 if lod==0 else 0,1,L=0,g=.3,drop=((0,1),(0,-1),(1,1)))
        tbox(m,(x1-x0+.06,.20,.032),(w/2,.012,z0+.002),'metal_brushed',.008 if lod==0 else 0,s2,L=0,g=.35,drop=((1,1),));tbox(m,(x1-x0+.04,.05,.05),(w/2,-.045,z1+.05),'concrete_edge',.010 if lod==0 else 0,1,L=0,g=.3,drop=((1,1),))
    else:
        for i in range(mull+2):tbox(m,(.06,.05,z1-z0),(min(max(x0+(x1-x0)*i/(mull+1),x0+.03),x1-.03),Y,(z0+z1)/2),fr,0,1,g=.2,drop=((2,1),(2,-1),(1,1)))
        tbox(m,(x1-x0,.05,.055),(w/2,Y,zt),fr,0,1,L=0,g=.2,drop=((0,1),(0,-1),(1,1)))
    if 'O' in var and lod<2: # 위로 열린 창 한 짝
        i=mull;a=x0+(x1-x0)*i/(mull+1)+.03;b=x1-fw;zz=zt-.03;h=zz-z0-fw;M_=MB();frame4(M_,a,b,-h,0,0,.045,.035,fr,.005 if lod==0 else 0,1,.3);vq(M_,a+.04,b-.04,-h+.04,-.04,-.004,cut(pic,(a-x0)/(x1-x0),(b-x0)/(x1-x0),.05,tr-.05),'YM_C_Glass',ao=[1]*4);put(m,M_,Matrix.Translation((0,rec-.09,zz))@Matrix.Rotation(math.radians(-16),4,'X'))
        for x in(a+.03,b-.03):ttube(m,[(x,rec-.08,z0+h*.55),(x,rec-.09-h*.24,z0+h*.16)],.007,5,'metal_brushed',.1)
    if 'A' in var:
        ax=w*(.32 if 'L' in var else .66);ac(m,ax,-ledge+.12,.235,0 if lod==1 and ledge<.2 else lod)
    if 'R' in var and lod<2:rail(m,.06,w-.06,-ledge+.035,.21,.80,lod)
    if 'F' in var and lod<2:
        a,b=x0+.12,x1-.12;tbox(m,(b-a,.20,.19),((a+b)/2,-.125,z0+.10),'wood_planks',.010,1,L=0,g=.35);r=random.Random(int(w*100)+len(var))
        for k in range(int((b-a)/.13)):
            x=a+.08+k*.13;h=r.uniform(.14,.26)
            for q in range(5):
                an=q*1.257+k;dx,dy=math.cos(an)*.10,math.sin(an)*.075;p=[Vector((x,-.125,z0+.18)),Vector((x+dx-.035,-.125+dy,z0+.18+h*.7)),Vector((x+dx+.035,-.125+dy,z0+.18+h*.7)),Vector((x+dx*1.5,-.125+dy*1.5,z0+.18+h))];kt=('in_mint' if q%2 else 'wall_sage') if q<4 or k%2 else 'cloth_coral';mt,v0,v1,_h=ST[kt];up=Vector((dx,dy,.4)).normalized();U=[(.1,v0+.003),(.13,v1-.003),(.12,v0+.004),(.16,v0+.005)]
                for F_ in([[0,1,2],[1,3,2]],[[2,1,0],[2,3,1]]):m.raw(p,F_,[[U[i] for i in f] for f in F_],mt,0)
    for i,x in enumerate((.0,)):pass
def corner_col(m,P,z0,z1,r=.17,st='concrete_plain',n=10,idx=None,g=.35):
    for i in(range(len(P)) if idx is None else idx):
        zz=z0;hs=max(1,round((z1-z0)/1.5));h=(z1-z0)/hs
        for k in range(hs):tlathe(m,[(r-.012,0),(r,.012),(r,h-.012),(r-.012,h)],n,(P[i][0],P[i][1],zz+k*h),st,g=g,capt=False)
def penthouse(m,x0,x1,y0,y1,z0,z1,lod=0):
    """옥상 기계실: 몸통, 가로 루버, 지붕 테"""
    w,d,h=x1-x0,y1-y0,z1-z0;tbox(m,(w-.10,d-.10,h),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),'paint_slate',0,1,L=0,g=.2,drop=((2,-1),));n=int(h/(.16 if lod==0 else .3))
    for i in range(n):
        z=z0+.14+(h-.25)*i/n
        for y,s in((y0+.03,1),(y1-.03,-1)):tbox(m,(w-.3,.11,.018),((x0+x1)/2,y,z),'metal_brushed',0,1,R(35*s),L=0,g=.12,drop=((0,1),(0,-1)))
        for x,s in((x0+.03,-1),(x1-.03,1)):tbox(m,(.11,d-.3,.018),(x,(y0+y1)/2,z),'metal_brushed',0,1,R(0,35*s),L=1,g=.12,drop=((1,1),(1,-1)))
    for x in(x0+.05,x1-.05):
        for y in(y0+.05,y1-.05):tbox(m,(.14,.14,h),(x,y,(z0+z1)/2),'paint_plain_neutral',.01,1,g=.3,drop=((2,-1),))
    tbox(m,(w+.35,d+.35,.10),((x0+x1)/2,(y0+y1)/2,z1+.05),'paint_plain_neutral',.02,1,L=0,g=.4);tbox(m,(w+.15,d+.15,.07),((x0+x1)/2,(y0+y1)/2,z1+.135),'concrete_edge',.015,1,L=0,g=.2)
def roofedge(m,P,zc,lod=0,rails=True,top='concrete_plain',acc='paint_plain_neutral'):
    """처마와 난간벽: 층층이 나온 돌림띠, 난간벽, 두겁돌, 금속 난간. zc=처마 아래"""
    e='concrete_edge';ring(m,P,[(.00,zc,e),(.13,zc+.02,e),(.145,zc+.035,acc),(.145,zc+.12,e),(.20,zc+.145,e),(.26,zc+.16,e),(.275,zc+.175,acc),(.275,zc+.345,e),(.262,zc+.36,'granite_cap'),(.10,zc+.375,top),(.10,zc+.68,e),(.15,zc+.70,e),(.165,zc+.715,'granite_cap'),(.165,zc+.765,e),(.150,zc+.780,'granite_cap'),(-.17,zc+.780,e),(-.18,zc+.70,top),(-.18,zc+.36,top)],.3)
    I=miter(P,-.18);c=sum((Vector(p) for p in I),Vector((0,0)))/len(I);b=max(abs(p[0]) for p in I);nx=int(b)*2;ys=max(abs(p[1]) for p in I)
    o=len(m.v);vs=[(x,y,zc+.40) for x,y in I];k,v0,v1,hm=ST['concrete_plain'];m.raw(vs,[list(range(len(I)))],[[(x/2,v0+(v1-v0)*(y+ys)/(2*ys)) for x,y in I]],k,0)
    if rails:
        Q=miter(P,-.01)
        for i in range(len(Q)):
            T,L=face(m,Q,i);T0=m.T;m.T=T;n=max(1,round(L/2.));st='paint_plain_navy'
            for k_ in range(n+1):tbox(m,(.045,.045,.46),(L*k_/n if 0<k_<n else (.03 if k_==0 else L-.03),0,zc+1.0),st,.005,1,g=.3,drop=((2,-1),))
            for z in(zc+1.22,zc+1.02):tbox(m,(L,.040,.034),(L/2,0,z),st,.008 if lod==0 else 0,1,L=0,g=.3)
            m.T=T0
VARS=[['O','AL','F','','RO','A'],['F','','RO','AL','','O'],['','RO','A','O','F','']]
def tower08(lod=0):
    """8번 건물 전체(1층 상점 앞면과 옥상 정원 제외). 원점 = 월드"""
    m=MB();m.T=Matrix.Translation((-26.522,-18.701,0))@Matrix.Rotation(math.radians(40),4,'Z');P=octa(9.82,6.19,1.85);P=ccw(P);e='concrete_edge';c=0
    for f in range(3):
        for i in range(8):
            T,L=face(m,P,i,5.10+f*3.);T0=m.T;m.T=T;n=max(1,round(L/2.7));mid=(Vector(P[i])+Vector(P[(i+1)%8]))/2;front=mid.y<-6;lf=0 if (lod==0 and mid.y<0) else 1 if lod<2 else 2
            if lod==0 and mid.y>5:lf=2
            for k in range(n):
                v=VARS[f][k%6] if front else ('AL' if (k+f+i)%4==0 and n>1 else 'O' if (k+f)%3==0 else '');M_=MB();bay(M_,L/n,3.0,PANE[(k*3+f*5+i*2)%8],v,lf);put(m,M_,T4(k*L/n))
            m.T=T0
    corner_col(m,P,5.31,14.10,.185,n=10 if lod==0 else 6)
    for f in range(3):ring(m,P,[(.10,5.09+f*3,e),(.30,5.10+f*3,e),(.315,5.115+f*3,e),(.315,5.255+f*3,e),(.30,5.27+f*3,'granite_cap'),(.0,5.312+f*3,e)],.3,faces=None) if lod<2 else None
    roofedge(m,P,14.10,lod)
    # 1층 위 처마: 원래의 넓은 회색 띠(4.45~5.09)를 단이 있는 돌림띠로
    B=ccw(octa(9.88,6.25,.43));ring(m,B,[(-.02,4.44,e),(.06,4.455,e),(.075,4.47,'granite_cap'),(.075,4.56,e),(.13,4.585,e),(.215,4.60,e),(.23,4.615,'granite_cap'),(.23,4.79,e),(.24,4.80,e),(.30,4.815,e),(.315,4.83,'paint_plain_navy'),(.315,4.90,e),(.33,4.915,'granite_cap'),(.33,5.055,e),(.31,5.075,'granite_cap'),(-.62,5.10,e)],.35)
    # 덩어리 사이 틈막이와 1층 옆, 뒷면
    ring(m,B,[(.36,0,'granite_face'),(.36,.30,'granite_cap'),(.34,.33,'granite_cap'),(0,.36,e)],.3,faces=[i for i in range(8) if (Vector(B[i])+Vector(B[(i+1)%8])).y/2>-6.2])
    for i in range(8):
        mid=(Vector(B[i])+Vector(B[(i+1)%8]))/2;T,L=face(m,B,i)
        if mid.y<-6.2 or L<1:
            if L<1 and mid.y>-5.9:T0=m.T;m.T=T;tbox(m,(L,.2,4.1),(L/2,.1,2.4),'concrete_plain',0,1,g=.2,drop=((1,1),(2,1),(2,-1)));m.T=T0
            continue
        T0=m.T;m.T=T;n=round(L/3.3);q=L/n
        for k in range(n):M_=MB();farbay(M_,q,k+i,sh='A' if i%2 else 'B');put(m,M_,T4(k*q))
        m.T=T0
    return m
def farbay(m,w,k,z0=.36,z1=4.45,sh='B',lod=1):
    """먼 상점 앞면 한 칸: 기둥, 하부 판, 창틀, 그림 유리, 간판 띠"""
    pn,pl,cp=SC[sh];p=.14
    for x in(p,w-p):tbox(m,(p*2,.24,z1-z0-.02),(x,.036,(z0+z1)/2-.01),'concrete_plain',.012 if lod<2 else 0,1,g=.3,drop=((2,1),(2,-1),(1,1)))
    a,b=2*p,w-2*p;tbox(m,(b-a,.12,.42),(w/2,.05,z0+.21),pn,0,1,L=0,g=.2,drop=((2,-1),(0,1),(0,-1),(1,1)));tbox(m,(b-a,.18,.05),(w/2,.03,z0+.445),'metal_brushed',.008 if lod<2 else 0,1,L=0,g=.3,drop=((1,1),))
    vq(m,a,b,z0+.45,3.2,.12,FARSHOP if k%2 else [FARSHOP[1],FARSHOP[0],FARSHOP[3],FARSHOP[2]],'YM_C_Glass',ao=[.9,.9,.75,.75])
    for x in(a+.03,(a+b)/2,b-.03):tbox(m,(.06,.09,2.75-z0+0),(x,.075,(z0+.45+3.2)/2),pl,.006 if lod<2 else 0,1,g=.3,drop=((2,1),(2,-1),(1,1)))
    tbox(m,(b-a,.09,.05),(w/2,.072,2.55),pl,0,1,L=0,g=.2,drop=((0,1),(0,-1),(1,1)));tbox(m,(w,.20,.80),(w/2,.0,3.60),pl,.01 if lod<2 else 0,1,L=0,g=.25,drop=((1,1),(0,1),(0,-1)));tbox(m,(w,.28,.07),(w/2,-.03,3.23),pl,.01 if lod<2 else 0,1,L=0,g=.3,drop=((1,1),(0,1),(0,-1)));nr=max(1,math.ceil((z1-4.0)/.5));hr=(z1-4.0)/nr
    for i in range(nr):tbox(m,(w,.24,hr-.004),(w/2,0,4.0+hr*(i+.5)),'concrete_edge' if nr==1 else 'concrete_plain',.01 if lod<2 else 0,1,L=0,g=.3,drop=((1,1),(0,1),(0,-1)),ufit=None)
