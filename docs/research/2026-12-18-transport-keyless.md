# 자료조사 기록: 파리 교통 장애 데이터, 키 없이 쓸 수 있는가 (2026-12-18)

> 조사만 한 기록이다. 방향은 정하지 않았다. 키 없이 가능한 후보는 1건(제3자 SNCF 일별 파일)이고, 공식 IDFM 장애 데이터는 이번 조사에서 확인하지 못했다.

## 조사 범위

- 기준: `docs/decisions/004-demo-sources.md` (교통 장애는 1차 버전에서 DEMO), `docs/research/2026-12-17-data-and-platform.md` (PRIM은 키 필요로 보류), `config/transport_lines.json` (대상 노선: 메트로 1, 4, 6, 9, 13 / RER A, B).
- 허용 호스트만 조회했다: data.gouv.fr API, opendata.paris.fr API, prim.iledefrance-mobilites.fr.
- 키 발급, 계정 등록은 하지 않았다.

## 후보 표

| 이름 | URL | 키 필요 여부 | 라이선스 | 갱신 / 실시간성 | 확인 수준 |
|---|---|---|---|---|---|
| Alertes et perturbations SNCF, jour par jour (Train Nomade, 제3자) | 데이터셋: https://www.data.gouv.fr/datasets/alertes-et-perturbations-sncf-jour-par-jour-texte-cause-trains-et-gares-concernes , CSV 리소스: https://api.trainnomade.fr/donnees/v1/perturbations-dernier-jour.csv | 메타데이터에 키 언급 없음. 실제 CSV 내려받기는 하지 않아 [미확인] | odc-odbl (ODbL). 조건 원문은 [미확인] | 매일 03시에 전날 파일 공개. 일 단위 파일이며 실시간 조회는 아님. 기간은 2026-11-21 이후 | data.gouv 메타데이터 직접 확인. 내용은 SNCF 실시간 알림을 제3자가 모은 것 |
| Perturbations des transports dues aux grèves et manifestations, tous réseaux (radarmanif) | https://radarmanif.fr/api/v1/perturbations (data.gouv 리소스 목록에 있음) | [미확인] | odc-odbl | data.gouv 기준 continuous. 실제 호출은 하지 않음 | 검색 결과 메타데이터만 확인. 대상은 파업·시위 중심으로 보임 [미확인] |
| IDFM / PRIM 교통 장애 (공식) | https://prim.iledefrance-mobilites.fr/ | 이번 조사에서 확인 못 함 (Cloudflare 차단 페이지만 받음). 이전 기록(2026-12-17)에는 키 필요로 되어 있음 | [미확인] | [미확인] | 이번 조사 실패. 이전 기록은 검색 요약 기준 |

## 조사 결과 (확인된 사실)

1. data.gouv.fr 검색 `perturbations trafic`은 결과 0건. 검색어 `perturbations`는 14건이었고, IDFM, RATP 공식 장애 데이터는 없었다.
2. data.gouv.fr 검색 `info trafic IDFM`은 결과 0건.
3. 검색 결과 중 교통 관련이지만 파리 대상이 아닌 것: ilévia (릴), 대중교통 perturbation 데이터 (AMP, 마르세유). 이번 비교에서 제외했다.
4. opendata.paris.fr: 키워드 `perturbation`은 489건이 나왔지만 상위 20건은 교통과 무관했다. `RATP trafic`도 같은 결과 목록이었다. 교통 장애 데이터셋은 찾지 못했다. 나머지 469건은 [미확인].
5. data.iledefrance-mobilites.fr: 프록시가 403으로 차단했다. 이 호스트는 허용 목록에 없었고, 한 번 시도한 것은 실수였다. 이후 재시도하지 않았다. 내용은 [미확인].
6. prim.iledefrance-mobilites.fr 루트 페이지와 `/fr/apis/idfm-disruptions-bulk` 페이지 모두 403 (Cloudflare "Attention Required"). 키 필요 여부는 이번에 확인하지 못했다.

## 비교 (중립)

| 구분 | 키 없이 가능 | 공식 여부 | 대상 범위 | 갱신 | 주의점 |
|---|---|---|---|---|---|
| A. Train Nomade SNCF 일별 파일 | 메타데이터 기준 키 언급 없음 [미확인: 실제 다운로드] | 제3자 가공 | SNCF 알림 중심. RER A, B 포함 여부 [미확인] | 일 단위 (실시간 아님) | ODbL 조건, 제3자 안정성 미검증 |
| B. IDFM PRIM 공식 장애 API | 이전 기록 기준 키 필요 (이번 재확인 실패) | 공식 (IDFM) | 메트로, RER, 버스 (범위 [미확인]) | [미확인] | 키 발급이 필요하면 무료 원칙 안에서만 가능한지 별도 확인 필요 |
| C. DEMO 유지 (004 결정) | 해당 없음 | - | - | - | 실데이터 없음 |

## 판단이 필요한 항목 (결정하지 않음)

- ODbL 적용 조건: 출처 표기와 파생 데이터의 공유 조건이 우리 프로젝트에 적용되는지는 법적 판단이 필요하다. PO 확인 대상이다.
- 방향 선택: A, B, C 중 무엇을 택할지는 PO가 정한다.
- PRIM 키 요구 여부와 조건: 직접 확인이 필요하다. Cloudflare 차단 때문에 이번에는 확인하지 못했다.

## 관련 기록

- 교통 DEMO 결정: [docs/decisions/004-demo-sources.md](../decisions/004-demo-sources.md)
- 이전 자료조사: [docs/research/2026-12-17-data-and-platform.md](2026-12-17-data-and-platform.md)
- 대상 노선 설정: `config/transport_lines.json`
