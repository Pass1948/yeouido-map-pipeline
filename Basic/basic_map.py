"""위에서 본 이미지 → 단순한 3D 맵(GLB, FBX). 필요한 것: Python + OpenCV + numpy, Blender. 절차는 ../AGENTS.md
  python basic_map.py new   <맵 이름> <이미지> <이미지 가로를 맵에서 몇 m로>   maps/<이름>/ 에 image.png, grid.png, map.json
  python basic_map.py trace <맵 이름>   map.json 의 colors 로 도형을 자동으로 따서 traced.json 에 저장
  python basic_map.py build <맵 이름>   검사 → Blender 생성 → 다시 열어 확인 → out/"""
import sys,os,json,math,re,random,glob,shutil,subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
# 아래로 갈수록 위에 칠한다. 높이(m), 색(RGB 0~1)
LAYERS=dict(ground=(.15,(.72,.69,.62)),park=(.15,(.36,.58,.28)),water=(-.6,(.2,.45,.7)),path=(.15,(.76,.58,.38)),road=(0,(.22,.24,.28)))
BUILDING=(.82,.8,.76)
OPT=dict(building_shape='outline',floors=[3,8],floor_m=3.0,min_building_m2=20,simplify_m=1.0,seed=1)
KEYS=['width_m','area','options','colors','drop','road','path','park','water','building']

# ---------- 일반 Python 쪽 ----------
def die(*m):sys.exit('고칠 것:\n- '+'\n- '.join(m))
def folder(name):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',name):die('맵 이름은 영문·숫자·_- 만')
    return HERE+'/maps/'+name+'/'
def read(p):
    import cv2,numpy as np
    im=cv2.imdecode(np.fromfile(p,np.uint8),1) if os.path.isfile(p) else None # 한글 경로도 읽힌다
    return die('이미지를 읽지 못했다: '+p) if im is None else im
def write(p,im):
    import cv2
    cv2.imencode(os.path.splitext(p)[1],im)[1].tofile(p)
def grid(im,area=None):
    """눈금 숫자는 image.png 의 픽셀 좌표다. 작은 이미지는 확대해서 그린다"""
    import cv2
    H,W=im.shape[:2];k=max(1,min(4,1800/max(H,W)));step=next(s for s in(10,20,50,100,200,500,1000,2000) if max(H,W)/s<=20);o=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC) if k>1 else im.copy();f=max(H,W)*k/1800
    for v in range(0,max(H,W),step):
        for a,b in(((v,0),(v,H)),((0,v),(W,v))):
            if max(a[0]/W,a[1]/H)>=1:continue
            a,b=[tuple(int(c*k) for c in q) for q in(a,b)];cv2.line(o,a,b,(120,120,120),1);cv2.rectangle(o,a,(a[0]+int((9*len(str(v))+6)*f),a[1]+int(17*f)),(255,255,255),-1);cv2.putText(o,str(v),(a[0]+int(3*f),a[1]+int(13*f)),0,.45*f,(0,0,0),max(1,round(f)),cv2.LINE_AA)
    if area:cv2.rectangle(o,tuple(int(c*k) for c in area[:2]),tuple(int(c*k) for c in area[2:]),(255,0,255),2)
    return o
def new(name,src,width):
    D=folder(name);w=float(width)
    if os.path.exists(D):die('이미 있다: '+D)
    if not w>0:die('가로 길이(m)는 0보다 커야 한다')
    im=read(src);os.makedirs(D);write(D+'image.png',im);write(D+'grid.png',grid(im));H,W=im.shape[:2]
    C=dict(width_m=w,area=[0,0,W,H],options=OPT,colors={},drop=[],road=[],path=[],park=[],water=[],building=[])
    open(D+'map.json','w',encoding='utf8').write('{\n'+',\n'.join(' "%s": %s'%(k,json.dumps(v)) for k,v in C.items())+'\n}\n')
    print('만듦',D,'이미지 %dx%d px, 맵 %.0fx%.0f m, 1px = %.3f m'%(W,H,w,w*H/W,w/W))
