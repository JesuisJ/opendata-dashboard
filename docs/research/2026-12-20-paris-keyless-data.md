# 자료조사 기록: 키 없이 쓸 수 있는 새 파리 오픈데이터 (2026-12-20)

> opendata.paris.fr Explore API v2.1은 키·계정 없이 열리고(실제 호출), 후보는 모두 ODbL이다. 추천 1~3위는 복합 교통수단 계수(D-1, 30일을 한 번에 받음), Belib' 충전기 사용률(스냅샷 누적), 도로 혼잡 비율(D-1)이다. 교통 장애를 키 없이 대신할 공식 소스는 이번에도 찾지 못했다.

## 조사 범위와 방법

- 조회한 호스트: opendata.paris.fr(Explore API v2.1, 약 25회 호출, 대부분 `limit` ≤ 10 또는 집계 쿼리), www.data.gouv.fr(검색 1회). 계정 생성, 키 발급은 하지 않았다.
- help.opendatasoft.com(공식 API 문서)은 이 세션의 네트워크 허용 목록 밖이라 열지 못했다. 한도는 실제 응답 헤더와 오류 메시지로만 확인했다.
- 기준 문서: `context/data-sources.md`, `context/project-overview.md`, `docs/decisions/008-free-only.md`, `011-transport-demo-keep.md`, `docs/research/2026-12-20-transport-keyless-recheck.md`.
- `docs/decisions/017-transport-demo-final.md`는 main에 아직 없다. 교통 탭은 PRIM 가입이 불가능해서 DEMO로 확정한다는 PO 결정을 전제로 쓴다.
- 표기: [확인됨] 이번 실제 응답·메타데이터에서 봄 / [추정] 근거는 있으나 직접 확인 못 함 / [미확인] 확인 못 함.
- 날짜는 API가 `+00:00`으로 돌려준 값을 그대로 적었다. 실제로 UTC인지 파리 현지 시각인지는 [미확인].

## Explore API 공통 사항

| 항목 | 내용 | 표기 |
|---|---|---|
| 주소 | `https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/<id>/records` | [확인됨] |
| 키 | 헤더·파라미터 없이 200 응답 | [확인됨] |
| 일 한도 | 응답 헤더 `X-RateLimit-Limit: 10000`, `X-RateLimit-Reset: 2026-12-21 00:00:00+00:00` (하루 1만 회, UTC 자정 초기화) | [확인됨] 헤더 |
| 한도 단위 | IP별인지 익명 사용자 전체인지, GitHub Actions 러너의 공유 IP와 겹치는지 | [미확인] |
| 데이터셋별 한도 | `X-RateLimit-dataset-*` 헤더 이름은 노출 목록에 있으나 값은 이번 응답에 없었다 | [미확인] |
| 행 한도 | `limit`는 최대 100, `offset + limit` ≤ 10,000 (초과 시 `InvalidRESTParameterError`) | [확인됨] 오류 메시지 |
| 집계 | `select=sum(...)`, `group_by=date_format(t,'yyyy-MM-dd') as day`, `where=...`가 서버에서 동작. 원본 수백만 행을 받지 않고 1회 호출로 일별 합계를 받는다 | [확인됨] |
| 캐시 | `Cache-Control: public, max-age=30` | [확인됨] |
| 압축 | 응답이 gzip으로 온다. 받는 쪽에서 압축 해제가 필요하다 (`urllib`는 직접 풀어야 함) | [확인됨] |

## 후보 비교

모든 후보의 라이선스는 메타데이터 기준 `Open Database License (ODbL)`이다 [확인됨]. 개인정보 열은 보이지 않았다 [확인됨, 필드 목록 기준].

