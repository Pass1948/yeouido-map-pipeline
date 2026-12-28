# bash doctor.sh : 시작 전에 필요한 것이 다 있는지 본다. "없음"이 하나라도 있으면 실패로 끝난다
cd "$(dirname "$0")"; . ./env.sh example; bad=0; A="$UNITY_PROJECT/Assets/Modeler/YeouidoMap"
c(){ if "${@:2}" >/dev/null 2>&1; then echo "있음 $1"; else echo "없음 $1"; bad=1; fi; }
c "Python + OpenCV, numpy" python -c "import cv2,numpy"
c "Blender ($B)" test -f "$B"
c "레포 경로가 영문" python -c "import sys;sys.argv[1].encode('ascii')" "$ROOT"
for t in 2B_Ground 2C_Glass 2C_Kit C_Glass C_Kit Plaza_V2 Road_V2 Tactile_V2 TrimA TrimB Walk_V2; do c "텍스처 Export/Textures/YM_$t.png" test -f "../Export/Textures/YM_$t.png"; done
c "환경 변수 UNITY_PROJECT" test -d "$UNITY_PROJECT/Assets"
for f in Scenes/Z02_Full.unity Materials/2 Models/1B/1B_B.fbx Models/2/2_D.fbx Shaders/MapToon.shader Scripts/YMSeeThrough.cs Scripts/YMInstanced.cs Pipeline/Shared/TreeShadow_{A,B,CherryB}.asset; do c "Unity $f" test -e "$A/$f"; done
s=$(u state.cs 60 300); echo "Unity 에디터: $s"; echo "$s" | grep -q "dirty=False playing=False compiling=False" || { echo "없음 쓸 수 있는 Unity 에디터(열려 있고, 저장 안 된 변경·재생·컴파일이 없어야 한다)"; bad=1; }
[ $bad = 0 ] && echo "준비 완료" || { echo "준비 안 됨"; exit 1; }
