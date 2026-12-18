# 이력(history) 저장 방식 비교

> 한 줄 요약: Vélib' 일별 요약 1줄/일을 쌓는 방법 6가지를 비교했고, **별도 `data` 브랜치에 봇 커밋(월별 파일, 같은 날은 첫 값 유지)**을 추천한다. 쓰기 권한은 저장 전용 job 하나에만 준다.

- 작성: architect, 2026-12-18. 문서 조사만 했고 코드·워크플로는 바꾸지 않았다.
- 배경: 지금 자전거 섹션은 Vélib' GBFS 현재 스냅샷 1개뿐이라 추이가 없다 (010 결정, 구현 설계 §10-2 위험 1 "이력 없음"). §5의 "매 실행 덮어쓰기, 봇 커밋 없음"은 이 문제 때문에 재검토 대상으로 남아 있다. 교통은 DEMO(011)라 이력 대상이 아니다.
- 표기: **[확인됨]** = 아래 출처의 공식 문서를 이 세션(2026-12-18)에서 읽어 확인. **[관찰]** = 이 저장소를 GitHub API로 읽기 전용 조회한 결과. **[추정]** = 계산이나 추론. **[미확인]** = 확인하지 않음.

## 1. 확인한 사실

| 항목 | 내용 | 표기 |
|---|---|---|
| 60일 무활동 | "공개 저장소에서 60일 동안 저장소 활동이 없으면 예약 워크플로가 자동으로 꺼진다." 무엇이 "활동"인지(봇 커밋 포함 여부)는 문서에 없다 | [확인됨] / 정의 [미확인] |
| GITHUB_TOKEN 이벤트 | GITHUB_TOKEN으로 생긴 이벤트는 새 워크플로 실행을 만들지 않는다. 예외: `workflow_dispatch`, `repository_dispatch`, PR(승인 대기) | [확인됨] |
| GITHUB_TOKEN 수명 | job이 끝나면 만료 (GitHub 호스트 러너 최대 6시간) | [확인됨] |
| Actions cache | 7일 넘게 안 쓰면 삭제, 저장소당 기본 10GB 넘으면 오래 안 쓴 것부터 삭제, 기존 캐시 내용은 바꿀 수 없음(새 키로 저장), 현재 브랜치와 기본 브랜치 캐시만 복원 | [확인됨] |
| Release 첨부 | 릴리스당 첨부 1,000개, 파일당 2GiB 미만, 총량·대역폭 제한 없음 | [확인됨] |
| 저장소 크기 | 1GB 미만 권장, 5GB 미만 강력 권장. 파일 50MiB 경고, 100MiB 차단 | [확인됨] |
| Pages | 게시 사이트 1GB 이하, 월 100GB 소프트 한도, 배포 10분 제한. 시간당 10회 빌드 한도는 사용자 정의 Actions 워크플로에는 적용 안 됨 | [확인됨] |
| 표준 러너 비용 | 공개 저장소 표준 러너 무료 (`2026-12-18-api-actions-limits.md`) | [확인됨] |
| main 보호 | 저장소 ruleset `protect-main`: 대상 기본 브랜치만, 삭제 금지, force-push 금지, PR 필수, 상태 검사 `test` 필수, 우회 actor 없음 | [관찰] |
| `data` 브랜치 보호 | 위 ruleset 대상이 기본 브랜치뿐이라 다른 브랜치는 보호되지 않는다 | [관찰] |
| 저장소 크기 | API `size` 69,072 KB (약 67MB), 공개 | [관찰] |
| 저장소 Actions 권한 설정(기본 토큰 권한) | 프록시가 막아 조회하지 못함. job에 `contents: write`를 적으면 쓰기 토큰이 나오는지 | [미확인] |

출처 (2026-12-18 확인):
- https://docs.github.com/en/actions/using-workflows/disabling-and-enabling-a-workflow
- https://docs.github.com/en/actions/concepts/security/github_token
- https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching
- https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
- https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits

## 2. 무엇을 쌓을지 (제안)

