# 이미지 → 3D 맵

위에서 본 이미지 한 장을 단순한 3D 맵(GLB, FBX, Blender)으로 바꿉니다. 지역, 크기, 건물 단순화 정도를 정할 수 있고, Python과 Blender만 있으면 됩니다. 텍스처나 소품 같은 꾸미기는 결과를 받은 쪽에서 합니다.

**AI에게 시키는 법:** 이 레포를 열고 이렇게 말합니다.
> AGENTS.md를 읽고 `<이미지 경로>`로 맵을 만들어 줘. 가로는 `<몇>`m, 건물은 `<상자 / 바닥 모양 그대로>`, 층수는 `<몇~몇>`층.

순서와 끝 조건은 [AGENTS.md](AGENTS.md)에 있습니다.

![본보기: 입력에 겹친 칠, 위에서 본 결과, 비스듬히 본 결과](Basic/maps/example/result.jpg)

| 폴더 | 내용 |
|---|---|
| Basic/ | 맵 생성기(`basic_map.py`)와 본보기 |
| Specs/52, Pipeline/, Maps/, Scripts/, Export/, Unity/ | 여의도와 같은 재질·나무까지 넣는 Unity 전용 방법. 텍스처와 Unity 자산이 따로 필요합니다 |
