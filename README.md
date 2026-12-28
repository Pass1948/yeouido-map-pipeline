# 이미지 → 3D 맵 파이프라인

위에서 본 이미지 한 장에서 Unity 탑뷰 맵을 만드는 반자동 파이프라인입니다. AI가 이미지를 보고 길·건물·녹지 좌표를 적으면, 배치 → Blender → Unity 조립 → 검사는 스크립트가 합니다.

**AI에게 시키는 법:** 이 레포를 열고 "AGENTS.md를 읽고 `<이미지 경로>`로 맵을 만들어 줘. 이미지 가로는 약 `<몇>`m야"라고 말합니다. 순서와 끝 조건은 모두 [AGENTS.md](AGENTS.md)에 있습니다.

![본보기: 입력 위 칠, 배치도, 결과 화면](Maps/example/result.jpg)

| 폴더 | 내용 |
|---|---|
| Maps/ | 맵마다 하나: 이미지, 설정(`map.json`), 좌표(`fixes.json`). `example` 은 본보기, `yeouido` 는 여의도 |
| Pipeline/ | 단계별 스크립트 |
| Scripts/, Export/ | 건물 부품을 만드는 Blender 코드와 배치 데이터 |
| Unity/ | `Assets/Modeler/YeouidoMap/` 에 넣는 쉐이더, 스크립트, 나무 그림자 모양 |
| Specs/ | [정립본](Specs/51_파이프라인_정립.md), [처음 설계서](Specs/50_자동화_파이프라인_설계.md) |

## 필요한 것
Windows + Git Bash, Python(OpenCV, numpy), Blender 5.3, Unity 6000.7 + URP 17.7, Unity CLI와 `com.unity.pipeline` 패키지. 이 레포에 없는 것은 텍스처 PNG 11개(`Export/Textures/`), 맵 02의 씬·모델·재질, 데니아 모델입니다. `bash Pipeline/doctor.sh` 가 빠진 것을 알려 줍니다.
