"""2-C 공용: 1B-C 모듈에 새 띠, 유리, 실내, 커튼월을 더한다. LOD 0 가까이 / 1 _Far1 / 2 _Far2"""
import importlib,inspect;_l=importlib.import_module('1b_C_bldg');globals().update({k:v for k,v in _l.__dict__.items() if not k.startswith('__')});S1=importlib.import_module('1b_C_shop')
K2L=json.load(open(W+'Export/2_C_kit_layout.json',encoding='utf8'));Y2=K2L['signs_y']
MATS['YM_2C_Kit']=dict(tex='YM_2C_Kit');MATS['YM_2C_KitLit']=dict(tex='YM_2C_Kit',emissive=.42);MATS['YM_2C_FrontLit']=dict(tex='YM_2C_Glass',emissive=.42);MATS['YM_2C_Glass']=dict(tex='YM_2C_Glass',emissive=.30)
for n,s in K2L['strips'].items():ST[n]=('YM_2C_Kit',s['v_min'],s['v_max'],s['height_m']);ST['L:'+n]=('YM_2C_KitLit',s['v_min'],s['v_max'],s['height_m'])
SC.update(V=('paint_panel_neutral','paint_slate','cap_white'),G=('paint_green','paint_plain_neutral','cap_white'),H=('paint_blue','paint_slate','cap_navy'))
def K2(x0,y0,x1,y1,i=2):return [((x0+i)/2048,1-(y1-i+Y2)/2048),((x1-i)/2048,1-(y1-i+Y2)/2048),((x1-i)/2048,1-(y0+i+Y2)/2048),((x0+i)/2048,1-(y0+i+Y2)/2048)]
VIO=[GP((i%4)*512,(i//4)*512,(i%4)*512+512,(i//4)*512+512) for i in range(8)];SKY=[GP((i%4)*512,1024+(i//4)*384,(i%4)*512+512,1408+(i//4)*384) for i in range(8)];G2='YM_2C_Glass';pw_='paint_plain_neutral';pp_='paint_panel_neutral';e_='concrete_edge'
_a=inspect.getsource(S1.awning).replace("Y='cloth_yellow')","Y='cloth_yellow',G='cloth_green',T='cloth_mint')");exec(_a,S1.__dict__,globals())
def rect(a,b):return [(-a,-b),(a,-b),(a,b),(-a,b)]
def on(m,P,i,z,f):
    """i 번째 변의 좌표계에서 f(M_,L) 을 만들어 합친다"""
    T,L=face(MB(),P,i,z);CUR[0]=m.T@T;M_=MB();f(M_,L);put(m,M_,T)
def fq(m,x0,x1,z0,z1,y,st,u=0.):
    """앞면 한 장(먼 단계용 살, 띠)"""
    mt,v0,v1,hm=ST[st];h=z1-z0;w=x1-x0
    if w>=h:k=min(1.,h/hm);vq(m,x0,x1,z0,z1,y,[(u,v1-(v1-v0)*k),(u+w/2,v1-(v1-v0)*k),(u+w/2,v1),(u,v1)],mt,g=.15)
    else:k=min(1.,w/hm);vq(m,x0,x1,z0,z1,y,[(u,v1),(u,v1-(v1-v0)*k),(u+h/2,v1-(v1-v0)*k),(u+h/2,v1)],mt,g=.15)
def cw(m,x0,x1,H,nf,n,pics,lod,wall=pw_,fr='paint_slate',edge=pw_,ledge=.16,sp=.55,rec=.14,seed=0,vent=True,mt=G2,step=3,mull=1,tr=.70,sill=True):
    """커튼월: 층마다 바닥띠와 창 아래 판이 이어지고, 칸마다 살, 가로대, 유리 그림. z=0 이 첫 층 바닥"""
    L=x1-x0;q=L/n;s2=2 if lod==0 else 1;D=((0,1),(0,-1),(1,1))
    for f in range(nf):
        z=f*H;zg,zt=z+sp,z+H-.05;zh=zg+(zt-zg)*tr
        if lod<2:
            tbox(m,(L,ledge+.10,.13),((x0+x1)/2,-ledge/2+.05,z+.065),edge,.014 if lod==0 else 0,s2,L=0,g=.35,drop=D);tbox(m,(L,.06,sp-.13),((x0+x1)/2,.02,z+(sp+.13)/2),wall,0,1,L=0,g=.05,ufit=(0,round(L)/2) if wall==pp_ else None,drop=D+((2,-1),(2,1)))
            if sill:tbox(m,(L,.13,.035),((x0+x1)/2,-.005,zg+.012),'metal_brushed',.007 if lod==0 else 0,1,L=0,g=.3,drop=D)
            tbox(m,(L,.12,.06),((x0+x1)/2,rec-.06,zt+.02),edge,0,1,L=0,g=.2,drop=D+((2,1),))
        else:tbox(m,(L,ledge+.05,.16),((x0+x1)/2,-ledge/2+.02,z+.08),edge,0,1,L=0,g=.3,drop=D);fq(m,x0,x1,z+.16,zg,-.005,wall,f*.3)
        for k in range(n):
            a=x0+k*q;b=a+q;i=(k*step+f*5+seed)%len(pics);vq(m,a,b,zg,zt,rec if lod<2 else .06,pics[i],mt,ao=[.88,.88,.8,.8])
            if lod==2:
                fq(m,a-.05,a+.05,zg,zt,.0,edge,k*.3);fq(m,(a+b)/2-.03,(a+b)/2+.03,zg,zt,.05,fr,k*.2) if mull else None;fq(m,a+.05,b-.05,zh-.03,zh+.03,.05,fr,k*.1);continue
            r=.007 if lod==0 else 0
            if k:tbox(m,(.10,rec+.05,zt-zg),(a,rec/2-.025,(zg+zt)/2),edge,r,1,g=.35,drop=((2,1),(2,-1),(1,1)))
            for j in range(1,mull+1):tbox(m,(.05,.075,zt-zg),(a+q*j/(mull+1),rec-.035,(zg+zt)/2),fr,r,1,g=.3,drop=((2,1),(2,-1),(1,1)))
            tbox(m,(q-.1,.070,.05),((a+b)/2,rec-.034,zh),fr,r,1,L=0,g=.3,drop=D)
            if lod==0:
                frame4(m,a+.05,b-.05,zg,zt,rec-.022,.030,.045,fr,.005,1,.2)
                if vent and (k*7+f*3+seed)%5==0:
                    j=(k+f)%(mull+1);c0=a+.085+q*j/(mull+1);c1=a+q*(j+1)/(mull+1)-.085;hh=zh-zg-.07;M_=MB();frame4(M_,c0,c1,-hh,0,0,.04,.03,fr,.004,1,.3);vq(M_,c0+.035,c1-.035,-hh+.035,-.035,-.004,cut(pics[i],(c0-a)/q,(c1-a)/q,.05,tr-.05),mt,ao=[1]*4);put(m,M_,Matrix.Translation((0,rec-.085,zh-.03))@Matrix.Rotation(math.radians(-14),4,'X'))
def shopfar(m,x0,x1,n,pic,pn,pl,lod,z0=.30,zt=3.28,post=.12,mt=G2,rec=.10):
    """먼 상점 앞면: 하부 판, 창턱, 살, 그림 유리"""
    q=(x1-x0)/n;D=((0,1),(0,-1),(1,1))
    if lod<2:tbox(m,(x1-x0,.10,.46),((x0+x1)/2,-.02,z0+.23),pn,0,1,L=0,g=.2,drop=D+((2,-1),));tbox(m,(x1-x0,.16,.04),((x0+x1)/2,-.03,z0+.48),'metal_brushed',0,1,L=0,g=.3,drop=D)
    else:fq(m,x0,x1,z0,z0+.48,-.03,pn)
    for k in range(n):
        a=x0+k*q;u=pic if k%2 else [pic[1],pic[0],pic[3],pic[2]];vq(m,a,a+q,z0+.48,zt,rec if lod<2 else .0,cut(u,.02,.98,0,1),mt,ao=[.9,.9,.78,.78])
        for j,w in((0,post),(.5,.05)):
            x=min(max(a+q*j,x0+w/2),x1-w/2)
            if lod<2:tbox(m,(w,.16 if j==0 else .07,zt-z0),(x,rec-.08 if j==0 else rec-.03,(z0+zt)/2),pl,0,1,g=.3,drop=((2,1),(2,-1),(1,1)))
            else:fq(m,x-w/2,x+w/2,z0,zt,-.04 if j==0 else -.01,pl,k*.2)
        if lod<2:tbox(m,(q,.07,.05),(a+q/2,rec-.03,2.62),pl,0,1,L=0,g=.25,drop=D)
def rows(m,x0,x1,z0,z1,st,n,y=-.02,d=.06,lod=0,uf=False):
    """간판 띠나 벽을 가로 판 n줄로"""
    h=(z1-z0)/n;L=x1-x0
    if lod==2:fq(m,x0,x1,z0,z1,y-d/2,st);return
    for i in range(n):tbox(m,(L,d,h-.006),((x0+x1)/2,y,z0+h*(i+.5)),st,.007 if lod==0 else 0,1,L=0,g=.3,drop=((1,1),(0,1),(0,-1)),u0=i*.37,ufit=(0,round(L*2)/4) if uf else None)
def windowN(m,w,sh,k=2,zt=2.62,top=3.30,gas=True):
    """5m 밖에서 보는 창: 나사와 겹 베벨을 뺀 V2 창 + 유리 홈"""
    window(m,w,sh,1,k=k,zt=zt,top=top);z0=.812;fw=.07;P=[w*i/k for i in range(k+1)]
    for i in range(k if gas else 0):
        a=P[i]+(fw if i==0 else .0275);b=P[i+1]-(fw if i==k-1 else .0275)
        for q0,q1 in((z0,zt-.0275),(zt+.0275,top)):frame4(m,a,b,q0,q1,-.046,.032,.045,SC[sh][1],0,1,.2)
# ---------- 1층 실내 그림: 가까운 단계를 정면에서 구운 칸(2_C_bake.py)
CUR=[None];REG=[];BAKE=[False];ZW=(.80,3.28);ZD=(.38,3.28)
def _layout():
    """칸 이름 -> 픽셀 자리. YM_2C_Glass 아래 256px 두 줄, 1m 당 약 53px"""
    W6,W6c=3.43,2.34;C={}
    for t,n,w in(('06_0_1_',2,W6),('06_0_0_',3,W6c),('06_0_2_',2,W6),('06_3_4_',2,W6),('06_3_2_',2,W6)):
        for k in range(n):C[t+str(k)]=w
    C.update({'18_51':3.625,'18_52':3.625,'18_53':3.625,'18_54':3.625,'18_61':3.64,'17_3':3.94,'17_4':2.83,'17_5':2.2,'17_6':3.19,'17_7':4.05,'17_8':4.05,'13_1':3.78*.74,'13_s':2.89*.74,'13_d':3.78*.74}) # 13번은 30m 밖에서만 쓰므로 밀도를 낮춘다
    ks=sorted(C,key=lambda k:-C[k]);rows=[[],[]];s=[0,0]
    for k in ks:i=0 if s[0]<=s[1] else 1;rows[i].append(k);s[i]+=C[k]
    q=min((2048-4*len(r))/sum(C[k] for k in r) for r in rows);R={}
    for i,r in enumerate(rows):
        x=0
        for k in r:w=int(C[k]*q);R[k]=(x+2,1792+i*128+2,x+2+w,1792+i*128+126);x+=w+4
    return R
CELL=_layout();ALIAS={'18_62':('18_61',.637,.997),'18_63':('18_61',.41,.99)}  # 9번 뒷벽과 마주 봐 거의 안 보이는 두 칸은 이웃 그림을 나눠 쓴다
DOORS=('06_0_0_1','17_5','13_d')
def reg(key,a,w):
    if BAKE[0]:REG.append((key,CUR[0]@T4(a),w))
def cellq(M,a,w,key,y=.0):
    """그림 한 장. 노멀을 아래로 눕혀 해가 비쳐도 그늘 색으로 남는다(가까운 단계의 실내는 늘 그늘이다)"""
    z0,z1=ZD if key in DOORS else ZW;k_,f0,f1=ALIAS.get(key,(key,0,1));x0,y0,x1,y1=CELL[k_];M.quad([(a,y,z0),(a+w,y,z0),(a+w,y,z1),(a,y,z1)],cut(GP(x0,y0,x1,y1,.5),f0,f1,0,1),'YM_2C_FrontLit',0,ns=[(0,-.2,-.98)]*4,ao=[1]*4)
def frontbay(M,a,w,key,pn,pl,lod):
    """먼 단계 1층 한 칸: 하부 판과 창턱은 모델, 유리 부분은 구운 그림"""
    D=((0,1),(0,-1),(1,1));cellq(M,a,w,key)
    if key in DOORS:
        if lod<2:tbox(M,(w,.40,.355),(a+w/2,-.145,.1775),'granite_face',0,1,L=0,g=.3,drop=((2,-1),(1,1)))
        for q,y0,y1,z in((.42,-1.20,-.34,.19),(.24,-.78,-.34,.365)):dw=min(2.1,w-.3);tbox(M,(dw+2*q-.2,y1-y0,z),(a+w/2,(y0+y1)/2,z/2),'granite_cap',0,1,L=0,g=.4,drop=((2,-1),(1,1)))
        return
    if lod<2:tbox(M,(w,.12,.46),(a+w/2,-.045,.545),pn,0,1,L=0,g=.2,drop=D+((2,-1),));tbox(M,(w,.20,.035),(a+w/2,-.085,.792),'metal_brushed',0,1,L=0,g=.3,drop=D)
    else:fq(M,a,a+w,.30,ZW[0],-.05,pn)
def fronts(M,x0,x1,n,pre,pn,pl,lod,s=0):
    """짝이 되는 가까운 단계가 없는 면: 같은 건물의 그림을 돌려 쓴다"""
    K=[k for k in CELL if k.startswith(pre) and k not in DOORS];q=(x1-x0)/n
    for k in range(n):
        a=x0+k*q;frontbay(M,a+.10,q-.2,K[(k*2+s)%len(K)],pn,pl,lod)
        for x in((a+.05,) if k else (a+.05,)):fq(M,x-.05,x+.05,.3,3.34,-.08,pl) if lod==2 else tbox(M,(.20,.22,3.04),(max(x-.05,x0+.10),.0,1.82),pl,0,1,g=.3,drop=((2,1),(2,-1),(1,1)))
    fq(M,x1-.10,x1,.3,3.34,-.08,pl)
# ---------- 실내
X2='YM_2C_KitLit';Lp='L:plaster_white';Lg='L:paint_green'
def pic2(m,x0,x1,z0,z1,y,uv,fr=Lw):
    frame4(m,x0-.03,x1+.03,z0-.03,z1+.03,y-.01,.035,.025,fr,0,1,.1);vq(m,x0,x1,z0,z1,y-.012,uv,X2)
def nook(m,w):
    """모퉁이 칸에서 옆 가게와 만나는 빈 1m: 뒷벽, 바닥, 천장만. 옆 가게와 겹치지 않게 7mm 띄운다"""
    if w<=0:return
    boards(m,0,w,1.42,3.355,.985,LW);boards(m,0,w,.37,1.42,.985,LS,seed=.3);bx(m,0,w,-.01,.985,.342,.377,Lw,drop=((2,-1),(0,1),(0,-1),(1,1),(1,-1)),L=0);bx(m,0,w,-.01,.985,3.348,3.385,LW,drop=((2,1),(0,1),(0,-1),(1,1),(1,-1)),L=0)
def bigplant(m,x,y,z,s,seed=0):
    r=random.Random(seed);tlathe(m,[(.13*s,0),(.17*s,.26*s),(.19*s,.27*s),(.19*s,.31*s),(.16*s,.31*s),(.15*s,.27*s)],10,(x,y,z),LH if seed%2 else LT,g=.2)
    for k in range(13):
        a=k*2.4;t=r.uniform(.25,1.);h=r.uniform(.55,1.05)*s;dx,dy=math.cos(a)*t*.34*s,math.sin(a)*t*.22*s;b=Vector((x,y,z+.28*s));p1=b+Vector((dx*.5,dy*.5,h*.66));p2=b+Vector((dx*1.25,dy*1.25,h*(1-.25*t)));sd=Vector((-math.sin(a),math.cos(a),0))*.062*s;_,v0,v1,_h=ST[Lg if k%3 else LS];uv=[(.1,v0+.003),(.13,v1-.004),(.13,v0+.004),(.2,v0+.004)]
        for F_ in([[0,1,2],[1,3,2]],[[2,1,0],[2,3,1]]):m.raw([b,p1-sd,p1+sd,p2],F_,[[uv[i] for i in f] for f in F_],X2 if k%3 else KX,0)
def sofa(m,x,y,w,st=LM):
    z=.37;bx(m,x-w/2,x+w/2,y-.30,y+.30,z+.10,z+.40,st,.03,1,.2);bx(m,x-w/2,x+w/2,y+.16,y+.36,z+.38,z+.80,st,.04,1,.2)
    for s in(-1,1):bx(m,x+s*(w/2-.02)-.08,x+s*(w/2-.02)+.08,y-.30,y+.34,z+.10,z+.56,st,.03,1,.2)
    n=max(1,round(w/.7))
    for i in range(n):a=x-w/2+.12+(w-.24)*i/n;bx(m,a+.01,a+(w-.24)/n-.01,y-.31,y+.16,z+.39,z+.50,LW,.03,1,.15)
    for a in(-1,1):bx(m,x+a*(w/2-.1)-.025,x+a*(w/2-.1)+.025,y-.24,y-.19,z,z+.11,Ld)
def interiorL(m,w,v=0,seed=1,accent=LM):
    """로비: 접수대 / 소파와 액자 / 화분과 책장"""
    room(m,w,'A');d=1.
    if v%3==0:
        a,b=max(.2,w/2-1.35),min(w-.2,w/2+1.35);bx(m,a,b,.50,.78,.37,1.36,LH,.01,1,.2,drop=((2,-1),),L=0);bx(m,a-.05,b+.05,.44,.80,1.36,1.41,Lw,.01,1,.2,L=0);bx(m,a+.02,b-.02,.485,.50,.46,.56,accent,L=0);bx(m,a+.02,b-.02,.485,.50,1.16,1.26,accent,L=0);pic2(m,w/2-.98,w/2+.98,1.72,2.64,.975,K2(1536,1008,2048,1248))
        cup(m,a+.35,.60,1.41,LH);plant(m,b-.35,.62,1.41,1.2,seed);bigplant(m,.32,.55,.37,1.15,seed);bigplant(m,w-.32,.55,.37,1.,seed+1)
    elif v%3==1:
        n=2 if w>3 else 1
        for i in range(n):sofa(m,w*(i+.5)/n,.58,min(1.55,w/n-.5),accent)
        for i in range(int(w/.85)):x=w*(i+.5)/int(w/.85);j=(i+seed)%5;pic2(m,x-.27,x+.27,1.68+.10*(i%2),2.22+.10*(i%2),.975,K2(1408+j*128,640,1536+j*128,768))
        if n==2:tlathe(m,[(.16,0),(.03,.03),(.025,.50),(.24,.52),(.24,.55)],12,(w/2,.50,.37),Lw,g=.2);plant(m,w/2,.50,.92,1.,seed)
        bigplant(m,w-.25,.70,.37,1.1,seed)
    else:
        interiorB_part(m,.25,w*.52,seed);bigplant(m,w*.60,.55,.37,1.3,seed);bigplant(m,w*.60+.5,.62,.37,1.,seed+1)
        if w>2.6:sofa(m,w-.85,.60,1.2,accent);pic2(m,w-1.2,w-.5,1.7,2.4,.975,K2(1408+(seed%5)*128,640,1536+(seed%5)*128,768))
    for i in range(max(1,int(w/1.9))):lampA(m,w*(i+.5)/max(1,int(w/1.9)),.36,3.355,2.70)
def interiorB_part(m,a,b,seed):
    """벽 책장 한 덩이"""
    for x in(a,b):bx(m,x-.02,x+.02,.72,1.,.37,2.45,Lw,drop=((2,-1),(1,1)))
    bx(m,a,b,.70,1.,2.43,2.48,Lw,L=0,drop=((1,1),))
    for j,z in enumerate((.50,.92,1.32,1.70,2.08)):bx(m,a+.02,b-.02,.72,1.,z-.022,z,Lw,L=0,drop=((1,1),(0,1),(0,-1)));(books(m,a+.05,b-.05-(.3 if (j+seed)%3==0 else 0),.75,z,.27,seed*7+j),plant(m,b-.18,.86,z,.7,seed) if (j+seed)%3==0 else None)
def pills(m,x0,x1,y,z,seed,h=.155):
    """약 상자 줄: 묶음마다 높이와 깊이가 다르다"""
    r=random.Random(seed);x=x0
    while x<x1-.10:
        n=min(r.randint(2,5),int((x1-x)/.078));
        if n<1:break
        c=r.randrange(0,11-n);w=n*.078;hh=h*r.choice([1,.86,1.12]);dy=r.uniform(0,.03);vq(m,x,x+w,z,z+hh,y+dy,K2(768+c*64,640,768+(c+n)*64,768,1),X2,ao=[.85,.85,1,1]);bx(m,x,x+w,y+dy,y+.13,z,z+hh,LH,drop=((1,-1),(1,1),(2,-1)),L=0);x+=w+r.choice([.01,.02,.10])
def interiorP(m,w,seed=1,counter=False):
    """약국: 흰 선반, 약 상자, 십자"""
    room(m,w,'A');n=max(1,round(w/1.2));q=w/n;y0=.74
    for i in range(n+1):bx(m,min(max(i*q-.018,.0),w-.036),min(max(i*q+.018,.036),w),y0-.01,1.,.37,2.62,LH,drop=((2,-1),(1,1)))
    bx(m,.01,w-.01,y0-.02,1.,2.60,2.86,Lg,.006,1,.2,L=0,drop=((1,1),(0,1),(0,-1)));bx(m,.01,w-.01,y0-.004,1.,.37,.58,LH,L=0,drop=((1,1),(2,-1)))
    for j,z in enumerate((.62,.90,1.18,1.46,1.74,2.02,2.30)):
        bx(m,.01,w-.01,y0,1.,z-.022,z,LH,L=0,drop=((1,1),(0,1),(0,-1)))
        for i in range(n):pills(m,i*q+.04,(i+1)*q-.04,y0+.02,z,seed*41+i*7+j)
    for i in range(n):
        if (i+seed)%2==0:x=(i+.5)*q;pic2(m,x-.12,x+.12,2.62,2.84,y0-.022,K2(1284,1012,1516,1244),LH)
    if counter:
        a,b=.25,w-.25;bx(m,a,b,.34,.58,.37,1.24,LH,.01,1,.2,L=0,drop=((2,-1),));bx(m,a-.03,b+.03,.31,.60,1.24,1.285,Lw,.008,1,.2,L=0);bx(m,a+.02,b-.02,.325,.34,.95,1.06,Lg,L=0);bx(m,b-.55,b-.29,.38,.54,1.285,1.36,LC,.008,1,.2);m2=MB();bx(m2,-.12,.12,-.02,.02,0,.24,LH,.006,1,.2,drop=((1,-1),));vq(m2,-.115,.115,.005,.235,-.02,KP(515,771,765,1021),KX);put(m,m2,T4(b-.42,.42,1.36)@Matrix.Rotation(math.radians(-14),4,'X'));plant(m,a+.25,.45,1.285,1.1,seed);pills(m,a+.5,a+1.0,.40,1.285,seed+3)
    for i in range(max(1,int(w/1.9))):lampA(m,w*(i+.5)/max(1,int(w/1.9)),.30,3.355,2.86)
def goodsP(m,w,seed):
    r=random.Random(seed);bx(m,.03,w-.03,.01,.40,.775,.805,LH,.004,1,.1,L=0);x=.25
    while x<w-.45:
        t=r.random()
        if t<.55:pills(m,x-.1,x+.34,r.uniform(.10,.20),.805,seed+int(x*10),.17);x+=.55
        elif t<.8:plant(m,x,.22,.805,1.2,r.randrange(99));x+=.42
        else:jar(m,x,.2,.805,1.5,Lg);jar(m,x+.17,.24,.805,1.2,LH);x+=.45
def goodsL(m,w,seed):
    r=random.Random(seed);bx(m,.03,w-.03,.01,.40,.775,.805,Lw,.004,1,.1,L=0);x=.35
    while x<w-.3:plant(m,x,.2,.805,r.uniform(1.1,1.5),r.randrange(99));x+=r.uniform(.6,1.2)
def shadow(boxes,T):
    m=MB();m.T=T
    for x0,x1,y0,y1,z0,z1 in boxes:bx(m,x0,x1,y0,y1,z0,z1,'concrete_plain',L=0)
    return m
def plaster(m,x0,x1,z0,z1,lod,wins=(),st='plaster_white',y=0.,fr=pw_,pics=None,mt=G2,seed=0,rec=.14):
    """미장 벽: 띠를 위아래로 뒤집어 이어 이음매가 안 보인다. wins=[(가운데 x, 폭, 아래 줄, 위 줄)] 은 줄 번호로 창을 뚫는다"""
    k,v0,v1,hm=ST[st];n=max(1,round((z1-z0)/.36));h=(z1-z0)/n
    if lod==2:n2=max(1,n//2);
    for j in range(n):
        xs=[x0]
        for c,w,a,b in sorted(wins):
            if a<=j<b:xs+=[c-w/2,c+w/2]
        xs.append(x1);va,vb=(v0,v1) if j%2 else (v1,v0)
        for p,q in zip(xs[::2],xs[1::2]):
            if q-p>.01:vq(m,p,q,z0+j*h,z0+(j+1)*h,y,[(p*.26+j*.31,va),(q*.26+j*.31,va),(q*.26+j*.31,vb),(p*.26+j*.31,vb)],k,g=.05)
    for i,(c,w,a,b) in enumerate(wins):
        q0,q1=z0+a*h,z0+b*h;p,q=c-w/2,c+w/2;vq(m,p,q,q0,q1,y+(rec if lod<2 else .03),pics[(i*3+seed)%len(pics)],mt,ao=[.88,.88,.8,.8])
        if lod==2:
            for x in(p,q,c):fq(m,x-.03,x+.03,q0,q1,y+.02,fr)
            continue
        frame4(m,p,q,q0,q1,y+rec/2+.02,.06,rec-.02,fr,.006 if lod==0 else 0,1,.35);tbox(m,(.045,.06,q1-q0-.1),(c,y+rec-.04,(q0+q1)/2),fr,0,1,g=.3,drop=((2,1),(2,-1),(1,1)));tbox(m,(w-.1,.06,.045),(c,y+rec-.04,q0+(q1-q0)*.68),fr,0,1,L=0,g=.3,drop=((0,1),(0,-1),(1,1)))
        tbox(m,(w+.16,.16,.05),(c,y-.03,q0-.01),'concrete_edge',.010 if lod==0 else 0,1,L=0,g=.35,drop=((1,1),));tbox(m,(w+.10,.07,.07),(c,y-.02,q1+.035),'concrete_edge',.010 if lod==0 else 0,1,L=0,g=.3,drop=((1,1),))
def filler(m,x0,x1,st,lod,z1=3.36):
    """모퉁이 기둥과 첫 창 사이를 막는 벽"""
    if lod==2:fq(m,x0,x1,.25,z1,-.02,st);return
    tbox(m,(x1-x0,.30,z1-.30),((x0+x1)/2,.09,(z1+.30)/2),st,.010 if lod==0 else 0,1,g=.35,drop=((2,1),(2,-1),(1,1)));tbox(m,(x1-x0,.36,.36),((x0+x1)/2,.0,.18),'granite_face',.010 if lod==0 else 0,1,L=0,g=.3,drop=((2,-1),(1,1)))
def pipe(m,x,z0,z1,lod,st='metal_brushed',y=-.09):
    if lod==2:return
    ttube(m,[(x,y,z0),(x,y,z1-.25),(x,y+.10,z1)],.045,8 if lod==0 else 5,st,.3)
    for z in np.arange(z0+.5,z1-.3,1.2):tbox(m,(.13,.10,.035),(x,y+.03,z),st,0,1,g=.2,drop=((1,1),))
def tower(m,C,hu,hv,z0,H,nf,nS,nE,pics,lod,groups=None,fin=None,posts=(),canopy=None,gpic='06',gmt=G2,tint='paint_slate',top=None,ph=None,ventz=()):
    """늘 25m 밖인 흰 틀 유리 건물(5, 10번): 윤곽과 창 배열은 원본과 같다"""
    m.T=C;P=rect(hu,hv);D=((0,1),(0,-1),(1,1));groups=groups or [(z0,H,nf)];zt=groups[-1][0]+groups[-1][1]*groups[-1][2]
    for i,n in enumerate((nS,nE,nS,nE)):
        for g,(z,h,k) in enumerate(groups):on(m,P,i,z,lambda M,L:cw(M,.9,L-.9,h,k,n,pics,lod,seed=i*3+g*7,vent=False,fr=tint,sill=False))
        on(m,P,i,0,lambda M,L:(fronts(M,.9,L-.9,round(L/3.4),gpic,pp_,tint,lod,i) if isinstance(gpic,str) else shopfar(M,.9,L-.9,round(L/3.4),gpic,pw_,tint,lod,.36,mt=gmt),rows(M,.9,L-.9,3.28,4.46,pw_,2,-.04,.06,lod)))
    for z,h,k in groups[1:]:ring(m,P,[(0,z-.36,pw_),(.15,z-.34,pw_),(.15,z-.02,pw_),(0,z,pw_)],.3)
    for sx in(-1,1):
        for sy in(-1,1):
            tbox(m,(.80,.80,4.46),(sx*(hu-.25),sy*(hv-.25),2.23),pw_,.05 if lod<2 else 0,1,g=.4,drop=((2,-1),(2,1)));k=round((zt+.26-5.05)/4) if lod<2 else 1;q=(zt+.26-5.05)/k
            for j in range(k):tbox(m,(.96,.96,q-(.03 if k>1 else 0)),(sx*(hu-.29),sy*(hv-.29),5.05+q*(j+.5)),pw_,.05 if lod<2 else 0,1,g=.4,drop=((2,-1),(2,1)) if k==1 else ())
    ring(m,P,[(.38,0,'granite_face'),(.38,.33,'granite_cap'),(-.1,.36,e_)],.3);ring(m,P,[(0,4.44,pw_),(.36,4.47,pw_),(.36,4.80,tint),(.37,4.9,pw_),(.37,5.07,pw_),(-.2,5.10,pw_)],.3)
    ring(m,P,[(0,zt-.28,pw_),(.15,zt-.25,pw_),(.15,zt+.08,tint),(.13,zt+.11,pw_),(.15,zt+.13,pw_),(.15,zt+.41,pw_),(-.02,zt+.42,pw_),(-.02,zt+.76,pw_),(-.24,zt+.76,pw_),(-.24,zt+.42,pw_)],.35)
    k,v0,v1,_h=ST[e_];m.raw([(-hu,-hv,zt+.43),(hu,-hv,zt+.43),(hu,hv,zt+.43),(-hu,hv,zt+.43)],[[0,1,2,3]],[[(0,v0),(hu,v0),(hu,v1),(0,v1)]],k,0)
    for x in posts:on(m,P,0,5.1,lambda M,L:tbox(M,(.24,.26,zt-5.1),(hu+x,-.08,(zt-5.1)/2),pw_,0,1,g=.35,drop=((2,1),(2,-1),(1,1))))
    if fin is not None:tbox(m,(.82,2*hv+.10,zt+.86-5.1),(fin,0,(zt+.86+5.1)/2),'paint_violet',.03 if lod<2 else 0,1,g=.45,drop=((2,-1),))
    if canopy:
        w,x=canopy;tbox(m,(w,1.78,.26),(x,-hv-.97,3.64),pw_,.03 if lod<2 else 0,1,L=0,g=.45);tbox(m,(w-.3,1.6,.10),(x,-hv-.96,3.47),tint,0,1,L=0,g=.2)
    if ph:
        x0,x1,y0,y1=ph;Q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];
        for i in range(4):on(m,Q,i,zt+.44,lambda M,L:cw(M,.05,L-.05,1.98,1,max(2,round(L/2.4)),PANE,lod,ledge=.05,sp=.2,rec=.08,mt='YM_C_Glass',vent=False,sill=False))
        tbox(m,(x1-x0+.5,y1-y0+.6,.24),((x0+x1)/2,(y0+y1)/2,zt+2.56),pw_,.03 if lod<2 else 0,1,g=.4)
    for x,y,w,d in ventz:tbox(m,(w,d,.45),(x,y,zt+.66),'metal_brushed',0,1,g=.3,faces={1:'metal_vent',0:'metal_vent'},drop=((2,-1),))
def poster(m,x,z,w,uv,lod,y=-.25,mt='YM_2C_KitLit'):
    """대형 광고판: 틀, 뒤판, 위 조명"""
    tbox(m,(w,.20,w),(x,y+.10,z),'paint_plain_navy',0,1,L=0,g=.3,drop=((1,-1),(1,1)));vq(m,x-w/2,x+w/2,z-w/2,z+w/2,y,uv,mt);frame4(m,x-w/2-.16,x+w/2+.16,z-w/2-.16,z+w/2+.16,y-.0,.18,.16,'paint_plain_navy',.02 if lod==0 else 0,1,.4)
    if lod<2:
        tbox(m,(w+.5,.5,.09),(x,y+.02,z+w/2+.22),'metal_brushed',.01 if lod==0 else 0,1,L=0,g=.35)
        for k in range(max(3,round(w/1.4))):
            n=max(3,round(w/1.4));xx=x-w/2+w*(k+.5)/n;ttube(m,[(xx,y,z+w/2+.24),(xx,y-.45,z+w/2+.34),(xx,y-.62,z+w/2+.24)],.018,5,nv_,.2);tlathe(m,[(.10,-.09),(.05,.0),(.02,.03)],8,(xx,y-.62,z+w/2+.20),nv_,R(-24),.3)
nv_='paint_plain_navy'
