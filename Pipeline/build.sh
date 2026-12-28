# bash build.sh <맵> <칸> : 4단계를 조각 8개로 동시에. 하나라도 실패하면 실패로 끝난다
cd "$(dirname "$0")"; . ./env.sh "$1"; T=${2/,/_}; N=8; rm -f "$G"/log_${T}_p*.txt "$G"/YP_${T}_p*.fbx "$G"/place_${T}_p*.json; P=()
for i in $(seq 0 $((N-1))); do "$B" -b --factory-startup --disable-autoexec --python-exit-code 1 -P s3_build.py -- $2 $i/$N > "$G/log_${T}_p$i.txt" 2>&1 & P+=($!); done
r=0; for p in "${P[@]}"; do wait $p || r=1; done
grep -hE "^MOD|Error|assert" "$G"/log_${T}_p*.txt | grep -v "재질\|벽돌" | cut -c1-300; [ $r = 0 ] && echo "생성 성공" || { echo "생성 실패"; exit 1; }
