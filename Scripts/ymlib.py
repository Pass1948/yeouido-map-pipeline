import bpy,bmesh,math,numpy as np,sys,os
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/';TEX=W+'Export/Textures/'
sys.path.insert(0,W+'Scripts')
from b_tex import PAL
SW={n:i for i,(n,c) in enumerate(PAL)}
# 재질: 이름 -> dict(tex, cutout, emissive, glass, color)
MATS={k:dict(tex=t,**d) for k,t,d in [
('YM_Props','YM_Palette',{}),('YM_Wood','YM_Wood',{}),('YM_Bark','YM_Bark',{}),
('YM_LeafA','YM_LeafA',dict(cutout=1)),('YM_LeafB','YM_LeafB',dict(cutout=1)),('YM_LeafCherry','YM_LeafCherry',dict(cutout=1)),('YM_LeafShrub','YM_LeafShrub',dict(cutout=1)),
('YM_Asphalt','YM_Asphalt',{}),('YM_PaintWhite','YM_PaintWhite',{}),('YM_PaintYellow','YM_PaintYellow',{}),('YM_Plaza','YM_Plaza',{}),('YM_Walk','YM_Walk',{}),
('YM_Tactile','YM_Tactile',{}),('YM_Curb','YM_Curb',{}),('YM_Graphics','YM_Graphics',{}),('YM_Awning','YM_Awning',{}),('YM_Interior','YM_Interior',dict(emissive=.35)),
('YM_Glow','YM_Palette',dict(emissive=1.0)),('YM_Glass',None,dict(glass=1,color=[.62,.80,.84,.22]))]}
def mat(name):
    m=bpy.data.materials.get(name)
    if m: return m
    d=MATS[name];m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
    def node(t,**k):
        n=N(t)
        for a,b in k.items(): setattr(n,a,b)
        return n
    if d.get('glass'):
        tr=node('ShaderNodeBsdfTransparent');em=node('ShaderNodeEmission');mx=node('ShaderNodeMixShader');fr=node('ShaderNodeLayerWeight');mr=node('ShaderNodeMapRange')
        em.inputs[0].default_value=(.60,.80,.86,1);fr.inputs[0].default_value=.35;mr.inputs[3].default_value=.10;mr.inputs[4].default_value=.6
        o=node('ShaderNodeOutputMaterial');L(fr.outputs['Facing'],mr.inputs[0]);L(mr.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0]);m.surface_render_method='BLENDED';m['ym']=1
        return m
    im=bpy.data.images.get(d['tex']+'.png') or bpy.data.images.load(TEX+d['tex']+'.png')
    t=node('ShaderNodeTexImage',image=im);col=node('ShaderNodeVertexColor',layer_name='Col');sep=node('ShaderNodeSeparateColor');L(col.outputs[0],sep.inputs[0])
    df=node('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(1,1,1,1);s2=node('ShaderNodeShaderToRGB');L(df.outputs[0],s2.inputs[0])
    bw=node('ShaderNodeRGBToBW');L(s2.outputs[0],bw.inputs[0])
    if d.get('cutout'):
        ge=node('ShaderNodeNewGeometry');dt=node('ShaderNodeVectorMath',operation='DOT_PRODUCT');dt.inputs[1].default_value=Vector((-.42,-.72,.80)).normalized();L(ge.outputs['Normal'],dt.inputs[0]);nx=node('ShaderNodeNewGeometry')
        # 뒷면에서 뒤집힌 법선 복원
        sg=node('ShaderNodeMapRange');sg.inputs[3].default_value=1;sg.inputs[4].default_value=-1;L(nx.outputs['Backfacing'],sg.inputs[0]);mu=node('ShaderNodeMath',operation='MULTIPLY');L(dt.outputs['Value'],mu.inputs[0]);L(sg.outputs[0],mu.inputs[1]);bw=mu
    lit=node('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');lit.inputs[1].default_value=-.12 if d.get('cutout') else .03;lit.inputs[2].default_value=.38 if d.get('cutout') else .24;L(bw.outputs[0],lit.inputs[0])
    ao=node('ShaderNodeMapRange');ao.inputs[1].default_value=.0;ao.inputs[2].default_value=1;L(sep.outputs[0],ao.inputs[0])
    sh=node('ShaderNodeMix',data_type='RGBA');sh.inputs[6].default_value=(.60,.52,.68,1);sh.inputs[7].default_value=(1,1,1,1);L(lit.outputs[0],sh.inputs[0])
    a2=node('ShaderNodeMix',data_type='RGBA');a2.inputs[6].default_value=(.58,.50,.62,1);a2.inputs[7].default_value=(1,1,1,1);L(ao.outputs[0],a2.inputs[0])
    m1=node('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');m1.inputs[0].default_value=1;L(t.outputs[0],m1.inputs[6]);L(sh.outputs[2],m1.inputs[7])
    m2=node('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');m2.inputs[0].default_value=1;L(m1.outputs[2],m2.inputs[6]);L(a2.outputs[2],m2.inputs[7])
    out=m2.outputs[2]
    if d.get('emissive'):
        m3=node('ShaderNodeMix',data_type='RGBA');m3.inputs[0].default_value=d['emissive'];L(out,m3.inputs[6]);L(t.outputs[0],m3.inputs[7]);out=m3.outputs[2]
    em=node('ShaderNodeEmission');L(out,em.inputs[0]);o=node('ShaderNodeOutputMaterial')
    if d.get('cutout'):
        tr=node('ShaderNodeBsdfTransparent');mx=node('ShaderNodeMixShader');g=node('ShaderNodeMath',operation='GREATER_THAN');g.inputs[1].default_value=.5
        L(t.outputs[1],g.inputs[0]);L(g.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0]);m.surface_render_method='DITHERED'
    else: L(em.outputs[0],o.inputs[0])
    m['ym']=1;m.use_backface_culling=False;return m
