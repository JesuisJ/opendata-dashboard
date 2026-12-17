# 구현 설계 (로드맵 3~6단계)

> 한 줄 요약: Open-Meteo 날씨·대기질을 도시별로 하루 1회 받아(fetch) 일별 값과 요약으로 계산하고(transform) 화면용 JSON 1개로 만든 뒤(render), 빌드 없는 정적 페이지가 Chart.js로 그린다.

- 상태: 초안 (architect, 2026-12-17). 구현 전 설계. 코드는 아직 없다.
- 전제: `docs/decisions/001-data-source.md`, `docs/decisions/002-stack.md`
- 표기: **[미확인]** = 공식 자료나 실제 호출로 아직 확인하지 않은 것. 구현 작업에서 확인하고 이 문서를 고친다.

## 1. 디렉터리/파일 구조

```
pyproject.toml                 # Python 버전, 의존성(dev: pytest, ruff), ruff/pytest 설정
config/cities.json             # 도시 목록 (데이터 파일, 코드 아님)
src/dashboard/
  config.py                    # 도시 목록 읽기
  fetch/http.py                # HTTP GET + 재시도 (Open-Meteo를 모름)
  fetch/open_meteo.py          # Open-Meteo 요청 파라미터와 호출
  fetch/raw_store.py           # 원본 응답 저장/읽기
  transform/validate.py        # 원본 응답 구조 검사
  transform/daily.py           # 원본 → 일별 행
  transform/window.py          # 완료된 날짜만 남기기
  transform/summary.py         # 평균, 최대, EAQI 등급 집계
  render/view.py               # 화면용 JSON 구조 만들기
  render/write_json.py         # JSON 파일 쓰기 (원자적)
  demo.py                      # DEMO 데이터 생성
  pipeline.py                  # 순서 연결만 (CLI 진입점)
tests/
  conftest.py                  # 네트워크 차단 fixture (autouse)
  fixtures/open_meteo/         # 녹화한 원본 응답 (도시별)
  test_*.py                    # 모듈당 테스트 파일 1개
site/                          # Pages에 그대로 올라가는 폴더
  index.html
  css/style.css
  js/i18n.js                   # 언어 선택과 문자열 적용
  js/data.js                   # dashboard.json 읽기
  js/charts.js                 # Chart.js 차트 생성
  js/ui.js                     # DEMO 배너, 요약 카드, 도시 선택, 출처
  js/main.js                   # 순서 연결만
  i18n/en.json fr.json ko.json
  vendor/chart.umd.min.js      # Chart.js 고정 버전 사본 + LICENSE
  data/demo/dashboard.json     # 커밋되는 DEMO 데이터 (demo: true)
.github/workflows/ci.yml       # PR: ruff + pytest
.github/workflows/pages.yml    # 예약 실행: 수집 → 빌드 → (공개 후) 배포
```

- 002의 `i18n/`은 Pages가 바로 서빙하도록 `site/i18n/`에 둔다 (위치만 구체화).
- 수집/계산/화면이 서로 import하는 방향: `pipeline` → `fetch`, `transform`, `render`. `transform`은 `fetch`를 import하지 않는다 (dict만 받음).
- 실제 수집 결과(`_site/`, `build/`)는 커밋하지 않는다. `.gitignore`에 추가한다.

## 2. 함수 목록과 시그니처

모든 함수 30줄 이내. 부수효과(네트워크, 파일, 시간)는 인자로 주입해서 테스트에서 바꾼다.

