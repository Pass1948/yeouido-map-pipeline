"""2~3단계: 색칠 지도 → 칸 배치 layout_X_Y.json. seg_fixed.png(사람이 고친 것)가 있으면 그것을 쓴다.
좌표: 칸 가운데가 원점, x=오른쪽, y=위(북), 단위 m"""
import cv2,numpy as np,json,sys,os,math,random,shutil
from s1_extract import MD,C,F,G,COL
(TX,TX1),(TY,TY1)=[(int(q.split('-')[0]),int(q.split('-')[-1])) for q in sys.argv[1].split(',')];NT=TX1-TX+1;assert NT==TY1-TY+1,'정사각형 구역만';NM=sys.argv[1].replace(',','_');K=4;S=C['m_per_px'];tan=math.tan(math.radians(C['view']['pitch']))
cx=C['origin_px'][0]+(TX+NT/2)*C['tile_m']/S;cy=C['origin_px'][1]+(TY+NT/2)*C['tile_m']/S;R=C['tile_m']*NT/2+C['margin_m']
W2=lambda p:[round((p[0]-cx)*S,3),round((cy-p[1])*S,3)]
src=MD+'seg_fixed.png' if os.path.exists(MD+'seg_fixed.png') else G+'seg.png';seg=cv2.imread(src).astype(int)
names=list(COL);D=np.stack([((seg-np.array(COL[n]))**2).sum(2) for n in names],-1);lab=D.argmin(-1)
far=(D.min(-1)>900).sum()
if far>50:print('경고: 정해진 색이 아닌 픽셀',far,'개 → 가장 가까운 색으로 처리')
M={n:lab==i for i,n in enumerate(names)}
for k in('path','road'): # 보행교가 덮은 자리의 길을 잇는다
    t=np.zeros(lab.shape,np.uint8)
    for e in F[k]:cv2.polylines(t,[np.int32(e['p'])],False,1,e['w'])
    M[k]=M[k]|((t>0)&M['deck'])
r=R/S;x0,y0,x1,y1=int(cx-r),int(cy-r),int(cx+r),int(cy+r);assert x0>=8 and y0>=8 and x1<seg.shape[1]-8 and y1<seg.shape[0]-8,'칸이 도면 밖'
assert not M['water'][y0:y1,x0:x1].any(),'물이 있는 칸은 아직 만들지 못한다: 물 없는 칸을 고르거나 fixes.json 에서 그 자리를 park 로 칠한다' # shortcut: 물가 칸 미지원, 강변 칸을 만들 때 추가
dl=lambda m,k:cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(2,(k,k)))>0
def smooth(m,sg):
    """계단진 경계를 매끈하게: 넓게 잘라 4배로 키우고 흐린 뒤 반으로 자른다"""
    q=8;a=m[y0-q:y1+q,x0-q:x1+q].astype(np.float32);a=cv2.resize(a,None,fx=K,fy=K,interpolation=cv2.INTER_LINEAR);a=cv2.GaussianBlur(a,(0,0),sg*K);return a[q*K:-q*K,q*K:-q*K]>.5
def loops(m,eps=.3,amin=6):
    """[[바깥 고리, 구멍...], ...] 바깥은 반시계, 구멍은 시계 방향"""
    m=np.pad(m[1:-1,1:-1],1).astype(np.uint8);cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out=[]
    def P(c,ccw):
        p=cv2.approxPolyDP(c,eps*K,True)[:,0]/K;q=[W2((x+x0,y+y0)) for x,y in p]
        a=sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)));return q if (a>0)==ccw else q[::-1]
    if h is None:return out
    for i,c in enumerate(cs):
        if h[0][i][3]>=0 or cv2.contourArea(c)<amin*K*K:continue
        L=[P(c,True)];j=h[0][i][2]
        while j>=0:
            if cv2.contourArea(cs[j])>=amin*K*K:L.append(P(cs[j],False))
            j=h[0][j][0]
        if all(len(l)>2 for l in L):out.append(L)
    return out
