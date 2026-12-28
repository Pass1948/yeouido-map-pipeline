"""새 맵 준비: python new_map.py <맵 이름(영문)> <위에서 본 이미지> <이미지 가로가 실제 몇 m> [한 변 칸 수=3]
이미지를 1px=1m 로 맞추고 Maps/<이름>/ 에 plan.png, map.json, 빈 fixes.json, 좌표 눈금 그림 grid.png 를 만든다"""
import cv2,numpy as np,json,os,re,sys
def grid(im,C):
    """좌표를 읽기 쉽게 확대하고 50px 눈금, 만들 구역(분홍)과 바깥 둘레(노랑)를 그린다. 숫자는 plan.png 의 픽셀 좌표"""
    H,W=im.shape[:2];k=max(1.5,min(4,1800/max(H,W)));o=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);P=lambda x,y:(int(x*k),int(y*k))
    for v in range(0,max(H,W),50):
        for a,b,t in((P(v,0),P(v,H),P(v,0)),(P(0,v),P(W,v),P(0,v))):
            cv2.line(o,a,b,(120,120,120),1)
            cv2.rectangle(o,t,(t[0]+32,t[1]+17),(255,255,255),-1);cv2.putText(o,str(v),(t[0]+3,t[1]+13),0,.45,(0,0,0),1,cv2.LINE_AA)
    if 'nt' in C:
        x,y=C['origin_px'];s=C['nt']*C['tile_m'];m=C['margin_m'];cv2.rectangle(o,P(x-m,y-m),P(x+s+m,y+s+m),(0,220,255),2);cv2.rectangle(o,P(x,y),P(x+s,y+s),(255,0,255),2)
    return o
def main(name,src,width,nt=3):
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=R+'/Maps/'+name+'/';nt=int(nt);width=float(width)
    if not re.fullmatch(r'[A-Za-z0-9_-]+',name) or name.lower()=='shared':sys.exit('맵 이름은 영문·숫자·_- 만')
    if os.path.exists(D):sys.exit('이미 있다: '+D)
    im=cv2.imdecode(np.fromfile(src,np.uint8),1);C=json.load(open(R+'/Maps/yeouido/map.json',encoding='utf8')) # 한글 경로도 읽힌다
    if im is None:sys.exit('이미지를 읽지 못했다: '+src)
    f=width/im.shape[1];im=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC);H,W=im.shape[:2]
    need=nt*C['tile_m']+2*C['margin_m']+20;a,b=max(0,need-W),max(0,need-H);im=cv2.copyMakeBorder(im,b//2,b-b//2,a//2,a-a//2,cv2.BORDER_CONSTANT,value=(235,235,235));H,W=im.shape[:2]
    C.update(extract='shapes',unity_out='Assets/Modeler/YeouidoMap/Pipeline/%s/'%name,origin_px=[(W-nt*C['tile_m'])//2,(H-nt*C['tile_m'])//2],nt=nt);os.makedirs(D)
    cv2.imwrite(D+'plan.png',im);cv2.imwrite(D+'grid.png',grid(im,C));json.dump(C,open(D+'map.json','w',encoding='utf8'),indent=1)
    open(D+'fixes.json','w',encoding='utf8').write('{\n'+',\n'.join(' "%s": []'%k for k in('route','road','path','park','building','deck','water','tree'))+'\n}\n')
    print('만듦',D,'plan.png',W,'x',H,'px(=m), 칸 이름 0-%d,0-%d'%(nt-1,nt-1) if nt>1 else '칸 이름 0,0')
if __name__=='__main__':main(*sys.argv[1:]) if len(sys.argv) in(4,5) else sys.exit(__doc__)