def load(name):
    """map.json 을 읽고 모양을 검사한다. 돌려주는 도형은 모두 {'p':[...], ...} 꼴"""
    D=folder(name)
    if not os.path.isfile(D+'map.json'):die('맵이 없다. 먼저 new: '+D)
    try:C=json.load(open(D+'map.json',encoding='utf8'))
    except ValueError as x:die('map.json 문법 오류: %s'%x)
    im=read(D+'image.png');H,W=im.shape[:2];num=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v);e=['map.json 에 모르는 항목: '+k for k in C if k not in KEYS]
    e+=['options 에 모르는 항목: '+k for k in C.get('options',{}) if k not in OPT];O={**OPT,**C.get('options',{})}
    if not num(C.get('width_m')) or C['width_m']<=0:e.append('width_m 은 0보다 큰 수')
    if O['building_shape'] not in('outline','box'):e.append('building_shape 는 outline 또는 box')
    fl=O['floors'];fl=O['floors']=fl if isinstance(fl,list) else [fl,fl]
    if len(fl)!=2 or not all(isinstance(v,int) and v>0 for v in fl) or fl[0]>fl[1]:e.append('floors 는 층수 하나 또는 [최소, 최대]')
    e+=['options.%s 는 0 이상의 수'%k for k in('floor_m','min_building_m2','simplify_m') if not num(O[k]) or O[k]<0]
    a=C.get('area',[0,0,W,H])
    if len(a)!=4 or not all(map(num,a)) or not(0<=a[0]<a[2]<=W and 0<=a[1]<a[3]<=H):e.append('area 는 이미지 안의 [왼쪽, 위, 오른쪽, 아래] 픽셀')
    S={}
    for k in('road','path','park','water','building'):
        S[k]=[]
        for i,s in enumerate(C.get(k,[])):
            s=dict(s) if isinstance(s,dict) else dict(p=s);t='%s[%d]'%(k,i);p=s.get('p',[])
            bad=[q for q in s if q not in dict(road=('p','w'),path=('p','w'),building=('p','floors','h')).get(k,('p',))]
            if bad:e.append(t+' 에 모르는 항목: '+', '.join(bad))
            if not isinstance(p,list) or not all(isinstance(q,list) and len(q)==2 and all(map(num,q)) for q in p):e.append(t+' 점은 [x, y] 목록');continue
            p=[q for j,q in enumerate(p) if j==0 or q!=p[j-1]];line='w' in s
            if not line and len(p)>1 and p[0]==p[-1]:p=p[:-1]
            if len(p)<(2 if line else 3):e.append(t+(' 선은 점 2개 이상' if line else ' 다각형은 점 3개 이상 (선으로 적으려면 폭 "w" 가 필요하다)'));continue
            if line and not(num(s['w']) and s['w']>0):e.append(t+' w 는 폭(m), 0보다 큰 수')
            if not line and crossed(p):e.append(t+' 다각형의 변이 서로 엇갈린다. 점 순서를 고친다')
            e+=[t+' %s 는 0보다 큰 수'%q for q in('floors','h') if q in s and not(num(s[q]) and s[q]>0)]
            S[k].append({**s,'p':p,'src':t})
    if e:die(*e)
    if os.path.isfile(D+'traced.json'):
        for k,v in json.load(open(D+'traced.json',encoding='utf8')).items():
            S[k]+=[{**s,'src':'traced %s[%d]'%(k,i)} for i,s in enumerate(v) if not any(inside(d,s['p']) and not any(inside(d,h) for h in s.get('holes',[])) for d in C.get('drop',[]))]
    return D,C,O,S,im,a,C['width_m']/W
def inside(q,p):
    c=False
    for a,b in zip(p,p[1:]+p[:1]):
        if (a[1]>q[1])!=(b[1]>q[1]) and q[0]<(b[0]-a[0])*(q[1]-a[1])/(b[1]-a[1])+a[0]:c=not c
    return c
