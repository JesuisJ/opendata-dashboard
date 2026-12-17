# 기술 스택 비교안

> 상태: **A안으로 결정 (2026-12-17).** `docs/decisions/002-stack.md`
> 전제: Open-Meteo 일 1회 수집(`docs/decisions/001-data-source.md`), GitHub Actions 예약 실행, GitHub Pages 정적 사이트, UI EN/FR/KO.

## 공통 흐름

```
Actions(매일) → fetch(Open-Meteo) → transform(계산·요약) → JSON 저장 → 정적 사이트가 JSON을 읽어 그래프 표시 → Pages 배포
```

## 비교

| 항목 | A. Python 수집 + 정적 HTML/JS | B. TypeScript 전체 (Node + Vite) | C. Python 전체 (HTML 생성 + 이미지 그래프) |
|---|---|---|---|
| 수집·계산 | Python | TypeScript (Node) | Python |
| 화면 | HTML + 순수 JS + 차트 라이브러리 | Vite + TypeScript + 차트 라이브러리 | 템플릿으로 HTML 생성, 그래프는 SVG 이미지 |
| 빌드 단계 | 없음 (파일 그대로 배포) | 있음 (`vite build`) | 생성 스크립트 1개 |
| 그래프 | 인터랙티브 (hover, 확대) | 인터랙티브 | 정적 이미지 (hover 없음) |
| 다국어 | `i18n/en.json` 등 3개, JS가 전환 | 같음 | 언어별 HTML 3벌 생성 |
| 테스트 | pytest (수집·계산), 화면은 최소 | vitest 하나로 전체 | pytest 하나로 전체 |
| 언어 수 | 2개 (Python, JS) | 1개 | 1개 |
| 의존성 관리 | pip 소량 + 화면 쪽 거의 없음 | npm (패키지 많음) | pip 소량 |
| 함수 1개 = 기능 1개 | 쉬움 (fetch/transform/render 파일 분리 자연스러움) | 쉬움 | 쉬움, 다만 HTML 생성 코드가 커지기 쉬움 |
| 확장 (IDFM, Vélib' 추가) | 수집 모듈 추가만 | 같음 | 같음 |
| 단점 | 언어 2개를 오감 | 빌드 설정과 패키지 관리 부담, 데이터 처리 코드가 Python보다 김 | 그래프 인터랙션 없음, 대시보드 느낌이 약함 |

## 에이전트 분담 관점

| 작업 | A | B | C |
|---|---|---|---|
| 수집·계산 구현 (builder) | 짧고 테스트하기 쉬움 | 보통 | 짧고 테스트하기 쉬움 |
| 화면 (builder + architect 디자인) | 빌드 없음, 오류 지점 적음 | 빌드 오류가 CI 실패 원인이 되기 쉬움 | 단순하지만 디자인 폭이 좁음 |
| 번역 (clerk) | JSON 3개만 편집 | 같음 | 템플릿 문자열 관리 |
| CI 오류 가능성 | 낮음 | 중간 | 낮음 |

## 추천: A

- 데이터 처리는 Python이 짧고 읽기 쉽다. 테스트(pytest)도 단순하다.
- 화면은 빌드 단계가 없어서 Pages 배포와 CI가 단순하다. 망가질 곳이 적으면 토큰도 덜 쓴다.
- 수집 → JSON → 화면의 경계가 분명해서 "파일 1개 = 역할 1개" 규칙을 지키기 쉽다.
- 대시보드답게 인터랙티브 그래프를 쓸 수 있다 (C의 약점).
- B는 언어가 하나라는 장점이 있지만, 이 규모에서는 빌드·패키지 부담이 더 크다.

## A를 고르면 정할 것 (architect가 구현 설계에서 결정, PO 확인 불필요)

- 차트 라이브러리 (예: Chart.js, Apache ECharts). 라이선스와 번들 크기를 확인해서 고른다.
- Python 버전, 린터/포매터 (예: ruff), HTTP 클라이언트.
- JSON 저장 위치와 이력 보관 방식 (매일 덮어쓰기 vs 날짜별 누적).

## 확인 필요

- 라이브러리 버전과 라이선스는 구현 직전에 공식 자료로 확인한다. 이 문서에는 적지 않았다.
