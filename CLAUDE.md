# Project Context - Open Data Dashboard (가칭)

## About This Project - 프로젝트 개요

- 용도: 매일 예약 실행으로 공공 데이터를 모아 그래프가 있는 정적 웹사이트로 자동 게시한다.
- 스택: GitHub Actions(예약 실행) + GitHub Pages(정적 사이트). 언어: Python 3.12(수집·계산) + 순수 JS·Chart.js(화면), 빌드 단계 없음 (`docs/decisions/002-stack.md`).
- 진짜 목적: PO가 모델(haiku/sonnet/opus)과 effort를 상황에 맞게 고르는 연습. 토큰은 아끼되, 에이전트 구조는 최대한 활용해서 배운다.
- 역할: 사용자 = PO(검수, 승인, 방향 결정). Claude = 개발, 디자인, QA, 문서. PO에게 코드 작성을 요구하지 않는다.
- 상세: `context/project-overview.md`, `context/roadmap.md`

## Key Directories - 핵심 구조

- `CLAUDE.md` - 핵심 규칙 (200줄 이하)
- `.claude/rules/` - 주제별 상세 규칙
- `.claude/agents/` - 모델별 서브에이전트 (architect, builder, clerk)
- `context/` - 프로젝트 지식 (개요, 제한, 데이터, 로드맵, 작업 방식)
- `docs/learning-log/` - 모델/effort 학습 로그
- `docs/decisions/` - 확정된 결정 기록
- `docs/archive/` - 지난 원본 문서 (수정하지 않음)
- `scripts/` - 보조 스크립트 (`secret-scan.sh`)

## 코드 규칙

- 함수 1개 = 기능 1개. 함수는 30줄 이내를 목표로 한다. 넘으면 나눈다.
- 파일도 역할 하나. 수집, 계산, 화면 코드를 섞지 않는다.
- 새 기능에는 테스트를 함께 쓴다. 실제로 실행한 결과만 보고한다.
- 웹사이트 UI는 영어(EN), 프랑스어(FR), 한국어(KO) 3개 언어.
- 상세: `.claude/rules/code-style.md`

## 작업 프로세스

1. 계획: 작업을 작게 나누고 담당 에이전트를 정한다 (`.claude/rules/model-routing.md`).
2. 구현: 작업 브랜치에서 작은 단위로 진행한다.
3. 테스트: 실제로 실행하고 결과를 확인한다.
4. 보고: 한국어로 보고한다 (형식은 아래 참조).
5. 검수: PO가 확인하고 직접 `main`에 병합한다.

- 사소한 코드 결정은 묻지 않고 진행한다. 물어야 하는 일은 `.claude/rules/approval.md`.
- 흐름이 막힐 때만(같은 오류 2번, 테스트 반복 실패) 모델이나 effort 변경을 한 줄로 추천한다.

## 하지 말아야 할 것

- IMPORTANT: 비밀정보 검사(`sh scripts/secret-scan.sh`)가 `SECRET SCAN: CLEAN`이 아니면 push하지 않는다.
- IMPORTANT: 검사와 push를 한 명령으로 잇지 않는다. 결과를 본 다음 push한다.
- IMPORTANT: `main`에 직접 push하거나 병합하지 않는다. 병합은 PO가 한다. (예외: 문서만 바꾸는 PR은 `.claude/rules/approval.md` 참조)
- IMPORTANT: API 키, 토큰, 개인정보, 로컬 절대경로를 커밋하지 않는다. 권한을 우회하지 않는다.
- IMPORTANT: 유료 플랜, 유료 서비스, 유료 API는 쓰지 않는다. 무료 한도 안에서만 진행한다. 한도에 막히면 우회하지 말고 멈춰서 보고한다.
- IMPORTANT: 삭제, force-push, 이력 변경, 저장소 공개 전환은 PO 승인 없이 하지 않는다.
- IMPORTANT: 실행하지 않은 테스트를 성공으로 보고하지 않는다. 검증하지 않은 정보를 사실처럼 쓰지 않는다.
- IMPORTANT: 데모 데이터는 화면에 항상 DEMO로 표시한다.
- IMPORTANT: 테스트를 약하게 바꾸거나 지워서 CI를 통과시키지 않는다.

## 커밋 규칙

- 브랜치: 작업 하나 = 브랜치 하나 (`claude/<주제>`).
- 커밋 메시지는 영어, 명령형 (`Add data fetcher`). 작성자 이메일은 GitHub noreply 주소만.
- PR 설명은 한국어. PO 검토 후 PO가 병합한다.
- 상세: `.claude/rules/git-workflow.md`

## 명령어

```bash
sh scripts/secret-scan.sh   # push 전 필수. CLEAN + 종료 코드 0 확인
pip install -r requirements-dev.txt  # 개발 도구, 버전 고정 (런타임 의존성 0)
ruff check .                # 린트
ruff format --check .       # 포맷 검사
pytest                      # 테스트 (네트워크 차단됨)
node --test "tests/js/*.test.mjs"   # JS 단위 테스트 (Node 내장, 의존성 0)
node tests/ui/smoke.mjs     # 화면 스모크 (npm ci 후, DEMO 24조합)
```

빌드와 미리보기:

```bash
sh scripts/build_site.sh                               # 실데이터로 _site/ 빌드 (Open-Meteo 10회 + Vélib' 2회 + 파리 교통 계수 3회 호출)
PYTHONPATH=src python -m dashboard.pipeline --demo --out site  # DEMO 파일 다시 만들기 (네트워크 없음)
python -m http.server 8000 -d _site                    # 미리보기 (DEMO는 -d site)
```

## 우리끼리 정한 규칙

- PO는 집에 와이파이 핫스팟이 없어서 외출 중에는 맥북 작업이 불가능하다. 외출 중에는 폰으로 클라우드 세션에 지시한다.
- 클라우드 세션은 GitHub에 push된 것만 볼 수 있다. 맥북에만 있는 변경은 모른다.
- 외출 전에 맥북 작업을 WIP 커밋으로 push한다. 이어받을 때는 브랜치 이름을 지정한다.
- 공개 전환처럼 나중에 할 일은 그 시점이 오면 Claude가 먼저 알린다.
- 상세: `context/work-style.md`

## 보고 형식 (한국어)

- 완료한 작업과 변경 파일
- 작업별 담당 에이전트(모델)
- 실행한 명령과 실제 결과
- 미해결 문제, 다음 작업, PO 결정 필요 사항

## 참조

- 프로젝트 개요: `context/project-overview.md`
- GitHub 제한: `context/github-limits.md`
- 데이터 후보: `context/data-sources.md`
- 로드맵: `context/roadmap.md`
- 작업 방식: `context/work-style.md`
- 학습 로그: `docs/learning-log/MODEL_LOG.md`
- 원본 기획서: `docs/archive/INITIAL_PLAN.md`
