# Open Data Dashboard (가칭)

> 사이트가 GitHub Pages에 배포되어 있습니다: https://jesuisj.github.io/opendata-dashboard/ (2026-12-18 첫 배포). 날씨·대기질은 Open-Meteo 실데이터, 공유 자전거는 Vélib' GBFS 현재 시점 스냅샷(실데이터)이고, 교통 장애는 DEMO(샘플)입니다. 로컬 `--demo` 빌드는 모든 데이터가 DEMO입니다.

매일 예약 실행(GitHub Actions)으로 공공 데이터를 모아, 그래프가 있는 정적 웹사이트(GitHub Pages)로 자동 게시하는 프로젝트입니다. 웹사이트 UI는 영어, 프랑스어, 한국어를 지원합니다.

이 프로젝트는 Claude 모델별 역할 분담(`architect` / `builder` / `clerk`)과 토큰 절약 방법을 공부하는 것도 목표로 합니다.

## 상태

| 기능 | 상태 |
|---|---|
| 날씨·대기질 실데이터 수집 (Open-Meteo) | 구현됨 (`scripts/build_site.sh`로 `_site/` 빌드, Actions 예약·수동 실행은 `pages.yml`) |
| 데이터 계산, 요약 | 구현됨 (날씨·대기질·자전거는 실데이터, 교통 장애는 DEMO) |
| 교통 장애 (파리, IDFM) | 구현됨 (DEMO 확정, [017 결정 기록](docs/decisions/017-transport-demo-final.md)). 실데이터 연동 계획 없음 |
| 공유 자전거 (파리, Vélib') | 구현됨 (실데이터, 현재 시점 스냅샷). 일별 요약 이력을 `data` 브랜치에 쌓기 시작 (016). 이력 그래프(최근 30일) 구현됨 |
| 이동량 (파리, 복합 교통수단 계수) | 구현됨. 수단별 일일 통행량 30일 추이와 수단별 비율 ([018](docs/decisions/018-mobility-tab.md)). 데이터가 없는 날은 빈칸으로 표시 |
| 그래프 웹사이트 (EN/FR/KO) | 구현됨 (GitHub Pages 게시, 교통 장애 탭만 DEMO) |
| 오래된 데이터 경고 | 구현됨. 데이터가 36시간 넘게 갱신되지 않으면 헤더 갱신 시각 옆에 경고 표시 |
| 접근성: 차트 "표로 보기" | 구현됨. 차트마다 접힌 표와 스크린리더용 요약(제목, 기간) |
| 테스트·린트·포맷 검사 (PR마다 CI 실행) | 구현됨 (`.github/workflows/ci.yml`) |
| 매일 예약 실행 (05:17, 11:23 UTC) | 구현됨 (`pages.yml`). 두 번째 실행은 첫 실행이 실패한 날을 대비 ([015](docs/decisions/015-second-daily-run.md)). 첫 예약 실행(2026-12-19 05:17 UTC 예정) 로그는 아직 확인 전. main 병합만으로는 사이트가 다시 배포되지 않음 (다음 예약 실행 또는 수동 실행 때 반영) |
| GitHub Pages 배포 | 구현됨. 2026-12-18 수동 실행으로 첫 배포 성공 (빌드·deploy 모두 성공) |

## 로컬에서 보기

Python 3로 실행합니다. 실행하면 `site/data/demo/dashboard.json`이 다시 만들어집니다. `site/data/dashboard.json`이 없으면 화면은 이 DEMO 파일을 읽고 DEMO로 표시합니다.

```
PYTHONPATH=src python -m dashboard.pipeline --demo --out site
cd site && python -m http.server 8000
```

브라우저에서 `http://localhost:8000`을 엽니다.

실데이터 빌드(인터넷 필요, Open-Meteo 10회 + Vélib' 2회 호출): `sh scripts/build_site.sh` 후 `cd _site && python -m http.server 8000`. 교통 장애는 여전히 DEMO입니다.

테스트와 린트:

```
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

## 문서

- [구현 설계](docs/design/implementation-design.md)
- [UI 설계](docs/design/ui-design.md)
- [결정 기록](docs/decisions/)
- [프로젝트 개요](context/project-overview.md)
- [로드맵](context/roadmap.md)
- [초기 기획서 (보관)](docs/archive/INITIAL_PLAN.md)
- [모델 학습 로그](docs/learning-log/MODEL_LOG.md)
- [작업 방식](context/work-style.md)
- [AI 작업 지침](CLAUDE.md)

## 데이터 출처와 라이선스

- **날씨·대기질 (실데이터, `scripts/build_site.sh` 빌드):** Open-Meteo, [CC BY 4.0](https://open-meteo.com/en/licence). 무료 API 약관 (비상업 용도, 무료 티어): [이용 약관](https://open-meteo.com/en/terms). 대기질은 Copernicus CAMS (ENSEMBLE) 데이터를 포함합니다. 원본 값을 일별 값으로 가공함. 값은 관측소 측정값이 아니라 모델 값입니다: 날씨는 Open-Meteo의 과거 예보 보관값(`past_days`), 대기질은 CAMS 예보 자료입니다 ([조사 기록](docs/research/2026-12-18-open-meteo-model-data.md)).
- **`--demo` 로컬 빌드:** 날씨·대기질 값도 이 사이트가 만든 샘플(DEMO)입니다. Open-Meteo 데이터가 아닙니다.
- **교통 장애 (DEMO):** 이 사이트가 만든 샘플이며 IDFM 데이터가 아닙니다. 실데이터 연동은 하지 않습니다 (IDFM PRIM 가입 불가, [017 결정 기록](docs/decisions/017-transport-demo-final.md)).
- **공유 자전거 (실데이터 스냅샷):** Vélib' Métropole 공개 GBFS 피드(`velib-metropole-opendata.smovengo.cloud`, station_information + station_status). 데이터 출처 표기: "Données Vélib' Métropole / Ville de Paris, ODbL". 라이선스: [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/) (데이터셋 "Vélib' - Vélos et bornes - Disponibilité temps réel", data.gouv.fr 확인, 2026-12-18). ODbL은 출처 표기를 요구합니다. 사이트는 집계값(합계·비율·상위 10개 대여소 수)만 게시하며 정류소 데이터베이스 전체는 게시하지 않습니다. 화면은 빌드 시점의 현재 값을 보여줍니다. 하루 1줄의 전체 요약(대여소별 값 없음)은 `data` 브랜치 `velib/YYYY-MM.jsonl`에 쌓습니다 ([016 결정 기록](docs/decisions/016-bikes-history-branch.md)). 사용 중단·오래된 정류소는 제외합니다 ([010 결정 기록](docs/decisions/010-bikes-snapshot.md)).
- **공유 자전거 수치의 라이선스:** 사이트가 게시하는 자전거 수치(`data/dashboard.json`의 `bikes`·`bikes_history` 부분, `data` 브랜치의 이력 파일, 화면의 자전거 값)는 원본과 같은 [ODbL](https://opendatacommons.org/licenses/odbl/)로 제공합니다. 출처: "Données Vélib' Métropole / Ville de Paris, ODbL".
- **이동량 (실데이터):** Ville de Paris 오픈데이터 "Comptage multimodal - Comptages" (데이터셋 id `comptage-multimodal-comptages`, opendata.paris.fr). 라이선스: [ODbL](https://opendatacommons.org/licenses/odbl/). 데이터 출처 표기: "Comptage multimodal – Ville de Paris, ODbL". 사이트는 수단 7종의 **일별 합계만** 게시하고 계수 지점별 원본 행은 게시하지 않습니다. 직전 7일 중앙값의 50% 미만인 날(불완전 집계)과 데이터가 없는 날은 0으로 두지 않고 `null`(화면에서는 빈칸)로 두며, 화면에 그 날짜를 안내합니다. 이 수치도 원본과 같은 ODbL로 제공합니다.
- **`--demo` 로컬 빌드의 자전거:** 이 사이트가 만든 샘플이며 Vélib' 데이터가 아닙니다.
- **차트 라이브러리:** Chart.js 4.6.3, MIT License (`site/vendor/`에 사본과 `LICENSE` 포함).
- 데이터 출처 결정: [001 결정 기록](docs/decisions/001-data-source.md), DEMO 표시: [004](docs/decisions/004-demo-sources.md), [005](docs/decisions/005-demo-display.md).
- 코드 라이선스: MIT (루트의 [LICENSE](LICENSE) 참고, 결정 기록 [013](docs/decisions/013-code-license-mit.md)). 데이터 라이선스는 위 각 항목을 따릅니다.
