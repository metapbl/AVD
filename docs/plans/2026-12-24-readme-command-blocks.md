# 서른아홉 번째 계획 — README 명령 블록 정리 (Metarche readme §4·§6 개정)
Status: done (2026-12-24) | 시작: 2026-12-24 | 근거: Metarche 스킬 세션 전달(readme.md §4·§6 개정, §8 신설, e891170), 사용자 승인 2026-12-24

목표: README 6개에서 사용자가 실행할 명령을 모두 코드 블록으로 옮기고, OS 마다 그대로 붙여넣을 수 있는 블록으로 나눈다. Project status 의 macOS 확인 환경을 가상 머신으로 바로 적는다.

사용자 결정 (2026-12-24):
- 범위 승인: winget 2줄, From source·Quick start·기여·번역 명령을 Windows/macOS 블록으로, "real Mac" → 가상 머신
- macOS 도구 설치: `brew install ffmpeg node` 블록 + Intel Mac 에서 ffmpeg 컴파일이 오래 걸릴 수 있다는 문장과 정적 빌드 링크
- macOS 앱 한 번 붙여넣기 빌드(§8): 이 계획 밖. README 정리 뒤 `/metarche discover` 로 D092 재검토

구조:
- 바뀜: `README.md`, `README.ko.md`, `README.zh-CN.md`, `README.ja.md`, `README.es.md`, `README.ru.md`, `CHANGELOG.md`
- 안 바뀜: 앱 코드, PRD, 스크린샷

전역 제약:
- `brew install ffmpeg node` 는 이 쪽에서 실행해 보지 않았다 (12-23 VM 시험은 martin-riedl 정적 빌드 ffmpeg). README 에 확인됐다고 쓰지 않는다
- macOS 명령(`python3 -m venv`, `venv/bin/python`)은 Windows 에서 실행 불가 — 문법만 확인

## 작업
- [x] 1. README.md — Requirements 뒤 설치 블록(Windows/macOS), From source·Quick start·기여·번역을 OS 별 블록으로, Project status VM 표기
- [x] 2. 번역 5개에 같은 구조 반영
- [x] 3. §6 검사 — 6개 파일에서 문장 속 명령(`winget`·`brew`·`pip install`·`venv\Scripts`) 0건, `##` 개수 동일, 상대 링크 존재, Windows 명령은 실제 실행
  - 결과: 2026-12-24 — 6개 파일 문장 속 명령 0건, `##` 14개·코드 블록 경계 20줄로 같음, 상대 링크 모두 있음. Windows 명령 실행: pip install(requirements·requirements-dev) 통과, `ruff check .` All checks passed, `tools/update_translations.py` 실행 뒤 i18n 변경 없음, pytest 469 passed, winget v1.30 있음. 실행 안 함: macOS 명령 전부(`brew`·`python3`·`venv/bin`), 새 clone 에서 빠른 시작(기동 때 yt-dlp 자동 업데이트가 venv 를 바꿀 수 있어서)
- [x] 4. CHANGELOG 항목, 커밋