rm=M['road'].copy();hl=np.zeros(((y1-y0)*K,(x1-x0)*K),np.uint8)
for e in F['road']: # 곧은 큰길은 계단 픽셀 대신 선으로 그린다. 색칠 지도에서 그 길을 지웠으면 그 구간은 그리지 않는다
    if not e.get('straight'):continue
    for a,b in zip(e['p'],e['p'][1:]):
        t=np.zeros(lab.shape,np.uint8);cv2.line(t,a,b,1,e['w']-4)
        if M['road'][t>0].mean()<.9:continue
        cv2.line(t,a,b,1,e['w']+4);rm&=t==0;cv2.line(hl,*[(int((v[0]+.5-x0)*K),int((v[1]+.5-y0)*K)) for v in (a,b)],1,int(e['w']*K))
def dense(l,g=60.):
    """긴 변을 g 이하로 나눈다"""
    o=[]
    for i in range(len(l)):
        a,b=l[i],l[(i+1)%len(l)];n=max(1,math.ceil(math.dist(a,b)/g));o+=[tuple(a[k]+(b[k]-a[k])*j/n for k in(0,1)) for j in range(n)]
    return o
road=smooth(rm,1.2)|(hl>0);hi=lambda m,k:dl(m,int(k*K/S)|1)
walk=hi(road,8.4)&~road
# 공원: 보행교·나무 밑도 공원으로 메운다
park=smooth(cv2.morphologyEx((M['park']|M['path']|M['deck']).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0,1.2)&~road&~walk
path=smooth(M['path'],2.2)&~road&~walk
park=cv2.morphologyEx(park.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(4*K+1,)*2))>0
for q in F['deck']: # 다리 양 끝 25m 는 다리가 바닥이다
    a,b=[np.array([(q[i][j]+q[k][j])/2 for j in(0,1)]) for i,k in((0,1),(2,3))];u=(b-a)/np.linalg.norm(b-a);n_=np.array([-u[1],u[0]])
    for c,sg in((a,1),(b,-1)):
        t=np.zeros(road.shape,np.uint8);cv2.fillPoly(t,[np.int32([((c+u*sg*d+n_*w*6-[x0,y0])*K) for d,w in((.3,-1),(25,-1),(25,1),(.3,1))])],1);path&=t==0
O=dict(tile=[TX,TY],nt=NT,tile_m=C['tile_m'],R=R,half=C['tile_m']*NT/2,source=os.path.basename(src),raised=loops(~road),walk=loops(walk),park=loops(park),path=loops(path))
route=[[W2(p) for p in l['p']] for l in F['route']];KD=[l['kind'] for l in F['route']];GR=[i for i,k in enumerate(KD) if k!='deck']
def rpts(l,st=1.):
    o=[]
    for a,b in zip(l,l[1:]):
        n=max(1,int(math.dist(a,b)/st));o+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    return [p for p in o if abs(p[0])<R and abs(p[1])<R]
RP=[rpts(l) for l in route];O['route']=[dict(kind=k,p=l) for k,l in zip(KD,route)]
# 보행교: 중심선, 폭
dk=[l for l in F['deck']];O['deck']=[]
for q in dk:
    q=[W2(p) for p in q];a=[(q[0][i]+q[1][i])/2 for i in(0,1)];b=[(q[2][i]+q[3][i])/2 for i in(0,1)]
    O['deck'].append(dict(a=a,b=b,w=12.))
# 건물
ang0=math.degrees(math.atan2(route[0][2][1]-route[0][1][1],route[0][2][0]-route[0][1][0]));bm=M['building'].astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(bm,connectivity=4);O['buildings']=[]
def sdist(P,a,b,k=24):
    u=np.array(b)-np.array(a);q=np.array([[x[0]+(y[0]-x[0])*i/k,x[1]+(y[1]-x[1])*i/k] for x,y in zip(P,P[1:]+P[:1]) for i in range(k)])-np.array(a);t=np.clip(q@u/(u@u),0,1);return float(np.hypot(*(q-t[:,None]*u).T).min())
def clip(P,o,d):
    """o 를 지나고 법선 d 인 직선의 d 쪽만 남긴다"""
    Q=[];f=lambda p:(p[0]-o[0])*d[0]+(p[1]-o[1])*d[1]
    for i in range(len(P)):
        a,b=P[i-1],P[i];fa,fb=f(a),f(b)
        if (fa>=0)!=(fb>=0):t=fa/(fa-fb);Q.append([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t])
        if fb>=0:Q.append(b)
    return Q