- 대상: Vélib' 일별 요약만. 날씨·대기질은 Open-Meteo가 과거 31일을 주므로 쌓지 않는다. DEMO 데이터(교통, `--demo` 자전거)는 절대 쌓지 않는다.
- 1줄 = 1일, JSON Lines. 필드: `date`(파리 현지 날짜), `as_of`(피드 시각 UTC), `stations`, `bikes`, `mechanical`, `ebike`, `docks`, `empty_stations`, `full_stations`, `excluded_stations`. 모두 지금 `summarize_snapshot`과 `bikes` 섹션에 이미 있는 값이다. 정류소별 값과 이름은 넣지 않는다 (개인정보 없음, 크기 최소).
- 파일: 월 1개 (`velib/2026-12.jsonl`). 한 파일이 31줄을 넘지 않아 커밋마다 새로 저장되는 크기가 작다.
- 예상 크기 [추정]: 예시 1줄을 직렬화하면 207 B (줄바꿈 포함). 1년 약 76 KB, 5년 약 380 KB. Git은 커밋마다 그 달 파일 전체를 새 객체로 저장하므로 압축 전 누적은 1년 약 1.2 MB(월 31줄 기준 합)이고, zlib·pack 델타 압축 뒤에는 이보다 훨씬 작다. 커밋·트리 객체가 하루 1세트(수백 B) 더해진다. 현재 저장소 약 67MB와 1GB 권장 대비 무시할 수준이다.

## 3. 비교표

| 기준 | ① `data` 브랜치 봇 커밋 | ② 배포된 사이트의 지난 파일 읽기 | ③ Actions cache | ④ Release 첨부 | ⑤ Actions artifact (추가) | ⑥ 별도 데이터 저장소 (추가) |
|---|---|---|---|---|---|---|
| 무료 | 예 | 예 | 예 (10GB) | 예 | 예 [보존 기간 미확인] | 예 |
| 유실 위험 | 낮음. 브랜치 삭제·force-push만 위험 (보호 규칙으로 막을 수 있음) | 중간. 잘못된 배포 1번이면 그 뒤로 계속 이어짐. Pages CDN이 이전 파일을 주면 최근 줄이 빠질 수 있음 [미확인: 캐시 시간] | 높음. 7일 미사용·10GB 초과 시 삭제. 60일 정지 뒤 재개하면 이미 사라짐 | 중간. 교체(삭제→업로드) 사이 실패 시 유실, 덮어쓰면 과거본 없음 | 높음. 보존 기간이 지나면 삭제 [미확인: 기간] | 낮음 |
| 복구 | 쉬움. 커밋마다 전체 이력, `git revert`로 되돌림 | 어려움. 과거 배포본이 남지 않음 [미확인: Pages 아티팩트 보존] | 불가 | 날짜별 첨부를 남기면 가능 (1,000개 한도, 약 2.7년) | 불가 | 쉬움 (①과 같음) |
| 권한 변경 | 저장 job 하나에 `contents: write` 추가 | 없음 (빌드가 Pages 주소 1곳을 GET) | 없음 [미확인: 저장에 추가 권한 불필요] | `contents: write` (릴리스 API) [미확인] | 이전 실행 아티팩트 읽기에 `actions: read` [미확인] | PAT 또는 GitHub App 토큰 필요 → 비밀 등록, 외부 권한 (approval.md) |
| 보안 | 쓰기 토큰은 외부 데이터 처리와 분리된 job에만. main은 ruleset으로 봇 push 차단 예상 [미확인: 실제 시도 안 함] | 쓰기 권한 없음. 단 사이트 파일을 입력으로 신뢰해야 함 | 영향 적음 | ①과 비슷, 태그 1개 추가 | 영향 적음 | 장기 토큰 관리 부담이 가장 큼 |
| 저장소 크기 | 1년 수백 KB 이하 [추정] | 0 | 0 | 0 (첨부는 Git 밖) | 0 | 다른 저장소 |
| 구현 복잡도 | 중간. Python: 읽기·덮어쓰기·창 자르기 함수 4~5개. 워크플로: job 1개 추가 | 낮음~중간. Python은 ①과 비슷, 워크플로 변경 작음. 첫 실행·404 처리 필요 | 중간. 키를 매번 새로 만들고 prefix로 복원 | 중간~높음. `gh release` 업로드·교체 단계 | 중간 | 높음 |
| 하루 2회 실행 중복 | 날짜 키로 처리. 같은 날 두 번째 성공 실행은 줄을 바꾸지 않음 → 커밋 없음 | 같은 방식 | 같은 방식, 단 캐시가 실행마다 늘어남 | 같은 방식 | 같은 방식 | 같은 방식 |
| 60일 무활동 | 봇 커밋이 "활동"으로 세어지면 예약 실행이 영원히 안 꺼질 수 있다 [미확인] | 관계없음 | 관계없음. 단 정지 뒤 캐시 소실 | 관계없음 [미확인] | 관계없음 | 이 저장소와 관계없음 |
| main 보호 | 충돌 없음 (main은 그대로). `data`는 별도 보호 규칙 필요 | 충돌 없음 | 충돌 없음 | 충돌 없음 | 충돌 없음 | 충돌 없음 |
| 이력 공개·확인 | 저장소에서 누구나 원본 줄을 볼 수 있음 | 사이트에서만 | 안 보임 | 릴리스 페이지 | 안 보임 | 다른 저장소 |