def crossed(p):
    n=len(p);X=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    return any(X(p[i],p[(i+1)%n],p[j])*X(p[i],p[(i+1)%n],p[(j+1)%n])<0 and X(p[j],p[(j+1)%n],p[i])*X(p[j],p[(j+1)%n],p[(i+1)%n])<0 for i in range(n) for j in range(i+2,n) if (j+1)%n!=i)
def area_of(p):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1]))/2
def trace(name):
    """단색으로 칠해진 지도용: 지정한 색과 비슷한 곳을 다각형으로 딴다"""
    import cv2,numpy as np
    D,C,O,_,im,_,m=load(name);col=C.get('colors',{});e=[k+' 는 ground/road/path/park/water/building 이 아니다' for k in col if k not in('ground','road','path','park','water','building')];out={}
    e+=['colors.%s 는 ["#rrggbb", ...]'%k for k,v in col.items() if not isinstance(v,list) or not all(re.fullmatch('#[0-9a-fA-F]{6}',str(c)) for c in v)]
    if not col.get('ground') or len(col)<2:e.append('colors 에 빈 땅 색 ground 와 딸 색을 함께 적는다. 땅 색이 없으면 비슷한 색의 길로 잘못 딴다. 예: "colors": {"ground": ["#f5f0e6"], "building": ["#d9d0c9"]}')
    if e:die(*e)
    lab=cv2.cvtColor(im.astype(np.float32)/255,cv2.COLOR_BGR2LAB);ref=[(k,cv2.cvtColor(np.float32([[[int(c[i:i+2],16)/255 for i in(5,3,1)]]]),cv2.COLOR_BGR2LAB)[0,0]) for k,v in col.items() for c in v]
    d=np.stack([np.linalg.norm(lab-c,axis=2) for _,c in ref]);best=d.argmin(0);ok=d.min(0)<8 # shortcut: 색 차이 8 고정, 비슷한 색이 섞이는 지도가 나오면 옵션으로 뺀다
    K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
    for k in col:
        if k=='ground':continue
        M=(ok&np.isin(best,[i for i,(n,_) in enumerate(ref) if n==k])).astype(np.uint8);M=cv2.morphologyEx(cv2.morphologyEx(M,cv2.MORPH_OPEN,K(1)),cv2.MORPH_CLOSE,K(1 if k=='building' else 3)) # 글자·선이 낸 틈을 메운다
        if k!='building':M=cv2.dilate(M,K(1)) # 이웃한 색 사이 테두리 선을 덮는다
        cs,h=cv2.findContours(M,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);out[k]=[];lim=max(O['min_building_m2'],1)/m/m
        def poly(c):
            p=cv2.approxPolyDP(c,O['simplify_m']/m,True)[:,0].tolist();return p if len(p)>2 and not crossed(p) else None
        for i,c in enumerate(cs):
            if h[0][i][3]>=0 or cv2.contourArea(c)<lim:continue
            p=poly(c)
            if not p:p=cv2.convexHull(c)[:,0].tolist()
            hs=[];j=h[0][i][2]
            while j>=0:
                q=poly(cs[j]) if k!='building' and cv2.contourArea(cs[j])>=lim else None;hs+=[q] if q else [];j=h[0][j][0]
            out[k].append(dict(p=p,holes=hs) if hs else dict(p=p))
    json.dump(out,open(D+'traced.json','w'));print('자동으로 딴 도형',{k:len(v) for k,v in out.items()});overlay(*load(name))
def mask(S,shape,m,k,s):
    import cv2,numpy as np
    M=np.zeros(shape,np.uint8);I=lambda p:np.int32(np.round(np.float64(p)*k*16))
    if 'w' in s:
        for f in strip([[x*m,y*m] for x,y in s['p']],s['w']):cv2.fillPoly(M,[I(np.divide(f,m))],1,shift=4)
    else:
        cv2.fillPoly(M,[I(s['p'])],1,shift=4)
        for h in s.get('holes',[]):cv2.fillPoly(M,[I(h)],0,shift=4)
    return M>0
