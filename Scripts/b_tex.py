"""모퉁이 텍스처 생성 (host python + numpy). 구운 빛 없음, 약한 색 변화만. usage: python b_tex.py [이름 ...]"""
import numpy as np, zlib, struct, sys, os
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')+'/Export/Textures/'
def save(name,a):
    a=np.clip(a,0,1);b=(a*255+.5).astype(np.uint8);h,w,c=b.shape
    raw=np.concatenate([np.zeros((h,1),np.uint8),b.reshape(h,w*c)],1).tobytes()
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(OUT+name+'.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{3:2,4:6}[c],0,0,0))+ch(b'sRGB',b'\0')+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
    print(name,b.shape)
C=lambda s:np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
def noise(n,scale,rng,ax=1.,ay=1.):
    """주기적 부드러운 노이즈, 평균0 표준편차1. scale=특징 크기(px)"""
    f=np.fft.fft2(rng.standard_normal((n,n)));k=np.fft.fftfreq(n)
    g=np.exp(-((k[None]*ax)**2+(k[:,None]*ay)**2)*(scale**2)*8);r=np.fft.ifft2(f*g).real
    return (r-r.mean())/r.std()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def paint(n,base,rng,amt=.02,hue=.012):
    base=np.asarray(base);o=np.ones((n,n,1))*base
    o=o*(1+amt*(noise(n,n/5,rng)*.7+noise(n,n/18,rng,1,.35)*.5)[...,None])
    return o+hue*noise(n,n/4,rng)[...,None]*np.array([1,.0,-1])
# ---------- 팔레트
PAL=[('navy','33425F'),('navy_dk','2A3650'),('steel','8593AB'),('lgray','C6CBD6'),('stone','CFC9C2'),('stone_dk','ABA6AC'),('cream','F1E4CC'),('white','F4F1EC'),
('mint','8CCFC0'),('mint_dk','4E9E95'),('orange','E9A45C'),('red','CF6A5E'),('yellow','EBC46E'),('blue','6C93C6'),('pink','EDB9C6'),('plum','6E5571'),
('grass','93B571'),('soil','8A6B5C'),('wood','C9976B'),('wood_dk','A06D50'),('dark','3A3A52'),('lamp','FFF0C8'),('sred','E5604F'),('sgreen','58CFA8'),
('samber','F0B352'),('book1','D98C76'),('book2','7FA9BF'),('book3','E3C486'),('book4','8E86B5'),('book5','9DBE9A'),('wall_in','D9C5AE'),('leafdk','5F8A62')]
def palette():
    rng=np.random.default_rng(3);S=128;o=np.ones((1024,1024,3))*.7
    for i in range(64):
        n,c=PAL[i%len(PAL)];c=C(c);t=paint(S,c,rng,.014,.006);y=np.linspace(1,0,S)[:,None,None]
        t=t*(1+.05*(y-.5))+(1-y)**2*.02*np.array([.2,-.3,.6]);r,q=divmod(i,8);o[r*S:r*S+S,q*S:q*S+S]=t
    save('YM_Palette',o)
def wood():
    rng=np.random.default_rng(5);n=512;o=paint(n,C('C6A07E'),rng,.02,.010)
    g=noise(n,26,rng,3.2,.16);y=np.arange(n)[:,None]/n
    line=ss(.55,.95,np.sin((y*22+g*.33)*2*np.pi)*.5+.5);o=o*(1-.055*line[...,None]*np.array([.7,1,1.15]))
    o=o*(1+.022*noise(n,34,rng,4,.2)[...,None]);save('YM_Wood',o)
def bark():
    rng=np.random.default_rng(6);n=512;o=paint(n,C('8E7167'),rng,.04,.012)
    g=noise(n,30,rng,.3,2.4);o=o*(1-.12*ss(.35,1.0,g)[...,None]*np.array([1,1.02,.92]))+.05*ss(.6,1.2,-g)[...,None]*np.array([1,.9,.8])
    save('YM_Bark',o)
# ---------- 잎
def stamp(rgb,al,x,y,ang,L,kind,col,col2,rng,wid=.36):
    n=al.shape[0];R=int(L*1.1)+2;x0,x1=int(x)-R,int(x)+R;y0,y1=int(y)-R,int(y)+R
    if x0<0 or y0<0 or x1>=n or y1>=n:return
    Y,X=np.mgrid[y0:y1,x0:x1];dx,dy=X-x,Y-y;c,s=np.cos(ang),np.sin(ang);u=(dx*c+dy*s)/L;v=(-dx*s+dy*c)/L
    if kind=='leaf':
        uu=np.clip(u+.5,0,1);w=wid*np.sin(np.pi*uu**.8)**.85;d=(w-np.abs(v))*L;d=np.where((u<-.5)|(u>.5),-9,d);a=np.clip(d+.5,0,1)
        t=np.clip(.25+uu*.75,0,1)[...,None];cc=col*(1-t)+col2*t;cc=cc*(1-.035*(v>0))[...,None]
        cc=cc+.05*np.exp(-(v*L/1.6)**2)[...,None]
    else:
        r=np.hypot(u,v)*2;th=np.arctan2(v,u);p=np.abs(np.cos(2.5*th));e=(.50+.46*p**.55)*(1-.10*np.exp(-((p-1)/.02)**2));a=np.clip((e-r)*L*.5+.5,0,1)
        t=ss(.12,.75,r)[...,None];cc=col*(1-t)+col2*t;cc=cc*(1-.05*np.exp(-(r/.17)**2))[...,None]
        cc=cc*(1-.05*np.exp(-((p)/.16)**2)*(r>.2))[...,None]
    a=a[...,None];s_=np.s_[y0:y1,x0:x1];rgb[s_]=rgb[s_]*(1-a)+cc*a;al[s_]=np.maximum(al[s_],a[...,0])
def leaves(name,kind,dark,mid,light,seed,nleaf,L,flowers=None):
    rng=np.random.default_rng(seed);S=1024;out=np.zeros((S*2//2*1,S,4));Q=512;ssf=2;q=Q*ssf
    dark,mid,light=map(C,(dark,mid,light));out=np.zeros((1024,1024,4))
    for k in range(4):
        rgb=np.ones((q,q,3))*(dark*.5+mid*.5);al=np.zeros((q,q))
        if k==3: al[:]=1;N=int(nleaf*3.2)
        else: N=nleaf
        for i in range(N):
            f=i/N
            if k==3: x,y=rng.uniform(L*ssf,q-L*ssf,2)*1.; ang=rng.uniform(0,6.28);
            else:
                a=rng.uniform(0,6.28);rr=np.sqrt(rng.uniform(0,1))*(1-.42*f)*q*.5*(.80+.12*np.sin(3*a+k*2)+.05*np.sin(5*a+k))
                x=q/2+np.cos(a)*rr;y=q/2+np.sin(a)*rr;ang=a+rng.normal(0,.75)
            l=L*ssf*rng.uniform(.8,1.2)
            t=np.clip(f*.8+rng.normal(.1,.16),0,1);c=dark*(1-t)**2+2*mid*t*(1-t)+light*t*t
            if k==3:c=c*.5+mid*.5
            if kind=='flower': stamp(rgb,al,x,y,ang,l,kind,c*np.array([.97,.86,.90]),c,rng)
            else: stamp(rgb,al,x,y,ang,l,kind,c*np.array([.93,.96,.95]),c,rng,.30 if flowers is None else .34)
        if flowers and k in(1,2):
            for i in range(15):
                a=rng.uniform(0,6.28);rr=np.sqrt(rng.uniform(0,1))*q*.36;fc=C(flowers[rng.integers(len(flowers))])
                stamp(rgb,al,q/2+np.cos(a)*rr,q/2+np.sin(a)*rr,rng.uniform(0,6),L*ssf*rng.uniform(1.4,1.8),'flower',C('F2C86B') if rng.random()<.5 else fc*.85,fc,rng)
        T=np.concatenate([rgb,al[...,None]],-1).reshape(Q,ssf,Q,ssf,4);A=T[...,3:];rgbm=(T[...,:3]*np.maximum(A,1e-3)).sum((1,3))/np.maximum(A,1e-3).sum((1,3));am=A.mean((1,3))
        r,c_=divmod(k,2);out[r*Q:r*Q+Q,c_*Q:c_*Q+Q]=np.concatenate([rgbm,am],-1)
    # 투명부 색 채우기(밉 번짐 방지)
    for k in range(4):
        r,c_=divmod(k,2);t=out[r*Q:r*Q+Q,c_*Q:c_*Q+Q];m=t[...,3:]>.02;avg=(t[...,:3]*m).sum((0,1))/m.sum();t[...,:3]=np.where(m,t[...,:3],avg)
    save(name,out)
def leafA(): leaves('YM_LeafA','leaf','6F9A5E','90B56C','B7D08A',11,190,58)
def leafB(): leaves('YM_LeafB','leaf','5B8C74','7BAA88','A5C9A0',12,210,54)
def leafC(): leaves('YM_LeafCherry','flower','E7B3C1','F2C9D3','FBE4E7',13,250,46)
def leafS(): leaves('YM_LeafShrub','leaf','61906B','83AC78','ABCB92',14,240,48,['F7E3E6','F0B7C4','F6E2A8'])
# ---------- 바닥 (256px/m 이상)
def asphalt():
    rng=np.random.default_rng(21);n=1024;o=paint(n,C('566B85'),rng,.016,.006);o=o*(1+.018*noise(n,3,rng)[...,None]*.6)
    g=noise(n,14,rng);o=o+.018*ss(1.5,1.9,g)[...,None];save('YM_Asphalt',o)
def tiles(n,nx,ny,off,base,rng,gap,bev,var,groutmul,hue=.012):
    """벽돌/판석. gap,bev px"""
    Y,X=np.mgrid[0:n,0:n]+.5;tw,th=n/nx,n/ny;r=(Y//th).astype(int);x=X+(r%2)*off*tw;c=(x//tw).astype(int)%nx;fx=x%tw;fy=Y%th
    d=np.minimum(np.minimum(fx,tw-fx),np.minimum(fy,th-fy));w=noise(n,40,rng)*.5;k=ss(gap*.5-.8,gap*.5+.8,d+w*.5);e=ss(gap*.5,gap*.5+bev,d)
    t=1+var*rng.standard_normal((ny,nx))[r,c];h=hue*rng.standard_normal((ny,nx))[r,c];o=paint(n,base,rng,.010,.004)*t[...,None]+h[...,None]*np.array([1,.1,-1]);o=o*(1-.030*(1-e))[...,None]
    g=np.asarray(base)*np.array(groutmul);return o*k[...,None]+g*(1-k[...,None])
def plaza(): # 원본과 같은 1.64m 판석(3.28m 텍스처에 2칸), 가운데에 옅은 보조 줄눈
    rng=np.random.default_rng(22);n=1024;o=tiles(n,2,2,0,C('D9D6C9'),rng,5,9,.007,(.86,.845,.86),.003);t=(np.arange(n)+.5)%512;l=1-ss(1.2,2.6,np.abs(t-256));m=np.maximum(l[None],l[:,None])
    save('YM_Plaza',o*(1-.055*m)[...,None])
PZ=4
def walk():
    rng=np.random.default_rng(23);save('YM_Walk',tiles(1024,10,20,.5,C('EBDCC1'),rng,3.2,6,.016,(.86,.82,.83)))
def curb():
    rng=np.random.default_rng(24);save('YM_Curb',tiles(512,2,1,0,C('DCD8D8'),rng,3,5,.012,(.80,.78,.84),.004))
def tactile():
    rng=np.random.default_rng(25);n=512;o=tiles(n,2,2,0,C('EDB866'),rng,5,8,.012,(.84,.80,.80),.004);Y,X=np.mgrid[0:n,0:n]+.5;s=n/8
    d=np.hypot((X%s)-s/2,(Y%s)-s/2);o=o*(1+.075*ss(s*.33,s*.27,d)-.075*ss(s*.42,s*.34,d)*(1-ss(s*.33,s*.27,d)))[...,None];save('YM_Tactile',o)
def paints():
    for nm,c,sd in(('YM_PaintWhite','F2EFE6',26),('YM_PaintYellow','EDC06A',27)):
        rng=np.random.default_rng(sd);n=512;o=paint(n,C(c),rng,.012,.004);w=noise(n,12,rng);o=o*(1-.035*ss(1.2,1.9,w))[...,None];save(nm,o)
def awning():
    rng=np.random.default_rng(28);n=512;o=np.ones((n,n,3))*C('F6EEDD');x=(np.arange(n)+.5)/n*8;k=ss(-.0022,.0022,np.sin(x*np.pi)*.1)[None,:,None]
    a=C('7FC3B6');b=C('E39A8A');q=np.where((np.arange(n)<n//2)[:,None,None],a,b);o=o*(1-k)+q*k;o=o*paint(n,np.ones(3),rng,.012,.004);save('YM_Awning',o)
F={k:v for k,v in globals().items() if k in('palette','wood','bark','leafA','leafB','leafC','leafS','asphalt','plaza','walk','curb','tactile','paints','awning')}
if __name__=='__main__':
    for k in (sys.argv[1:] or F): F[k]()