def inkmat():
    m=bpy.data.materials.get('YMPreview_Ink')
    if m:return m
    m=bpy.data.materials.new('YMPreview_Ink');nt=m.node_tree;m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    g=nt.nodes.new('ShaderNodeNewGeometry');e=nt.nodes.new('ShaderNodeEmission');t=nt.nodes.new('ShaderNodeBsdfTransparent');x=nt.nodes.new('ShaderNodeMixShader');o=nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value=(.162,.040,.101,1);lp=nt.nodes.new('ShaderNodeLightPath');mm=nt.nodes.new('ShaderNodeMath');mm.operation='MAXIMUM';iv=nt.nodes.new('ShaderNodeMath');iv.operation='SUBTRACT';iv.inputs[0].default_value=1
    nt.links.new(lp.outputs['Is Camera Ray'],iv.inputs[1]);nt.links.new(g.outputs['Backfacing'],mm.inputs[0]);nt.links.new(iv.outputs[0],mm.inputs[1])
    nt.links.new(mm.outputs[0],x.inputs[0]);nt.links.new(e.outputs[0],x.inputs[1]);nt.links.new(t.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);return m
def nomat():
    m=bpy.data.materials.get('YMPreview_None')
    if m:return m
    m=bpy.data.materials.new('YMPreview_None');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();t=nt.nodes.new('ShaderNodeBsdfTransparent');o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(t.outputs[0],o.inputs[0]);return m
