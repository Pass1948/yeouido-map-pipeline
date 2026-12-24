# bash make_map.sh 5,5 또는 4-6,4-6(3x3칸) [시작 단계 1~6] : 추출 → 배치 → Blender(8조각 동시) → Unity 조립 → 화면. 실패하면 그 단계에서 멈춘다
cd "$(dirname "$0")"; set -e -o pipefail; T=$1; S=${2:-1}; echo -n ${T/,/_} > Gen/tile.txt
u(){ o=$(unity command script eval --file C:/Users/user/Documents/YeouidoMap_Work/Pipeline/$1 --timeout $2 --project-path C:/Users/user/ModelShaderTestProject 2>&1 | tail -n +2 | cut -c1-1200) || true; echo "$o"; echo "$o" | grep -q "^script.true"; }
[ $S -le 1 ] && python s1_extract.py; [ $S -le 3 ] && python s2_layout.py $T; [ $S -le 4 ] && bash build.sh $T; [ $S -le 5 ] && u s4_unity.cs 170; u s5_shots.cs 110