| 데이터셋 (id) | 키 | 갱신 (메타 / 실제 최신 기록) | 주요 필드 | 차트 아이디어 | 실행당 호출 | 위험 |
|---|---|---|---|---|---|---|
| 복합 교통수단 계수 `comptage-multimodal-comptages` | 불필요 [확인됨] | Quotidienne / 최신 `2026-12-19T22:00` (D-1) [확인됨] | `t`, `mode`, `nb_usagers`, `id_site`, `voie`, `sens` | 수단별 일일 통행량 30일 추이 (자전거·킥보드·승용차·버스 등 7종) | 1~2 | 2026-12-11 값이 비정상적으로 작음(자전거 6,833 vs 평소 약 20만), 최소 `t`가 `0001-01-02`인 오류 행 존재 [확인됨]. 이상치 처리 필요 |
| Belib' 충전기 실시간 `belib-points-de-recharge-pour-vehicules-electriques-disponibilite-temps-reel` | 불필요 [확인됨] | continuous / `last_updated` 최신 `2026-12-20T19:12` [확인됨] | `statut_pdc`, `arrondissement`, `last_updated` | 충전기 사용률(%) 추이. 현재값만 주므로 하루 2회 스냅샷을 쌓는다 (Vélib' 방식) | 1 | 이력이 없어 차트가 차려면 시간이 든다. "Inconnu" 29건 등 상태값 정의 [미확인] |
| 도로 계수 `comptages-routiers-permanents` | 불필요 [확인됨] | Quotidienne / 최신 `2026-12-19T23:00` (D-1) [확인됨] | `t_1h`, `q`(유량), `k`(점유율), `etat_trafic`, `libelle` | 혼잡 상태 비율(Fluide/Pré-saturé/Saturé/Bloqué) 일별 추이 | 2 (30일×5상태 = 150행 > 100) | `etat_trafic`의 "Inconnu"가 약 34% (12-19 이후 24,294 / 71,376) [확인됨]. `q` 합계는 구간 중복이라 "차량 수"로 쓰면 틀린다 [추정] |
| 자전거 계수기 `comptage-velo-donnees-compteurs` | 불필요 [확인됨] | daily / 최신 `2026-12-13T23:00` (약 1주 지연) [확인됨] | `nom_compteur`, `sum_counts`, `date` | 일일 자전거 통행량 추이, 계수기 113곳 | 1 | 설명에 "2023-09-08부터 오작동으로 정확성이 떨어질 수 있음" 경고가 그대로 있음. 12-11 누락, 12-12 106행뿐 [확인됨] |
| 교통 방해 공사 `chantiers-perturbants` | 불필요 [확인됨] | Quotidienne / 메타 수정 `2026-12-20T09:25` [확인됨] | `niveau_perturbation`, `statut`, `cp_arrondissement`, `date_debut`, `date_fin` | 공사 건수(Perturbant/Très perturbant) 추이, 구별 막대 | 1 | 총 89건이라 하루 변화가 작아 선이 평평할 수 있다 [추정]. 대중교통 장애가 아님 |
| 공공 화장실 `sanisettesparis` | 불필요 [확인됨] | 주기 표기 없음 / 메타 수정 `2026-12-20T17:45` [확인됨] | `statut`(En service 582, Hors service 29), `arrondissement` | 고장 비율 추이 (스냅샷) | 1 | 하루 몇 건만 바뀜. 주제 매력 낮음 [추정] |
| 음수대 `fontaines-a-boire` | 불필요 [확인됨] | Quotidienne / 메타 수정 `2026-12-14` (6일 전) [확인됨] | `dispo`, `motif_ind` | 사용 가능 비율 | 1 | 실제 갱신이 매일이 아닐 수 있다 [추정] |
| 대기질 연평균 `qualite-de-lair-concentration-moyenne-no2-pm25-pm10-o3-a-partir-de-2015` | 불필요 [확인됨] | 11행, 수정 `2026-11-10` [확인됨] | 연도별 농도 | 연도별 막대 (정적) | 1 | 연 단위라 매일 실행 의미 없음. 일 단위 대기질은 이미 Open-Meteo로 표시 중 |
| 승강기 원격감시 `ascenseurs-escalators-tele-surveillance-temps-reel` | 불필요 [확인됨] | 수정 `2026-12-20T17:00` [확인됨] | `statut`, `type_equipement` | 고장 대수 추이 | 1 | 203건 중 상당수가 "Non télé-surveillé"(학교·복지시설) [확인됨 2건 표본]. 주제가 대시보드와 약함 |