for i in range(1,n):
    X,Y,w,h,a=s[i]
    if X>x1 or X+w<x0 or Y>y1 or Y+h<y0 or a*S*S<60:continue
    c=max(cv2.findContours((l==i).astype(np.uint8),0,2)[0],key=cv2.contourArea);r_=cv2.minAreaRect(c);fill=cv2.contourArea(c)/(r_[1][0]*r_[1][1]);p=cv2.boxPoints(r_) if fill>.9 else cv2.approxPolyDP(c,3.,True)[:,0]
    P=np.array([W2(q) for q in p])
    if sum(P[j-1][0]*P[j][1]-P[j][0]*P[j-1][1] for j in range(len(P)))<0:P=P[::-1]
    # 큰길·정방향과 7도 안으로 비슷하면 딱 맞춘다
    e=P[1]-P[0];th=math.degrees(math.atan2(e[1],e[0]));m=P.mean(0)
    for t in(0,ang0):
        d=(t-th+45)%90-45
        if fill>.9 and abs(d)<7:q=math.radians(d);P=(P-m)@np.array([[math.cos(q),math.sin(q)],[-math.sin(q),math.cos(q)]])+m;break
    P=[list(map(float,q)) for q in P]
    for k in O['deck']:
        if sdist(P,k['a'],k['b'])>k['w']/2+1.5:continue
        ux,uy=k['b'][0]-k['a'][0],k['b'][1]-k['a'][1];L=math.hypot(ux,uy);nx,ny=-uy/L,ux/L;sd=1 if (m[0]-k['a'][0])*nx+(m[1]-k['a'][1])*ny>0 else -1;P=clip(P,(k['a'][0]+nx*sd*(k['w']/2+1.5),k['a'][1]+ny*sd*(k['w']/2+1.5)),(nx*sd,ny*sd))
    # 도로 가운데선에서 8.5(차도)+4.2(보도) 밖
    for A,B in zip(route[0],route[0][1:]):
        if len(P)<3 or sdist(P,A,B)>13.2:continue
        ux,uy=B[0]-A[0],B[1]-A[1];L=math.hypot(ux,uy);nx,ny=-uy/L,ux/L;sd=1 if (m[0]-A[0])*nx+(m[1]-A[1])*ny>0 else -1;P=clip(P,(A[0]+nx*sd*13.2,A[1]+ny*sd*13.2),(nx*sd,ny*sd))
    # 산책로·옆길 가까이 있는 건물도 길 폭만큼 물린다
    for gi in GR[1:]:
        w=dict(road=13.2,path=4.,street=9.)[KD[gi]]
        for A,B in zip(route[gi],route[gi][1:]):
            if len(P)<3 or sdist(P,A,B)>w:continue
            ux,uy=B[0]-A[0],B[1]-A[1];L=math.hypot(ux,uy);nx,ny=-uy/L,ux/L;sd=1 if (m[0]-A[0])*nx+(m[1]-A[1])*ny>0 else -1;P=clip(P,(A[0]+nx*sd*w,A[1]+ny*sd*w),(nx*sd,ny*sd))
    if len(P)<3:continue
    area=cv2.contourArea(np.float32(P));rr=cv2.minAreaRect(np.float32(P));asp=max(rr[1])/max(min(rr[1]),1);ds=min(math.dist(q,z) for q in P for z in RP[0]) if RP[0] else 99
    ty='office' if ds<20 and area>450 else 'stone' if area>450 or asp>2.2 else 'brown';T=C['types'][ty]
    # 카메라가 남쪽에서 내려다본다. cap = 이동로 가운데선에서 남쪽 5.5m까지 보이는 높이
    cap=99.
    for gi in GR:
        mg=dict(road=5.5,street=3.5,path=2.)[KD[gi]]
        for z in RP[gi]:
            ys=[a[1]+(b[1]-a[1])*(z[0]-a[0])/(b[0]-a[0]) for a,b in zip(P,P[1:]+P[:1]) if (a[0]-z[0])*(b[0]-z[0])<0]
            if ys and max(ys)<z[1]:cap=min(cap,(z[1]-max(ys)-mg)*tan)
    # 1번 사진의 층수 범위에서 건물마다 고른다. 이동로를 가리면 hides 층으로 낮춘다(가려진 데니아는 비침 쉐이더가 보여 준다)
    nf=random.Random('%s%d'%(i,C['seed'])).randint(*T['floors'])
    if 5.6+T['H']*nf>cap:nf=T['hides']
    # 카메라가 지나가는 자리 근처는 옥상 설비(3.3m)까지 카메라보다 4m 넘게 낮아야 한다. 16 = 이동로 가운데에서 보도 끝(12.7)과 여유
    ch,cb=C['view']['cam_m']
    if any(cv2.pointPolygonTest(np.float32(P),(z[0],z[1]-cb),True)>-16 for gi in GR for z in RP[gi]):nf=min(nf,int((ch-4-3.3-4.6)/T['H']))
    O['buildings'].append(dict(id='B%02d'%i,poly=[[round(v,2) for v in q] for q in P],type=ty,floors=nf,cap_m=round(cap,1),area=round(area),inside=bool(abs(m[0])<O['half'] and abs(m[1])<O['half'])))
