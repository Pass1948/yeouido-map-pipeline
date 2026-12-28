# 공용 설정. 쓰는 법: . ./env.sh <맵 이름>. UNITY_PROJECT 는 꼭 정하고, BLENDER 는 설치 위치가 다를 때만 정한다
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && (pwd -W 2>/dev/null || pwd)); export YM_MAP=$1 PYTHONUTF8=1; G=$ROOT/Maps/$1/Gen
[ -n "$1" ] && [ -f "$ROOT/Maps/$1/map.json" ] || { echo "맵이 없다: Maps/$1 (먼저 new_map.py)"; exit 1; }
B=${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}; mkdir -p "$G"
# u <파일.cs> <제한 초> <출력 글자수> : 경로 자리표시자(@GEN@ @OUT@)를 채워 열려 있는 Unity 에디터에서 실행한다
u(){ [ -n "$UNITY_PROJECT" ] || { echo "UNITY_PROJECT 가 비어 있다"; return 1; }
 local out; out=$(python -c "import json;print(json.load(open('$ROOT/Maps/$YM_MAP/map.json',encoding='utf8'))['unity_out'])" | tr -d '\r'); sed "s#@GEN@#$G/#g;s#@OUT@#$out#g" "$ROOT/Pipeline/$1" > "$G/_$1"
 unity command script eval --file "$G/_$1" --timeout $2 --project-path "$UNITY_PROJECT" 2>&1 | tail -n +2 | cut -c1-${3:-1500}; }