| 파일 | 함수 | 하는 일 |
|---|---|---|
| config.py | `load_cities(path: Path) -> list[dict]` | cities.json 읽고 필수 키(id, lat, lon, timezone) 검사 |
| fetch/http.py | `parse_retry_after(value: str \| None) -> float \| None` | `Retry-After` 초 값 해석 (숫자 아니면 None) |
| | `compute_wait(attempt: int, retry_after: float \| None) -> float` | 대기 시간: Retry-After 우선, 없으면 2·4·8초, 상한 60초 |
| | `request_once(url: str, opener) -> tuple[int, dict, bytes]` | 요청 1회, 상태·헤더·본문 반환 |
| | `get_json(url: str, *, opener=urlopen, sleep=time.sleep, max_attempts=3) -> dict` | 429/5xx/네트워크 오류 시 재시도, 그 외 4xx는 바로 실패 |
| fetch/open_meteo.py | `build_weather_url(city: dict, past_days: int) -> str` | 날씨 요청 URL |
| | `build_air_url(city: dict, past_days: int) -> str` | 대기질 요청 URL |
| | `fetch_city(city: dict, get_json, past_days: int) -> dict` | 도시 1곳의 날씨·대기질 원본 2개 반환 |
| fetch/raw_store.py | `wrap_raw(source: str, city_id: str, url: str, payload: dict, fetched_at: str) -> dict` | 원본에 메타 붙이기 |
| | `save_raw(path: Path, record: dict) -> None` | 원본 저장 |
| | `load_raw(path: Path) -> dict` | 원본 읽기 (로컬 캐시, 테스트) |
| transform/validate.py | `validate_weather(payload: dict) -> None` | `daily.time`과 각 변수 길이 일치 검사, 실패 시 ValueError |
| | `validate_air(payload: dict) -> None` | `hourly.time`과 각 변수 길이 일치 검사 |
| transform/daily.py | `weather_daily_rows(payload: dict) -> list[dict]` | 날씨 daily 배열 → 날짜별 행 |
| | `group_by_date(times: list[str], values: list) -> dict[str, list]` | 시간별 값을 현지 날짜(`time[:10]`)로 묶기 |
| | `air_daily_rows(payload: dict) -> list[dict]` | PM2.5 일평균, EAQI 일최대 |
| | `merge_rows(weather: list[dict], air: list[dict]) -> list[dict]` | 날짜 기준 합치기, 없는 값은 None |
| transform/window.py | `local_today(timezone: str, now_utc: datetime) -> date` | 도시 현지 날짜 |
| | `keep_complete_days(rows: list[dict], today: date, days: int) -> list[dict]` | 오늘(미완료) 제외, 최근 N일만 |
| transform/summary.py | `mean_or_none(values: list) -> float \| None` | None 제외 평균, 값 없으면 None |
| | `max_or_none(values: list) -> float \| None` | None 제외 최대 |
| | `eaqi_band(value: float \| None) -> str \| None` | EAQI 값 → 등급 키 |
| | `count_bands(values: list) -> dict[str, int]` | 등급별 일수 |
| | `summarize_city(rows: list[dict]) -> dict` | 위 함수로 도시 요약 |
| render/view.py | `build_city_view(city: dict, rows: list[dict], summary: dict) -> dict` | 도시 1곳 화면용 구조 |
| | `build_dashboard(cities: list[dict], generated_at: str, demo: bool) -> dict` | 최상위 구조 + 메타 |
| render/write_json.py | `write_json(path: Path, data: dict) -> None` | 임시 파일 쓰고 `os.replace` (반쯤 쓴 파일 방지) |
| demo.py | `make_demo_rows(city_id: str, today: date, days: int) -> list[dict]` | 고정 시드로 결정적 가짜 행 |
| | `build_demo_dashboard(cities: list[dict], today: date) -> dict` | `demo: true` 대시보드 |
| pipeline.py | `process_city(city, raw: dict, today: date, days: int) -> dict` | 검사 → 일별 → 기간 → 요약 → 도시 뷰 |
| | `run(cities_path, out_dir, get_json, now_utc, demo=False) -> Path` | 전체 순서 연결 |
| | `main(argv: list[str] \| None = None) -> int` | 인자 해석 (`--out`, `--demo`, `--use-cache`) |

JS (전부 함수 1개 = 기능 1개):

| 파일 | 함수 |
|---|---|
| i18n.js | `detectLanguage()` (`?lang=` → localStorage → `navigator.language` → `en`), `loadLocale(lang)`, `t(key)` (없는 키는 키 그대로 + `console.warn`), `applyTranslations(root)` (`data-i18n` 속성) |
| data.js | `loadDashboard(url)`, `pickCity(dashboard, cityId)` |
| charts.js | `buildTemperatureChart(canvas, city)`, `buildPm25Chart(canvas, city)`, `buildEaqiChart(canvas, city)`, `destroyCharts(charts)` |
| ui.js | `renderDemoBanner(dashboard)`, `renderSummaryCards(city)`, `renderCitySelector(dashboard, onChange)`, `renderLanguageSelector(onChange)`, `renderUpdatedAt(dashboard)`, `renderAttribution()` |
| main.js | `init()` |

## 3. JSON 데이터 스키마

### 3-1. 원본 (raw, `build/raw/<source>/<city_id>.json`, 커밋 안 함)

