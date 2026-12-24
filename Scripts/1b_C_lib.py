"""담당 C 공용: a2_lib 에 YM_C_Kit / YM_C_Glass 를 더한다. importlib.import_module('1b_C_lib')"""
import sys,inspect,random;sys.path.insert(0,'C:/Users/user/Documents/YeouidoMap_Work/Scripts')
from a2_lib import *;import a2_door as AD
from a2_door import frame4,glassq
KL=json.load(open(W+'Export/1B_C_kit_layout.json',encoding='utf8'));SY,TY,KH=KL['signs_y'],KL['train_y'],4096
MATS['YM_C_Kit']=dict(tex='YM_C_Kit');MATS['YM_C_KitLit']=dict(tex='YM_C_Kit',emissive=.42);MATS['YM_C_Glass']=dict(tex='YM_C_Glass',emissive=.30)
for n,s in KL['strips'].items():ST[n]=('YM_C_Kit',s['v_min'],s['v_max'],s['height_m']);ST['L:'+n]=('YM_C_KitLit',s['v_min'],s['v_max'],s['height_m'])
def KP(x0,y0,x1,y1,s=True):
    """간판 칸 픽셀(왼쪽 위 기준, s=True 면 signs 안 좌표) -> uv 4점(왼아래부터)"""
    o=SY if s else 0;return [(x0/2048,1-(y1+o)/KH),(x1/2048,1-(y1+o)/KH),(x1/2048,1-(y0+o)/KH),(x0/2048,1-(y0+o)/KH)]
def GP(x0,y0,x1,y1,i=3):return [((x0+i)/2048,1-(y1-i)/2048),((x1-i)/2048,1-(y1-i)/2048),((x1-i)/2048,1-(y0+i)/2048),((x0+i)/2048,1-(y0+i)/2048)]
PANE=[GP((i%4)*512,(i//4)*512,(i%4)*512+512,(i//4)*512+512) for i in range(8)];WIDE=[GP((i%4)*512,1024+(i//4)*256,(i%4)*512+512,1280+(i//4)*256) for i in range(8)]
FARSHOP=GP(0,1536,1024,2048);ROOFP=GP(1024,1536,1536,2048);BLUE=GP(1536,1536,2048,2048)
def cut(uv,a0,a1,b0,b1):
    """uv 사각형의 일부(가로 a, 세로 b, 0~1)"""
    (x0,y0),(x1,_),(_,y1)=uv[0],uv[1],uv[2];return [(x0+(x1-x0)*p,y0+(y1-y0)*q) for p,q in((a0,b0),(a1,b0),(a1,b1),(a0,b1))]
def vq(m,x0,x1,z0,z1,y,uv,mt,ao=None,g=0):m.quad([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],uv,mt,g,ao=ao)
def put(M,m,T=None):
    """MB m 을 M 에 합친다. T(4x4)는 M.T 앞에 곱한다"""
    A=M.T@(T or Matrix.Identity(4));Rm=A.to_3x3();o=len(M.v);mp=[M.mi(n) for n in m.mats];M.v+=[A@v for v in m.v];M.f+=[[o+i for i in f] for f in m.f];M.uv+=m.uv;M.m+=[mp[i] for i in m.m];M.g+=m.g;M.b+=m.b;M.n+=[None if n is None else (Rm@n).normalized() for n in m.n];M.ao+=m.ao
def bx(m,x0,x1,y0,y1,z0,z1,st,r=0,seg=1,g=0,L=None,**k):
    tbox(m,(x1-x0,y1-y0,z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),st,r,seg,g=g,L=L,**k)
_s=inspect.getsource(AD.door).split('    # 내부')[0].replace("m=MB();w=2.",'m=MB();w=2.')+'    return m\n'
exec(_s.replace('def door(','def door_mb('),dict(AD.__dict__),globals())
def T4(x=0,y=0,z=0,rz=0):return Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')
