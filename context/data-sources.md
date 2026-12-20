# 데이터 주제 후보

> 출처: docs/archive/INITIAL_PLAN.md 5절

상태: 1차 소스 결정 (날씨·대기질: Open-Meteo, 2026-12-17). Vélib' 채택 (현재 스냅샷, 010 결정). 결정 기록은 `docs/decisions/001-data-source.md`, `docs/decisions/010-bikes-snapshot.md`.

## 조사 결과 (2026-12-17)

| 후보 | 키 필요 | 라이선스·조건 | 상태 |
|---|---|---|---|
| Open-Meteo 날씨 | 불필요 (실제 호출 확인) | CC BY 4.0. 무료는 비상업만, 일 10,000회 | **1차 채택** |
| Open-Meteo 대기질 (EAQI, PM2.5) | 불필요 (실제 호출 확인) | CC BY 4.0 + CAMS 출처 표기 | **1차 채택** |
| IDFM 교통 장애 (PRIM) | 필요 (계정 + API 키) | Mobility License (API), Open License (정적 데이터) | DEMO 확정 (017 결정). PRIM 가입 불가 |
| Vélib' (GBFS) | 불필요 (공개 GBFS 피드, 실제 호출 확인) | ODbL (data.gouv.fr·opendata.paris.fr 확인, 2026-12-18) | **채택** (현재 스냅샷, 010 결정) |
| 파리 복합 교통수단 계수 (`comptage-multimodal-comptages`) | 불필요 (실제 호출 확인, 2026-12-20) | ODbL (opendata.paris.fr 메타데이터) | **채택** (이동량 탭, 018 결정). 일별 합계만 사용 |

상세: `docs/decisions/001-data-source.md`

## 5. 데이터 주제 (PO 결정 필요)

후보만 적는다. 새 세션이 각 데이터의 **접근 방식, API 키 필요 여부, 라이선스, 출처 표기 문구**를 조사해 보고하고, PO가 고른다.

| 후보 | 예시 | 메모 |
|---|---|---|
| 파리 교통 운행 장애 통계 | 노선별 장애 횟수, 요일별 추이 | Métro Pocket과 이어짐. 단, Métro Pocket에서 쓰려던 IDFM PRIM은 **API 키 발급이 보류되어 실제 요청을 한 번도 못 했다.** 같은 문제가 생길 수 있다 |
| 공유 자전거 현황 | Vélib 대여소별 자전거 수 추이 | GBFS 공개 표준. 키 없이 열리는지 확인 필요 → 키 없이 열림 확인, 010 결정으로 현재 스냅샷만 채택 (추이 없음) |
| 날씨, 대기질 | 도시별 기온, 미세먼지 추이 | 키 없는 공개 API가 있는지 확인 필요 |
| 기타 정부 오픈데이터 | data.gouv.fr 등 | 데이터셋별 라이선스 확인 필요 |

**교훈 (Métro Pocket):** 외부 계정이나 키가 필요한 데이터는 막힐 수 있다. **1차 버전은 키 없이 쓸 수 있는 데이터로 시작**하는 것을 권장한다. 키가 필요한 데이터는 나중에 추가한다.
