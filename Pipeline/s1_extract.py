"""1단계: 도면 → 색칠 지도(seg.png) + 대조 그림(overlay.png) + 나무 점(trees.json)
사람이 고친 seg_fixed.png 는 절대 쓰지 않는다(읽기는 2단계가 한다)."""
import cv2,numpy as np,json,sys,os
from new_map import grid
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
MD=W+'Maps/'+os.environ['YM_MAP']+'/';C=json.load(open(MD+'map.json',encoding='utf8'));F=json.load(open(MD+'fixes.json',encoding='utf8'));G=MD+'Gen/';os.makedirs(G,exist_ok=True)
# 색(BGR): 그림판에서 그대로 찍어 쓰는 단색
COL=dict(water=(200,150,70),road=(90,90,90),building=(60,130,240),park=(90,190,120),paved=(190,215,230),bridge=(200,80,160),deck=(60,60,150),path=(120,180,225))
def E(k):return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def op(m,k):return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,E(k))>0
def cl(m,k):return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,E(k))>0
def dens(m,k):return cv2.blur(m.astype(np.float32),(k,k))
def big(m,a):
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4);k=s[:,4]>=a;k[0]=False;return k[l]
def check():
    """fixes.json 이 뒷단계의 전제를 지키는지. 틀리면 무엇을 고칠지 알려 주고 멈춘다"""
    e=[];r=F['route'];ln=lambda p:sum(np.hypot(*(np.subtract(a,b))) for a,b in zip(p,p[1:]))
    if C['m_per_px']!=1:e.append('m_per_px 는 1 이어야 한다: new_map.py 로 이미지를 다시 맞춘다')
    if not r or r[0]['kind']!='road' or len(r[0]['p'])<3:e.append('route[0] 은 kind=road 이고 점이 3개 이상이어야 한다(가장 큰 길)')
    e+=['route[%d] kind 는 road/street/path/deck 중 하나'%i for i,l in enumerate(r) if l['kind'] not in('road','street','path','deck')]
    e+=['route[%d] 점이 2개 미만이거나 같은 점이 이어진다'%i for i,l in enumerate(r) if len(l['p'])<2 or any(a==b for a,b in zip(l['p'],l['p'][1:]))]
    e+=['deck[%d] 은 점 4개, 길이 130 이상이어야 오르내릴 수 있다'%i for i,q in enumerate(F['deck']) if len(q)!=4 or ln([np.add(q[0],q[1])/2,np.add(q[2],q[3])/2])<130]
    if len(F['deck'])!=sum(l['kind']=='deck' for l in r):e.append('deck 마다 route 에 kind=deck 인 가운데선이 하나씩 있어야 한다')
    if e:sys.exit('fixes.json 고칠 것:\n- '+'\n- '.join(e))
def save(seg,im,T,bm):
    json.dump(T,open(G+'trees.json','w'));cv2.imwrite(G+'seg.png',seg);o=cv2.addWeighted(im,.55,seg,.45,0)
    for p in cv2.findContours(bm,0,2)[0]:cv2.drawContours(o,[p],-1,(0,60,220),1)
    for x,y,r in T:cv2.circle(o,(int(x),int(y)),max(2,int(r)),(0,110,0),1)
    for l in F['route']:cv2.polylines(o,[np.int32(l['p'])],False,(0,0,255),1)
    cv2.imwrite(G+'overlay.png',grid(o,C))