def R(rx=0,ry=0,rz=0): return Euler((math.radians(rx),math.radians(ry),math.radians(rz))).to_matrix()
class MB:
    """조각을 모아 한 메시로. verts, faces, per-loop uv, per-vert (outline,leaf), 선택적 법선"""
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.m=[];s.g=[];s.b=[];s.n=[];s.ao=[];s.mats=[];s.T=Matrix.Identity(4)
    def mi(s,n):
        if n not in s.mats:s.mats.append(n)
        return s.mats.index(n)
    def raw(s,vs,fs,uvs,mt,g=.6,b=0,ns=None,ao=None,flip=False):
        o=len(s.v);T=s.T;Rm=T.to_3x3();mi=s.mi(mt)
        s.v+= [T@Vector(v) for v in vs]
        for f,u in zip(fs,uvs):
            if flip:f=f[::-1];u=u[::-1]
            s.f.append([o+i for i in f]);s.uv.append(list(u));s.m.append(mi)
        n=len(vs);s.g+=list(g) if hasattr(g,'__len__') else [g]*n;s.b+=[b]*n
        s.n+=[(Rm@Vector(x)).normalized() for x in ns] if ns is not None else [None]*n
        s.ao+=list(ao) if ao is not None else [None]*n
    # --- uv 도우미
    def boxuv(s,vs,fs,mt,sw=None,scale=1.,rot=False,off=(0,0)):
        V=np.array([tuple(v) for v in vs]);lo,hi=V.min(0),V.max(0);d=np.maximum(hi-lo,1e-5);out=[]
        for f in fs:
            p=V[list(f)];n=np.zeros(3)
            for i in range(len(p)): n+=np.cross(p[i],p[(i+1)%len(p)])
            k=int(np.argmax(np.abs(n)));ax=[(1,2),(0,2),(0,1)][k]
            if sw is not None:
                i=SW[sw];q=(p-lo)/d;m=.10;u=np.stack([q[:,ax[0]],q[:,ax[1]]],1);u=m+u*(1-2*m);r,c=divmod(i,8);u=np.stack([(c+u[:,0])/8,1-(r+1-u[:,1])/8],1)
            else:
                u=np.stack([p[:,ax[0]],p[:,ax[1]]],1)
                if rot:u=u[:,::-1]
                u=u*scale+np.array(off)
            out.append([tuple(x) for x in u])
        return out
    def box(s,size,c=(0,0,0),r=.01,seg=2,rot=None,mt='YM_Props',sw=None,scale=1.,urot=False,off=(0,0),g=.6,taper=None):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);sx,sy,sz=size
        for v in bm.verts:
            v.co=Vector((v.co.x*sx,v.co.y*sy,v.co.z*sz))
            if taper and v.co.z>0: v.co.x*=taper[0];v.co.y*=taper[1]
        r=min(r,min(size)*.49)
        if r>0: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=seg,profile=.5,affect='EDGES')
        bm.verts.index_update();vs=[v.co.copy() for v in bm.verts];fs=[[v.index for v in f.verts] for f in bm.faces];bm.free()
        uv=s.boxuv(vs,fs,mt,sw,scale,urot,off);M=rot or Matrix.Identity(3);c=Vector(c);s.raw([M@v+c for v in vs],fs,uv,mt,g)
    def lathe(s,prof,n=16,c=(0,0,0),rot=None,mt='YM_Props',sw=None,g=.6,capb=True,capt=True,ph=0.):
        """prof: [(r,z)] 아래→위"""
        vs=[];fs=[];uv=[]
        L=[0]
        for a,b in zip(prof,prof[1:]):L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
        for r,z in prof:
            for i in range(n):a=2*math.pi*(i+ph)/n;vs.append(Vector((r*math.cos(a),r*math.sin(a),z)))
        def m(u,v):
            if sw is None:return(u*2,v)
            r_,c_=divmod(SW[sw],8);return((c_+.1+.8*u)/8,1-(r_+1-(.1+.8*v/max(L[-1],1e-6)))/8)
        for j in range(len(prof)-1):
            for i in range(n):
                k=(i+1)%n;q=[j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i];uq=[m(i/n,L[j]),m((i+1)/n,L[j]),m((i+1)/n,L[j+1]),m(i/n,L[j+1])];fs.append(q);uv.append(uq)
        for ok,j,rev in((capb,0,True),(capt,len(prof)-1,False)):
            if ok and prof[j][0]>1e-4:
                q=[j*n+i for i in range(n)];uq=[m(.5+.4*math.cos(2*math.pi*i/n),(.5+.4*math.sin(2*math.pi*i/n))*max(L[-1],1e-6)) for i in range(n)]
                fs.append(q[::-1] if rev else q);uv.append(uq[::-1] if rev else uq)
        M=rot or Matrix.Identity(3);c=Vector(c);s.raw([M@v+c for v in vs],fs,uv,mt,g)
    def cyl(s,r,h,c=(0,0,0),n=16,bev=.01,rot=None,**k):
        b=min(bev,r*.45,h*.45);s.lathe([(r-b,0),(r-b*.3,b*.3),(r,b),(r,h-b),(r-b*.3,h-b*.3),(r-b,h)],n,c,rot,**k)
    def tube(s,pts,rad,n=8,mt='YM_Props',sw=None,g=.6,cap=True,vs_=1.,us=1.,wob=None):
        pts=[Vector(p) for p in pts];k=len(pts);vs=[];ref=None;L=[0]
        for a,b in zip(pts,pts[1:]):L.append(L[-1]+(b-a).length)
        for i,p in enumerate(pts):
            t=(pts[min(i+1,k-1)]-pts[max(i-1,0)]).normalized()
            if ref is None: ref=t.orthogonal().normalized()
            ref=(ref-t*ref.dot(t)).normalized();bi=t.cross(ref);r=rad[i] if hasattr(rad,'__len__') else rad
            for j in range(n):
                a=2*math.pi*j/n;rr=r*(1+(wob(i,j) if wob else 0));vs.append(p+ref*math.cos(a)*rr+bi*math.sin(a)*rr)
        fs=[];uv=[]
        def m(u,v):
            if sw is None:return(u*us,v*vs_)
            r_,c_=divmod(SW[sw],8);return((c_+.1+.8*u)/8,1-(r_+1-(.1+.8*v/max(L[-1],1e-6)))/8)
        for i in range(k-1):
            for j in range(n):
                q=(j+1)%n;fs.append([i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j]);uv.append([m(j/n,L[i]),m((j+1)/n,L[i]),m((j+1)/n,L[i+1]),m(j/n,L[i+1])])
        if cap:
            for i,rev in((0,True),(k-1,False)):
                q=[i*n+j for j in range(n)];u=[m(.5+.3*math.cos(2*math.pi*j/n),(.5+.3*math.sin(2*math.pi*j/n))*L[-1]) for j in range(n)];fs.append(q[::-1] if rev else q);uv.append(u[::-1] if rev else u)
        s.raw(vs,fs,uv,mt,g)
    def quad(s,p,uv,mt,g=0,**k): s.raw(p,[[0,1,2,3]],[uv],mt,g,**k)
    def tri_count(s): return sum(len(f)-2 for f in s.f)
    def build(s,name,ao=True,ground=True,aodist=.7,extra=None,aomin=.35,weld=0):
        me=bpy.data.meshes.new(name);me.from_pydata(s.v,[],s.f);
        for n in s.mats:me.materials.append(mat(n))
        me.polygons.foreach_set('material_index',s.m);me.polygons.foreach_set('use_smooth',[True]*len(s.f))
        ul=me.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',np.array([x for u in s.uv for p in u for x in p],'f'))
        # 면적 가중 정점 법선 (갈라짐 없음)
        V=np.array([tuple(v) for v in s.v]);N=np.zeros_like(V)
        for p in me.polygons:
            n=np.array(p.normal)*p.area
            for v in p.vertices:N[v]+=n
        for i,n in enumerate(s.n):
            if n is not None:N[i]=n
        l=np.linalg.norm(N,axis=1,keepdims=True);N=np.where(l>1e-12,N/np.maximum(l,1e-12),[0,0,1])
        A=np.ones(len(V))
        if ao:
            solid=[f for f,m in zip(s.f,s.m) if not MATS[s.mats[m]].get('cutout') and not MATS[s.mats[m]].get('glass')]
            vv=list(s.v);ff=list(solid)
            if ground:
                o=len(vv);lo,hi=V.min(0)-2,V.max(0)+2;vv+=[Vector((lo[0],lo[1],0)),Vector((hi[0],lo[1],0)),Vector((hi[0],hi[1],0)),Vector((lo[0],hi[1],0))];ff.append([o,o+1,o+2,o+3])
            if extra:
                o=len(vv);vv+=extra[0];ff+=[[o+i for i in f] for f in extra[1]]
            t=BVHTree.FromPolygons(vv,ff);K=20;ga=math.pi*(3-math.sqrt(5));D=[]
            for i in range(K):
                z=math.sqrt(1-(i+.5)/K);r=math.sqrt(1-z*z);D.append((r*math.cos(ga*i),r*math.sin(ga*i),z))
            for i in range(len(V)):
                if s.ao[i] is not None:A[i]=s.ao[i];continue
                n=Vector(N[i]);x=n.orthogonal().normalized();y=n.cross(x);p=Vector(V[i])+n*.006;h=0
                for d in D:
                    q=t.ray_cast(p,x*d[0]+y*d[1]+n*d[2],aodist)
                    if q[0] is not None:h+=1-q[3]/aodist*.6
                A[i]=max(aomin,1-h/K*1.05)
        ca=me.color_attributes.new('Col','BYTE_COLOR','CORNER');c=np.ones((len(V),4),'f');c[:,0]=A;c[:,1]=s.g;c[:,2]=s.b
        li=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',li);ca.data.foreach_set('color_srgb',c[li].ravel())
        me.normals_split_custom_set_from_vertices([tuple(n) for n in N]);me.update()
        ob=bpy.data.objects.new(name,me);return ob