```json
{
  "source": "open-meteo-weather",
  "city_id": "paris",
  "url": "https://api.open-meteo.com/v1/forecast?...",
  "fetched_at": "2026-12-17T05:20:03Z",
  "payload": { "...Open-Meteo 응답 그대로..." }
}
```

- `source`는 `open-meteo-weather` 또는 `open-meteo-air-quality`. URL에는 키가 없다 (키를 쓰지 않음).

### 3-2. 가공 결과 (도시별 일별 행, 메모리 안에서만 사용)

```json
{ "date": "2026-12-16", "temp_max_c": 9.1, "temp_min_c": 3.4, "precip_mm": 0.2,
  "pm25_mean": 11.3, "eaqi_max": 38 }
```

- 값이 없으면 `null`. 0으로 채우지 않는다 (차트에서 빈칸으로 보인다).
- `pm25_mean`은 시간별 값 중 null이 아닌 값의 평균. 하루 중 유효 값이 18개 미만이면 `null` (임계값은 설계 가정, builder가 상수로 둔다).

### 3-3. 화면용 (`<out>/data/dashboard.json`, Pages에 게시)

```json
{
  "schema_version": 1,
  "demo": false,
  "generated_at": "2026-12-17T05:20:10Z",
  "window_days": 30,
  "sources": ["open-meteo-weather", "open-meteo-air-quality"],
  "cities": [
    {
      "id": "paris", "timezone": "Europe/Paris", "lat": 48.8566, "lon": 2.3522,
      "dates": ["2026-11-17", "...", "2026-12-16"],
      "series": { "temp_max_c": [], "temp_min_c": [], "precip_mm": [], "pm25_mean": [], "eaqi_max": [] },
      "summary": { "temp_max_c_mean": 8.2, "temp_min_c_mean": 2.9, "precip_mm_total": 41.5,
                   "pm25_mean": 10.8, "eaqi_band_days": { "good": 12, "fair": 14, "moderate": 4 },
                   "latest_date": "2026-12-16" }
    }
  ]
}
```

- `series`는 열 방향 배열 (Chart.js에 바로 넣기 쉬움). 모든 배열 길이 = `dates` 길이 (테스트로 보장).
- 도시 이름, 단위 설명, 등급 이름은 JSON에 넣지 않는다. 화면이 `city.<id>`, `eaqi.band.<key>` 키로 번역한다.
- **DEMO:** `demo`는 필수 필드. `true`면 화면이 모든 언어에서 상단 고정 배너와 차트 제목 옆에 `DEMO`를 표시한다. `demo` 필드가 없거나 boolean이 아니면 화면은 DEMO로 취급한다 (안전한 쪽 기본값).
- DEMO 데이터는 `site/data/demo/dashboard.json`에만 둔다. 실제 데이터 경로(`data/dashboard.json`)에 DEMO를 쓰지 않는다. 수집이 실패해도 DEMO로 대체하지 않는다 (실패 = 배포 안 함, 이전 사이트 유지).

## 4. Open-Meteo 호출 설계

- 엔드포인트: 날씨 `https://api.open-meteo.com/v1/forecast`, 대기질 `https://air-quality-api.open-meteo.com/v1/air-quality`. 키 없음 (001에서 실제 호출 확인).
- 날씨 파라미터: `latitude`, `longitude`, `timezone=<도시 timezone>`, `daily=temperature_2m_max,temperature_2m_min,precipitation_sum`, `past_days=31`, `forecast_days=1`.
- 대기질 파라미터: `latitude`, `longitude`, `timezone`, `hourly=pm2_5,european_aqi`, `past_days=31`, `forecast_days=1`.
- **이력 보관 방식:** 매번 `past_days`로 지난 31일을 다시 받아 덮어쓴다. 저장소에 날짜별 누적 커밋을 하지 않는다 (봇이 main에 커밋하지 않아도 됨, 저장소 용량 증가 없음). 31일 중 오늘(미완료)을 빼고 최근 30일을 쓴다.
  - [미확인] `past_days` 최대값(92로 알고 있음)과 대기질 API의 `past_days` 지원. fixture 녹화 작업에서 확인.
  - 30일보다 긴 이력(예: 1년 추이)이 필요해지면 별도 설계 (Historical API 또는 누적 저장). 지금 범위 밖.