def paint(S,shape,m,k=1):
    """도형을 층 순서대로 칠한 그림(층 번호). 3D 결과와 견주는 기준으로도 쓴다"""
    import numpy as np
    L=np.zeros(shape,np.uint8)
    for i,n in enumerate(LAYERS):
        for s in S.get(n,[]):L[mask(S,shape,m,k,s)]=i
    return L
def overlay(D,C,O,S,im,a,m):
    import cv2,numpy as np
    L=paint(S,im.shape[:2],m);c=np.uint8([[int(255*v) for v in reversed(LAYERS[n][1])] for n in LAYERS]);o=np.where((L>0)[...,None],cv2.addWeighted(im,.45,c[L],.55,0),im)
    for i,s in enumerate(S['building']):cv2.fillPoly(o,[np.int32(np.round(s['p']))],(60,130,240));cv2.polylines(o,[np.int32(np.round(s['p']))],True,(0,0,200),1)
    o=cv2.addWeighted(im,.35,o,.65,0);os.makedirs(D+'out',exist_ok=True);write(D+'out/overlay.png',grid(o,a));print('대조 그림',D+'out/overlay.png');return L
def ccw(p):return p if area_of(p)>0 else p[::-1]
def strip(p,w):
    """폭이 있는 선 = 토막마다 사각형 + 꺾이는 곳마다 16각형"""
    r=w/2;o=[]
    for a,b in zip(p,p[1:]):
        l=math.dist(a,b);nx,ny=-(b[1]-a[1])/l*r,(b[0]-a[0])/l*r;o.append([[a[0]+nx,a[1]+ny],[a[0]-nx,a[1]-ny],[b[0]-nx,b[1]-ny],[b[0]+nx,b[1]+ny]])
    return o+[[[c[0]+r*math.cos(t*math.pi/8),c[1]+r*math.sin(t*math.pi/8)] for t in range(16)] for c in p[1:-1]]
def blender():
    c=[os.environ.get('BLENDER'),shutil.which('blender'),*sorted(glob.glob('C:/Program Files/Blender Foundation/*/blender.exe'),reverse=True),'/Applications/Blender.app/Contents/MacOS/Blender']
    return next((x for x in c if x and os.path.isfile(x)),None) or die('Blender 를 찾지 못했다. 환경 변수 BLENDER 에 실행 파일 경로를 넣는다')
