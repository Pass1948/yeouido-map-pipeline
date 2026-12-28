# 나무 단계처럼 형상과 무관한 배치 값만 바꿨을 때: 2단계만 다시 하고 Blender는 건너뛴다. 나무 자리가 달라지면 멈춘다
# bash relayout.sh <맵> <칸>
cd "$(dirname "$0")"; . ./env.sh "$1"; set -e; python s2_layout.py $2 > /dev/null; python - ${2/,/_} "$G/" <<'P'
import json,sys
T,G=sys.argv[1:];l=json.load(open(G+'layout_%s.json'%T,encoding='utf8'));p=json.load(open(G+'place_%s_p0.json'%T));assert [t['p'] for t in p['trees']]==[t['p'] for t in l['trees']],'나무 자리가 달라졌다: make_map.sh 를 쓴다';p['trees']=l['trees'];json.dump(p,open(G+'place_%s_p0.json'%T,'w'))
P
bash make_map.sh $1 $2 5