- 도시 목록 (제안, PO 결정 필요): 파리, 리옹, 마르세유, 서울, 부산 (5곳). UI 3개 언어 사용자에 맞춤. 좌표는 각 도시 중심 근사값을 `config/cities.json`에 둔다.
  - [미확인] 서울·부산의 `european_aqi`/`pm2_5` 값 제공 여부 (CAMS 유럽 영역 밖). 녹화 작업에서 확인. 값이 전부 null이면 그 도시는 대기질 차트에 "데이터 없음"을 표시한다.
- 호출 수: 도시당 2회 × 5곳 = **하루 10회** (재시도 최대 3배 → 최악 30회). 무료 한도 일 10,000회 대비 매우 작다.
  - [미확인] Open-Meteo가 긴 기간·많은 변수 요청을 1회 이상으로 계산하는지. 계산되더라도 한도 대비 여유가 크다.
- 도시별 요청으로 한다 (여러 좌표 한 번 요청보다 응답 형태가 단순하고, fixture와 오류 위치가 도시 단위로 분명).
- 요청 사이 1초 대기 (`sleep` 주입). User-Agent는 `opendata-dashboard/0.1` (개인정보 없음).
- 재시도: 429·5xx·연결 오류만, 최대 3회. 대기 = `Retry-After`(초) 우선, 없으면 2·4·8초, 상한 60초. 그 외 4xx는 즉시 실패.
- 실패 정책: 한 요청이라도 최종 실패하면 실행 전체를 실패(종료 코드 1)로 끝낸다. 배포 단계로 가지 않아 이전 사이트가 그대로 남는다.
- 캐시: Actions 실행 간 캐시는 두지 않는다 (하루 10회라 불필요). 로컬 개발용으로만 `--use-cache`가 `build/raw/`에 파일이 있으면 네트워크 대신 읽는다.
- [미확인] GitHub Actions 공유 IP에서 429가 실제로 나는지 (roadmap 미확인 항목). 6단계 첫 수동 실행 로그로 확인.

## 5. 002에서 남긴 5개 결정

| 항목 | 결정 | 한 줄 이유 |
|---|---|---|
| 차트 라이브러리 | Chart.js (MIT), `site/vendor/`에 고정 버전 사본 | ECharts보다 작고 API가 단순하다. CDN 대신 사본이라 외부 의존과 버전 흔들림이 없다. 버전·라이선스는 구현 직전 공식 확인 |
| Python 버전 | 3.12 | 오래 검증된 안정 버전이고 `zoneinfo` 등 필요한 표준 기능이 모두 있다. Actions에서 `setup-python`으로 고정 |
| 린터 | ruff (lint + format) | 도구 하나로 린트와 포맷을 처리하고 빠르다 |
| HTTP 클라이언트 | 표준 라이브러리 `urllib.request` | 하루 10회 GET이라 추가 의존성이 필요 없다. 런타임 의존성 0개, dev만 pytest·ruff |
| JSON 저장 방식 | 매 실행 덮어쓰기, `past_days`로 30일 재수집, 결과는 Pages 아티팩트로만 게시 (커밋 안 함) | 봇 커밋이 없어 main 규칙과 충돌하지 않고 저장소가 커지지 않는다. 원자적 쓰기로 반쯤 쓴 파일 방지 |

## 6. 테스트 계획

- IMPORTANT: 테스트는 실제 API를 부르지 않는다. `tests/conftest.py`의 autouse fixture가 `urllib.request.urlopen`을 막아, 실수로 호출하면 테스트가 실패한다.
- fixture: `tests/fixtures/open_meteo/{weather,air}_{city}.json`. 실제 응답을 **한 번만** 녹화해 커밋한다 (개인정보 없음). 크기가 크면 날짜를 줄인 사본을 쓴다.
- 손으로 만든 작은 fixture도 쓴다: null 섞인 값, 길이 불일치, 빈 배열, 날짜 경계.

