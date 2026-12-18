# Vélib' GBFS 피드 조사

Vélib' Métropole 공개 GBFS 피드를 키 없이 읽을 수 있는지, 어떤 필드가 있는지, 현재 설계(스냅샷만, 누적 저장 없음)에 맞는지 확인한 결과 (조사일 2026-12-18).

## 확인 방법

- 읽기 전용 GET/HEAD 6회 (gbfs, system_information, station_information, station_status, gzip 크기 확인 1회, HEAD 1회). 키·계정·반복 호출 없음.
- 원본 응답은 저장소에 저장하지 않았다.
- 호스트: `velib-metropole-opendata.smovengo.cloud`, 경로: `/opendata/Velib_Metropole/`

## 확인된 사실

| 항목 | 결과 |
|---|---|
| 접근 | 6회 모두 HTTP 200. 키·인증 불필요. 차단·429 없음 |
| `gbfs.json` | 574 B. feeds 4개: gbfs, system_information, station_information, station_status (언어 `en`만) |
| `system_information.json` | 137 B. `system_id: Paris`, 시간대 `Europe/Paris`, `url` 빈 값 |
| `station_information.json` | 약 285 KB (284,802 B). 정류소 1,525개 |
| `station_status.json` | 약 466 KB (465,791 B). 정류소 1,525개. gzip 요청 시 약 30 KB |
| 최상위 필드 | `lastUpdatedOther`(Unix 초), `ttl`, `data` |
| `ttl` | 4개 피드 모두 3600 (표준 GBFS 의미로는 1시간) |

### 필드

- `station_information`: `station_id`, `stationCode`, `name`, `lat`, `lon`, `capacity`, `rental_methods`, `station_opening_hours`(조사 시 null)
- `station_status`: `station_id`, `num_bikes_available`, `num_docks_available`, `num_bikes_available_types`(mechanical/ebike 구분), `is_installed`, `is_renting`, `is_returning`, `last_reported`, `stationCode`, 그리고 같은 값의 camelCase 중복 필드(`numBikesAvailable`, `numDocksAvailable`)
- `station_id`로 두 피드를 조인할 수 있다 (같은 정류소 1건에서 값 일치 확인).

### 갱신 주기 (부분 확인)

- 조사 시점 `lastUpdatedOther`는 요청 시각과 약 11초 차이였다. 즉 피드 자체는 최신 상태로 보인다.
- 정류소별 `last_reported`는 `lastUpdatedOther`보다 중앙값 약 37분, 90백분위 약 42분 전이었다. 단일 시점 관측이다.
- `ttl` 3600이 실제 갱신 주기인지는 1회 관측으로 알 수 없다 (반복 호출 금지 조건). 실제 주기: [미확인]

### 스냅샷 합계 (조사 시점 1회)

- 이용 가능 자전거 합계 16,471, 빈 거치대 합계 29,017
- `is_renting`이 0인 정류소 127개
- `last_reported`가 극단적으로 오래된 정류소가 있었다 (최대 약 5.8년 전). 오래된 값 필터링이 필요할 수 있다.

## 라이선스

- 응답 본문과 헤더에는 라이선스 문구가 없었다 (`system_information`에 `url`도 비어 있음).
- 확인 (2026-12-18, data.gouv.fr API와 opendata.paris.fr API): `gbfs.json` 피드 URL은 데이터셋 "Vélib - Vélos et bornes - Disponibilité temps réel"의 "Flux GBFS" 리소스로 등록되어 있다. 발행: Ville de Paris / Vélib' Métropole. 라이선스: Open Database License (ODbL), https://opendatacommons.org/licenses/odbl/
- ODbL은 출처 표기를 요구한다. 공유 조건(share-alike)은 공개하는 개작 데이터베이스에 적용된다. 사이트는 집계값만 게시하므로 이 조건이 적용되는지 여부는 결론 내리지 않았다. 집계값만 게시, 재배포 의무는 PO 확인 필요.
- 출처 표기 문구: "Données Vélib' Métropole / Ville de Paris, ODbL".

## 설계 적합성 분석

현재 설계: 매일 예약 실행, 정적 사이트, 스냅샷만 사용, 누적 저장 없음, 봇 커밋 없음.

- 적합한 점: 키 없음(1차 버전 규칙 충족), 무료, 개인정보 없음(정류소 위치와 수량만), JSON이라 파싱이 단순함, 필드가 필요한 항목(자전거 수, 빈 거치대, 용량, 위경도)을 모두 포함.
- 한계: 이 피드는 현재 상태 스냅샷만 준다. 과거 값 API가 없다 ([미확인]이지만 피드 목록에 없음). 하루 1회 실행에서 얻는 값은 그 시각의 단면 1개이므로 30일 추세 그래프를 만들 수 없다. 누적 저장과 봇 커밋이 없다는 전제 아래에서는 시계열이 생기지 않는다.
- 하루 1회 스냅샷은 실행 시각에 따라 값이 크게 달라진다 (출퇴근 시간 vs 새벽). 하루 대표값으로 쓰기 어렵다.

### PO가 고를 수 있는 선택지 (방향 결정은 하지 않음)

1. 스냅샷 대시보드: 현재 정류소별 자전거/거치대 지도·분포·상위 10개 등 단면 그래프만 만든다. 설계 변경 없음. 추세는 포기한다.
2. 누적 저장 허용: 실행마다 요약값(예: 구/지역별 합계)을 저장소에 커밋하거나 별도 브랜치에 저장해 30일 추세를 만든다. 봇 커밋 금지 규칙과 설계 변경이 필요하다. 저장소 용량·히스토리 증가 확인 필요.
3. 누적 저장 허용 (Actions 캐시/아티팩트): 무료 한도와 보존 기간 제약이 있다 (보존 한도 [미확인], `context/github-limits.md` 확인 필요). 안정성은 낮다.
4. 추세가 있는 다른 데이터로 교체: 자체 이력을 제공하는 공공 데이터(`context/data-sources.md` 후보 재검토).
5. 혼합: Vélib' 스냅샷 + 이력을 제공하는 다른 데이터를 한 대시보드에 둔다.

## 다음 확인 후보

- Vélib' 이용 조건·라이선스 (공식 문서)
- 갱신 주기 실측 (허용된다면 최소 횟수의 간격 관측)
- 선택지 2·3을 고를 경우 GitHub 무료 한도 확인
