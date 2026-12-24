"""1단계: 도면 → 색칠 지도(seg.png) + 대조 그림(overlay.png) + 나무 점(trees.json)
사람이 고친 seg_fixed.png 는 절대 쓰지 않는다(읽기는 2단계가 한다)."""
import cv2,numpy as np,json,sys,os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
C=json.load(open(W+'Pipeline/map.json',encoding='utf8'));F=json.load(open(W+'Pipeline/fixes.json',encoding='utf8'));G=W+C['out']+'/';os.makedirs(G,exist_ok=True)
# 색(BGR): 그림판에서 그대로 찍어 쓰는 단색
COL=dict(water=(200,150,70),road=(90,90,90),building=(60,130,240),park=(90,190,120),paved=(190,215,230),bridge=(200,80,160),deck=(60,60,150),path=(120,180,225))
def E(k):return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def op(m,k):return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,E(k))>0
def cl(m,k):return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,E(k))>0
def dens(m,k):return cv2.blur(m.astype(np.float32),(k,k))
def big(m,a):
    n,l,s,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=4);k=s[:,4]>=a;k[0]=False;return k[l]
def run():
    im=cv2.imread(W+C['plan']);g=cv2.cvtColor(im,6);H,Wd=g.shape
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
    json.dump(T,open(G+'trees.json','w'))
    cv2.imwrite(G+'seg.png',seg)
    o=cv2.addWeighted(im,.55,seg,.45,0)
    for p in cv2.findContours(bm,0,2)[0]:cv2.drawContours(o,[p],-1,(0,60,220),1)
    for x,y,r in T:cv2.circle(o,(int(x),int(y)),max(2,int(r)),(0,110,0),1)
    cv2.imwrite(G+'overlay.png',cv2.resize(o,None,fx=1.5,fy=1.5,interpolation=3))
    n=len(cv2.findContours(bm,0,2)[0]);rn=cv2.connectedComponentsWithStats((road&island).astype(np.uint8))[2][1:,4]
    print('건물',n,'나무',len(T),'도로 최대 덩어리 비율',round(rn.max()/rn.sum(),2),'섬 m2',int(island.sum()*C['m_per_px']**2))
if __name__=='__main__':run()
