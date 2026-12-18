# Open-Meteo 값은 측정값인가 모델 값인가

최종 리뷰 12번 확인: 사이트가 쓰는 Open-Meteo 날씨·대기질 값의 성격 (조사일 2026-12-18).

## 확인 방법

- 공식 문서 2개를 읽었다. API 호출 없음.
  - https://open-meteo.com/en/docs
  - https://open-meteo.com/en/docs/air-quality-api

## 확인된 사실

- **날씨 (Forecast API, `past_days`):** 과거 날짜 값은 "archived forecasts"(보관된 예보)라고 적혀 있다. 데이터 출처 절은 여러 국가 기상청의 "weather model output"을 이어 붙인 시계열이라고 설명한다. 관측소 측정값을 쓴다는 말은 없다.
- **일별 값:** "simple 24 hour aggregation from hourly values" (시간별 값의 24시간 집계).
- **대기질 (Air Quality API):** "Forecast is based on the 11 kilometre CAMS European air quality forecast and the 45 kilometre CAMS global atmospheric composition forecasts." PM2.5는 지상 10m 농도 모델 값이고, `european_aqi`는 개별 오염물질 지수 중 최댓값이다. 관측소 언급 없음.
- [미확인] 대기질 `past_days` 값이 예보 보관값인지 재분석(Reanalysis) 값인지는 문서에 없다. 둘 다 모델 값이라는 결론은 같다.

## 결론

- 사이트의 날씨·대기질 값은 **모델 값**이다. README가 "실제 측정값"처럼 읽히지 않도록 표현을 고쳤다.
