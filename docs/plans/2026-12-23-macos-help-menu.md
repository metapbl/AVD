# 서른일곱 번째 계획 — 도움말 단축키: F1 모든 OS, macOS 시스템 도움말 메뉴
Status: done (2026-12-23) | Started: 2026-12-23 | Source: PRD F18 (D103, Q110)

Goal: macOS 에서도 도움말 창을 키보드로 열 수 있게 한다. F1 은 모든 OS 에서 창을 바로 열고, macOS 는 메뉴 막대 "도움말" 메뉴를 시스템 도움말 메뉴로 알려 ⇧⌘/ 가 그 메뉴를 연다.
Structure:
- 바뀜: `ui/main_window.py`(F1 단축키, macOS 메뉴 막대·등록, 언어 전환), `ui/help_dialog.py`(단축키 주제), `tests/test_help_dialog.py`, `i18n/*.ts`·`.qm`, README 6개(96행), `CHANGELOG.md`
- 생김: `ui/main_window.py > register_macos_help_menu(title)` (GainDB ce2fd5d 와 같은 함수, ctypes 로 `NSApp setHelpMenu:`)
Global constraints:
- Windows 화면은 그대로 — 메뉴 막대는 `sys.platform == "darwin"` 일 때만 만든다
- 새 의존성 없음 (ctypes). `gaindb/` 무수정 (D015)
- 같은 키의 QShortcut 을 둘 두지 않는다 (Windows 에서 HelpContents 도 F1 이라 겹치면 둘 다 안 눌림) — `HelpContents` 대신 `F1` 하나
- ⇧⌘/ 동작은 자동 테스트로 못 잡는다 — Mac 실기 전에는 된다고 적지 않는다 (Metarche help.md §5, 359f879)
Test seam: `MainWindow` 의 `QShortcut`·`menuBar()` 액션, `sys.platform`·`register_macos_help_menu` 를 monkeypatch, `_keys_html()` 문자열

## Tasks
- [x] 1. 테스트 먼저 → 구현 — `tests/test_help_dialog.py`, `ui/main_window.py`, `ui/help_dialog.py`
  - 테스트: (a) F1 QShortcut → 도움말 창 (모든 OS) (b) darwin 이면 메뉴 막대 "도움말" 메뉴에 "AV Downloader 도움말" 액션, 누르면 창 (c) 모달 창이 떠 있으면 메뉴 액션도 열지 않음 (d) darwin 에서 ActivationChange → `register_macos_help_menu("도움말")` 호출, 언어를 바꾸면 바뀐 제목으로 (e) win32 이면 메뉴 막대 액션 없음 (f) 단축키 주제에 F1, darwin 이면 ⇧⌘/ "도움말 메뉴" 줄 추가
  - 확인: 구현 전 새 테스트 빨강 → 구현 뒤 전체 테스트 통과, ruff 통과
  - 결과: 2026-12-23 — 구현 전 새 테스트 5개 실패(2 failed, 3 errors), 구현 뒤 전체 468 통과·ruff 통과. 화면 문구와 번역은 같은 커밋 규칙(F17)이라 작업 2 의 번역 2개(5개 언어)를 여기로 당김, unfinished 0
- [x] 2. 문서 — (번역은 작업 1 로 옮김) README 6개 "F1(macOS 는 ⇧⌘/ 도움말 메뉴도)", CHANGELOG (after: 3 — 실기 전에는 된다고 적지 않는다, help.md §5)
  - 확인: README 6개 문구 일치. Windows 주 창 모양이 같아 스크린샷은 다시 찍지 않는다
  - 결과: 2026-12-23 — Mac 실기 2차(F1·⇧⌘/ 통과) 뒤 README 6개 96행: "F1 로 연다, macOS 는 메뉴 막대 도움말 메뉴로도, ⇧⌘/ 가 그 메뉴를 연다". 메뉴 이름은 각 언어 화면 문구(Help·帮助·ヘルプ·Ayuda·Справка)와 같음