data.gouv.fr에서 `q=paris`, `frequency=daily` 검색(387건) 상위 20건에는 위보다 나은 파리 일일 데이터가 없었다. 대부분 갱신이 멈췄거나 라이선스가 `notspecified`다 [확인됨, 상위 20건만]. 공유 킥보드·자전거 GBFS(Lime, Voi 등)는 있으나 Vélib'과 겹친다.

## 교통 장애의 키 없는 대체

- 새 공식 소스는 없다. 지난 재조사(`2026-12-20-transport-keyless-recheck.md`) 결론과 같다.
- `chantiers-perturbants`와 `comptages-routiers-permanents`는 **도로** 정보다. 메트로·RER 장애를 대신하지 못한다. 교통 탭 DEMO는 그대로 두고, 별도 차트로만 고려한다.

## 추천 1~3위

1. **복합 교통수단 계수** (`comptage-multimodal-comptages`)
   - D-1까지 매일 채워지고, 서버 집계로 30일 추이를 호출 1~2회에 바로 받는다. 이력 브랜치가 필요 없다.
   - "자전거 vs 승용차" 같은 비교가 한눈에 보여 차트 가치가 크다. 기존 Vélib' 탭과 주제가 이어진다.
   - 조건: 하루 합계가 직전 7일 중앙값보다 크게 낮으면 "데이터 부족"으로 표시하는 규칙이 필요하다 (12-11 사례).
2. **Belib' 충전기 사용률** (`belib-...-disponibilite-temps-reel`)
   - 실시간 상태만 주므로 Vélib'과 같은 스냅샷 + `data` 브랜치 이력 구조(016 결정)를 그대로 재사용한다. 집계 1회 호출.
   - 하루 2회 실행이라 시간대별 차이(오전/저녁)는 2점뿐이다. 30일 차트는 약 한 달 뒤에 찬다.
3. **도로 혼잡 비율** (`comptages-routiers-permanents`)
   - D-1, 서버 집계로 30일을 받는다. "오늘 파리 도로가 얼마나 막혔나"를 보여 준다.
   - "Inconnu" 비율이 높아서 Inconnu를 뺀 비율로 그리고, 그 사실을 화면에 적어야 한다.

자전거 계수기는 지연(약 1주)과 공식 오작동 경고 때문에 1위 데이터셋의 자전거 값으로 대신한다.

## 공통 위험

- **ODbL 동일조건**: 우리 `data` 브랜치 JSON은 파생 데이터베이스로 공개되므로 ODbL로 공개하고 "Ville de Paris" 출처를 적어야 한다 [추정, Vélib'과 같은 조건]. README "데이터 출처와 라이선스"에 추가 필요.
- **한도**: 실행당 2~5회면 1만 회 한도와 멀다. 다만 한도 단위가 공유 IP일 경우는 [미확인].
- **사생활**: 복합 계수는 열화상 카메라 + AI로 만든 집계다. 설명에 "얼굴·번호판 식별 불가"라고 적혀 있다 [확인됨 설명 문구]. 우리는 일별 합계만 쓴다.
- **시간대**: `+00:00` 표기가 실제 UTC인지 [미확인]. 일 경계가 1~2시간 어긋날 수 있다. 구현 전 원본 시각을 한 번 대조한다.

## PO 결정 필요

1. 새 탭(또는 차트)을 추가할지. 추천: 1위 복합 교통수단 계수 1개만 먼저 추가.
2. 추가한다면 기존 탭 안 차트로 넣을지, 새 탭으로 만들지 (방향 결정 = PO 승인 항목).
3. Belib'(2위)처럼 스냅샷을 쌓는 데이터를 하나 더 `data` 브랜치에 저장할지.