| 테스트 파일 | 확인할 것 |
|---|---|
| test_config.py | 필수 키 없으면 실패, 중복 id 실패 |
| test_http.py | 429 + `Retry-After: 5` 후 200 → 성공, 대기 5초 호출됨 / 5xx 3회 → 예외 / 404 → 재시도 없이 예외 / 상한 60초 / 잘못된 Retry-After |
| test_open_meteo.py | URL에 필요한 파라미터와 timezone 포함, 키 파라미터 없음 |
| test_validate.py | 길이 불일치·키 누락 → ValueError |
| test_daily.py | 시간별 → 일별 평균/최대, null 제외, 유효 값 부족 시 null, 날짜 합치기 |
| test_window.py | 현지 날짜 기준 오늘 제외 (UTC와 서울 날짜가 다른 시각 포함), 최근 30일 |
| test_summary.py | EAQI 경계값(20, 40, 60, 80, 100), 전부 null이면 None |
| test_view.py | 스키마 키, 배열 길이 일치, `demo` 필드 boolean |
| test_write_json.py | 쓰기 후 다시 읽어 같음, 임시 파일 남지 않음 |
| test_demo.py | `demo: true`, 같은 입력 → 같은 출력 |
| test_pipeline.py | 녹화 fixture + 가짜 `get_json`으로 끝까지 실행 → dashboard.json 생성, 한 요청 실패 시 종료 코드 1 |
| test_i18n.py | en/fr/ko 키 집합이 같다, 빈 값 없다, `index.html`의 `data-i18n` 키가 모두 en.json에 있다 |

- EAQI 등급 경계: good 0–20, fair 20–40, moderate 40–60, poor 60–80, very_poor 80–100, extremely_poor 100 초과. [미확인] Open-Meteo 문서 기준값과 경계 포함 방향. 구현 전 확인.
- JS는 자동 테스트를 두지 않는다 (빌드·npm 없음 유지). 대신 DEMO 데이터로 로컬 서버(`python -m http.server`)를 띄워 3개 언어 화면을 확인하고 스크린샷으로 보고한다.
- 실행 명령 (스택 확정 후 CLAUDE.md에 추가): `ruff check .`, `ruff format --check .`, `pytest`.

## 7. i18n 구조와 키 규칙, 출처 표기

- 파일: `site/i18n/en.json`, `fr.json`, `ko.json`. 평평한(flat) 객체, 키는 점으로 나눈 소문자 snake_case.
- 키 접두사: `app.*`(제목, 설명), `nav.*`(언어·도시 선택), `chart.<name>.*`(제목, 축), `summary.*`, `eaqi.band.<key>`, `city.<id>`, `demo.*`, `status.*`(로딩, 오류, 데이터 없음), `attribution.*`.
- 기준은 `en.json`. 새 키는 builder가 en에 추가하고, clerk가 fr/ko를 채운다. 키 집합 일치는 test_i18n.py가 검사한다.
- HTML 문자열은 `data-i18n="key"` 속성으로만 넣는다. JS 코드에 화면 문자열을 직접 쓰지 않는다.
- DEMO: `demo.badge` 값은 3개 언어 모두 `DEMO` 그대로, `demo.notice`는 "샘플 데이터입니다" 류 설명을 번역한다.
- 숫자·날짜 형식은 `Intl.NumberFormat`/`Intl.DateTimeFormat`에 현재 언어를 넘겨 처리한다 (번역 파일에 넣지 않음).
- 출처 표기 위치:
  1. 화면: 모든 페이지 하단 footer (`renderAttribution`). 문구: Open-Meteo(링크), CC BY 4.0(링크), 대기질 Copernicus CAMS, "일별 값으로 가공함"(수정 여부 표시).
  2. README "데이터 출처와 라이선스" 섹션 (001의 문구를 옮김). Chart.js 라이선스도 적는다.
  3. `site/vendor/` 안의 Chart.js LICENSE 파일.

## 8. GitHub Actions 예약 실행 + Pages 배포 흐름

```
ci.yml    (pull_request)        : ruff → pytest
pages.yml (schedule + 수동 실행) : ruff → pytest → 수집·빌드(_site/) → upload-pages-artifact → deploy-pages
```

- 예약 시각: 매일 05:17 UTC (정각 혼잡 회피, 파리 06:17 / 서울 14:17, 겨울 기준). `workflow_dispatch`로 수동 실행도 연다.
- 빌드: `site/`를 `_site/`로 복사하고 `python -m dashboard.pipeline --out _site`로 `_site/data/dashboard.json` 생성.
- 단계 분리:
  - **6a (비공개 상태):** pages.yml에서 배포 job을 빼고 빌드까지만. 결과를 일반 아티팩트로 올려 PO가 내려받아 확인. Actions 공유 IP 429 여부도 이때 확인.
  - **6b (공개 전환 후):** 배포 job 추가.
