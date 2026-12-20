# 코드 규칙

## 구조

- 함수 1개 = 기능 1개. 함수는 30줄 이내를 목표로 한다.
- 30줄을 넘거나 "그리고"로 설명되는 함수는 나눈다.
- 파일도 역할 하나. 수집(fetch), 계산(transform), 화면(render)을 다른 파일에 둔다.
- 예외: `scripts/secret-scan.sh` 같은 보안 셸 스크립트는 이 규칙의 대상이 아니다.

## 이름

- 코드, 변수명, 파일명은 영어.
- 함수 이름은 하는 일을 동사로 (`fetch_stations`, `count_incidents`).

## 테스트

- 새 기능에는 테스트를 함께 쓴다.
- 테스트는 실제로 실행하고 결과를 그대로 보고한다.
- JS 테스트: `tests/js/*.test.mjs`(node:test 단위), `tests/ui/smoke.mjs`(Playwright 화면 스모크).
- 테스트를 약하게 바꾸거나 지워서 통과시키지 않는다.

## 화면

- UI 문자열은 EN/FR/KO 번역 파일로 분리한다. 코드에 직접 쓰지 않는다.
- 데모 데이터는 화면에 항상 DEMO로 표시한다.

## 도구 (002 결정)

- 수집·계산: Python 3.12, 런타임 의존성 없음. 린트·포맷: `ruff check .`, `ruff format --check .`. 테스트: `pytest`.
- 화면: HTML + 순수 JS(ES 모듈) + Chart.js (`site/vendor/`). 빌드 단계 없음.
