# 자료조사 기록: 데이터 소스, 모델, GitHub 제한 (2026-12-17)

> 조사만 한 기록이다. 구현, 데모, 공개 전환은 아직 하지 않았다.
> 확인 수준은 항목마다 표시한다. "공식 확인"은 공식 페이지를 직접 읽은 것이고, "검색 확인"은 검색 결과 요약에 의존한 것이다.

## 1. 데이터 소스

### 1-1. Open-Meteo (1차 채택)

| 항목 | 내용 | 확인 |
|---|---|---|
| API 키 | 무료 티어는 키 없이 호출 가능 | 공식 확인 (실제 호출 성공) |
| 사용 조건 | 무료 API는 비상업 용도만. 상업용은 유료 구독 필요 | 공식 확인 ([약관](https://open-meteo.com/en/terms)) |
| 호출 한도 | 분당 600회, 시간당 5,000회, 일 10,000회, 월 300,000회 | 공식 확인 (약관, [가격 페이지](https://open-meteo.com/en/pricing)) |
| 한도 기준 | IP와 앱 단위 | 공식 확인 |
| 라이선스 | CC BY 4.0. 출처 표기, 라이선스 링크, 수정 여부 표시 필요. 데이터를 표시하는 위치 근처에 링크 필요 | 공식 확인 ([라이선스](https://open-meteo.com/en/licence)) |
| 대기질 | `european_aqi`, `european_aqi_pm2_5`, `pm2_5` 변수 확인. 데이터는 Copernicus CAMS 기반이라 CAMS 출처 표기 필요 | 공식 확인 ([AQ 문서](https://open-meteo.com/en/docs/air-quality-api)) |
| 상업용 가격 | 월 호출량 기준. Standard 100만 회, Professional 500만 회. 가격표는 없음 | 공식 확인 |
| GitHub Actions 공유 IP 한도 | 제한에 걸릴 수 있다는 것은 추론 | 미확인 (구현 때 테스트) |

결론: 개인 포트폴리오, 학습 목적, 무료 티어만 쓰는 조건에서 사용 가능하다.

### 1-2. IDFM 교통 장애 (PRIM) (보류)

| 항목 | 내용 | 확인 |
|---|---|---|
| API 키 | 필요. PRIM 무료 계정 후 개인 메뉴에서 토큰 발급 | 검색 확인 (PRIM 페이지 요약). 공식 원문은 Cloudflare 차단으로 열지 못함 |
| 쿼터 | 새 계정 API당 하루 1,000회 (제3자 설명). Global Query API 토큰 정책은 검색 결과에 있음 | 검색 확인. 공식 쿼터 페이지로 재확인 필요 |
| 라이선스 | API는 Mobility License, 정적 데이터는 Open License (출처 표기 필수) | 검색 확인 |

결론: 키가 필요하므로 나중에 진행한다.

### 1-3. Vélib' 자전거 현황 (보류)

| 항목 | 내용 | 확인 |
|---|---|---|
| 형식 | GBFS 표준. PRIM의 `/station_status/`, `/station_information/` 엔드포인트 존재 | 검색 확인 |
| API 키 | 불명확. PRIM 경유 시 계정 필요 가능성. 제3자 설명은 키 없이 열린다고 함 | 미확인 (PRIM 페이지와 피드가 Cloudflare 차단) |
| 라이선스 | Licence Ouverte (PRIM 페이지 기준) | 검색 확인 |
| 갱신 주기 | 1분 (data.gouv 설명 기준) | 검색 확인 |

결론: 키 필요 여부가 미확정이다. PO가 PRIM 페이지를 직접 확인하면 된다.

## 2. 모델 정보 (6절)

공식 Models Overview와 Pricing 페이지 기준. 가격과 모델 목록은 시점에 따라 바뀌므로 구현 전 다시 확인한다.

| 모델 | Model ID | 입력 / 출력 ($/MTok) | 기본 effort | 컨텍스트 / 최대 출력 |
|---|---|---|---|---|
| Claude Opus 5.5 | `claude-opus-5-5` | 4 / 20 | medium | 1M / 128K |
| Claude Sonnet 5.5 | `claude-sonnet-5-5` | 2 / 10 | high | 1M / 128K |
| Claude Haiku 5.5 | `claude-haiku-5-5` | 0.10 / 0.50 (10만 토큰 초과 시 0.50 / 2.50) | medium | 1M / 128K |
| Claude Fable 5.2 | `claude-fable-5-2` | 8 / 40 | high | 1M / 128K |

확인 출처: [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview), [Pricing](https://platform.claude.com/docs/en/about-claude/pricing).

## 3. GitHub 제한 (4절)

| 항목 | 내용 | 확인 |
|---|---|---|
| 예약 실행 자동 중지 | "In a public repository, scheduled workflows are automatically disabled when no repository activity has occurred in 60 days." 포크된 공개 저장소는 예약 실행이 기본 비활성 | 공식 확인 ([Disable and enable workflows](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)) |
| 방지 방법 | 공식 문서에는 예약 실행을 유지하는 옵션이 없음. 수동 재활성화, REST API로 재활성화, 저장소 활동 발생이 방법 | 공식 확인 (같은 문서) |
| Pages 한도 | 소스 저장소 1GB 권장, 사이트 1GB 이하, 월 대역폭 100GB (soft limit), 빌드 시간당 10회 (soft limit, 커스텀 Actions 워크플로로 배포하면 미적용), 배포 타임아웃 10분 | 공식 확인 ([Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)) |
| Pages 플랜 (무료) | 공개 저장소에서만 Pages 사용 가능 (GitHub Free) | 공식 확인 ([About GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages)) |
| 비공개 저장소 Pages | GitHub Pro, Team, Enterprise Cloud, Enterprise Server의 공개·비공개 저장소에서 사용 가능. 무료 개인 계정은 공개 저장소만 가능. 단 "비공개 사이트"(읽기 권한자만 접근)는 조직 계정과 Enterprise Cloud가 필요 | 공식 확인 ([About GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages), [GitHub's plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)) |

이 프로젝트 영향: 저장소를 비공개로 두면 Pages 배포는 Pro 이상 개인 계정이 필요하다. 무료로 계속하려면 공개 전환이 필요하다. 공개 전환은 PO 결정 사항이다.

## 4. 미확인 항목 (구현 전 해결)

1. Vélib' API 키 필요 여부 (PO가 PRIM 페이지에서 직접 확인)
2. IDFM 쿼터 공식 수치 (PRIM 쿼터 페이지)
3. Open-Meteo가 GitHub Actions 공유 IP에서 제한에 걸리는지 (구현 단계에서 테스트)

## 5. 관련 기록

- 1차 데이터 소스 결정: [docs/decisions/001-data-source.md](../decisions/001-data-source.md)
- 데이터 후보 비교: [context/data-sources.md](../../context/data-sources.md)
- 로드맵 메모: [context/roadmap.md](../../context/roadmap.md)
