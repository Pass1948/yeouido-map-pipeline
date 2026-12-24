# 4번 도면에서 도로·건물·나무가 자동으로 갈리는지 보는 시험(설계 근거용, 제품 코드 아님)
import cv2, numpy as np, sys
im=cv2.imdecode(np.fromfile(sys.argv[1],np.uint8),1); g=cv2.cvtColor(im,6); H,W=g.shape
print('gray pct',np.percentile(g,[5,25,50,75,90,95,99]))
E=lambda k:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
vis=(im*.45+130).clip(0,255).astype(np.uint8)
# 섬: 테두리에서 이어진 배경의 반대
f=cv2.medianBlur(g,5); bg=((f>215)&(f<232)).astype(np.uint8)
# 도로: 흰 띠(잔선은 메움)
w=(cv2.morphologyEx(g,cv2.MORPH_CLOSE,E(3))>=240).astype(np.uint8); w=cv2.morphologyEx(w,cv2.MORPH_OPEN,E(7))
n,l,s,_=cv2.connectedComponentsWithStats(w); order=[i for i in np.argsort(-s[:,4]) if i][:200]
road=np.isin(l,[i for i in order if s[i,4]>600]); vis[road]=(70,70,235)
print('road parts',sum(s[i,4]>600 for i in order),'largest',s[order[0],4],'area% ',round(road.mean()*100,1))
# 건물: 규칙 격자 = 가로/세로 미세선 밀도가 높은 곳
hp=g.astype(np.float32)-cv2.GaussianBlur(g.astype(np.float32),(0,0),3)
e=cv2.blur((np.abs(hp)),(9,9)); mean=cv2.blur(g.astype(np.float32),(9,9))
m=((e>3)&(e<16)&(mean>170)&(mean<222)&~road).astype(np.uint8); m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_CLOSE,E(5)),cv2.MORPH_OPEN,E(13))
b=0
for c in cv2.findContours(m,0,2)[0]:
    a=cv2.contourArea(c); r=cv2.minAreaRect(c); ra=r[1][0]*r[1][1]
    if a>400 and a/ra>.62: b+=1; cv2.polylines(vis,[cv2.approxPolyDP(c,.02*cv2.arcLength(c,True),True)],True,(230,90,0),3)
print('building candidates',b)
d=cv2.morphologyEx((cv2.GaussianBlur(g,(0,0),2)<165).astype(np.uint8),cv2.MORPH_OPEN,E(5)); n,l,s,c=cv2.connectedComponentsWithStats(d); t=0
for i in range(1,n):
    if 40<s[i,4]<2500 and max(s[i,2],s[i,3])<70: t+=1; cv2.circle(vis,tuple(int(v) for v in c[i]),6,(0,150,0),2)
print('tree candidates',t)
cv2.imencode('.png',vis)[1].tofile(sys.argv[2])