def build(name):
    import cv2,numpy as np
    D,C,O,S,im,a,m=load(name);L=overlay(D,C,O,S,im,a,m);cx,cy=(a[0]+a[2])/2,(a[1]+a[3])/2;P=lambda p:[[(x-cx)*m,(cy-y)*m] for x,y in p]
    w,h=(a[2]-a[0])*m,(a[3]-a[1])*m;faces=[];B=[];warn=[];bm=np.zeros(L.shape,np.uint8);road=list(LAYERS).index('road');wat=list(LAYERS).index('water')
    for i,n in enumerate(LAYERS):
        for j,s in enumerate(S.get(n,[])):
            for f in strip(P(s['p']),s['w']) if 'w' in s else [P(s['p'])]:faces.append([i,len(faces),0,ccw(f)]);g=faces[-1][1]
            faces+=[[i,g,1,ccw(P(q))] for q in s.get('holes',[])]
    small=out=0
    for i,s in enumerate(S['building']):
        p=s['p'];q=P(p);ar=abs(area_of(q));c=np.mean(p,0)
        if ar<O['min_building_m2']:small+=1;continue
        if not(a[0]<=c[0]<=a[2] and a[1]<=c[1]<=a[3]):out+=1;continue
        if O['building_shape']=='box':p=cv2.boxPoints(cv2.minAreaRect(np.float32(p))).tolist();q=P(p)
        M=mask(S,L.shape,m,1,dict(p=p));t=max(1,M.sum())
        for n,v in(('도로',(L[M]==road).sum()),('물',(L[M]==wat).sum()),('옆 건물',(bm[M]>0).sum())):
            if v>.1*t:warn.append('%s : %s 위에 %d%% 겹친다'%(s['src'],n,100*v/t))
        bm[M]=1;fl=s.get('floors') or random.Random('%d %s'%(O['seed'],s['src'])).randint(*O['floors']);H=s.get('h',fl*O['floor_m']);r=cv2.minAreaRect(np.float32(q));x,y=r[0]
        B.append(dict(name='Building_%03d'%(len(B)+1),center=[round(x,3),round(y,3)],size=[round(v,2) for v in r[1]],angle=round(r[2],1),height=round(H,2),floors=None if 'h' in s else fl,footprint=[[round(u-x,3),round(v-y,3)] for u,v in ccw(q)],src=s['src']))
    if not faces and not B:die('도형이 하나도 없다. map.json 에 적거나 trace 를 먼저 한다')
    for x in glob.glob(D+'out/map*')+glob.glob(D+'out/_*'):os.remove(x) # 옛 결과로 합격하는 일을 막는다
    json.dump(dict(w=w,h=h,faces=faces,buildings=B,out=D+'out/'),open(D+'out/_job.json','w'));lg=D+'out/_blender.txt'
    rc=subprocess.run([blender(),'-b','--factory-startup','--disable-autoexec','--python-exit-code','1','-P',os.path.abspath(__file__),'--',D+'out/_job.json'],stdout=open(lg,'w'),stderr=subprocess.STDOUT).returncode
    if rc or not os.path.isfile(D+'out/_check.json'):sys.exit('Blender 실패. 마지막 줄:\n'+''.join(open(lg,encoding='utf8',errors='replace').readlines()[-15:]))
    # 도형을 따로 칠해 잰 넓이와, 내보낸 파일을 다시 열어 잰 넓이를 견준다
    k=max(1,min(4,3000/max(L.shape)));sh=(round(L.shape[0]*k),round(L.shape[1]*k));Z=paint(S,sh,m,k)[round(a[1]*k):round(a[3]*k),round(a[0]*k):round(a[2]*k)];bad=0
    for f,R in json.load(open(D+'out/_check.json')).items():
        df=max(abs(R['area'].get(n,0)-(Z==i).mean()*w*h) for i,n in enumerate(LAYERS))/w/h*100
        for n,ok,v in(('건물 수',R['buildings']==len(B),'%d/%d'%(R['buildings'],len(B))),('바닥 빈틈·겹침 %',abs(sum(R['area'].values())/w/h-1)<.001,round(abs(sum(R['area'].values())/w/h-1)*100,3)),('층별 넓이 차이 %',df<1,round(df,2)),('크기 m',abs(R['size'][0]-w)<.01*w+.1 and abs(R['size'][1]-h)<.01*h+.1,R['size']),('건물 높이 차이 m',R['dh']<.01,round(R['dh'],4)),('열린 건물',R['open']==0,R['open'])):
            print('합격' if ok else '불합격',f,n,v);bad+=not ok
    json.dump(dict(unit='m',axes='x 동쪽, y 북쪽, z 위. 원점은 맵 가운데. Unity 로 불러오면 180도 돌아가 있다: 최상위 물체를 Y 180도 돌리면 (x, z, y)',size=[round(w,2),round(h,2)],layer_height={n:v[0] for n,v in LAYERS.items()},buildings=B,**{n:[dict(points=[[round(c,2) for c in q] for q in P(s['p'])],**({'width':s['w']} if 'w' in s else {}),**({'holes':[[[round(c,2) for c in q] for q in P(r)] for r in s['holes']]} if s.get('holes') else {})) for s in S[n]] for n in('road','path','park','water')}),open(D+'out/map_data.json','w',encoding='utf8'),ensure_ascii=False)
    for x in warn[:20]:print('경고',x)
    if len(warn)>20:print('경고 외 %d건'%(len(warn)-20))
    print('바닥 비율 %',{n:round(100*float((Z==i).mean()),1) for i,n in enumerate(LAYERS)})
    print('맵 %.0f x %.0f m, 건물 %d (작아서 뺀 것 %d, 구역 밖 %d), 삼각형 %d'%(w,h,len(B),small,out,R['tris']));print('판정','불합격 %d건'%bad if bad else '합격',D+'out/ : map.glb map.fbx map.blend map_data.json map_view.png map_top.png');sys.exit(bad>0)