- [x] 3. Mac 실기 (macOS 13 VM, `bash ~/avd-run.sh` — 설치 스크립트는 yt-dlp 를 핀으로 되돌려 쓰지 않는다) (after: 2)
  - (순서: 작업 1 뒤 바로. main push 가 있어야 Mac 이 받는다)
  - F1(VM·키보드에 따라 fn+F1) → 도움말 창 | ⇧⌘/ → 도움말 메뉴(검색 칸) → "AV Downloader 도움말" → 창 | 환경설정에서 언어를 English 로 바꾼 뒤 ⇧⌘/ 다시 | 화질 선택 창이 떠 있을 때 F1 → 안 열림
  - 함께: F16 남은 항목 — 폴더 열기(Finder 에서 파일 선택), 재생(기본 앱), 한글 파일명
  - 확인: 사용자 결과. 실패하면 Windows 에서는 통과라고 적지 않고 macOS 미확인으로 남긴다
  - 1차 (2026-12-23, `4ab0450`): ⇧⌘/ → 검색 칸 있는 "도움말" 메뉴·"AV Downloader 도움말" 통과. F1·fn+F1 은 안 열림(같은 VM 의 GainDB 는 F1 로 열림) — 차이는 GainDB 는 F1 을 메뉴 항목 단축키로, AVD 는 창 QShortcut 으로 등록. macOS 에서는 메뉴 항목 단축키로 옮기고 창 QShortcut 은 Windows 만 (테스트 먼저, 468 통과)
  - 2차 (2026-12-23, `e53596c`): F1 → 도움말 창 통과, 메뉴 항목 옆 F1 표시 통과. 남은 것: 단축키 주제 ⇧⌘/ 줄, English 에서 Help 메뉴, 화질 선택 창 중 F1, F16 폴더 열기·재생·한글 파일명
  - 3차 (2026-12-23, `269d2e0`): 남은 6개 모두 통과 — 단축키 주제 ⇧⌘/ 줄, English 에서 Help 메뉴·"AV Downloader Help F1", 화질 선택 창 중 F1 안 열림, 폴더 열기(Finder 에서 파일 선택), 재생, 한글 파일명. AV1 mp4 는 macOS 13 QuickTime 이 못 열고 H.264(최고 호환)는 재생 — 앱 문제 아님. 환경: macOS 13.0 Intel(x86_64, VMware), 소스 실행 — Python 3.13.18(uv), PySide6 6.11.3(6.12 는 macOS 14 이상 휠만), ffmpeg martin-riedl 정적 빌드, Node 22.24.0
- [x] 4. (계획 중 PRD 변경으로 덧붙임, D104) yt-dlp 핀 2026.3.17 → 2026.12.12, AGENTS 규칙·README 6개 설명·RELEASE §1·§3·REFERENCE T21/T29·CHANGELOG
  - 확인: pip-audit 종료 0, 전체 테스트 통과
  - 결과: 2026-12-23 — pip-audit "No known vulnerabilities found"(이전 릴리스마다 yt-dlp 핀 9건), 전체 468 통과·ruff 통과. venv 는 이미 2026.12.12 라 설치 변화 없음

## Self-review
- PRD features missing: 없음 (F18 단축키 부분만)
- Acceptance criteria not turned into tests: "macOS ⇧⌘/ → AV Downloader 도움말 → 창" → 시스템 단축키라 화면 없는 테스트로 못 잡음, 작업 3 실기
- Order dependencies: 2 after 1, 3 after 2
- 하지 않는 것: Windows 메뉴 막대, 도움말 메뉴의 다른 항목(정보 등), macOS .app
- 위험: (1) Qt 가 메뉴 막대를 창이 활성화될 때 채워서 그 전에 찾으면 못 찾음 → GainDB 처럼 ActivationChange 뒤 `QTimer.singleShot(0)` (2) 메뉴 제목 비교는 번역된 제목으로 — 언어 전환 뒤에도 같은 경로로 다시 등록 (3) `ctypes.CDLL("/usr/lib/libobjc.dylib")` 는 macOS 에서만 — Windows 테스트는 함수를 바꿔 끼운다
- 따로 기록: Mac 실기에서 `requirements.txt` 의 PySide6 6.12 가 macOS 14 이상 휠만 있어 macOS 13 은 6.11.3 으로 설치함 — README macOS 최소 버전 표기는 이 계획 밖, PROGRESS 미해결에 적는다
