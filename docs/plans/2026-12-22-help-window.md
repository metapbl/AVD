# 서른다섯 번째 계획 — 도움말 창·F1
Status: done (2026-12-23) | Started: 2026-12-22 | Source: PRD F18 (D098, D100~D102, Q107~Q109) · 2026-12-22 PRD 변경으로 작업 1·3 개정 (D099 → D101·D102)

Goal: 도구 모음 "도움말" 버튼과 플랫폼 도움말 단축키(Windows F1, macOS Cmd+?)로 앱 안 도움말 창이 열린다. 왼쪽 주제 목록 + 오른쪽 주제 하나로 9주제를 6개 언어로 보이고, 언어·테마를 바꾸면 고른 주제를 지킨 채 따라 바뀐다. README 와 스크린샷이 새 화면에 맞는다.
Structure:
- 생김: `ui/help_dialog.py`(`HelpDialog` — 왼쪽 QListWidget + 오른쪽 QTextBrowser, 비모달), `tests/test_help_dialog.py`, `docs/images/*-v5.png`
- 바뀜: `ui/main_window.py`(`_build_toolbar` 에 `btn_help`, 도움말 `QShortcut`, `_on_help`, `_retranslate`), `i18n/*.ts`·`.qm`, README 6개(사용법에 도움말 한 줄, 스크린샷 링크 v5), `tools/make_screenshots.py`(v5), `CHANGELOG.md`
Global constraints:
- 창 모양·동작은 Designarche "Help window"(desktop.md, pyside6-theme.md, 431e9dd), 내용·절차는 Metarche help.md(d64dcb5) (D101, D102)
- 창 코드에 색을 직접 쓰지 않는다. `@이름` 만 (D065). 테마가 바뀌면 고른 주제로 `setHtml` 을 다시 부른다(링크 색)
- 화면 문구는 `translate("HelpDialog", …)`, 번역 단위는 주제마다(제목·본문). 한국어 문구를 실제 창에서 사용자 승인 → 그 뒤 5개 언어 번역을 같은 커밋에 (help.md §4, F17)
- 본문: 주제마다 짧은 문단 1~3개, 한 주제 안에서는 문단이나 목록 중 하나. 화면 이름은 글자 그대로, 화면에 안 보이는 기능·파일을 바꾸는지·되돌릴 수 없는 동작 포함, 코드로 사실 확인, 긴 설명은 README 절 링크 (help.md §2~§3)
- 창은 하나만, 주 창이 부모라 함께 닫힘. 모달 창이 떠 있으면 `_on_help` 는 아무것도 하지 않는다 (D098)
- README 를 바꾸면 6개를 한 커밋에 (D085). 화면이 바뀌면 스크린샷을 다시 찍고 `-v` 숫자와 링크를 올린다 (D089)
Test seam: `MainWindow`(도움말 단축키·`btn_help` 클릭 → `HelpDialog`), `HelpDialog`(주제 목록·Esc·`LanguageChange`·테마 변경)

## Tasks
- [x] 1. 도움말 창과 단축키 — `ui/help_dialog.py > HelpDialog`, `ui/main_window.py > _build_toolbar·_on_help`, `i18n/*`
  - 2026-12-22 한 페이지 판·버튼·F1 을 만들어 작업 트리에 둠(커밋 안 함) → 스킬 개정 뒤 왼쪽 목록으로 다시 만든다
  - 먼저 실패하는 테스트 `tests/test_help_dialog.py`: 단축키(`QKeySequence.StandardKey.HelpContents`)와 버튼이 창을 띄우고 주 창이 막히지 않음 / 다시 열어도 하나 / 모달 창이 떠 있으면 안 열림 / 열면 첫 주제 선택, 화살표로 9주제 모두 이동, Esc 로 닫힘 / 창 높이 ≤ 화면의 쓸 수 있는 높이(6개 언어) / 언어·테마를 바꾸면 고른 주제 유지·글이 그 언어 / 6개 언어에서 도움말이 가리키는 화면 이름이 실제 화면 문구와 같음
  - 한국어 문구를 help.md §2 로 보강하고 실제 창 캡처로 사용자 승인 → 5개 언어 `.ts`·`.qm`. CHANGELOG 항목
  - 확인: `venv\Scripts\python -m pytest tests/test_help_dialog.py tests/test_translations.py -q` 통과, 전체 테스트 통과, ruff 에 새 오류 없음(기존 `core/info_fetcher.py` C414 는 별건) | 실기: 사용자 문구 승인
  - 결과: 2026-12-22 `feat(ui)` 4b7e748 — 사용자가 실제 창 캡처로 한국어 문구 승인("승인, 번역"). 5개 언어 번역(unfinished 0). 640x440 에서 6개 언어 모두 스크롤 없음(러시아어 400 에선 38px 넘쳐 440 으로). 전체 463 통과, ruff 는 기존 C414 하나뿐. 테스트 고침: 기존 closeEvent 가짜 창에 `_help`, `test_playlist_enter_adds_and_keeps_unchecked_rows` 가 남기던 모달 창 닫기