def shapes():
    """어떤 이미지든: fixes.json 에 적은 도형만으로 색칠 지도를 만든다. 뒤에 칠한 것이 위로 온다"""
    im=cv2.imread(MD+C['plan']);seg=np.zeros_like(im);seg[:]=COL['paved'];bm=np.zeros(im.shape[:2],np.uint8)
    for k in('park','water'):
        for p in F[k]:cv2.fillPoly(seg,[np.int32(p)],COL[k])
    for k in('path','road'):
        for e in F[k]:cv2.polylines(seg,[np.int32(e['p'])],False,COL[k],e['w'])
    for p in F['deck']:cv2.fillPoly(seg,[np.int32(p)],COL['deck'])
    for i,p in enumerate(F['building']):
        t=np.zeros_like(bm);cv2.fillPoly(t,[np.int32(p)],1);hit=(t>0)&(seg==COL['road']).all(2)
        if hit.sum()>.1*t.sum():print('경고: building[%d] 이 도로와 %d%% 겹친다'%(i,100*hit.sum()/t.sum()))
        t[(cv2.dilate(bm,np.ones((3,3),np.uint8))>0)|hit]=0;bm|=t # 붙은 건물 사이 1px 틈 = 따로 된 동
    seg[bm>0]=COL['building'];T=[[float(v) for v in t] for t in F['tree']];save(seg,im,T,bm);print('건물',len(F['building']),'나무',len(T),'이동로',len(F['route']))
