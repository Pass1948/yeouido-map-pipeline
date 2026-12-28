# 이미지 → 3D 맵

위에서 본 이미지 한 장을 단순한 3D 맵(GLB, FBX, Blender)으로 바꿉니다. 지역, 크기, 건물 단순화 정도를 정할 수 있고, Python과 Blender만 있으면 됩니다. 텍스처나 소품 같은 꾸미기는 결과를 받은 쪽에서 합니다.

## 쓰는 법
1. 이 레포를 내려받고 [Blender](https://www.blender.org/download/)와 Python을 설치한 뒤 `pip install opencv-python numpy`를 실행합니다.
2. 똑바로 위에서 본 이미지(지도, 도면, 항공 사진)를 준비합니다.
3. AI에게 레포 폴더를 열게 하고 아래 예시처럼 말합니다. 순서와 끝 조건은 [AGENTS.md](AGENTS.md)에 있어서 AI가 읽고 따라 합니다.

### 예시
**기본**
> AGENTS.md를 읽고 `C:/images/town.png`로 맵을 만들어 줘. 맵 이름은 town, 가로는 500m야.

**건물을 단순하게**
> AGENTS.md를 읽고 `C:/images/town.png`로 맵을 만들어 줘. 가로는 500m, 건물은 모두 사각 상자로, 층수는 3~8층, 50m²보다 작은 건물은 빼 줘.

**이미지의 일부만, 실제보다 작게**
> AGENTS.md를 읽고 `C:/images/city.png`에서 가운데 공원 주변만 맵으로 만들어 줘. 실제로는 1km지만 이미지 전체 가로를 300m로 줄여 줘.

**건물이 많은 단색 지도**
> AGENTS.md를 읽고 `C:/images/city_map.png`로 맵을 만들어 줘. 가로는 3km야. 건물이 많으니 색으로 자동 추출하고, 잘못 딴 것만 고쳐 줘.

**만든 맵 고치기**
> town 맵에서 강 옆 건물 두 동은 빼고, 큰길가 건물은 15층으로 바꿔서 다시 만들어 줘.

### 결과
`Basic/maps/<맵 이름>/out/`에 생깁니다.

| 파일 | 내용 |
|---|---|
| `map.glb`, `map.fbx`, `map.blend` | 3D 맵. Unity에서는 `map.fbx`를 넣고 맵 최상위 물체를 Y축으로 180도 돌립니다 |
| `map_data.json` | 건물·길·녹지·물의 위치와 크기(m). 꾸미는 AI에게 함께 줍니다 |
| `map_top.png`, `map_view.png` | 결과 화면 |
| `overlay.png` | 이미지를 맞게 읽었는지 보는 대조 그림 |

### 직접 실행해 보기
본보기 맵으로 설치가 잘 됐는지 확인할 수 있습니다. 마지막에 `판정 합격`이 나오면 됩니다.
```
python Basic/basic_map.py build example
```

![본보기: 입력에 겹친 칠, 위에서 본 결과, 비스듬히 본 결과](Basic/maps/example/result.jpg)

## 폴더
| 폴더 | 내용 |
|---|---|
| Basic/ | 맵 생성기(`basic_map.py`)와 본보기 |
| Specs/52, Pipeline/, Maps/, Scripts/, Export/, Unity/ | 여의도와 같은 재질·나무까지 넣는 Unity 전용 방법. 텍스처와 Unity 자산이 따로 필요합니다 |
