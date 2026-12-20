# 구현 설계 (로드맵 3~6단계)

> 한 줄 요약: Open-Meteo 날씨·대기질(실데이터)을 도시별로 받아 계산하고, 공유 자전거는 Vélib' 현재 스냅샷(실데이터), 파리 교통 장애는 고정 시드 DEMO 데이터로 만들어, 소스별 `demo` 플래그가 붙은 화면용 JSON 1개를 빌드 없는 정적 페이지가 Chart.js로 그린다.

- 상태: 초안 v2 (architect, 2026-12-17). 작성 당시에는 구현 전 설계였다. 지금 상태는 아래 "현재 상태 (2026-12-18)" 줄을 따른다.
- 전제: `docs/decisions/001-data-source.md`, `docs/decisions/002-stack.md`, `docs/decisions/003-cities.md`
- v2 변경: PO 결정으로 교통 장애(IDFM PRIM)와 공유 자전거(Vélib' GBFS)를 **DEMO 전용**으로 추가. 실제 수집 코드는 범위 밖 ("개발 예정"). 나중에 실데이터로 바꿀 수 있는 구조로 설계한다.
- **비용 제약 (PO 결정, `docs/decisions/008-free-only.md`):** 이 설계의 모든 구성요소는 무료 한도 안에서만 쓴다. Open-Meteo는 무료 티어(비상업), GitHub Actions와 Pages는 공개 저장소의 무료 사용량, Chart.js는 MIT 로컬 사본이다. 유료 플랜·유료 API·결제가 필요한 기능은 설계에 넣지 않는다. 한도(예: Open-Meteo 일 10,000회, Actions 사용량)에 막히면 우회하지 않고 멈춰서 PO에게 보고한다.
- 표기: **[미확인]** = 공식 자료나 실제 호출로 아직 확인하지 않은 것. 구현 작업에서 확인하고 이 문서를 고친다.
- **현재 상태 (2026-12-18):** 구현 완료. 공유 자전거는 010 결정으로 Vélib' GBFS 실데이터 현재 스냅샷으로 바뀌었다 (`fetch/velib.py`, `transform/velib.py`, `bikes_flow.py`, 3-5절). 교통 장애는 011 결정으로 DEMO 유지. 아래 v2 본문 중 자전거를 DEMO 전용으로 적은 부분은 3-5절과 010 결정이 대체한다. 최종 리뷰 후속(2026-12-18): 하루 2회 실행 05:17·11:23 UTC (015 결정), 개발 도구 버전 고정 (`requirements-dev.txt`), 화면의 오래된 데이터 경고(36시간), Vélib' 피드가 24시간 넘게 오래되면 실행 실패, 차트별 "표로 보기".

## 1. 디렉터리/파일 구조

```
pyproject.toml                 # Python 버전, 의존성(dev: pytest, ruff), ruff/pytest 설정
config/cities.json             # 도시 5곳 (003)
config/sources.json            # 소스별 모드: weather=live, transport=demo, bikes=live
config/transport_lines.json    # 교통 노선 목록 (DEMO와 실데이터가 같이 씀)
config/demo_bike_stations.json # DEMO용 가상 대여소 5곳 (실데이터 전환 시 교체)
src/dashboard/
  config.py                    # 설정 파일 읽기와 필수 키 검사
  fetch/http.py                # HTTP GET + 재시도 (Open-Meteo를 모름)
  fetch/open_meteo.py          # Open-Meteo 요청 파라미터와 호출
  fetch/raw_store.py           # 원본 응답 저장/읽기
  fetch/idfm.py                # 개발 예정 (이번 범위에서 만들지 않음)
  fetch/velib.py               # Vélib' GBFS 요청 2회 (010 결정으로 구현)
  transform/validate.py        # Open-Meteo 원본 구조 검사
  transform/daily.py           # 날씨 원본 → 일별 행
  transform/window.py          # 완료된 날짜만 남기기, 날짜 목록 만들기
  transform/summary.py         # 날씨: 평균, 최대, EAQI 등급 집계
  transform/mobility_rows.py   # 교통·자전거 행 형식 검사 (DEMO와 실데이터 공통 계약)
  transform/transport.py       # 교통 행 → 노선별 합계, 요일별 평균, 일별 합계
  transform/bikes.py           # 자전거 행 → 이용 가능률, 최신 스냅샷
  demo/seed.py                 # 고정 시드 난수 생성기
  demo/weather.py              # DEMO 날씨 행 (v1 demo.py를 옮김)
  demo/transport.py            # DEMO 교통 장애 행
  demo/bikes.py                # DEMO 자전거 스냅샷 행
  render/view.py               # 섹션별 화면용 구조
  render/write_json.py         # JSON 파일 쓰기 (원자적)
  sources.py                   # 소스 모드 → 행 공급 함수 선택
  pipeline.py                  # 순서 연결만 (CLI 진입점)
tests/
  conftest.py                  # 네트워크 차단 fixture (autouse)
  fixtures/open_meteo/         # 녹화한 원본 응답 (도시별)
  test_*.py                    # 모듈당 테스트 파일 1개
site/
  index.html
  css/style.css
  js/i18n.js                   # 언어 선택, 문자열 적용, 자리표시자 치환
  js/data.js                   # dashboard.json 읽기, 섹션 꺼내기
  js/demo.js                   # DEMO 판정, 배너·배지·워터마크
  js/charts_weather.js         # 날씨·대기질 차트
  js/charts_transport.js       # 교통 차트
  js/charts_bikes.js           # 자전거 차트
  js/ui.js                     # 탭, 요약 카드, 도시 선택, 출처
  js/main.js                   # 순서 연결만
  i18n/en.json fr.json ko.json
  vendor/chart.umd.min.js      # Chart.js 고정 버전 사본 + LICENSE
  data/demo/dashboard.json     # 커밋되는 전체 DEMO 데이터 (모든 섹션 demo: true)
.github/workflows/ci.yml       # PR: ruff + pytest
.github/workflows/pages.yml    # 예약 실행: 수집 → 빌드 → (공개 후) 배포
```

- 의존 방향: `pipeline` → `sources` → (`fetch` 또는 `demo`) → `transform` → `render`. `transform`은 `fetch`와 `demo`를 import하지 않는다 (dict 행만 받음).
- **교체 지점:** 교통·자전거는 "행 공급 함수"만 바뀐다. 지금은 `demo/transport.py`가 행을 만들고, 나중에는 `fetch/idfm.py` + 변환 함수가 **같은 형식의 행**을 만든다. `transform/transport.py` 이후는 그대로 쓴다 (§3-2 계약).
- 실제 수집 결과(`_site/`, `build/`)는 커밋하지 않는다. `.gitignore`에 추가한다.

## 2. 함수 목록과 시그니처

모든 함수 30줄 이내. 부수효과(네트워크, 파일, 시간)는 인자로 주입해서 테스트에서 바꾼다.

### 2-1. 날씨·대기질 (v1과 같음, 위치만 정리)

| 파일 | 함수 | 하는 일 |
|---|---|---|
| config.py | `load_cities(path: Path) -> list[dict]` | cities.json 읽고 필수 키(id, lat, lon, timezone) 검사 |
| | `load_sources(path: Path) -> dict[str, str]` | 소스별 모드 읽기. 키는 weather/transport/bikes, 값은 `live`/`demo`만 허용 |
| | `load_lines(path: Path) -> list[dict]` | 노선 목록 읽기 (id, mode, code) |
| | `load_stations(path: Path) -> list[dict]` | 대여소 목록 읽기 (id, capacity) |
| fetch/http.py | `parse_retry_after(value: str \| None) -> float \| None` | `Retry-After` 초 값 해석 (숫자 아니면 None) |
| | `compute_wait(attempt: int, retry_after: float \| None) -> float` | 대기 시간: Retry-After 우선, 없으면 2·4·8초, 상한 60초 |
| | `request_once(url: str, opener) -> tuple[int, dict, bytes]` | 요청 1회, 상태·헤더·본문 반환 |
| | `get_json(url: str, *, opener=None, sleep=time.sleep, max_attempts=3) -> dict` | 429/5xx/네트워크 오류 시 재시도, 그 외 4xx는 바로 실패. `opener=None`이면 호출 시점에 `urlopen`으로 정한다 (테스트에서 막을 수 있게) |
| fetch/open_meteo.py | `build_weather_url(city: dict, past_days: int) -> str` | 날씨 요청 URL |
| | `build_air_url(city: dict, past_days: int) -> str` | 대기질 요청 URL |
| | `fetch_city(city: dict, get_json, past_days: int) -> dict` | 도시 1곳의 날씨·대기질 원본 2개 반환 |
| fetch/raw_store.py | `wrap_raw(source, city_id, url, payload, fetched_at) -> dict` | 원본에 메타 붙이기 |
| | `save_raw(path: Path, record: dict) -> None` / `load_raw(path: Path) -> dict` | 원본 저장 / 읽기 |
| transform/validate.py | `validate_weather(payload: dict) -> None` | `daily.time`과 각 변수 길이 일치 검사, 실패 시 ValueError |
| | `validate_air(payload: dict) -> None` | `hourly.time`과 각 변수 길이 일치 검사 |
| transform/daily.py | `weather_daily_rows(payload: dict) -> list[dict]` | 날씨 daily 배열 → 날짜별 행 |
| | `group_by_date(times: list[str], values: list) -> dict[str, list]` | 시간별 값을 현지 날짜(`time[:10]`)로 묶기 |
| | `air_daily_rows(payload: dict) -> list[dict]` | PM2.5 일평균, EAQI 일최대 |
| | `merge_rows(weather: list[dict], air: list[dict]) -> list[dict]` | 날짜 기준 합치기, 없는 값은 None |
| transform/window.py | `local_today(timezone: str, now_utc: datetime) -> date` | 도시 현지 날짜 |
| | `keep_complete_days(rows: list[dict], today: date, days: int) -> list[dict]` | 오늘(미완료) 제외, 최근 N일만 |
| | `window_dates(today: date, days: int) -> list[str]` | 어제부터 N일 전까지 날짜 문자열(오름차순). DEMO 날짜축에 씀 |
| transform/summary.py | `mean_or_none`, `max_or_none`, `eaqi_band`, `count_bands`, `summarize_city` | v1과 같음 |
| demo/weather.py | `make_demo_weather_rows(city_id: str, dates: list[str]) -> list[dict]` | 고정 시드 가짜 날씨 행 |

### 2-2. 교통·자전거 DEMO와 공통 변환 (신규)

| 파일 | 함수 | 하는 일 |
|---|---|---|
| demo/seed.py | `seed_for(*parts: str) -> int` | `zlib.crc32("\|".join(parts))`로 시드 계산. **내장 `hash()` 금지** (실행마다 값이 바뀜) |
| | `rng_for(*parts: str) -> random.Random` | 위 시드로 만든 독립 난수 생성기 |
| demo/transport.py | `weekday_factor(day: date) -> float` | 평일 1.0, 토 0.7, 일 0.5 |
| | `make_line_count(line_id: str, day: str) -> int` | (노선, 날짜) 1칸의 장애 횟수. `rng_for("transport", line_id, day)` |
| | `make_demo_transport_rows(lines: list[dict], dates: list[str]) -> list[dict]` | 노선 × 날짜 행 목록 |
| demo/bikes.py | `make_station_snapshot(station: dict, day: str) -> dict` | (대여소, 날짜) 1칸: 일반·전기 자전거 수 |
| | `make_demo_bike_rows(stations: list[dict], dates: list[str]) -> list[dict]` | 대여소 × 날짜 행 목록 |
| transform/mobility_rows.py | `validate_transport_rows(rows: list[dict], line_ids: set[str]) -> None` | 키, 타입(0 이상 정수), 알 수 없는 노선, (노선, 날짜) 중복 검사. 실패 시 ValueError |
| | `validate_bike_rows(rows: list[dict], capacities: dict[str, int]) -> None` | 0 이상 정수, 일반+전기 ≤ 용량, 중복 검사 |
| transform/transport.py | `pivot_by_line(rows, line_ids, dates) -> dict[str, list]` | 노선별 날짜순 배열 (없는 칸은 None) |
| | `total_by_line(series: dict[str, list]) -> dict[str, int]` | 노선별 기간 합계 (None 제외) |
| | `daily_totals(series: dict[str, list]) -> list[int \| None]` | 날짜별 전 노선 합계 (그날 값이 모두 None이면 None) |
| | `mean_by_weekday(dates: list[str], totals: list) -> list[float \| None]` | 월~일 7칸 평균 |
| | `summarize_transport(series, dates) -> dict` | 위 함수 묶어 요약 |
| transform/bikes.py | `pivot_by_station(rows, station_ids, dates) -> dict[str, dict]` | 대여소별 `mechanical`, `ebike` 날짜순 배열 |
| | `fill_rate(bikes: int \| None, capacity: int) -> float \| None` | 이용 가능률 0~1 |
| | `fill_rate_daily(entry: dict, capacity: int) -> list[float \| None]` | 대여소 1곳의 날짜별 이용 가능률 0~1 (일반·전기 중 하나라도 None이면 None) |
| | `latest_snapshot(series: dict, dates: list[str]) -> dict` | 마지막 날짜 대여소별 값 |
| | `summarize_bikes(series, stations, dates) -> dict` | 평균 이용 가능률, 날짜별 이용 가능률(`fill_rate_daily`), 최신 스냅샷 |
| sources.py | `supply_transport_rows(mode: str, lines, dates) -> tuple[list[dict], bool]` | `demo`면 DEMO 행과 `True`. `live`면 `NotImplementedError` ("개발 예정") |
| | `supply_bike_rows(mode: str, stations, dates) -> tuple[list[dict], bool]` | 같은 방식 |
| render/view.py | `build_city_view(city, rows, summary) -> dict` | 날씨 도시 1곳 (v1과 같음) |
| | `build_weather_section(cities_views: list[dict], demo: bool) -> dict` | weather 섹션 |
| | `build_transport_section(lines, dates, series, summary, demo: bool) -> dict` | transport 섹션 |
| | `build_bikes_section(stations, dates, series, summary, demo: bool) -> dict` | bikes 섹션 |
| | `build_dashboard(sections: dict, generated_at: str, window_days: int) -> dict` | 최상위 구조 |
| render/write_json.py | `write_json(path: Path, data: dict) -> None` | 임시 파일 쓰고 `os.replace` |
| pipeline.py | `process_city(city, raw, today, days) -> dict` | 날씨: 검사 → 일별 → 기간 → 요약 → 도시 뷰 |
| | `build_transport(mode, lines, dates) -> dict` | 공급 → 검사 → 변환 → 섹션 |
| | `build_bikes(mode, stations, dates) -> dict` | 공급 → 검사 → 변환 → 섹션 |
| | `run(config_dir, out_dir, get_json, now_utc, demo=False) -> Path` | 전체 순서 연결 |
| | `main(argv: list[str] \| None = None) -> int` | 인자 해석 (`--out`, `--demo`, `--use-cache`) |

> **자전거 행 (`transform/bikes.py`, `supply_bike_rows`)은** 010 결정으로 대체 (2026-12-18): 자전거는 Vélib' 현재 스냅샷 1회만 보여주고 추이·이용 가능률은 없다. 실제 화면·데이터는 구현 설계 §3-5와 코드(`transform/velib.py`, `transform/bikes.py`, `bikes_flow.py`)를 따른다.

- `demo` 플래그는 **행을 만든 공급 함수가 정한다** (`supply_*`가 돌려주는 bool). 설정 파일 문자열을 그대로 복사하지 않는다. 그래서 DEMO 생성기를 거친 섹션은 코드상 `demo: false`가 될 수 없다.
- 교통·자전거 날짜축은 `Europe/Paris` 현지 기준 `window_dates(today, 30)`. 날씨 파리 도시와 같은 30일이 된다.
- `--demo`: 모든 섹션을 DEMO로 (날씨도 `demo/weather.py`). `site/data/demo/dashboard.json` 생성용. 이때 `today`는 고정값 `2026-12-17`을 써서 커밋 파일이 매번 바뀌지 않게 한다.

JS (전부 함수 1개 = 기능 1개):

| 파일 | 함수 |
|---|---|
| i18n.js | `detectLanguage()`, `loadLocale(lang)`, `t(key)`, `format(key, params)` (`{sources}` 같은 자리표시자 치환), `applyTranslations(root)` |
| data.js | `loadDashboard(url)`, `getSection(dashboard, name)`, `pickCity(weather, cityId)` |
| demo.js | `isDemo(section)` (`section.demo !== false`면 DEMO), `listDemoSections(dashboard)`, `renderDemoBanner(dashboard)`, `renderDemoBadge(el, section)`, `demoWatermarkPlugin` (Chart.js 플러그인: 캔버스 배경에 반투명 `DEMO`) |
| charts_weather.js | `buildTemperatureChart`, `buildPm25Chart`, `buildEaqiChart` |
| charts_transport.js | `buildLineTotalsChart(canvas, section)`, `buildWeekdayChart(canvas, section)`, `buildDailyTotalChart(canvas, section)` |
| charts_bikes.js | `buildStationTrendChart(canvas, section)`, `buildLatestStackChart(canvas, section)` |
| ui.js | `renderTabs(dashboard, onChange)`, `renderSummaryCards(sectionName, data)`, `renderCitySelector`, `renderLanguageSelector`, `renderUpdatedAt`, `renderAttribution(dashboard)`, `destroyCharts(charts)` |
| main.js | `init()` |

- 모든 차트 생성 함수는 섹션을 받고, 섹션이 DEMO면 `demoWatermarkPlugin`을 켠다. 차트 함수 안에서 DEMO 판정을 직접 하지 않고 `isDemo`만 부른다.

## 3. JSON 데이터 스키마

### 3-1. 원본 (raw, `build/raw/<source>/<city_id>.json`, 커밋 안 함)

v1과 같음. 날씨·대기질만 있다. 교통·자전거는 DEMO라 원본이 없다.

### 3-2. 가공 행 (메모리 안에서만 사용, DEMO·실데이터 공통 계약)

날씨 (v1과 같음):

```json
{ "date": "2026-12-16", "temp_max_c": 9.1, "temp_min_c": 3.4, "precip_mm": 0.2, "pm25_mean": 11.3, "eaqi_max": 38 }
```

교통 (노선 × 날짜 1행):

```json
{ "line_id": "metro-1", "date": "2026-12-16", "disruptions": 3 }
```

자전거 (대여소 × 날짜 1행, 하루 1회 스냅샷):

```json
{ "station_id": "demo-a", "date": "2026-12-16", "mechanical": 12, "ebike": 5 }
```

- 값이 없으면 `null`. 0으로 채우지 않는다.
- `transform/mobility_rows.py`가 이 형식을 검사한다. 나중의 실데이터 변환도 **이 검사를 통과해야** 한다 (교체 계약).

### 3-3. 화면용 (`<out>/data/dashboard.json`, schema_version 2) — 자전거 부분은 3-5절(schema_version 3)이 대체

```json
{
  "schema_version": 2,
  "generated_at": "2026-12-17T05:20:10Z",
  "window_days": 30,
  "sections": {
    "weather": {
      "demo": false,
      "sources": ["open-meteo-weather", "open-meteo-air-quality"],
      "cities": [ { "id": "paris", "dates": [], "series": {}, "summary": {} } ]
    },
    "transport": {
      "demo": true,
      "source": "demo-transport",
      "scope": "paris",
      "dates": ["2026-11-17", "...", "2026-12-16"],
      "lines": [ { "id": "metro-1", "mode": "metro", "code": "1" } ],
      "series": { "metro-1": [2, 0, 3] },
      "summary": { "total": 412, "total_by_line": { "metro-1": 58 },
                   "daily_total": [14, 11], "weekday_mean": [15.2, 14.8, 15.0, 14.1, 16.3, 9.9, 7.0] }
    },
    "bikes": {
      "demo": true,
      "source": "demo-bikes",
      "scope": "paris",
      "snapshot": "daily",
      "dates": ["2026-11-17", "...", "2026-12-16"],
      "stations": [ { "id": "demo-a", "capacity": 35 } ],
      "series": { "demo-a": { "mechanical": [12], "ebike": [5] } },
      "summary": { "fill_rate_mean": { "demo-a": 0.46 },
                   "fill_rate_daily": { "demo-a": [0.49, 0.31] },
                   "latest": { "demo-a": { "mechanical": 12, "ebike": 5 } } }
    }
  }
}
```

- weather 섹션의 도시 구조는 v1 `cities[]`와 같다. 최상위 `demo`와 `sources`는 v1에서 섹션 안으로 옮겼다 (schema_version 1 → 2).
- `bikes.summary.fill_rate_daily`는 대여소 id별 배열(길이 = `dates`, 값 0~1 또는 None). 필드 추가만이라 schema_version은 그대로 2.
- 모든 배열 길이 = 해당 섹션 `dates` 길이 (테스트로 보장). `weekday_mean`은 항상 7칸 (월요일 시작, None 허용).
- `source` 값이 `demo-*`이면 반드시 `demo: true` (테스트로 보장). 실데이터 전환 후 `idfm-prim`, `gbfs-velib` 같은 값을 쓴다 (이름은 전환 시 결정).
- 노선 `code`("1", "A")는 번역하지 않는 식별 표기로 그대로 보여준다. 모드 이름(Metro/RER)과 대여소 이름은 번역 키(`transport.mode.<mode>`, `bikes.station.<id>`)로 표시한다.

### 3-5. 자전거 스냅샷 (schema_version 3, 결정 010)

- 이 절이 위 3-3의 `bikes` 예시를 대체한다. 날짜 배열·추세 없음.
- `bikes`: `demo`, `source`(`gbfs-velib` / `demo-bikes`), `scope`, `snapshot: "current"`, `as_of`(피드 시각 UTC), `excluded_stations`, `summary`(`stations`, `bikes`, `mechanical`, `ebike`, `docks`, `empty_stations`, `full_stations`, `partial_stations`), `top_stations`(상위 10, `id`, `name`, `mechanical`, `ebike`, `docks`, `capacity`).
- 코드: `fetch/velib.py`(요청 2회), `transform/velib.py`(합치기와 제외 규칙), `transform/bikes.py`(요약), `bikes_flow.py`(섹션 조립, 원본 저장·캐시), `demo/bikes.py`(DEMO 행). 행 계약은 `transform/mobility_rows.validate_station_rows`.
- 이력 (schema_version 4): 이력 경로(`--history-in`, `--history-out`)가 주어지고 자전거가 실데이터일 때만 `sections.bikes_history`가 생긴다 (`demo`, `source: "gbfs-velib-history"`, `days`, `records` 최근 30일). 기록 1줄 = 파리 현지 1일 (`date`, `as_of`, `stations`, `bikes`, `mechanical`, `ebike`, `docks`, `empty_stations`, `full_stations`, `partial_stations`, `excluded_stations`). 같은 날짜는 첫 값 유지. DEMO는 저장하지 않는다. 파일은 `velib/YYYY-MM.jsonl`. 코드: `store/history_file.py`, `transform/history.py`, `history_flow.py`. 근거: `docs/research/2026-12-18-history-storage.md`.

### 3-4. DEMO 규칙 (v1 규칙 교체)

- IMPORTANT: 섹션마다 `demo`는 필수 boolean. 화면은 `demo`가 정확히 `false`일 때만 실데이터로 본다. 없거나 다른 값이면 DEMO로 취급한다.
- 실제 경로(`data/dashboard.json`)에도 이제 DEMO 섹션(transport, bikes)이 들어간다 (→ 010 결정 이후 bikes는 실데이터, DEMO는 transport만). 대신 섹션 단위로 `demo: true`가 반드시 붙는다.
- 날씨 수집이 실패하면 **날씨를 DEMO로 대체하지 않는다.** 실행 전체 실패(종료 코드 1), 배포 안 함, 이전 사이트 유지 (v1 정책 유지). DEMO 날씨는 `--demo` 빌드에서만 쓴다.
- 커밋되는 `site/data/demo/dashboard.json`은 모든 섹션 `demo: true`.

## 4. 소스별 호출 설계

### 4-1. Open-Meteo (실데이터)

v1과 같음. 요약:

- 엔드포인트: 날씨 `https://api.open-meteo.com/v1/forecast`, 대기질 `https://air-quality-api.open-meteo.com/v1/air-quality`. 키 없음 (001에서 실제 호출 확인).
- 날씨: `daily=temperature_2m_max,temperature_2m_min,precipitation_sum`, 대기질: `hourly=pm2_5,european_aqi`. 둘 다 `timezone=<도시>`, `past_days=31`, `forecast_days=1`.
- 매번 31일을 다시 받아 덮어쓰고, 오늘(미완료)을 뺀 최근 30일을 쓴다. 누적 저장·봇 커밋 없음.
- 도시: 003의 5곳. 도시당 2회 × 5곳 = **하루 10회** (재시도 포함 최악 30회).
- 요청 사이 1초 대기, User-Agent `opendata-dashboard/0.1`. 재시도는 429·5xx·연결 오류만 최대 3회.
- 한 요청이라도 최종 실패하면 실행 전체 실패.
- [확인됨 2026-12-18, fixture 녹화] `past_days=31` 허용 (날씨 daily 32일, 대기질 hourly 768시간 = 32일×24, 대기질 API도 지원). 서울 대기질 제공 O, PM2.5·EAQI에 null 없음. 단위: °C, mm, µg/m³, EAQI (유럽 대기질 지수).
- [확인됨 2026-12-18] EAQI 등급 경계: Good 0-20, Fair 20-40, Moderate 40-60, Poor 60-80, Very poor 80-100, Extremely poor >100. 출처: https://open-meteo.com/en/docs/air-quality-api (Open-Meteo 공식 문서). 문서는 경계값(20, 40 ...)을 두 등급에 겹쳐 적고 ">100"만 명시하므로, 구현은 **경계값을 낮은 등급에 넣는다** (20=Good, 100=Very poor, 101=Extremely poor). 이 겹침 처리는 문서에 명시된 규칙이 아니라 구현 결정이다. `site/js/charts_weather.js`의 `eaqiBandIndex`도 같은 규칙이다.
- 일별 변환: 하루 24시간 중 유효 값이 18시간 미만이면 그날 PM2.5·EAQI는 null (임계값은 구현 결정, `transform/daily.py`의 `MIN_VALID_HOURS`).
- [확인됨 2026-12-18, 작업 11 실호출 10회 전부 200] 부산 대기질 제공 O: 서울·부산 모두 PM2.5·EAQI 30일 중 null 0개. 이 컨테이너 호출 10회는 전부 200이었다.
- [확인됨 2026-12-18, `docs/research/2026-12-18-api-actions-limits.md`] 요청 가중치: 2주 초과 기간은 여러 회로 계산된다 (4주 = 3.0회, 정확한 계산식은 [미확인]). 하루 10개 요청이라 일 10,000회 대비 여유가 크다. Actions: 공개 저장소의 표준 러너는 무료.
- [미확인] Actions 공유 IP의 429 여부: 2026-12-18 Actions 수동 실행 1회에서 수집 성공(호출 10회, 실패 없음). 단 당시 http.py가 재시도를 기록하지 않았고 빌드가 44초(로컬 12초) 걸려 재시도 여부는 알 수 없음. 재시도 로그(stderr `retry n/m status=... wait=...`)를 추가했으므로 다음 실행(첫 예약 실행)의 로그에서 확인. [갱신 2026-12-18] 재시도 로그를 추가한 뒤 두 번째 Actions 수동 실행(첫 배포)에서 재시도는 1건(`status=0`, 연결 오류, 서울 날씨 요청, 2초 대기 후 성공)이었고 429는 로그에 없었다. 호출 10회 중 1회 재시도, 빌드 46초. 1회 관찰이므로 [미확인]은 유지하고 예약 실행 로그를 계속 본다. [갱신 2026-12-18] 세 번째 수동 실행(21:33 UTC, 이력 저장 첫 실행): 재시도 1건(서울 대기질, TLS 핸드셰이크 시간 초과 `status=0`, 2초 대기 후 성공), 429 없음. build·deploy·save-history 모두 성공. [갱신 2026-12-19] 첫 예약 실행(05:17 예정, 실제 10:48 UTC 시작): 재시도 1건(서울 날씨, TLS 핸드셰이크 시간 초과 `status=0`, 2초 대기 후 성공), 429 없음. 지금까지 Actions 실행 3회 모두 429 없음, 재시도는 매번 연결 오류 1건.

### 4-2. 교통 장애 (DEMO 전용)

- 범위: 파리 노선 7개 (제안): Métro 1, 4, 6, 9, 13, RER A, RER B. `config/transport_lines.json`에 `id`, `mode`, `code`를 둔다.
- 값: `make_line_count` = `round(base × weekday_factor(day) × rng.uniform(0.3, 1.7))`, 최소 0 정수. `base`는 노선별 1~4 고정 상수 (`demo/transport.py` 안 상수, 설정 파일 아님).
- 결과 모양: 평일이 주말보다 많고, 노선별 차이가 보인다. 실제 장애 경향을 흉내 낸 것이 아니라 차트 모양 확인용이다.
- 네트워크 호출 0회. `fetch/idfm.py`는 **개발 예정**.

### 4-3. 공유 자전거 DEMO (`--demo` 빌드 전용)

- 범위: 가상 대여소 5곳 `demo-a` ~ `demo-e`. 실제 대여소 이름·ID·용량은 쓰지 않는다 ([미확인], 그리고 실제 장소에 가짜 수치를 붙이지 않기 위해). `config/demo_bike_stations.json`에 `id`, `capacity`(20~60)를 둔다.
- 값: 하루 1회 스냅샷(현지 오전 6시 가정)을 흉내 낸다. 이용 가능률 = `rng.uniform(0.1, 0.9)`, 주말은 +0.1 (상한 1.0). 총 대수 = `floor(capacity × 비율)`, 그중 전기 = `floor(총 × rng.uniform(0.2, 0.4))`, 나머지 일반.
- 하루 1회 스냅샷인 이유: 예약 실행이 하루 1회라 실데이터도 하루 1점만 얻는다. DEMO가 실데이터로 불가능한 시간대별 추이를 보여주지 않게 맞춘다.
- 네트워크 호출 0회. 실데이터 빌드는 Vélib' GBFS를 쓴다 (3-5절, 010 결정).

### 4-4. 결정성 (고정 시드)

- 칸마다 `rng_for(<source>, <entity_id>, <date>)`로 독립 생성기를 만든다. 같은 (소스, 노선/대여소, 날짜)는 어느 실행, 어느 기간 창에서도 같은 값이 나온다.
- 그래서 매일 창이 하루 밀려도 겹치는 날짜 값은 바뀌지 않는다 (차트가 날마다 출렁이지 않음).
- `random` 모듈 전역 상태(`random.seed`)와 내장 `hash()`는 쓰지 않는다.

## 5. 002에서 남긴 5개 결정

| 항목 | 결정 | 한 줄 이유 |
|---|---|---|
| 차트 라이브러리 | Chart.js (MIT), `site/vendor/`에 고정 버전 사본 | ECharts보다 작고 API가 단순하다. 버전·라이선스는 구현 직전 공식 확인 |
| Python 버전 | 3.12 | 안정 버전, `zoneinfo` 등 필요한 표준 기능이 있다 |
| 린터 | ruff (lint + format) | 도구 하나로 린트와 포맷 |
| HTTP 클라이언트 | 표준 라이브러리 `urllib.request` | 하루 10회 GET. 런타임 의존성 0개 |
| JSON 저장 방식 | 매 실행 덮어쓰기, Pages 아티팩트로만 게시 (커밋 안 함) | 봇 커밋 없음, 저장소 증가 없음. 단 교통·자전거 실데이터는 이력이 필요해 재검토 대상 (§10). → [갱신 2026-12-18] 자전거 일별 요약만 `data` 브랜치에 봇 커밋으로 쌓는다 (016 결정). 화면용 JSON은 그대로 Pages 아티팩트로만 게시 |

## 6. 화면 구성

### 6-1. 탭

| 탭 | 내용 | 차트 |
|---|---|---|
| `#weather` 날씨·대기질 | 도시 선택(5곳) + 요약 카드 | 최고·최저 기온 선, 강수 막대, PM2.5 선, EAQI 등급 일수 막대 |
| `#transport` 파리 교통 장애 | 요약 카드(30일 합계, 가장 많은 노선) | ① 노선별 30일 합계 가로 막대 ② 요일별 평균 막대(월~일) ③ 일별 전체 합계 선 |
| `#bikes` Vélib' 공유 자전거 (014) | 요약 카드 4개(이용 가능한 자전거, 전기 비율, 자전거 없는 대여소 비율, 빈 거치대 없는 대여소 비율) | ① 자전거가 가장 많은 대여소 10곳 누적 막대(일반·전기·빈 거치대) ② 대여소 상태 막대 (010 결정) |

- 첫 화면은 `#weather` (실데이터). URL 해시로 탭을 기억한다.
- 요일 이름은 `Intl.DateTimeFormat(lang, { weekday: "short" })`로 만든다 (번역 파일에 넣지 않음).
- 탭 이름에 "Vélib'"를 쓰지 않고 "공유 자전거"로 쓴다. 실데이터 전환 전까지 실제 서비스 데이터로 오해받지 않게 한다. → 실데이터 전환 후 014 결정: 실데이터일 때만 "Vélib'"를 넣는다 (`tab.bikes_live`), DEMO는 "공유 자전거" 유지.

### 6-2. DEMO 표시 규칙 (결정: 전역 배너 + 소스별 배지 + 워터마크, 셋 다)

1. **전역 배너 (상단 고정):** DEMO 섹션이 하나라도 있으면 항상 보인다. 문구는 어떤 소스가 DEMO인지 이름을 넣는다.
   - 일부 DEMO: `demo.banner.partial` = "{sources} 데이터는 DEMO(샘플)입니다. 실제 값이 아닙니다." (`{sources}`에 `source.transport`, `source.bikes` 번역을 넣음)
   - 전부 DEMO (`--demo` 빌드): `demo.banner.all`
   - DEMO 섹션이 없으면 배너 없음.
2. **소스별 배지:** DEMO 섹션의 탭 이름, 모든 차트 제목, 모든 요약 카드 제목 옆에 `DEMO` 배지. 실데이터 섹션에는 배지 없음.
3. **워터마크:** DEMO 차트 캔버스 배경에 반투명 `DEMO`. 차트만 잘라 캡처해도 DEMO가 남는다.

이유:
- 배너만 있으면 사용자가 탭을 옮기거나 스크롤하면 어느 차트가 가짜인지 모른다. 배지만 있으면 페이지 전체가 섞여 있다는 사실을 놓친다.
- 날씨가 실데이터인데 전역 배너만 "DEMO"라고 하면 실데이터까지 의심받는다. 그래서 배너에 소스 이름을 넣는다.
- 워터마크는 캡처가 문맥 없이 퍼지는 위험을 막는다. Chart.js 플러그인 하나라 비용이 작다.

### 6-3. 출처 표기 (footer)

- 실데이터 섹션: v1과 같음 (Open-Meteo, CC BY 4.0, Copernicus CAMS, "일별 값으로 가공함").
- DEMO 섹션: "교통 장애·공유 자전거 값은 이 사이트가 만든 샘플이며 IDFM·Vélib' 데이터가 아닙니다." IDFM·Vélib' 로고나 출처 표기 문구는 쓰지 않는다 (받지 않은 데이터에 출처를 붙이지 않음).
- 현재 구현 (2026-12-18): 소스별로 한 줄씩 나눈다. 날씨(`attribution.weather` / DEMO면 `attribution.demo_weather`), 교통 DEMO(`attribution.demo_mobility`), 자전거(실데이터 `attribution.bikes`, ODbL 출처 문구 / DEMO면 `attribution.demo_bikes`).

## 7. 테스트 계획

- IMPORTANT: 테스트는 실제 API를 부르지 않는다. `tests/conftest.py`의 autouse fixture가 `urllib.request.urlopen`을 막는다.
- fixture: `tests/fixtures/open_meteo/{weather,air}_{city}.json` 실제 응답 한 번만 녹화. 교통·자전거는 녹화할 원본이 없다.

| 테스트 파일 | 확인할 것 |
|---|---|
| test_config.py | 필수 키 없으면 실패, 중복 id 실패, sources.json의 모드가 `live`/`demo` 외이면 실패 |
| test_http.py | v1과 같음 (Retry-After, 5xx 3회, 404 즉시 실패, 상한 60초) |
| test_open_meteo.py | URL 파라미터와 timezone, 키 파라미터 없음 |
| test_validate.py | 길이 불일치·키 누락 → ValueError |
| test_daily.py | 일별 평균/최대, null 제외, 유효 값 부족 시 null |
| test_window.py | 현지 날짜 기준 오늘 제외, `window_dates` 길이 30·오름차순·어제로 끝남 |
| test_summary.py | EAQI 경계값, 전부 null이면 None |
| test_demo_seed.py | 같은 인자 → 같은 시드, 다른 인자 → 다른 시드. **알려진 값 고정** (예: `seed_for("a")`의 기대 정수)으로 다른 프로세스에서도 같음을 보장 |
| test_demo_weather.py | 같은 입력 → 같은 출력 |
| test_demo_transport.py | 0 이상 정수, 행 수 = 노선 × 날짜, 같은 입력 → 같은 출력, **창이 하루 밀려도 겹치는 날짜 값 같음**, 고정 28일 창에서 평일 평균 > 주말 평균 |
| test_demo_bikes.py | 0 ≤ 일반+전기 ≤ 용량, 결정성, 창 이동 시 겹치는 값 같음 |
| test_mobility_rows.py | 음수·실수·문자열·알 수 없는 ID·중복·용량 초과 → ValueError. **DEMO 생성기 출력이 검사를 통과함** (교체 계약) |
| test_transport.py | 손으로 만든 행으로 노선별 합계, 일별 합계(None 처리), 요일 평균 7칸·월요일 시작 |
| test_bikes.py | 합계 0 입력, 빈/가득 대여소 수, 상위 10개 제한, 상위 대여소에 실제 빈 거치대(`docks`) 포함 |
| test_velib_transform.py | 제외 규칙(미설치·대여 불가·24시간 넘은 보고·정보 없음), 두 피드 값 합치기, 자전거 종류 수 읽기, 요약, 상위 정렬 |
| test_velib_fetch.py | 요청 정확히 2회(Vélib' 호스트), 잘못된 응답 구조는 오류, 요청 오류를 삼키지 않음 |
| test_sources.py | `demo` 모드 → 플래그 `True`, `live` 모드 → `NotImplementedError` |
| test_view.py | 섹션별 필수 키, 배열 길이 = `dates` 길이, `demo` boolean, `source`가 `demo-*`면 `demo: true` |
| test_write_json.py | 쓰기 후 다시 읽어 같음, 임시 파일 남지 않음 |
| test_pipeline.py | ① 녹화 fixture 실행 → weather·bikes `false`, transport `true` ② `--demo` → 모든 섹션 `true`, 고정 날짜로 2번 실행해 파일 내용 같음 ③ 날씨 요청 1개 실패 → 종료 코드 1, 출력 파일 없음 (DEMO 대체 안 함) ④ transport를 `live`로 설정 → 종료 코드 1, "개발 예정" 메시지 |
| test_i18n.py | en/fr/ko 키 집합 같음, 빈 값 없음, `index.html`의 `data-i18n` 키가 en.json에 있음, `demo.badge`가 3개 언어 모두 `DEMO`, `{sources}` 자리표시자가 3개 언어 모두 있음 |
| test_demo_file.py | 커밋된 `site/data/demo/dashboard.json`이 `--demo` 출력과 같고 모든 섹션 `demo: true` |

- [갱신 2026-12-20] 이제 JS 단위 테스트(`tests/js/*.test.mjs`)와 화면 스모크(`tests/ui/smoke.mjs`, 4개 탭 × 3개 언어 × 2개 폭 = 24조합)가 CI에서 돈다 (#45, #54). 아래는 처음 설계 당시 기록이다.
- JS는 자동 테스트를 두지 않는다 (빌드·npm 없음). 로컬 서버(`python -m http.server`)로 확인하고 스크린샷 보고:
  - 3개 탭 × 3개 언어. 교통·자전거의 모든 차트 제목에 배지, 캔버스에 워터마크, 날씨 탭에는 배지 없음.
  - 실경로 JSON(혼합)에서 배너가 `partial` 문구, DEMO JSON에서 `all` 문구.
  - JSON의 `demo` 필드를 지운 사본으로 열면 그 섹션이 DEMO로 보임 (안전 기본값).
- 실행 명령 (스택 확정 후 CLAUDE.md에 추가): `ruff check .`, `ruff format --check .`, `pytest`.

## 8. i18n 구조와 키 규칙

- 파일: `site/i18n/en.json`, `fr.json`, `ko.json`. 평평한 객체, 키는 점으로 나눈 소문자 snake_case.
- 기존 접두사: `app.*`, `nav.*`, `chart.<name>.*`, `summary.*`, `eaqi.band.<key>`, `city.<id>`, `demo.*`, `status.*`, `attribution.*`.
- 기준은 `en.json`. builder가 en에 추가, clerk가 fr/ko를 채운다. HTML 문자열은 `data-i18n` 속성으로만.
- 숫자·날짜·요일 형식은 `Intl`에 현재 언어를 넘겨 처리.

추가 키 (v2):

| 키 | 용도 |
|---|---|
| `tab.weather`, `tab.transport`, `tab.bikes`, `tab.bikes_live` | 탭 이름 (`tab.bikes_live`는 실데이터 자전거, 014) |
| `source.weather`, `source.transport`, `source.bikes` | 배너 `{sources}`에 넣을 소스 이름 |
| `demo.banner.partial`, `demo.banner.all` | 전역 배너 (기존 `demo.notice`를 이 둘로 나눔) |
| `demo.badge` | 3개 언어 모두 `DEMO` (v1과 같음) |
| `demo.watermark` | 워터마크 문자. 3개 언어 모두 `DEMO` |
| `chart.transport_by_line.title`, `.axis` | 노선별 합계 |
| `chart.transport_weekday.title`, `.axis` | 요일별 평균 |
| `chart.transport_daily.title`, `.axis` | 일별 합계 |
| `chart.bikes_top.title`, `bikes.top_unit` | 자전거가 가장 많은 대여소 (010 결정으로 추이 대체) |
| `chart.bikes_status.title`, `.axis`, `bikes.status.*` | 대여소 상태 |
| `transport.mode.metro`, `transport.mode.rer` | 노선 모드 이름 |
| `bikes.type.mechanical`, `bikes.type.ebike` | 자전거 종류 (범례) |
| (없음) | DEMO 대여소 이름은 Python이 만든다 ("Demo station A" 등, `demo/bikes.py`) |
| `summary.transport.total`, `summary.transport.top_line` | 교통 요약 카드 |
| `summary.bikes.total`, `.ebike_share`, `.empty_share`, `.full_share` | 자전거 요약 카드 4개 |
| `attribution.demo_mobility` | §6-3 DEMO 출처 문구 |

- ID의 `-`는 키에서 `_`로 바꾼다 (`demo-a` → `bikes.station.demo_a`). 변환은 JS 함수 하나(`toKey(id)`, ui.js)로만 한다. (자전거는 010 결정 이후 해당 없음)

## 9. GitHub Actions 예약 실행 + Pages 배포 흐름

v1과 같음. 교통·자전거 DEMO는 네트워크를 쓰지 않으므로 호출 수(하루 10회)와 권한은 바뀌지 않는다.

```
ci.yml    (pull_request)        : ruff → pytest
pages.yml (schedule + 수동 실행) : ruff → pytest → 수집·빌드(_site/) → upload-pages-artifact → deploy-pages
```

- 예약 시각: 매일 05:17 UTC. `workflow_dispatch` 수동 실행도 연다. (→ 015 결정으로 11:23 UTC 실행 추가)
- 단계: 6a(비공개, 빌드까지·일반 아티팩트) → 6b(공개 전환 후 배포 job). **6b 구현 완료 (작업 13).** 2026-12-18 PO가 배포 job 권한(`pages: write`, `id-token: write`)과 매일 예약 실행을 승인했다 (`docs/decisions/009-pages-deploy.md`). 최상위 권한은 `contents: read`만, 위 두 권한은 deploy job에만 준다. 배포는 main에서 실행된 경우에만 하고, 빌드가 실패하면 deploy job이 실행되지 않아 이전 사이트가 유지된다. 액션은 커밋 SHA로 고정했다. 첫 배포는 PO의 Pages Source 설정 후.
- **PO 승인 필요 지점:** ① pages.yml 배포 job 권한(`pages: write`, `id-token: write`) ② 저장소 공개 전환 (직전 secret-scan CLEAN) ③ Settings → Pages Source를 "GitHub Actions"로 (PO 직접) ④ 공개 전환 때 main 브랜치 보호.
- 위험: 공개 저장소 60일 무활동 시 예약 실행 꺼짐 (자동 유지 우회 안 함). 비공개 무료 플랜 월 Actions 한도는 저장소 공개 전환(2026-12-18)으로 해당 없음.

## 10. 실데이터 전환 (교통·자전거, 이번 범위 밖)

### 10-1. 전환 절차 (소스 1개당)

1. PO 승인: 계정·키 (아래 10-3).
2. 이력 저장 방식 결정 (아래 위험 1). 결정 기록 `docs/decisions/` 새 파일.
3. 원본 녹화 fixture + `fetch/<소스>.py` 작성 (자전거는 `fetch/velib.py`로 완료) (`fetch/http.py` 재사용).
4. 원본 → §3-2 행 변환 함수 추가. `validate_*_rows`를 통과해야 한다.
5. `sources.py`의 `live` 분기 구현, `config/sources.json`을 `live`로. `demo` 플래그는 공급 함수가 `False`를 돌려줘서 자동으로 바뀐다.
6. 자전거는 `config/demo_bike_stations.json` 대신 실제 대여소 목록 설정으로 교체, 번역 키 갱신.
7. README "데이터 출처와 라이선스"와 footer 출처 문구 추가, `attribution.demo_mobility`는 DEMO 섹션이 남아 있는 동안만 표시.
8. 탭 이름에 서비스 이름(Vélib' 등)을 쓸지는 이때 다시 결정. (자전거: 014 결정으로 완료)

### 10-2. 위험

1. **이력 없음:** GBFS `station_status`는 현재 상태만 준다 (2026-12-18 조사로 확인, `docs/research/2026-12-18-velib-gbfs.md`). 교통 장애 API도 그럴 것으로 보인다 [미확인]. 그렇다면 30일 추이는 매일 값을 **쌓아야** 만들 수 있고, 이는 §5 "누적 저장 없음·봇 커밋 없음"과 충돌한다. 선택지(봇 커밋 데이터 브랜치, Actions cache, Release 첨부 등)를 그때 architect가 비교하고 PO가 정한다.
2. **장애 횟수 정의:** 하루 1회 실행으로는 하루 동안 생겼다 끝난 장애를 놓친다. 더 잦은 실행은 Actions 사용 시간과 API 한도 [미확인] 문제가 있다. 장애 "횟수"를 어떻게 셀지는 API 응답 구조 확인 후 정한다.
3. **Métro Pocket 선례:** PRIM 키 발급이 보류된 적이 있다. 키가 끝내 안 나오면 교통 섹션은 DEMO로 남는다 (구조상 문제없음).

### 10-3. PO 승인 지점

| 항목 | 내용 | 상태 |
|---|---|---|
| PRIM 계정 생성·API 키 발급 | 외부 계정, 키 발급 (approval.md) | 미승인 |
| GitHub Actions secret 등록 | 키 저장, workflow 권한 변경. 값은 PO가 직접 입력, 커밋 금지 | 미승인 |
| Vélib' GBFS 접근 방식 | 키 없는 공개 GBFS 피드 확인 (010 결정) | 완료 |
| 라이선스·출처 문구 | PRIM API는 Mobility License, 정적 데이터는 Open License, Vélib'는 ODbL로 확인 (010 결정, 표기 문구 README·화면 반영). 가공 통계 재게시 허용 범위와 정확한 표기 문구는 [미확인]. 전환 전 PO 확인 | 미확인 |
| 이력 저장 방식 | 위험 1. 봇 커밋이 필요하면 main 규칙·권한과 연결되는 방향 결정 | 미결정 |

## 11. 구현 작업 목록

순서대로 진행. 각 작업 = 브랜치 1개 = PR 1개. 모든 PR은 마지막에 architect 리뷰, PO 병합.

| # | 담당 | 브랜치 | 내용 | 완료 조건 |
|---|---|---|---|---|
| 1 | builder | `claude/python-scaffold` | pyproject.toml, 패키지 빈 골격, conftest 네트워크 차단, ci.yml, `.gitignore`에 `build/` `_site/` | `ruff check .`·`pytest` 통과, CI 녹색, CLAUDE.md 명령어 갱신 |
| 2 | builder | `claude/fixtures` | 파리·서울 날씨·대기질 실제 응답 녹화(4회 호출) | fixture 커밋, §4-1 [미확인] 결과 보고 |
| 3 | builder | `claude/http-client` | fetch/http.py | test_http.py 통과 |
| 4 | builder | `claude/open-meteo-fetch` | config.py(날씨 부분), cities.json, open_meteo.py, raw_store.py | 관련 테스트 통과, URL에 키 없음 |
| 5 | builder | `claude/transform` | validate, daily, window, summary | 관련 테스트 통과, EAQI 경계 확인 결과 보고 |
| 6 | builder | `claude/demo-mobility` | config.py(sources·lines·stations), 설정 JSON 3개, demo/seed·transport·bikes·weather, transform/mobility_rows·transport·bikes, sources.py | test_demo_*, test_mobility_rows, test_transport, test_bikes, test_sources 통과 |
| 7 | builder | `claude/view-json` | view(섹션 3개), write_json, pipeline, `site/data/demo/dashboard.json` 생성·커밋 | test_view, test_pipeline ①~④, test_demo_file 통과 |
| 8 | architect | `claude/ui-design` | 탭·배너·배지·워터마크 배치, 색, 차트 구성 문서 + 정적 목업 | PO가 디자인 최종안 승인 |
| 9 | builder | `claude/web-page` | site/ HTML·CSS·JS(§2 JS 표), Chart.js 사본+LICENSE, en.json | 로컬 서버 §7 수동 확인 항목 전부, 콘솔 오류 0, 스크린샷 보고 |
| 10 | clerk | `claude/i18n-fr-ko` | en.json 기준 fr/ko 번역 (v2 키 포함) | test_i18n 통과 |
| 11 | builder | `claude/pages-build` | pages.yml 6a | 수동 실행 성공 로그 보고 (429 여부는 재시도 로그 추가 후 확인) |
| 12 | clerk | `claude/readme-sources` | README 출처·라이선스, 교통·자전거는 "DEMO, 실데이터 개발 예정"으로 표기, 상태표 갱신 | 001 문구와 일치, 미구현은 "개발 예정" |
| 13 | builder | `claude/pages-deploy` | pages.yml 6b 배포 job | **PO 승인(권한·공개 전환) 후에만 시작.** 공개 URL에서 화면 확인 |

- 작업 6은 네트워크가 없어 1 다음 바로 시작 가능 (2~5와 병렬). 7은 5·6 병합 뒤. 10은 9의 en.json 병합 뒤. 8은 1~7과 병렬.
- builder가 같은 오류 2번 → architect로 올리고 `docs/learning-log/MODEL_LOG.md`에 기록.

## 12. PO 결정 필요

1. DEMO 표시를 "전역 배너(소스 이름 포함) + 차트·카드별 배지 + 차트 워터마크" 세 가지 모두로 할 것을 추천합니다 (§6-2).
2. DEMO 교통 노선은 실제 노선 코드(Métro 1·4·6·9·13, RER A·B)를 쓰고 배지·워터마크로 구분할 것을 추천합니다. 대안은 가상 노선("Line A~G")으로, 오해 위험은 더 낮지만 실데이터 전환 때 설정을 다시 바꿔야 합니다. 자전거 대여소는 가상 5곳으로 고정합니다 (§4-3).
3. 표시 기간 30일은 003 메모대로 기본값을 유지합니다 (변경 시 알려주세요).
4. 교통·자전거 실데이터 전환(키 발급, 이력 저장, 라이선스)은 지금 결정하지 않습니다. 시작할 때 §10-3 순서로 하나씩 승인 요청하겠습니다.
