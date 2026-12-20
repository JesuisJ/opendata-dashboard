# 자료조사 기록: 파리 교통 장애 데이터, 키 없이 실데이터로 바꿀 수 있는가 (재조사, 2026-12-20)

> 키 없이 쓸 수 있는 후보 중 대상 노선(메트로 1·4·6·9·13, RER A·B)을 덮는 것은 이번에도 없다. PRIM은 키가 필요함을 실제 응답(401)으로 확인했다. 추천은 DEMO 유지(011 그대로)다.

## 조사 범위와 방법

- 기준 문서: `docs/research/2026-12-18-transport-keyless.md`(지난 조사), `docs/decisions/004-demo-sources.md`, `011-transport-demo-keep.md`, `008-free-only.md`, `016-bikes-history-branch.md`, `config/transport_lines.json`, `docs/design/implementation-design.md` §3-2, §10-2 위험 1·2.
- 조회한 호스트: www.data.gouv.fr(API), opendata.paris.fr(API), prim.iledefrance-mobilites.fr. 허용 목록 밖 호스트(api.trainnomade.fr, radarmanif.fr, ressources.data.sncf.com, data.iledefrance-mobilites.fr, proxy.transport.data.gouv.fr)는 호출하지 않았다.
- 계정 생성, 키 발급은 하지 않았다. 원본 파일은 받지 못했고(호스트가 허용 목록 밖), 저장소에 커밋한 원본도 없다.
- 표기: [확인됨] 이번에 공식 자료·실제 응답으로 확인 / [추정] 근거는 있으나 직접 확인 못 함 / [미확인] 확인 못 함.

## 1. 지난 후보 재확인: Train Nomade "Alertes et perturbations SNCF, jour par jour"

출처: https://www.data.gouv.fr/api/1/datasets/alertes-et-perturbations-sncf-jour-par-jour-texte-cause-trains-et-gares-concernes/ (데이터셋 페이지: https://www.data.gouv.fr/datasets/alertes-et-perturbations-sncf-jour-par-jour-texte-cause-trains-et-gares-concernes)