# 나무: 도면의 나무 + 1번 사진처럼 빽빽하게 채우는 나무. 이동로와 그 남쪽 앞(가리는 자리)은 비운다
rng=random.Random(C['seed']*1000+TX*50+TY);RA=np.array([p for i in GR for p in RP[i]]);DK=O['deck']
at=lambda m,p:m[min(max(int((cy-p[1]/S-y0)*K),0),m.shape[0]-1),min(max(int((cx+p[0]/S-x0)*K),0),m.shape[1]-1)]
bl=np.zeros(road.shape,np.uint8);ov=0
for b in O['buildings']:
    t=np.zeros_like(bl);cv2.fillPoly(t,[np.int32([[((cx+p[0]/S)-x0)*K,((cy-p[1]/S)-y0)*K] for p in b['poly']])],1);ov+=(cv2.erode(t,np.ones((5,5),np.uint8))&bl).sum()>40;bl|=t
bl=hi(bl>0,6);pth=hi(path,3)
def bad(p,h):
    if abs(p[0])>R-2 or abs(p[1])>R-2 or at(road,p) or at(walk,p) or at(bl,p) or at(pth,p):return True
    d=RA-np.array(p)
    if ((np.abs(d[:,0])<2.6)&(d[:,1]>-2.5)&(d[:,1]<h/tan+1)).any():return True
    for k in DK:
        a,b=np.array(k['a']),np.array(k['b']);u=(b-a)/np.linalg.norm(b-a);v=np.array(p)-a;s_=v@u;t=abs(v@np.array([-u[1],u[0]]))
        if -4<s_<np.linalg.norm(b-a)+4 and t<k['w']/2+h*.42+.4:return True
    return False
TR=[];skip=0
for x,y,rad in json.load(open(G+'trees.json')):
    p=W2((x,y))
    if abs(p[0])>R or abs(p[1])>R:continue
    sc=min(1.75,max(1.0,rad*S/5.));
    if bad(p,6*sc):skip+=1;continue
    TR.append([*p,round(sc,2),1])
drawn=len(TR);area=park.sum()/K/K*S*S
for _ in range(int(area/C['forest_m2_per_tree'])*6):
    if len(TR)-drawn>=area/C['forest_m2_per_tree']:break
    p=(rng.uniform(-R,R),rng.uniform(-R,R));sc=round(rng.uniform(1.05,1.6),2)
    if at(park,p) and not bad(p,6*sc) and all(math.dist(p,t[:2])>1.75*(sc+t[2]) for t in TR):TR.append([round(p[0],2),round(p[1],2),sc,0])
kinds=['A','A','A','B','A','B','A','A','CherryB'];O['trees']=[dict(p=t[:2],s=t[2],k=('CherryB' if (not at(park,t[:2])) and rng.random()<.45 else rng.choice(kinds)),rot=rng.randrange(360),pit=bool(not at(park,t[:2])),drawn=bool(t[3]),near=bool(np.hypot(*(RA-np.array(t[:2])).T).min()<5.5)) for t in TR]
O['shrubs']=[]
for _ in range(4000*NT*NT):
    p=(rng.uniform(-R,R),rng.uniform(-R,R))
    if len(O['shrubs'])<150*NT*NT and at(park,p) and not bad(p,1.):O['shrubs'].append([round(p[0],2),round(p[1],2),round(rng.uniform(1.5,2.6),2),rng.randrange(360)])
