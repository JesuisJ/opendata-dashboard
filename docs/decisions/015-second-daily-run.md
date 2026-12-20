# 015. 하루 두 번째 예약 실행 (11:23 UTC)

> 날짜: 2026-12-18

첫 예약 실행(05:17 UTC)이 실패한 날에도 사이트가 갱신되도록 11:23 UTC에 한 번 더 실행한다.

## 결정

- `pages.yml`에 cron `23 11 * * *`를 추가한다. 기존 05:17 UTC 실행은 그대로 둔다.
- 두 번째 실행은 첫 실행 성공 여부와 관계없이 돈다. 성공하면 같은 날 데이터로 다시 배포하고, 자전거 스냅샷은 그 시각 값으로 바뀐다.
- 시각 선택: 05:17~11:23 UTC 사이에는 파리(UTC+1)와 서울(UTC+9)의 현지 날짜가 같아서, 두 실행 모두 도시별 30일 창이 같은 날짜로 끝난다. 15:00 UTC 이후에는 서울이 다음 날이 되어 창이 하루 어긋난다.

## 이유

- 최종 리뷰(`docs/research/2026-12-18-final-review.md`) 3번: 요청 12개 중 1개만 최종 실패해도 그날 갱신 전체가 없다. 공유 IP의 일시적 429나 Vélib' 피드 일시 중단에 대비한다.
- 무료 범위: 공개 저장소 표준 러너는 무료 (`docs/research/2026-12-18-api-actions-limits.md`). Open-Meteo 요청은 하루 10개에서 20개로 늘지만 일 한도 대비 여유가 크다.

## 관찰

- [2026-12-19] 첫 예약일: 05:17 UTC 실행이 약 5시간 31분 늦은 10:48 UTC에 시작해 성공했다. 11:50 UTC까지 11:23 UTC 실행은 시작되지 않았다. GitHub 문서: "The `schedule` event can be delayed during periods of high loads ... If the load is sufficiently high enough, some queued jobs may be dropped." (https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows). [갱신] 11:23 UTC 실행은 약 4시간 34분 늦은 15:57 UTC에 시작해 성공했다 (그날 두 실행 모두 성공, 이력은 첫 값 유지). 예약 시각은 보장되지 않으므로 화면의 갱신 시각과 36시간 경고(최종 리뷰 2번)가 기준이다.

## 날짜

- 2026-12-18: PO 결정 (최종 리뷰 3번 추천안).
