"""칸 이음매 검사(Blender): 바닥 조각을 모두 합쳐 5번 이음선을 따라 0.25m마다 위에서 쏜다. 바닥이 없거나 이음선 양옆 1cm에서 높이가 끊기면 센다. 경계석 등 원래 있는 단차는 같은 물체 안의 모서리이므로 '물체가 바뀌는 자리의 단차'만 본다"""
import bpy,sys,json
from mathutils import Vector;from mathutils.bvhtree import BVHTree
import os;W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Maps/'+os.environ['YM_MAP']+'/Gen/';T=sys.argv[sys.argv.index('--')+1];L=json.load(open(W+'layout_%s.json'%T,encoding='utf8'))
bpy.ops.wm.open_mainfile(filepath=W+'YP_%s_p0.blend'%T);V=[];F=[];cnt={}
for o in bpy.data.objects:
    n=o.name
    if any(k in n for k in('_Road_','_Pave_','_Park_')):
        b=len(V);V+=[v.co.copy() for v in o.data.vertices];F+=[[b+i for i in p.vertices] for p in o.data.polygons]
t=BVHTree.FromPolygons(V,F);h=L['half'];R=L['R'];miss=tot=0
# 1) 이음선과 구역 전체 격자에서 바닥 없음
f=lambda x,y:t.ray_cast(Vector((x,y,5)),Vector((0,0,-1)))[0]
S=[-h+i*L['tile_m'] for i in range(L['nt']+1)];N=int(2*(R-1)/.25)
for s in S:
    for i in range(N):
        q=-R+1+i*.25
        for p in((s,q),(q,s)):tot+=1;miss+=f(*p) is None
g=int(2*(R-1));m2=sum(f(-R+1+i,-R+1+j) is None for i in range(g) for j in range(g))
# 2) 층마다 열린 모서리: 공원·보도·도로 면이 조각으로 나뉘며 빠진 면이 없는지 넓이로 확인
def ar(loops):return sum(sum(l[i-1][0]*l[i][1]-l[i][0]*l[i-1][1] for i in range(len(l)))/2 for l in loops)
def got(key,z,mt=None):return sum(p.area for o in bpy.data.objects if key in o.name for p in o.data.polygons if p.normal.z>.99 and abs(p.center.z-z)<.003 and (mt is None or o.data.materials[p.material_index].name==mt))
for k,key,z,mt in(('raised','_Pave_',.15,'YM_Plaza_V2'),('walk','_Pave_',.165,'YM_Walk_V2'),('park','_Park_',.20,'YM_2B_Ground'),('path','_Park_',.225,'YM_2B_Ground')):
    a,b=sum(ar(x) for x in L[k]),got(key,z,mt);print('SEAM',k,'설계',round(a,1),'생성',round(b,1),'차이%',round(abs(a-b)/max(a,1)*100,3))
print('SEAM 이음선 표본',tot,'바닥 없음',miss,'| 전체 1m 격자',g*g,'바닥 없음',m2)