- [x] 2. README·스크린샷 — README 6개, `tools/make_screenshots.py` (after: 1)
  - 사용법에 "도움말 — 도움말 버튼이나 F1(macOS Cmd+?)" 한 줄(6개 언어). 스크린샷 생성기를 v5 로 올려 다시 돌리고 README 6개 링크를 v5 로
  - 확인: `venv\Scripts\python -m pytest tests/test_readme.py -q` 통과, 새 `main-*-v5.png` 에 도움말 버튼이 보임(눈으로 그림 확인)
  - 결과: 2026-12-22 `docs` 0a9e2be — README 6개 사용법에 도움말 한 줄, 스크린샷 v5(main 은 도움말 버튼이 보임, format 은 그림 변화 없음), v4 지움. test_readme 34·전체 463 통과
- [x] 3. 인수 — F18 인수 기준 전체 (after: 2)
  - 확인: 전체 테스트 `venv\Scripts\python -m pytest -q` 통과 | 실기: `venv\Scripts\python main.py` 에서 F1 → 도움말 창, 라이트·다크·고대비에서 글자가 읽힘, 6개 언어로 바꿔 훑어보기·러시아어에서 도구 모음 버튼과 주제 목록이 잘리지 않음. macOS Cmd+? 는 Mac 실기 때(F16 대기와 함께)
  - 스펙 리뷰: 대화 맥락 없는 서브에이전트에 이 계획, PRD F18, `git diff {계획 시작 커밋}..` 를 주고 빠진 것·요청 없이 더한 것·잘못 구현한 것을 받는다
  - 결과: 2026-12-23 사용자 실기 통과(실제 앱 F1·빠른 시작 고친 문구·Windows 고대비). macOS Cmd+? 는 Mac 실기 때. 이하 자동·리뷰 — 전체 463 통과. 캡처 확인 — 라이트·다크·고대비(팔레트 흉내) 글자 읽힘, 러시아어 도구 모음 버튼(Справка 72px, 글자 46px)·주제 목록(275px) 잘림 없음. 스펙 리뷰: 빠진 것 = 화면 이름 테스트가 도움말 자신의 문구와만 대조(고침), 잘못 = 빠른 시작 "폴더 열기…파일을 엽니다"·손으로 쓴 Ctrl+V(고침) — `fix(ui)` 0a8c5e9. 남김: "글 영역만 스크롤"·"앞으로 온다" 는 자동 테스트 없음(QTextBrowser 기본 동작·실기), 단축키 주제의 Enter·Esc 와 닫기 버튼은 Designarche Help window 규격. 남은 실기: 사용자 실제 앱에서 F1·Windows 고대비. macOS Cmd+? 는 Mac 실기 때

## Self-review
- PRD 기능 누락: 없음 (F18 전부)
- 테스트로 옮기지 못한 인수 기준: "사용자가 실제 창에서 문구 승인"·"라이트·다크·고대비에서 읽힘"·"6개 언어 훑어보기"·macOS Cmd+? 는 실기
- 순서 의존: 2 는 1 뒤(버튼이 생겨야 스크린샷이 바뀜), 3 은 2 뒤
- 하지 않는 것: 버전 올리기·빌드·릴리스(끝난 뒤 따로 묻는다), 도움말 창 스크린샷, 버튼 툴팁 보강