- **PO 승인 필요 지점:**
  1. workflow 토큰 권한: ci.yml은 `contents: read`만. pages.yml 배포 job은 `pages: write`, `id-token: write`가 필요하다 → 권한 설정 변경이므로 6b 전에 PO 승인.
  2. **저장소 공개 전환** (무료 계정 Pages 조건) → 전환 직전 `sh scripts/secret-scan.sh` CLEAN 확인 후 PO 승인.
  3. Settings → Pages → Source를 "GitHub Actions"로 설정 (PO가 직접).
  4. 공개 전환 때 main 브랜치 보호 켜기 (approval.md 알림 항목).
- 위험: 공개 저장소는 60일 활동이 없으면 예약 실행이 꺼진다. 이 설계는 봇 커밋이 없으므로 PR·병합이 없으면 꺼질 수 있다. 꺼지면 Actions 화면에서 다시 켜면 된다 (자동 유지 우회는 하지 않음).
- 비공개 상태의 Actions 사용 시간은 무료 한도 안에서 쓴다 (1회 몇 분 예상). [미확인] 현재 무료 플랜 월 한도 수치.

## 9. 구현 작업 목록

순서대로 진행. 각 작업 = 브랜치 1개 = PR 1개. 모든 PR은 마지막에 architect 리뷰, PO 병합.

| # | 담당 | 브랜치 | 내용 | 완료 조건 |
|---|---|---|---|---|
| 1 | builder | `claude/python-scaffold` | pyproject.toml, 패키지 빈 골격, conftest 네트워크 차단, ci.yml, `.gitignore`에 `build/` `_site/` | `ruff check .`·`pytest` 통과(빈 테스트 1개 포함), CI 녹색, CLAUDE.md 명령어 갱신 |
| 2 | builder | `claude/fixtures` | 파리·서울 날씨·대기질 실제 응답 녹화(4회 호출) | fixture 커밋, §4 [미확인] 3개(past_days, 서울 대기질, 변수명) 결과 보고 |
| 3 | builder | `claude/http-client` | fetch/http.py | test_http.py 전 항목 통과 |
| 4 | builder | `claude/open-meteo-fetch` | config.py, cities.json, open_meteo.py, raw_store.py | 관련 테스트 통과, URL에 키 없음 |
| 5 | builder | `claude/transform` | validate, daily, window, summary | 관련 테스트 통과, EAQI 경계 확인 결과 보고 |
| 6 | builder | `claude/view-json` | view, write_json, demo, pipeline, DEMO JSON 생성·커밋 | test_pipeline 통과, `site/data/demo/dashboard.json`의 `demo: true` |
| 7 | architect | `claude/ui-design` | 레이아웃, 색, 차트 구성 결정 문서 + 정적 목업 1장 | PO가 디자인 최종안 승인 |
| 8 | builder | `claude/web-page` | site/ HTML·CSS·JS, Chart.js 사본+LICENSE, en.json | 로컬 서버에서 DEMO 배너 보임, 콘솔 오류 0, 스크린샷 보고 |
| 9 | clerk | `claude/i18n-fr-ko` | en.json 기준 fr/ko 번역 | test_i18n 통과 |
| 10 | builder | `claude/pages-build` | pages.yml 6a (빌드까지, 배포 없음) | 수동 실행 성공 로그, 429 여부 보고 |
| 11 | clerk | `claude/readme-sources` | README 출처·라이선스, 상태표 갱신 | 001 문구와 일치, 미구현은 "개발 예정" |
| 12 | builder | `claude/pages-deploy` | pages.yml 6b 배포 job | **PO 승인(권한·공개 전환) 후에만 시작.** 공개 URL에서 화면 확인 |

- 작업 9는 8의 en.json이 병합된 뒤 시작. 7과 1~6은 병렬 가능.
- builder가 같은 오류 2번 → architect로 올리고 `docs/learning-log/MODEL_LOG.md`에 기록.

## 10. PO 결정 필요

1. 도시 목록은 파리·리옹·마르세유·서울·부산 5곳으로 할 것을 추천합니다 (서울·부산 대기질은 작업 2에서 확인 후 확정).
2. 표시 기간은 최근 30일로 할 것을 추천합니다 (더 긴 이력은 누적 저장 설계가 따로 필요).
3. pages.yml 배포 권한(`pages: write`, `id-token: write`)과 저장소 공개 전환은 작업 12 직전에 따로 승인 요청하겠습니다 (지금은 결정 불필요).
