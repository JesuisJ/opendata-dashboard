# 로드맵 7단계 최종 리뷰

main `ac95b08` 기준 전체 리뷰 결과 (architect, 읽기 전용, 2026-12-18). 치명적인 정확성 버그나 보안 문제는 없고, 남은 위험은 주로 운영 쪽이다.

## 이미 확인된 것 (같은 날 메인 세션)

- `ruff check`, `ruff format --check`, `pytest` 147개 통과, 실데이터 빌드 성공, 화면 18조합(EN/FR/KO × 3탭 × 1280/390) 콘솔 오류·가로 넘침 없음, 배포 사이트 = main, 비밀정보 검사 CLEAN, main 브랜치 보호 켜짐.

## 문제없음으로 확인

- 날짜 창: 05:17 UTC는 파리 06:17, 서울 14:17이라 어제가 완결된 날이다. `now`를 요청 전에 정해 자정 경계에서도 창이 어긋나지 않는다.
- 대기질 일별 값의 18시간 기준은 서머타임 날(23·25시간)에도 동작한다.
- `http.py`: 잘린 응답은 재시도하고, 깨진 JSON은 바로 실패(종료 코드 1)한다.
- `build_site.sh`: 실패하면 `_site/`가 남지 않는다.
- 배포 권한 최소화(최상위 `contents: read`, deploy job에만 `pages`·`id-token`), 액션 SHA 고정.
- DEMO 표시: `demo !== false`면 DEMO. 배지·워터마크·배너 모두 있고, 배너를 닫아도 배지·워터마크는 남는다.
- i18n 3개 언어 키 일치, JS·HTML에 하드코딩된 문장 없음. 30줄 넘는 함수 없음.

## 발견 사항

| # | 심각도 | 위치 | 내용 | 제안 | 처리 |
|---|---|---|---|---|---|
| 1 | 중간 | `.github/workflows/pages.yml` | 매일 배포가 버전 고정 없는 `pip install pytest ruff` 후 `ruff check`를 돈다. ruff 새 버전이 규칙을 추가하면 코드 변경 없이 예약 빌드가 실패한다 | 두 워크플로에서 버전 고정 (또는 pages.yml에서 lint 제거) | 완료 (#29, 버전 고정 `requirements-dev.txt`) |
| 2 | 중간 | `site/js/ui.js` `renderUpdatedAt` | 빌드가 계속 실패해도 화면에 "오래된 데이터" 표시가 없다 | `generated_at`이 36시간 넘으면 경고 줄 (번역 키 1개) | 완료 (#31, 36시간 경고) |
| 3 | 중간 | `pipeline.py`, `fetch/http.py` | 요청 12개 중 1개만 최종 실패해도 그날 갱신 전체가 없다 (설계 의도대로 동작) | 다른 시각 cron 추가, 또는 자전거 실패 시 그 섹션만 빼고 배포 | 완료 (#30, 11:23 UTC cron 추가, 015 결정) |
| 4 | 낮음 | `transform/bikes.py`, `site/js/charts_bikes.js` | 자전거 0대·빈 거치대 0인 대여소가 "자전거 없음"과 "빈 거치대 없음"에 동시에 들어가 "일부 있음" 막대가 줄어든다 | full을 `docks == 0 and bikes > 0`으로, 또는 규칙 문서화 | 완료 (#34, `partial_stations`) |
| 5 | 낮음 | `transform/velib.py` | 오래됨 판정이 피드 시각 기준이라 피드 전체가 멈추면 옛 값이 "current"로 게시된다 (`as_of`는 표시됨) | 현재 시각 대비 피드 시각이 너무 오래되면 실패 또는 표시 | 완료 (#34, 24시간 초과 시 실행 실패) |
| 6 | 낮음 | `site/i18n/*.json` `bikes.excluded_note` | 제외 사유를 3가지만 적지만 실제로는 정보 없음·용량 0·수 읽기 실패도 포함 | 3개 언어에 "또는 데이터 불완전" 추가 | 완료 (#34) |
| 7 | 낮음 | `transform/summary.py`, `site/js/charts_weather.js` | `eaqi_band`·`count_bands`는 파이프라인에서 안 쓰이고 같은 규칙이 JS에 따로 있다. JS 주석 "Unconfirmed"는 설계의 [확인됨]과 다르다 | Python 쪽 정리 또는 "참조 구현" 명시, JS 주석 수정 | 완료 (#34, 참조 구현 주석) |
| 8 | 낮음 | `context/roadmap.md` | 브랜치 보호·Vélib' 키·7단계 비고가 낡음 | 갱신 | 완료 (#28) |
| 9 | 낮음 | `CLAUDE.md` | "언어와 프레임워크는 미정", 빌드 명령 미기재 | 002 결정과 `build_site.sh`·`--demo` 명령 반영 | 완료 (#32) |
| 10 | 낮음 | `docs/design/implementation-design.md` | 상태 줄 "코드는 아직 없다", §3-4 bikes DEMO, §6-3 footer가 현재와 다름 | 갱신 | 완료 (#28) |
| 11 | 낮음 | `pipeline.py` docstring | "Nothing is written unless every step succeeds"인데 `build/raw/` 원본은 먼저 저장된다 (게시 안 됨) | 문구를 dashboard.json 기준으로 | 완료 (#34) |
| 12 | 낮음 [추정] | `README.md` | DEMO 설명의 "실제 측정값이 아닙니다"가 실데이터는 관측 측정값이라는 뜻으로 읽힌다. Open-Meteo·CAMS 값은 모델 기반으로 알고 있으나 공식 문서로 재확인하지 않음 | 확인 후 "모델 기반 값" 등으로 표현 수정 | 완료 (#33, 공식 문서로 모델 값 확인) |

## PO 결정 필요

- [처리 완료 2026-12-18] (a) 1번: 버전 고정으로 진행 (#29). (b) 3번: cron 추가로 진행 (#30). (c) 2번: 경고 표시 추가 (#31). 낮음 등급 4~12번도 모두 처리됐다 (위 표).