| 항목 | 내용 | 표기 |
|---|---|---|
| 게시자 | Train Nomade (제3자, SNCF 공식 아님) | [확인됨] 메타데이터 |
| 다운로드 | data.gouv.fr 리소스 링크(`/api/1/datasets/r/dd5c5459-...`)는 302로 `https://api.trainnomade.fr/donnees/v1/perturbations-dernier-jour.csv`로 보낸다. 이 호스트는 허용 목록 밖이라 받지 못했다. data.gouv.fr 점검 기록은 `check:status 200`, `check:available true`, 크기 582,331바이트, `text/csv` | 리다이렉트 [확인됨], 실제 다운로드 [미확인] |
| 키 | 데이터셋 설명에 키 언급 없음. 같은 게시자의 실시간 API 설명에는 "Sans clé ni inscription"(키·가입 없음)이라고 적혀 있다 (https://www.data.gouv.fr/api/1/dataservices/6ade3cce7c66c382b08905d6/) | [추정] 파일도 키 없음 |
| 갱신 | "Un fichier par jour, publié le lendemain à 3 h." (하루 1파일, 다음 날 3시 공개). frequency `daily`, 최신 2026-12-19 | [확인됨] 메타데이터 |
| 라이선스 | `odc-odbl` (ODbL 1.0). 인용 문구: « Alertes SNCF : Train Nomade (https://trainnomade.fr), d'après les alertes et le temps réel SNCF Voyageurs (ODbL) » | [확인됨] 메타데이터 |
| 원천 | SNCF Voyageurs SIRI Lite "situation exchange"(알림) + "estimated timetable"(실시간), 데이터셋 `horaires-sncf` | [확인됨] 설명 문구 |
| 대상 노선 | 원천인 SNCF SIRI SX 피드의 범위는 "TER, Intercités et TGV, et incluant OUIGO"이고 "non inclus dans le périmètre : Transilien"이다 (https://www.data.gouv.fr/api/1/datasets/siri-sx-lite-informations-en-temps-reel-sur-les-trains-1/). 메트로(RATP)는 범위 목록에 없다. RER A·B의 SNCF 구간은 Transilien 쪽이라 범위 밖으로 보인다 | 메트로 제외 [확인됨] 범위 문구 기준. RER 제외 [추정]. 파일 내용으로는 [미확인] |
| 열 구조 | `jour`, `id`, `premiere_vue`, `derniere_vue`, `debut`, `fin`, `emetteur`, `emetteur_libelle`, `portee`, `cause`, `effets`, `titre`, `description`, `nb_trains`, `trains`, `nb_gares`, `gares_uic`, `annules_max`, `en_retard_15_min_max`, `retard_max_min`. 노선(line) 열은 없다. 열차 번호와 역(UIC)만 있다 | [확인됨] 설명 문구, 실제 파일 [미확인] |
| 장애 1건 세는 법 | "Une alerte peut apparaître plusieurs jours de suite (une ligne par jour où elle a été vue)." → (`jour`, `id`) 쌍 1개 = 그날 보인 알림 1건. 노선별로 세려면 `trains`·`gares_uic`를 노선에 연결하는 별도 표가 필요하다 | 규칙 [확인됨] 설명 문구, 노선 연결 가능성 [미확인] |
| 과거 30일 | 날짜별 파일 `.../perturbations/AAAA-MM-JJ.csv`와 목록 `index.json`이 있다고 적혀 있다. 기간은 2026-11-21부터(temporal_coverage 2026-11-21 ~ 2026-12-19, 29일) | 제공 문구 [확인됨], 실제 파일 [미확인] |

결론: 이력 문제(위험 1)는 풀 수 있는 구조지만, 대상 노선 7개를 덮지 않는다. 교통 탭 실데이터로는 쓸 수 없다 [추정, 근거 강함].

## 2. 새 후보 검색 (data.gouv.fr, opendata.paris.fr)

### 2-1. data.gouv.fr 검색 결과

검색 API: `https://www.data.gouv.fr/api/1/datasets/?q=...`, API 목록: `https://www.data.gouv.fr/api/1/dataservices/?q=...`

| 검색어 | 결과 수 | 파리 교통 장애 관련 |
|---|---|---|
| perturbations | 14 | Train Nomade(위 1절), RadarManif. 나머지는 릴·마르세유·전파 장애 |
| info trafic | 6 | 낭트·렌·마르세유 등. 파리 없음 |
| SIRI SX | 1 | SNCF SIRI SX Lite (TGV·IC·TER만, Transilien 제외) |
| horaires sncf | 2 | SNCF `horaires-sncf`, Train Nomade 시간표 |
| trafic RATP | 4 | 연간 역별 승객 수 (장애 아님) |
| qualite de service RATP | 2 | IDFM 품질 지표 (분기) |
| regularite transilien | 2 | SNCF 월별 정시율 |
| GTFS-RT | 55 | 일드프랑스는 CDG Express(미확정 데이터), Paris-Saclay 셔틀뿐. IDFM·RATP 없음 |
| perturbations trafic, incidents metro, perturbations RER, ponctualite RER, idfm perturbations, transilien temps reel, PRIM ile-de-france | 0 | - |
| (dataservices) PRIM, Ile-de-France Mobilites, perturbations | 0 | - |

- IDFM 조직(data.gouv.fr id `568e5e9488ee38033aaf0bf4`)의 데이터셋 95개를 모두 훑었다. 일별 장애 데이터는 없었다 [확인됨].
- IDFM 데이터셋 "Périmètre des données temps réel disponibles sur la plateforme d'échanges" 설명: "Informations de perturbation en temps réel pour une ligne ou un arrêt" 서비스가 있고, "Pour avoir accès à l'ensemble de ces services ... il est nécessaire de vous inscrire sur le portail PRIM" (https://www.data.gouv.fr/api/1/datasets/perimetre-des-donnees-temps-reel-disponibles-sur-la-plateforme-dechanges-ile-de-france-mobilites-2/) [확인됨].

새로 본 후보:

| 이름 | 내용 | 파리 노선 | 판단 |
|---|---|---|---|
| RadarManif (https://www.data.gouv.fr/datasets/perturbations-des-transports-dues-aux-greves-et-manifestations-tous-reseaux-en-temps-reel) | 전국 GTFS-RT 알림 중 파업·시위만 모음. ODbL. 5분 갱신 | 원천이 transport.data.gouv.fr의 GTFS-RT인데, data.gouv.fr에서 IDFM GTFS-RT를 찾지 못했다 → 파리 메트로·RER 포함 [미확인, 가능성 낮음 추정] | 파업·시위만이라 "장애 횟수"와 다르다. 제외 |
| SNCF SIRI SX Lite / GTFS-RT SA (공식) | 실시간 알림, 2분 갱신. 범위 TGV·IC·TER, Transilien 제외 | 없음 [확인됨 범위 문구] | 제외 |
| Train Nomade 실시간 API (https://www.data.gouv.fr/api/1/dataservices/6ade3cce7c66c382b08905d6/) | 키·가입 없음, IP당 10초 30회. 열차별 지연·운휴. "Transilien SNCF" 포함이라고 적힘. ODbL | 메트로 없음. RER A·B 포함 [미확인] | 장애가 아니라 열차 지연이고, 현재 상태만 줌. 제외 |
| IDFM 품질 지표 (분기), SNCF Transilien 월별 정시율 | 분기·월 단위 | RATP·SNCF 계약 단위. 노선별 여부 [미확인]. 원본 호스트가 허용 목록 밖이라 키 여부 [미확인] | 30일 일별 차트와 맞지 않는다. 지표를 바꾸는 방향 결정이라 참고만 |

### 2-2. opendata.paris.fr 검색 결과

검색 API: `https://opendata.paris.fr/api/explore/v2.1/catalog/datasets?where="<검색어>"`

| 검색어 | 결과 수 | 관련 |
|---|---|---|
| perturbation | 1 | `chantiers-perturbants` (도로 교통을 막는 공사). 대중교통 아님 |
| trafic | 17 | 도로 계측, 주차, 공사 등. 대중교통 장애 없음 |
| RATP | 9 | 공사 이력 등. 장애 없음 |
| metro | 65 | "Métropole" 관련이 대부분. 장애 없음 |
| incident | 0 | - |
| transport | 30 | 자전거, 주차, ZFE 등. 장애 없음 |

- 지난 조사의 "perturbation 489건"은 전문 검색 방식 차이로 보인다 [추정]. 이번 방식으로는 1건이다.
- 결론: 파리시 포털에는 메트로·RER 장애 데이터가 없다 [확인됨, 위 검색어 범위].

## 3. PRIM: 키 없이 열리는 엔드포인트가 있는가, 키는 무료인가

| 요청 | 응답 | 표기 |
|---|---|---|
| `/marketplace/disruptions_bulk/disruptions/v2` | 401 `{"message":"No API key found in request"}` | [확인됨] |
| `/marketplace/v2/navitia/line_reports/physical_modes/physical_mode:Metro/line_reports` | 401 같은 메시지 | [확인됨] |
| `/marketplace/general-message?LineRef=...` | 401 같은 메시지 | [확인됨] |
| `/marketplace/v2/navitia/coverage` | 401 같은 메시지 | [확인됨] |
| `/`, `/fr/apis/idfm-disruptions-bulk`, `/fr/conditions-utilisation`, `/fr/faq`, `/robots.txt`, `/marketplace/` | 403 Cloudflare "Attention Required!" | 내용 [미확인] |

- 키 필요: [확인됨]. 장애 관련 API 4곳이 모두 키 없이 401이다. IDFM 공식 설명도 "il est nécessaire de vous inscrire sur le portail PRIM"(PRIM 가입 필요)이다.
- 키 발급이 무료인가: [미확인]. 공식 PRIM 페이지가 이번에도 Cloudflare 403이라 원문을 인용하지 못했다. 2026-12-17 기록의 "무료 계정"은 검색 요약 기준이었다. PO가 브라우저로 PRIM 페이지를 직접 열어 확인해야 한다.
- 노선 범위: IDFM 실시간 범위 목록(위 데이터셋)에 RATP·SNCF가 들어 있다. 메트로 1·4·6·9·13, RER A·B 포함은 [추정]. 목록 원본(data.iledefrance-mobilites.fr)은 허용 목록 밖이라 열지 않았다.
- 이력: 장애 API는 현재·예정 장애를 주는 것으로 보인다 [추정]. 과거 30일 조회 기능은 [미확인].

## 4. 결론

### 4-1. 후보 비교

| 후보 | 키 | 무료 | 라이선스 | 대상 노선 7개 | 과거 30일 | 장애 횟수 정의 | 위험 |
|---|---|---|---|---|---|---|---|
| A. Train Nomade SNCF 일별 파일 | 없음 [추정] | 무료 [추정] | ODbL [확인됨] | 0개 (메트로 제외 [확인됨], RER 제외 [추정]) | 2026-11-21부터 날짜별 파일 [확인됨 문구] | (`jour`, `id`) 1쌍 = 1건 [확인됨 문구]. 노선 열 없음 | 노선 불일치가 결정적. 제3자 운영, 원천 호스트 허용 밖 |
| B. SNCF SIRI SX / GTFS-RT SA (공식) | [미확인] | [미확인] | data.gouv 표기 notspecified, `horaires-sncf`는 ODbL | 0개 [확인됨 범위 문구] | 없음 (실시간) | 알림 ID | 노선 불일치 |
| C. RadarManif | [미확인] | [미확인] | ODbL | [미확인, 가능성 낮음] | 없음 (현재 알림) | 파업·시위만 | 지표 의미가 다름 |
| D. IDFM PRIM 장애 API (공식) | 필요 [확인됨 401] | [미확인] | Mobility License (설계 §10-3 기록 기준, 이번 재확인 못 함) | 포함 [추정] | 없음 [추정] → `data` 브랜치에 쌓아야 함 (016 방식) | 노선별 장애 ID 수 (응답 구조 [미확인]) | 계정 생성·키 발급 PO 승인 필요, Secret 등록 필요, 무료 조건 미확인 |
| E. 월·분기 품질 지표 | [미확인] | [미확인] | ODbL / notspecified | [미확인] | 월·분기 값만 | 정시율 (장애 횟수 아님) | 차트·지표 바꾸는 방향 결정 |
| F. DEMO 유지 (011) | 해당 없음 | 무료 | 해당 없음 | DEMO 7개 | DEMO | DEMO 규칙 | 실데이터 없음 |

### 4-2. 추천: F. DEMO 유지 (011 결정 그대로)

- 키 없는 후보(A, B, C, E) 중 대상 노선을 덮는 것이 없다. A는 이력은 좋지만 원천 피드가 TGV·IC·TER 범위다.
- 대상 노선을 덮는 유일한 소스는 D(PRIM)이고, 키가 필요함을 이번에 실제 응답으로 확인했다.
- 노선 목록을 SNCF 장거리 열차로 바꾸면 A를 쓸 수 있지만, 이는 데이터 주제를 바꾸는 방향 결정이다. 추천하지 않는다 (파리 교통 탭의 목적과 다름).
- 실데이터가 꼭 필요해지면 다음 단계는 D뿐이다. 조건: PO가 PRIM 무료 조건을 직접 확인하고 계정·키 발급을 승인.

### 4-3. 장애 횟수 정의 추천안 (D로 전환할 때 쓸 안)

- 정의: (노선, 파리 현지 날짜)마다, 그날 실행(최대 2회, 015 결정)에서 본 서로 다른 장애 ID 중 적용 기간이 그날과 겹치는 것의 수.
- 같은 장애가 여러 날 이어지면 날마다 1건씩 센다 (A의 "하루 1줄" 규칙과 같은 방식).
- 같은 날 두 번 보면 ID로 합쳐 1건으로 센다.
- 계획 공사(travaux)를 넣을지, 예기치 않은 장애만 셀지는 응답의 원인·심각도 필드를 확인한 뒤 정한다 [미확인: 필드 존재 여부].
- 화면 표기: "관측된 장애 수"로 쓰고, 하루 사이에 생겼다 끝난 장애는 빠질 수 있다고 적는다 (위험 2).
- 이력: 016과 같은 방식으로 `data` 브랜치에 노선별 일별 값 1줄씩 쌓는다. 30일 차트는 쌓이는 만큼 채워진다. DEMO 값은 쌓지 않는다.

### 4-4. PO 결정 필요 항목 (추천 먼저)

1. 추천: 교통 탭은 DEMO로 유지한다(011 그대로) — 키 없이 대상 노선 7개를 덮는 소스가 없음을 이번에 다시 확인했다.
2. 추천: 실데이터 전환을 원하면 PO가 PRIM 페이지에서 무료 조건을 직접 확인한 뒤 계정 생성·키 발급 승인 여부를 정한다 — Claude는 Cloudflare 차단으로 무료 문구를 확인하지 못했다.
3. 추천: 노선 목록을 SNCF 장거리 열차로 바꿔 A를 쓰는 안은 택하지 않는다 — 데이터 주제가 바뀐다.
4. 추천: 전환하게 되면 장애 횟수는 4-3절 정의("관측된 장애 수", 노선·날짜별 서로 다른 ID)로 정한다.

## 관련 기록

- 지난 조사: [2026-12-18-transport-keyless.md](2026-12-18-transport-keyless.md)
- 결정: [004](../decisions/004-demo-sources.md), [008](../decisions/008-free-only.md), [011](../decisions/011-transport-demo-keep.md), [015](../decisions/015-second-daily-run.md), [016](../decisions/016-bikes-history-branch.md)
- 설계: `docs/design/implementation-design.md` §3-2, §10-2, §10-3
- 대상 노선: `config/transport_lines.json`
