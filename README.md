# 여의도 맵 생성 파이프라인

도면 한 장에서 Unity 탑뷰 맵(3×3칸, 360m)까지 만드는 반자동 파이프라인입니다. 만들기와 검사에 각각 약 1분 걸립니다.

```
bash Pipeline/make_map.sh 4-6,4-6     # 추출 → 배치 → Blender → Unity 조립 → 화면
bash Pipeline/check_map.sh 4-6,4-6    # 검사 12항목, 합격/불합격 판정
```

- [정립본](Specs/51_파이프라인_정립.md): 단계, 합격 기준, 비침 쉐이더, 개선점
- [처음 설계서](Specs/50_자동화_파이프라인_설계.md): 단점 검토와 배경

| 폴더 | 내용 |
|---|---|
| Pipeline/ | 단계별 스크립트와 설정(`map.json` 축척·층수, `fixes.json` 도면 보정) |
| Scripts/, Export/ | 건물 부품을 만드는 Blender 코드와 배치 데이터 |
| Unity/ | `Assets/Modeler/YeouidoMap/` 에 넣는 쉐이더, 스크립트, 나무 그림자 모양 |

## 필요한 것
Python(OpenCV, numpy), Blender 5.3, Unity 6000.7 + URP 17.7, Unity CLI와 `com.unity.pipeline` 패키지, Git Bash.

## 이 저장소에 없는 것
- 입력 도면: `Inputs/4_plan.png` 자리에 직접 넣어야 합니다.
- 텍스처: Blender 단계는 `Export/Textures/` 에 다음 PNG가 있어야 돌아갑니다. `YM_2B_Ground`, `YM_2C_Glass`, `YM_2C_Kit`, `YM_C_Glass`, `YM_C_Kit`, `YM_Plaza_V2`, `YM_Road_V2`, `YM_Tactile_V2`, `YM_TrimA`, `YM_TrimB`, `YM_Walk_V2`
- 맵 02의 씬·모델·재질·텍스처와 데니아 모델: Unity 조립 단계가 이것들을 가져다 쓰므로, 저장소만으로는 완성된 맵이 나오지 않습니다.
- 작업 폴더 경로가 `C:/Users/user/Documents/YeouidoMap_Work` 로 코드에 적혀 있습니다. 다른 PC에서는 바꿔야 합니다.
