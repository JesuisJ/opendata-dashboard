# Open-Meteo 호출 계산과 GitHub Actions 한도 확인

구현 설계 §4-1·§9에 [미확인]으로 남은 한도 항목을 공식 문서로 확인한 결과 (조사일 2026-12-18).

## 확인 방법

- 공식 페이지 5개를 읽었다 (아래 출처). API 호출, 계정, 결제 정보 입력 없음.

## 1. Open-Meteo 무료 API 호출 계산

- 보통 HTTP 요청 1개 = 호출 1회. 단 **변수 10개 초과** 또는 **한 지점에서 2주 초과 기간**을 요청하면 여러 회로 센다 (소수 단위).
- 공식 예시: "2주 + 변수 15개 = 1.5회", "4주 = 3.0회". 정확한 계산식은 페이지에 없다.
- 무료 한도: 분당 600, 시간당 5,000, 일 10,000, 월 300,000회. 한도는 IP 주소와 앱 단위로 적용된다.
- 출처: https://open-meteo.com/en/pricing ("How is one API call defined?"), https://open-meteo.com/en/terms

### 이 프로젝트에 대한 영향

- 요청 1개가 32일(`past_days=31` + 오늘)을 받으므로 1회가 아니라 **여러 회로 계산된다.** 4주가 3.0회라는 예시로 보아 요청 1개당 약 3회 이상으로 보인다 (계산식이 없어 정확한 값은 [미확인]).
- 하루 요청 10개(재시도 최악 30개)라 가중치를 넉넉히 잡아도 일 10,000회와 비교하면 매우 작다. 다만 Actions 공유 IP에서는 다른 사용자의 호출과 한도를 나눠 쓸 수 있다는 점은 그대로다 (추론, 429 관찰은 예약 실행 로그로 계속 확인).

## 2. GitHub Actions

- **공개 저장소의 표준 러너는 무료**이며 포함 사용량을 줄이지 않는다. 대형 러너(larger runners)는 공개 저장소에서도 과금된다. 이 프로젝트는 `ubuntu-latest` 표준 러너만 쓴다.
  - 출처: https://docs.github.com/en/billing/managing-billing-for-your-products/managing-billing-for-github-actions/about-billing-for-github-actions
- **예약 실행 자동 중지:** 공개 저장소에서 60일 동안 저장소 활동이 없으면 예약 워크플로가 자동으로 꺼진다.
  - 출처: https://docs.github.com/en/actions/using-workflows/disabling-and-enabling-a-workflow
- **Actions 캐시:** 7일 넘게 쓰지 않은 캐시 항목은 삭제된다. 저장소당 기본 총량 10GB, 넘으면 가장 오래 안 쓴 것부터 삭제된다. (이력 저장 방식 결정 때 참고: 매일 쓰면 7일 규칙에는 걸리지 않지만 삭제 가능성이 있는 저장소다.)
  - 출처: https://docs.github.com/en/actions/using-workflows/caching-dependencies-to-speed-up-workflows

## 결론

- 무료 범위 안이다 (008 결정 충족). 표준 러너만 쓰는 한 Actions 비용은 없다.
- Open-Meteo 호출은 요청 수보다 크게 계산되지만 한도 대비 여유가 크다. 정확한 가중치는 [미확인]으로 남긴다.
- 남은 확인: Actions 공유 IP의 429 여부 (예약 실행 로그).
