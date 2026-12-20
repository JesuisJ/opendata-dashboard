# 010. 공유 자전거는 Vélib' GBFS 현재 스냅샷 (실데이터)

> 날짜: 2026-12-18

## 결정

- 자전거 섹션 DEMO(004)를 Vélib' GBFS 실데이터 **스냅샷**으로 바꾼다 (PO 승인, 조사 문서의 선택지 1).
- 매 빌드에서 `station_information.json`과 `station_status.json`을 1번씩(총 2회) 받아 `station_id`로 합치고, 그 시점의 합계·종류별(일반/전기)·비어 있음/가득 참 비율·자전거가 많은 상위 10개 대여소만 보여준다.
- 추세, 누적 저장, 봇 커밋은 하지 않는다. 키 없음, 무료.
- `--demo` 빌드는 계속 DEMO 자전거 스냅샷(가상 대여소 5곳)을 만든다. 실데이터 실행에서는 `demo: false`, 소스 이름 `gbfs-velib`.
- JSON `schema_version`을 2에서 3으로 올린다 (bikes 섹션 구조가 호환되지 않게 바뀜).

## 제외 규칙

- `is_installed` 또는 `is_renting`이 1이 아닌 정류소.
- `last_reported`가 피드 시각(`lastUpdatedOther`)보다 24시간 넘게 오래된 정류소 (조사에서 중앙값 약 37분, 일부는 수년 전). 24시간은 구현 결정이다.
- `station_information`에 없거나, 용량이 0 이하이거나, 자전거 종류 수를 읽을 수 없는 정류소.
- [갱신 2026-12-18] 피드 시각이 실행 시각보다 24시간 넘게 오래되면 실행 전체 실패 (최종 리뷰 5번).
- [갱신 2026-12-20] 실데이터 스냅샷에 범위 검사(피드 규모, 제외 비율, 자전거 합계, 전기 비율)를 하고 벗어나면 실행 전체 실패. 기준값은 `transform/bikes_checks.py`, 3회 관측 기반 [추정].
- 제외 수는 화면에 표시한다. 429 등 요청 실패 시 실행 전체가 실패하고 우회하지 않는다.

## 이유

- 하루 1회 실행으로는 30일 추세를 만들 수 없고, 누적 저장은 설계 변경이 필요하다 (`docs/research/2026-12-18-velib-gbfs.md`).
- 키 없이, 개인정보 없이 실데이터를 보여줄 수 있다.

## 라이선스 (2026-12-18 확인)

- 데이터셋 "Vélib - Vélos et bornes - Disponibilité temps réel" (발행: Ville de Paris / Vélib' Métropole)의 "Flux GBFS" 리소스. 라이선스: ODbL https://opendatacommons.org/licenses/odbl/ (data.gouv.fr API, opendata.paris.fr API로 확인).
- 출처 표기: "Données Vélib' Métropole / Ville de Paris, ODbL" (README, 화면 문구).
- ODbL은 출처 표기를 요구한다. 사이트는 집계값(counts)만 게시한다. 집계값만 게시, 재배포 의무는 PO 확인 필요.
- [갱신 2026-12-18] PO 결정: 공유 조건(share-alike) 해당 여부를 따지지 않고, 게시하는 자전거 수치(`dashboard.json`의 `bikes` 부분)를 ODbL로 제공한다고 README에 적는다.

## 갱신

- [갱신 2026-12-18] 일별 전체 요약을 `data` 브랜치에 쌓기로 했다 (016 결정). 화면의 대여소 값은 여전히 현재 스냅샷이다.

## 미확인

- 피드의 실제 갱신 주기 (`ttl` 3600의 의미): [미확인].
