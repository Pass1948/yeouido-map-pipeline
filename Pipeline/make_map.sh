# bash make_map.sh <맵> <칸: 1,1 또는 0-2,0-2> [시작 단계 1~6] : 추출 → 배치 → Blender(8조각 동시) → Unity 조립 → 화면. 실패하면 그 단계에서 멈춘다
cd "$(dirname "$0")"; . ./env.sh "$1"; set -e -o pipefail; T=$2; S=${3:-1}; echo -n ${T/,/_} > "$G/tile.txt"
r(){ local o; o=$(u $1 $2 1200) || true; echo "$o"; echo "$o" | grep -q "^script.true"; }
[ $S -le 1 ] && python s1_extract.py; [ $S -le 3 ] && python s2_layout.py $T; [ $S -le 4 ] && bash build.sh $1 $T; [ $S -le 5 ] && r s4_unity.cs 170; r s5_shots.cs 110
