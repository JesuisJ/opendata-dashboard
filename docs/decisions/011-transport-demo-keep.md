# 011. 파리 교통 운행 장애 탭은 당분간 DEMO 유지

> 파리 교통 운행 장애 탭은 실데이터 전환 조건이 충족될 때까지 DEMO로 둔다.

## 결정

- 파리 교통 운행 장애 탭(IDFM PRIM)은 당분간 **DEMO 데이터로만** 표시한다. 화면에는 항상 DEMO로 표시한다 (`docs/decisions/004-demo-sources.md`).
- 실데이터 전환은 보류한다.

## 이유

- 키 없이 쓸 수 있는 공식 소스가 확인되지 않았다. PRIM은 API 키가 필요하고, 공식 페이지 재확인은 Cloudflare 403으로 막혀 이번에 다시 확인하지 못했다.
- 현재 유일한 후보는 제3자가 올린 SNCF 일일 파일이다. 라이선스는 ODbL이고, 실시간이 아니며, SNCF 중심이다. RER 노선 포함 여부는 [미확인]이다.
- 공식 키 발급은 계정 생성이 필요하다. 무료 원칙(`docs/decisions/008-free-only.md`)과 승인 규칙에 따라 PO 승인 없이는 진행하지 않는다.
- 조사 내용: `docs/research/2026-12-18-transport-keyless.md`

## 다시 볼 조건

- PO가 PRIM 계정 생성과 키 발급을 승인한다.
- 키 없이 쓸 수 있는 실시간 공식 소스가 확인된다.

## 갱신

- [갱신 2026-12-20] PRIM 가입이 계속 실패해 DEMO로 확정했다 (`docs/decisions/017-transport-demo-final.md`).

## 날짜

2026-12-18