def run():
    im=cv2.imread(MD+C['plan']);g=cv2.cvtColor(im,6);H,Wd=g.shape
    # 물: 테두리에서 이어지는 평평한 배경
    flat=(np.abs(cv2.medianBlur(g,5).astype(int)-224)<7)&(dens(np.abs(g.astype(int)-224)>10,7)<.12)
    n,l,_,_=cv2.connectedComponentsWithStats(flat.astype(np.uint8),connectivity=4)
    edge=set(np.r_[l[0],l[-1],l[:,0],l[:,-1]])-{0};bg=np.isin(l,list(edge))
    island=op(cl(~cv2.dilate(bg.astype(np.uint8),E(5)).astype(bool),5),61);island=big(island,50000)
    c,_=cv2.findContours(island.astype(np.uint8),0,2);t=np.zeros_like(g);cv2.drawContours(t,c,-1,1,-1);island=t>0
    # 나무: 어두운 테두리+회색 속
    dk=cv2.GaussianBlur(g,(0,0),2)<172
    tm=op(dk,5)
    # 건물: 밝은 가는 격자(top-hat)가 촘촘한 회색 면
    th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((5,5),np.uint8))
    base=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    line=g<120
    grid=(dens(th>9,9)>.30)&(cv2.blur(base,(5,5))>165)&(cv2.blur(g,(7,7))<235)&~tm&~line
    grid=op(cl(grid,5)&~line,9);grid=big(grid,150)&island
    # 도로: 흰 띠. 난간(건물 흰 테두리)은 건물을 부풀려 뺀다
    wh=cv2.morphologyEx(g,cv2.MORPH_CLOSE,E(3))>=238
    near=cv2.dilate(grid.astype(np.uint8),E(13))>0
    road=big(op(wh,7)&~(near&~op(wh,11)),220)
    road=cl(road,9)&~grid
    bridge=big(op(cl(g>=234,5),5)&~island,250)
    # 건물마다: 격자 + 흰 테두리까지 넓혀 다각형화
    lab=np.zeros((H,Wd),np.int32);n,l,s,_=cv2.connectedComponentsWithStats(grid.astype(np.uint8),connectivity=4);polys=[]
    for i in range(1,n):
        m=(l==i).astype(np.uint8);cs,_=cv2.findContours(m,0,2);c=max(cs,key=cv2.contourArea);r=cv2.minAreaRect(c);ra=r[1][0]*r[1][1]
        if ra<150 or min(r[1])<8:continue
        fill=cv2.contourArea(c)/ra
        if fill<.5 and s[i,4]<900:continue
        # 85% 넘게 차면 직사각형, 아니면 단순화한 다각형
        p=cv2.boxPoints(r) if fill>.82 else cv2.approxPolyDP(cv2.convexHull(c) if cv2.contourArea(c)/cv2.contourArea(cv2.convexHull(c))>.9 else c,3.2,True)[:,0]
        q=tuple(float(v) for v in np.mean(p,0))
        if any(cv2.pointPolygonTest(np.float32(z),q,False)>=0 for z in F['no_building']) and not any(cv2.pointPolygonTest(np.float32(p),tuple(map(float,k)),False)>=0 for k in F['keep_building']):continue
        polys.append(np.float32(p))
    seg=np.zeros((H,Wd,3),np.uint8);seg[:]=COL['water'];seg[island]=COL['paved']
    # 공원·녹지: 격자·도로를 뺀 나머지 중 큰 덩어리(가운데 공원, 바깥 강변)
    rest=island&~road&(cv2.dilate(grid.astype(np.uint8),E(9))==0)
    pk=big(op(rest,31),9000);pk=(cv2.dilate(pk.astype(np.uint8),E(27))>0)&rest
    rim=island&~(cv2.erode(island.astype(np.uint8),E(75))>0)&~road
    bed=(cv2.dilate(tm.astype(np.uint8),E(9))>0)&island&~road&~near
    seg[pk|(rim&~near)|bed]=COL['park']
    for i in F['park']:cv2.fillPoly(seg,[np.int32(F['no_building'][i])],COL['park'])
    seg[bridge]=COL['bridge'];seg[road&island]=COL['road'];seg[road&~island]=COL['bridge']
    # 곧은 큰길: 선에서 삐져나온 조각만 지운다. 띠 밖까지 이어지는 옆길은 남긴다
    for e in F['road']:
        if not e.get('straight'):continue
        q=[np.int32(e['p'])];ln=np.zeros_like(g);wd=np.zeros_like(g);cv2.polylines(ln,q,False,1,e['w']);cv2.polylines(wd,q,False,1,e['w']+18);rd=(seg==COL['road']).all(2)
        n,l,_,_=cv2.connectedComponentsWithStats((rd&(ln==0)).astype(np.uint8),connectivity=4);out=set(np.unique(l[(wd==0)&(l>0)]));seg[(l>0)&(wd>0)&~np.isin(l,list(out))]=COL['paved']
    for z in F.get('repaint_park',[]):cv2.fillPoly(seg,[np.int32(z)],COL['park'])
    for k in('path','road'):
        for e in F[k]:cv2.polylines(seg,[np.int32(e['p'])],False,COL[k],e['w'])
    for k in('water','deck'):cv2.fillPoly(seg,[np.int32(p) for p in F[k]],COL[k])
    seg[~island&(seg==COL['road']).all(2)]=COL['bridge']
    bm=np.zeros_like(g)
    for p in polys:
        t=np.zeros_like(g);cv2.fillPoly(t,[np.int32(np.round(p))],1);t=cv2.dilate(t,np.ones((5,5),np.uint8))
        seg[(cv2.dilate(t,np.ones((3,3),np.uint8))>0)&(bm>0)]=COL['paved'] # 붙은 건물 사이 1px 틈 = 따로 된 동
        t[cv2.dilate(bm,np.ones((3,3),np.uint8))>0]=0
        seg[t>0]=COL['building'];bm|=t
    # 나무 점: 거리변환 봉우리(뭉친 숲도 나뉨)
    blob=cl(tm,7)&(bm==0)&island&~np.isin(cv2.cvtColor(seg,6),[cv2.cvtColor(np.uint8([[COL[k]]]),6)[0,0] for k in('water','deck','road','bridge')]);d=cv2.distanceTransform(blob.astype(np.uint8),2,5);d=cv2.GaussianBlur(d,(0,0),1.2)
    pkx=(d==cv2.dilate(d,E(13)))&(d>2.2);n,_,_,c=cv2.connectedComponentsWithStats(pkx.astype(np.uint8));T=[]
    for x,y in c[1:]:T.append([round(float(x),1),round(float(y),1),round(float(min(d[int(y),int(x)]*1.25+1.5,14)),1)])
    save(seg,im,T,bm)
    n=len(cv2.findContours(bm,0,2)[0]);rn=cv2.connectedComponentsWithStats((road&island).astype(np.uint8))[2][1:,4]
    print('건물',n,'나무',len(T),'도로 최대 덩어리 비율',round(rn.max()/rn.sum(),2),'섬 m2',int(island.sum()*C['m_per_px']**2))
if __name__=='__main__':check();run() if C['extract']=='gray_plan' else shapes()
