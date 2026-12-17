# 보안 규칙

## 비밀정보 검사

IMPORTANT: 모든 push 전에 `sh scripts/secret-scan.sh`를 실행하고 `SECRET SCAN: CLEAN`과 종료 코드 0을 확인한다.

- 검사는 전체 Git 이력, staged 변경, 커밋된 이미지를 본다.
- 실패하면 push하지 않고 PO에게 알린다. 검사 스크립트를 약하게 고치지 않는다.

## 커밋하면 안 되는 것

- API 키, 토큰, 비밀번호 (`.env`는 `.gitignore`에 있다. `.env.example`만 허용)
- 개인 이메일 주소. 커밋 작성자는 GitHub noreply 주소만
- 로컬 절대경로 (`/Users/...`, `/home/...`). 문서와 코드에는 저장소 기준 상대경로만 쓴다
- 개인 기록 (`personal/`은 `.gitignore`에 있다)

## 공개 전환

- 저장소는 비공개로 시작했다. 공개 전환은 Pages 배포 단계에서 한다.
- 전환 전: 비밀정보 검사 CLEAN 확인 → PO 승인.

## 데이터

- 1차 버전은 API 키 없이 쓸 수 있는 데이터만.
- 개인정보가 들어간 데이터셋은 쓰지 않는다.
- 데이터 출처와 라이선스를 README에 항상 적는다.