# ---------- Blender 안쪽 ----------
def in_blender(job):
    import bpy
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt as cdt,tessellate_polygon as tess
    J=json.load(open(job));w,h=J['w'],J['h'];names=list(LAYERS);zs=[LAYERS[n][0] for n in names];bpy.ops.wm.read_factory_settings(use_empty=True)
    def mat(n,c):
        m=bpy.data.materials.new('M_'+n);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*[v**2.2 for v in c],1);b.inputs['Roughness'].default_value=.9;m.diffuse_color=(*c,1);return m
    def obj(n,V,F,U,m,col):
        me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m);uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for f in U for q in f for c in q]);assert not me.validate(),n+' 면이 잘못됐다';o=bpy.data.objects.new(n,me);col.objects.link(o);return o
    def coll(n):c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);return c
    # 바닥: 모든 도형을 한 번에 삼각형으로 나누고, 삼각형마다 맨 위 층을 고른다. 그래서 층끼리 겹치거나 비지 않는다
    V=[];F=[];tag=[]
    for t in [[-1,-1,0,[[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]]]]+J['faces']:F.append(list(range(len(V),len(V)+len(t[3]))));V+=[Vector(p) for p in t[3]];tag.append(t[:3])
    V,_,T,_,_,org=cdt(V,[],F,0,1e-3,True);lay=[]
    for o in org:
        hole={tag[i][1] for i in o if tag[i][2]};lay.append(max([0]+[tag[i][0] for i in o if not tag[i][2] and tag[i][1] not in hole]) if 0 in o else -1)
    M={n:([],[],[]) for n in names};E={}
    def add(l,ps,uv):v,f,u=M[names[l]];f.append(list(range(len(v),len(v)+len(ps))));v+=ps;u.append(uv)
    for t,l in zip(T,lay):
        if l<0:continue
        t=t if sum(V[a].x*V[b].y-V[b].x*V[a].y for a,b in zip(t,t[1:]+t[:1]))>0 else t[::-1];add(l,[(*V[i],zs[l]) for i in t],[tuple(V[i]) for i in t])
        for a,b in zip(t,t[1:]+t[:1]):E[a,b]=l
    for (a,b),l in E.items(): # 높이가 다른 이웃 사이 옆면(연석, 물가)
        n=E.get((b,a),l)
        if zs[l]>zs[n]:
            d=(V[a]-V[b]).length;add(l,[(*V[b],zs[l]),(*V[a],zs[l]),(*V[a],zs[n]),(*V[b],zs[n])],[(d,zs[l]),(0,zs[l]),(0,zs[n]),(d,zs[n])])
    G=coll('Ground')
    for n in names:
        if M[n][1]:
            o=obj('Layer_'+n,*M[n],mat(n,LAYERS[n][1]),G);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-4);bpy.ops.object.mode_set(mode='OBJECT');o.select_set(False)
    # 건물: 한 동에 물체 하나, 원점은 바닥 가운데(다른 모델로 바꿔 끼우기 쉽게)
    K=coll('Buildings');bmat=mat('building',BUILDING)
    for b in J['buildings']:
        p=b['footprint'];n=len(p);H=b['height'];v=[(x,y,0) for x,y in p]+[(x,y,H) for x,y in p];f=[];u=[];d=0
        for i in range(n):j=(i+1)%n;l=math.dist(p[i],p[j]);f.append([i,j,j+n,i+n]);u.append([(d,0),(d+l,0),(d+l,H),(d,H)]);d+=l
        for t in tess([[Vector((x,y,0)) for x,y in p]]):
            t=list(t);t=t if sum(p[a][0]*p[c][1]-p[c][0]*p[a][1] for a,c in zip(t,t[1:]+t[:1]))>0 else t[::-1];f+=[[i+n for i in t],t[::-1]];u+=[[p[i] for i in t],[p[i] for i in t[::-1]]]
        o=obj(b['name'],v,f,u,bmat,K);o.location=(*b['center'],0);o['height']=H
    bpy.context.view_layer.update();O=J['out'];bpy.ops.wm.save_as_mainfile(filepath=O+'map.blend')
    bpy.ops.export_scene.gltf(filepath=O+'map.glb',export_extras=True);bpy.ops.export_scene.fbx(filepath=O+'map.fbx',object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='FACE',use_custom_props=True)
    # 화면 두 장
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.view_settings.view_transform='Standard';wd=s.world=bpy.data.worlds.new('W');wd.use_nodes=True;bg=next(x for x in wd.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(.75,.85,1,1);bg.inputs[1].default_value=.7
    sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'));sun.data.energy=2.5;sun.rotation_euler=(.7,.15,.6);s.collection.objects.link(sun);cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'));s.collection.objects.link(cam);s.camera=cam;R=math.hypot(w,h);cam.data.clip_end=R*10;top=max([b['height'] for b in J['buildings']]+[0])
    def shot(n,loc,rot,x,y):cam.location=loc;cam.rotation_euler=rot;s.render.resolution_x,s.render.resolution_y=x,y;s.render.filepath=O+n;bpy.ops.render.render(write_still=True)
    a=math.radians(40);d=R*1.15+top;shot('map_view.png',(0,-d*math.sin(a),d*math.cos(a)),(a,0,0),1280,960)
    k=1200/max(w,h);cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h);shot('map_top.png',(0,0,top+50),(0,0,0),max(4,round(w*k)),max(4,round(h*k)))
    # 내보낸 파일을 빈 장면에 다시 열어 잰다
    res={};want={b['name']:b['height'] for b in J['buildings']}
    for f in('map.glb','map.fbx'):
        bpy.ops.wm.read_factory_settings(use_empty=True);(bpy.ops.import_scene.gltf if f.endswith('glb') else bpy.ops.import_scene.fbx)(filepath=O+f);r=dict(area={},buildings=0,open=0,dh=0,tris=0);lo=[1e9]*2;hi=[-1e9]*2
        for o in [x for x in bpy.data.objects if x.type=='MESH']:
            me=o.data;q=[o.matrix_world@v.co for v in me.vertices];r['tris']+=sum(len(p.vertices)-2 for p in me.polygons)
            if o.name in want:
                r['buildings']+=1;r['dh']=max(r['dh'],abs(max(v.z for v in q)-min(v.z for v in q)-want[o.name]));c={};key=[tuple(round(x,2) for x in v) for v in q]
                for p in me.polygons:
                    for a,b in zip(p.vertices,list(p.vertices)[1:]+[p.vertices[0]]):e=frozenset((key[a],key[b]));c[e]=c.get(e,0)+1
                r['open']+=any(v!=2 for v in c.values())
            elif o.name.startswith('Layer_'):
                A=0
                for p in me.polygons:
                    g=[q[i] for i in p.vertices];s2=sum(a.x*b.y-b.x*a.y for a,b in zip(g,g[1:]+g[:1]))/2
                    A+=s2 # 위를 보는 면은 +, 옆면은 0
                r['area'][o.name[6:]]=A
                for v in q:lo=[min(lo[0],v.x),min(lo[1],v.y)];hi=[max(hi[0],v.x),max(hi[1],v.y)]
        r['size']=[round(hi[0]-lo[0],2),round(hi[1]-lo[1],2)];res[f]=r
    json.dump(res,open(O+'_check.json','w'))

if __name__=='__main__':
    if 'bpy' in sys.modules:in_blender(sys.argv[sys.argv.index('--')+1])
    else:
        A=sys.argv[1:];f=dict(new=(new,4),trace=(trace,2),build=(build,2)).get(A[0] if A else '')
        if not f or len(A)!=f[1]:sys.exit(__doc__)
        os.environ['PYTHONUTF8']='1';sys.stdout.reconfigure(encoding='utf8');sys.stderr.reconfigure(encoding='utf8');f[0](*A[1:])
