# Git 작업 규칙

## 브랜치

- 작업 하나 = 브랜치 하나. 이름은 `claude/<주제>` (예: `claude/data-fetcher`).
- 예외: `data` 브랜치는 이력 데이터 전용이다. `pages.yml`의 `save-history` job만 커밋하고, 사람과 Claude는 직접 고치지 않는다 (`docs/decisions/016-bikes-history-branch.md`).
- 집 작업과 폰 작업은 같은 브랜치를 동시에 건드리지 않는다.
- `main`은 PO가 승인하고 병합한 상태만 유지한다.

## 커밋

- 메시지는 영어, 명령형, 50자 안팎 (`Add Velib fetcher`).
- 작성자 이메일은 GitHub noreply 주소만.
- 끝나지 않은 작업은 `WIP:`로 시작한다 (`WIP: Add chart layout`).

## Push

IMPORTANT: push 전에 `sh scripts/secret-scan.sh`를 따로 실행하고 `SECRET SCAN: CLEAN`과 종료 코드 0을 확인한다.

- 작업 브랜치에만 push한다. `main`에는 push하지 않는다.
- force-push는 PO 승인 후에만.

## PR

- 설명은 한국어: 변경 요약, 테스트 결과, 확인 방법.
- PO가 검토하고 직접 병합한다. 예외: 문서만 바꾸는 PR은 `.claude/rules/approval.md`의 조건으로 Claude가 병합한다.

## 집 ↔ 외출 이어받기

- 외출 전: 맥북 작업을 WIP 커밋하고 push한다.
- 외출 중: 폰에서 "`claude/<주제>` 이어서" 라고 브랜치를 지정한다.
- 귀가 후: 맥북에서 `git pull`로 클라우드 작업을 받는다.
- 상세: `context/work-style.md`