def outline_preview(ob,w=.007,col=None):
    """미리보기 전용 외곽선 껍질(별도 물체 INK_*, 내보내지 않음)"""
    key='INK_'+ob.data.name;me=bpy.data.meshes.get(key)
    if me is None:
        src=ob.data;bad=[i for i,m in enumerate(src.materials) if MATS.get(m.name,{}).get('cutout') or MATS.get(m.name,{}).get('glass')]
        n=len(src.vertices);co=np.empty(n*3);src.vertices.foreach_get('co',co);co=co.reshape(-1,3);li=np.empty(len(src.loops),'i');src.loops.foreach_get('vertex_index',li);c=np.empty(len(li)*4,'f');src.color_attributes['Col'].data.foreach_get('color_srgb',c);g=np.zeros(n);g[li]=c.reshape(-1,4)[:,1]
        ln=np.array([tuple(x.vector) for x in src.corner_normals]);N=np.zeros((n,3));N[li]=ln
        F=[list(p.vertices)[::-1] for p in src.polygons if p.material_index not in bad and max(g[v] for v in p.vertices)>0]
        me=bpy.data.meshes.new(key);me.from_pydata([tuple(x) for x in co+N*(g*w)[:,None]],[],F);me.materials.append(inkmat())
    o=bpy.data.objects.new('INK_'+ob.name,me);o.matrix_world=ob.matrix_world;o.location=ob.location;o.rotation_euler=ob.rotation_euler;o.scale=ob.scale;o.visible_shadow=False
    (col or bpy.context.scene.collection).objects.link(o);return o