- main에 직접 커밋하는 방식은 뺐다. ruleset이 PR과 `test` 검사를 요구해 봇이 매일 PR을 만들고 PO가 병합해야 하므로 맞지 않는다 [관찰].

## 4. 추천: ① `data` 브랜치 봇 커밋

이유:
1. 유실과 복구가 가장 낫다. 커밋 하나하나가 백업이라 잘못된 줄은 `git revert`로 되돌린다. ③⑤는 GitHub가 지우는 저장소이고, ②는 한 번 잘못 배포되면 되돌릴 원본이 없다.
2. 무료이고 크기 증가가 무시할 수준이다 (1년 수백 KB 이하 [추정]). `actions/checkout`은 지정한 ref만 얕게 받으므로 빌드 시간에도 영향이 거의 없다.
3. 권한 증가를 job 하나로 가둘 수 있다. 외부 데이터를 처리하는 build job은 지금처럼 `contents: read`만 쓰고, 쓰기는 외부 데이터를 다루지 않는 저장 job만 한다. main은 기존 ruleset으로 계속 보호된다.
4. 이력이 저장소에 공개 파일로 남아 PO가 폰에서 바로 확인할 수 있다.

차선: ② (권한 변경이 싫다면). 대가는 복구 불가와 CDN 캐시로 인한 줄 누락 위험이다.

위험과 대응:
- 60일 규칙: 봇 커밋이 활동으로 세어지면 예약 실행이 자동으로 안 꺼진다 [미확인]. 설계 §9의 "자동 유지 우회 안 함"은 일부러 유지용 커밋을 만들지 말라는 뜻이고, 이 커밋은 데이터 저장이 목적이라 우회는 아니라고 본다. 다만 결과는 같을 수 있으므로 PO 결정 항목으로 둔다.
- `data` 브랜치 삭제·force-push: 지금 ruleset은 main만 보호한다 [관찰]. `data`에 삭제 금지·force-push 금지 규칙을 추가하면 봇의 일반 push는 되고 유실은 막힌다 (설정 변경이라 PO 승인 필요).
- 브랜치 이름 규칙: `claude/<주제>` 규칙의 예외가 된다. 사람이 작업하는 브랜치가 아니라 데이터 전용이라는 점을 `git-workflow.md`에 한 줄 적는다.
- 커밋 작성자: `github-actions[bot]` noreply 주소만 쓴다 (커밋 규칙 충족). 이 커밋은 GITHUB_TOKEN이라 다른 워크플로를 실행시키지 않는다 [확인됨].

## 5. 추천안 구현 개요 (코드 없음)

### 5-1. 같은 날 처리 규칙

- 키: `as_of`를 파리 현지 날짜로 바꾼 `date`.
- 규칙: **같은 날짜 줄이 이미 있으면 바꾸지 않는다 (첫 값 유지).** 05:17 UTC(파리 06:17) 실행이 성공한 날은 늘 같은 시각대 값이 남는다. 첫 실행이 실패한 날만 11:23 UTC(파리 12:23) 값이 남고, `as_of`로 구분해 표에 시각을 보여준다. Vélib' 조사에서 실행 시각에 따라 값이 크게 달라질 수 있다고 본 점을 반영했다 (`2026-12-18-velib-gbfs.md`).
- 수동 실행(`workflow_dispatch`)도 같은 규칙이라 이미 있는 날은 바뀌지 않는다. 같은 줄이면 파일 변화가 없어 커밋하지 않는다.
- 두 실행이 겹치지 않는 것은 기존 `concurrency: group: pages` (취소 없음)가 보장한다.

### 5-2. 워크플로 흐름 (`pages.yml`, PO 승인 후 변경)

1. build job (`contents: read` 유지): main 체크아웃 → `data` 브랜치를 `build/history-in/`에 체크아웃 → 파이프라인이 이력을 읽고 오늘 줄을 더해 `_site/`(화면용)와 `build/history-out/`(저장용)에 쓴다 → Pages 아티팩트 업로드 → 저장용 파일을 일반 아티팩트로 업로드.
   - `data` 브랜치가 없거나 읽기에 실패하면 **실행 전체 실패**. 빈 이력으로 조용히 다시 시작하지 않는다 (유실 방지).