# 막는 곳 = 풀밭·숲. 보행교 양 끝의 낮은 부분은 연다
low=np.zeros(road.shape,np.uint8);px=lambda p:[((cx+p[0]/S)-x0)*K,((cy-p[1]/S)-y0)*K]
for k in O['deck']:
    a,b=np.array(k['a']),np.array(k['b']);L=np.linalg.norm(b-a);u=(b-a)/L;n_=np.array([-u[1],u[0]])
    for q0,q1 in((-1.,40.),(L-37.,L+1.)):cv2.fillPoly(low,[np.int32([px(a+u*q+n_*w*(k['w']/2-.2)) for q,w in((q0,-1),(q1,-1),(q1,1),(q0,1))])],1)
bl0=np.zeros(road.shape,np.uint8)
for b in O['buildings']:cv2.fillPoly(bl0,[np.int32([px(p) for p in b['poly']])],1)
block=park&~path&~(low>0);open_=~road&~park&~(bl0>0);O['block']=[[dense(l) for l in g] for g in loops(block,.3,4)]
hp=int(O['half']/S*K);c0=road.shape[0]//2;inn=np.zeros(road.shape,bool);inn[c0-hp:c0+hp,c0-hp:c0+hp]=True
free=inn&~block&~(bl0>0);free=cv2.erode(free.astype(np.uint8),cv2.getStructuringElement(2,(int(1.6*K)|1,)*2)) # 몸 반지름 0.8m
n,l,st,_=cv2.connectedComponentsWithStats(free,connectivity=4);z=[p for p in RP[0] if max(map(abs,p))<O['half']-3];q=px(z[len(z)//2]);home=l[int(q[1]),int(q[0])];assert home>0,'큰길 가운데가 막혔다'
miss=[]
for i in GR:
    for p in RP[i]:
        if max(map(abs,p))<O['half']-2:
            q=px(p)
            if l[int(q[1]),int(q[0])]!=home:miss.append((i,round(p[0]),round(p[1])))
ends=[bool((l[max(0,int(q[1])-8):int(q[1])+8,max(0,int(q[0])-8):int(q[0])+8]==home).any()) for k in O['deck'] for q in(px(k['a']),px(k['b']))]
print('걸을 수 있는 넓이',round((l==home).sum()/K/K),'m2, 떨어진 자리',[int(v/K/K) for v in sorted(st[1:,4])[::-1] if v>80*K*K][1:8],'이동로 끊김',len(miss),miss[:12],'보행교 끝 연결',ends)
for i,ln in enumerate(route): # 구역 안 → 밖 → 안
    io=[max(map(abs,p))<O['half']-2 for p,q in zip(ln,ln[1:]) for p in [(p[0]+(q[0]-p[0])*k/50,p[1]+(q[1]-p[1])*k/50) for k in range(51)]]
    if sum(y and not x for x,y in zip([False]+io,io))>1:print('알림: route[%d] 은 걷는 구역 밖으로 나갔다 돌아온다 → 경계에서 막다른 길이 된다'%i)
O['walkable_unreached']=loops((free>0)&(l!=home),.3,6)
# 소품: 큰길·산책로를 따라 일정 간격. 가로등은 적게, 도로 칠·신호등은 없음(사용자 결정)
O['props']=[];deg=math.degrees
def along(l,st,off,s0=0.):
    s=s0;acc=0
    for a,b in zip(l,l[1:]):
        L=math.dist(a,b);u=((b[0]-a[0])/L,(b[1]-a[1])/L)
        while s<acc+L:
            t=s-acc;yield (a[0]+u[0]*t-u[1]*off,a[1]+u[1]*t+u[0]*off),deg(math.atan2(u[1],u[0]));s+=st
        acc+=L
ok=lambda p,mk:abs(p[0])<R-4 and abs(p[1])<R-4 and at(mk,p) and not any(math.dist(p,q['p'][:2])<3.2 for q in O['props'])
def prop(n,p,z,r,s=1.,col=0):O['props'].append(dict(n=n,p=[round(p[0],2),round(p[1],2),z],rot=round(r,1),s=s,col=col))
av=route[0]
for sd in(-1,1):
    for i,(p,r) in enumerate(along(av,13.,sd*11.2,5*sd+6)):
        if ok(p,walk):prop('FlowerBed_Large_V2' if i%3 else '2D_Bench',p,.165,r if sd<0 else r+180)
for p,r in along(av,42.,10.1,20):
    if ok(p,walk):prop('2D_Lamp',p,.165,r-90)
for gi in GR:
    if KD[gi]!='path':continue
    for i,(p,r) in enumerate(along(route[gi],19.,3.9,9)):
        if ok(p,park) and not at(path,p):prop('2D_Bench' if i%2 else 'FlowerBed_V2',p,.2,r)
    for i,(p,r) in enumerate(along(route[gi],60.,-5.4,48)):
        if ok(p,park) and not at(pth,p):prop(('2D_Stall_Red','2D_Stall_Teal')[i%2],p,.2,r+180,1.,1)
for gi in GR:
    if KD[gi]!='street':continue
    for sd in(-1,1):
        for i,(p,r) in enumerate(along(route[gi],15.,sd*3.6,7+sd*4)):
            if at(open_,p) and ok(p,open_):prop('2D_Lamp' if i%4==2 and sd>0 else 'FlowerBed_Large_V2' if i%2 else '2D_Bench',p,.15,r-90 if i%4==2 and sd>0 else r+(180 if sd>0 else 0))
O['trees']=[t for t in O['trees'] if all(math.dist(t['p'],q['p'][:2])>(3.8 if 'Stall' in q['n'] else 2.) for q in O['props'])]
# 검사
json.dump(O,open(G+'layout_%s.json'%NM,'w',encoding='utf8'),ensure_ascii=False)
print('입력',O['source'],'건물',[(b['id'],b['type'],b['floors'],b['cap_m'],b['area'],len(b['poly']),b['inside']) for b in O['buildings']]);print('겹친 건물',ov,'나무 도면',drawn,'추가',len(TR)-drawn,'이동로 때문에 뺌',skip,'덤불',len(O['shrubs']),'소품',len(O['props']))
# 확인 화면 자리: 맵 폴더에 views_<칸>.txt 가 있으면 그것, 없으면 전체 + 이동로를 따라 고르게 5곳
if os.path.exists(MD+'views_%s.txt'%NM):shutil.copy(MD+'views_%s.txt'%NM,G)
else:
    z=[p for i in GR for p in RP[i] if max(map(abs,p))<O['half']-4]
    with open(G+'views_%s.txt'%NM,'w') as f:f.write('all 0 0 %d\n'%(1.9*R)+''.join('v%d %.1f %.1f 40\n'%(i,*z[int(len(z)*(i+.5)/5)]) for i in range(5)))
# 확인 그림
v=np.full((int(2*R*4),)*2+(3,),255,np.uint8);T=lambda P:np.int32([[(p[0]+R)*4,(R-p[1])*4] for p in P])
v[:]=(110,100,95)
for k,c in(('raised',(190,205,215)),('walk',(170,185,200)),('park',(110,190,130)),('path',(140,190,225))):
    for L in O[k]:cv2.fillPoly(v,[T(q) for q in L],c)
for b in O['buildings']:cv2.fillPoly(v,[T(b['poly'])],dict(office=(210,170,90),stone=(130,180,220),brown=(70,100,150))[b['type']]);cv2.putText(v,'%s %dF'%(b['id'],b['floors']),tuple(int(x) for x in T(b['poly']).mean(0)-[30,0]),0,.6,(0,0,0),2)
for k in O['deck']:cv2.line(v,*[tuple(int(x) for x in T([k[q]])[0]) for q in 'ab'],(80,80,170),int(k['w']*4))
for t in O['trees']:cv2.circle(v,tuple(int(x) for x in T([t['p']])[0]),int(2.5*t['s']*4),(60,130,40) if t['drawn'] else (90,170,60),2)
ov_=v.copy();mk=cv2.resize((l==home).astype(np.uint8),(v.shape[1],v.shape[0]),interpolation=0)>0;ov_[mk]=(0,230,255);v=cv2.addWeighted(v,.72,ov_,.28,0)
for l in route:cv2.polylines(v,[T(l)],False,(0,0,255),2)
h=O['half']
for i in range(NT+1):
    q=-h+i*C['tile_m'];cv2.polylines(v,[T([(q,-h),(q,h)]),T([(-h,q),(h,q)])],False,(255,0,255),2);cv2.imwrite(G+'layout_%s.png'%NM,v)