# ---------- 2D 경로 도우미
def area2(P): return sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2
def ccw(P): P=[tuple(p[:2]) for p in P];return P if area2(P)>0 else P[::-1]
def miter(P,d):
    """CCW 고리를 바깥으로 d 만큼(음수=안쪽) 같은 정점 수로 이동"""
    n=len(P);o=[]
    for i in range(n):
        a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[(i+1)%n]);u=(b-a).normalized();v=(c-b).normalized();n1=Vector((u.y,-u.x));n2=Vector((v.y,-v.x));m=n1+n2;k=max(m.length_squared/2,.25);o.append(tuple(b+m*(d/k)))
    return o
def offset(P,d):
    """뒤집힌 짧은 변을 지우는 안정 오프셋"""
    L=[]
    for i in range(len(P)):
        a,b=Vector(P[i]),Vector(P[(i+1)%len(P)]);u=(b-a)
        if u.length>1e-6:u.normalize();L.append((a+Vector((u.y,-u.x))*d,u))
    def X(l,m):
        c=l[1].x*m[1].y-l[1].y*m[1].x
        if abs(c)<1e-6:return m[0].copy()
        w=m[0]-l[0];return l[0]+l[1]*((w.x*m[1].y-w.y*m[1].x)/c)
    while len(L)>3:
        n=len(L);Q=[X(L[i-1],L[i]) for i in range(n)];bad=[((Q[(i+1)%n]-Q[i]).dot(L[i][1]),i) for i in range(n)];w=min(bad)
        if w[0]>=-1e-6:break
        L.pop(w[1])
    return [tuple(q) for q in Q]