2. deploy job: 변경 없음.
3. save-history job (신규, `needs: deploy`, main에서만, `permissions: contents: write`만): `data` 브랜치 체크아웃 → 저장용 아티팩트 받기 → 변화가 없으면 종료 → 커밋 → 일반 push. push가 거절되면 실패로 끝내고 force-push하지 않는다.
   - 배포가 성공한 뒤에만 저장해서 사이트와 저장본이 어긋나지 않는다. 저장이 실패하면 다음 실행이 그날 값을 다시 만든다.
   - 새로 쓰는 액션(`upload-artifact`, `download-artifact`)도 기존처럼 커밋 SHA로 고정한다.
4. 처음 한 번: 빈 `data` 브랜치(README 1개)를 만든다 (PO 승인 후).

### 5-3. Python 파일과 함수 (각 30줄 이내, 파일 역할 하나)

| 파일 | 역할 | 함수 |
|---|---|---|
| `src/dashboard/store/history_file.py` (신규) | 이력 파일 읽기·쓰기만 | `read_history(dir) -> list[dict]` (월 파일 전부 읽기, 줄 파싱), `write_month_files(dir, records)` (월별로 나눠 원자적 쓰기, `render/write_json.py` 방식 재사용) |
| `src/dashboard/transform/history.py` (신규) | 계산만 | `make_daily_record(section, local_date) -> dict`, `validate_history(records)` (필드·타입·날짜 중복 검사, 실패 시 실행 실패), `add_first_wins(records, record) -> list`, `last_days(records, today, days) -> list` |
| `src/dashboard/history_flow.py` (신규) | 순서 연결만 | `build_bikes_history(history_in, history_out, bikes_section, today) -> list` (읽기 → 검사 → 더하기 → 쓰기 → 30일 창) |
| `src/dashboard/render/view.py` | 화면 구조 | `build_bikes_history_section(records, demo=False)` 추가. DEMO 빌드는 이력을 만들지 않거나 `demo: true` 고정 DEMO 이력을 쓴다 |
| `src/dashboard/pipeline.py` | CLI | `--history-in`, `--history-out` 인자. 실데이터 자전거일 때만 이력 단계 호출 |
| `site/js/charts_bikes.js`, `site/i18n/*.json` | 화면 | 30일 추이 선 그래프 1개(자전거 수, 빈·가득 대여소 수) + 표로 보기, "누적 N일" 문구, 시각 표시. EN/FR/KO 키 추가 |
| `tests/test_history_file.py`, `tests/test_history.py`, `tests/test_history_flow.py` (신규), `tests/test_pipeline.py` | 테스트 | 첫 값 유지, 날짜 중복 오류, 월 경계, 빈 디렉터리 실패, DEMO 미저장, 30일 창 |

- `dashboard.json`에 `bikes_history` 섹션을 더하고 `schema_version`을 3에서 4로 올린다 (섹션 추가는 구현 결정, 보고에 한 줄).
- README "데이터 출처와 라이선스"에 이력 파일도 같은 ODbL 표기로 게시한다고 추가한다 (README 데이터·라이선스 변경이라 PO 병합).

## 6. PO 결정 필요 (추천 먼저)

1. 이력 저장은 ① `data` 브랜치 봇 커밋으로 할 것을 추천합니다 (차선은 ② 배포 사이트 읽기).
2. 저장 전용 job 하나에만 `contents: write`를 주는 권한 변경을 승인해 주시길 추천합니다 (build·deploy job 권한은 그대로).
3. `data` 브랜치에 삭제 금지·force-push 금지 ruleset을 추가할 것을 추천합니다 (PO가 Settings에서 직접 하거나 승인 후 Claude가 안내).
4. 봇 커밋 때문에 60일 무활동 자동 정지가 일어나지 않을 수 있는 점을 받아들일 것을 추천합니다 [미확인: 봇 커밋이 활동으로 세어지는지].
5. 같은 날 두 번째 실행은 이력을 바꾸지 않는 "첫 값 유지" 규칙을 추천합니다 (대안: 마지막 값 유지).
6. 쌓는 범위는 Vélib' 일별 요약 1줄/일(정류소별 값 없음)로 시작할 것을 추천합니다.
7. 데이터 전용 브랜치 이름은 `data`로 하고 `claude/<주제>` 규칙의 예외로 적을 것을 추천합니다.
