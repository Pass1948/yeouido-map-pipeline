# bash check_map.sh <맵> <칸> : 이음매(Blender)와 Unity 검사(걷기 → 성능·가림)를 동시에 돌리고 기준에 맞는지 판정한다. 결과 Maps/<맵>/Gen/verdict_<이름>.txt
cd "$(dirname "$0")"; . ./env.sh "$1"; cd "$G/.."; set -o pipefail; T=${2/,/_}; echo -n $T > Gen/tile.txt; V=Gen/verdict_$T.txt
"$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$ROOT/Pipeline/s8_seam.py" -- $T > Gen/seam_$T.txt 2>&1 & J=$!
u s7_walk.cs 110 > Gen/walk_$T.txt; u s6_check.cs 200 > Gen/perf_$T.txt; wait $J; python - $T <<'P' | tee $V
import re,sys
T=sys.argv[1];R=lambda n:open('Gen/%s_%s.txt'%(n,T),encoding='utf8',errors='replace').read();s,w,p=R('seam'),R('walk'),R('perf');bad=0
def g(t,k):
    m=re.search(re.escape(k)+r'\s*(-?[\d.]+)',t);return float(m[1]) if m else None
def ok(n,v,lim):
    global bad;r=v is not None and v<=lim;bad+=not r;print('합격' if r else '불합격',n,v,'기준',lim)
miss=[int(x) for x in re.findall(r'바닥 없음 (\d+)',s)];ok('바닥 구멍',sum(miss) if len(miss)==2 else None,0)
df=[float(x) for x in re.findall(r'차이% ([\d.]+)',s)];ok('설계와 넓이 차이%',max(df) if len(df)==4 else None,.5)
for n,k in(('막힌 구간','stuck'),('숲·바깥으로 탈출','escaped'),('떨어짐','fell')):ok(n,g(w,k),0)
for n,k,l in(('바닥 없는 지점','nofloor',0),('측정 실패 지점','blank',0),('카메라가 건물에 가까운 지점','camnear',0),('반복 측정 불일치','runs differ',0),('드로우콜','max draws',599),('삼각형','max tris',1160000),('30% 넘게 가린 지점','hidden>30%',0)):ok(n,g(p,k),l)
print('판정','불합격 %d건'%bad if bad else '합격');sys.exit(bad>0)
P