def inside(p,P):
    x,y=p;c=False;n=len(P)
    for i in range(n):
        x1,y1=P[i];x2,y2=P[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
    return c
def roundpoly(P,r,k=3):
    o=[];n=len(P);rr=r if hasattr(r,'__len__') else [r]*n
    for i in range(n):
        a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[(i+1)%n]);r=min(rr[i],(a-b).length*.45,(c-b).length*.45);p,q=b+(a-b).normalized()*r,b+(c-b).normalized()*r
        for j in range(k+1):t=j/k;o.append(tuple(p*(1-t)**2+b*2*t*(1-t)+q*t*t))
    return o
def sweep(m,P,prof,mt,sw=None,g=.3,su=1.,sv=1.,z0=0,closed=True):
    """고리 P(CCW)를 따라 단면 prof[(바깥거리,z)] 를 훑는다. 단면은 안쪽->바깥쪽 순서일 때 면이 위/바깥을 본다"""
    n=len(P);R_=[miter(P,d) for d,z in prof];S=[0]
    for i in range(n):S.append(S[-1]+math.dist(P[i],P[(i+1)%n]))
    T=[0]
    for a,b in zip(prof,prof[1:]):T.append(T[-1]+math.dist(a,b))
    vs=[(x,y,prof[j][1]+z0) for j in range(len(prof)) for x,y in R_[j]];fs=[];uv=[]
    def f(u,v):
        if sw is None:return(u*su,v*sv)
        r_,c_=divmod(SW[sw],8);return((c_+.1+.8*(u/S[-1]))/8,1-(r_+.1+.8*v/T[-1])/8)
    for j in range(len(prof)-1):
        for i in range(n):
            k=(i+1)%n;fs.append([j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k]);uv.append([f(S[i],T[j]),f(S[i],T[j+1]),f(S[i+1],T[j+1]),f(S[i+1],T[j])])
    m.raw(vs,fs,uv,mt,g)
def disc(m,P,z,mt,sw=None,g=0,bump=0,su=1.):
    c=sum((Vector(p) for p in P),Vector((0,0)))/len(P);n=len(P);vs=[(x,y,z) for x,y in P]+[(c.x+(x-c.x)*.55,c.y+(y-c.y)*.55,z+bump*.8) for x,y in P]+[(c.x,c.y,z+bump)]
    fs=[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[[n+i,n+(i+1)%n,2*n] for i in range(n)];uv=m.boxuv(vs,fs,mt,sw,su);m.raw(vs,fs,uv,mt,g)
def clip(m,rect):
    x0,x1,y0,y1=rect;o=MB();o.mats=list(m.mats);idx={}
    def vert(v,i,uvk):
        k=(round(v[0],5),round(v[1],5),round(v[2],5),i[1],i[2],uvk)
        if k not in idx:idx[k]=len(o.v);o.v.append(Vector(v));o.g.append(i[1]);o.b.append(i[2]);o.n.append(None);o.ao.append(None)
        return idx[k]
    for f,uv,mi in zip(m.f,m.uv,m.m):
        P=[(*m.v[i],*u) for i,u in zip(f,uv)]
        for ax,val,sg in((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
            Q=[]
            for i in range(len(P)):
                a,b=P[i-1],P[i];da,db=(a[ax]-val)*sg,(b[ax]-val)*sg
                if (da>=0)!=(db>=0):t=da/(da-db);Q.append(tuple(p+(q-p)*t for p,q in zip(a,b)))
                if db>=0:Q.append(b)
            P=Q
            if len(P)<3:break
        if len(P)<3:continue
        gi=(0,m.g[f[0]],m.b[f[0]]);ids=[vert(p[:3],gi,mi) for p in P];keep=[i for i in range(len(ids)) if ids[i]!=ids[i-1]]
        if len(keep)<3:continue
        o.f.append([ids[i] for i in keep]);o.uv.append([P[i][3:] for i in keep]);o.m.append(mi)
    return o
G=lambda x0,y0,x1,y1:[(x0/2048,1-y1/2048),(x1/2048,1-y1/2048),(x1/2048,1-y0/2048),(x0/2048,1-y0/2048)] # YM_Graphics 픽셀 사각형 -> uv
