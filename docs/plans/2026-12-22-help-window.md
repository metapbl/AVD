# 서른다섯 번째 계획 — 도움말 창·F1
Status: active | Started: 2026-12-22 | Source: PRD F18 (D098~D100, Q107~Q108)

Goal: 도구 모음 "도움말" 버튼과 주 창 F1 로 앱 안 도움말 창이 열린다. 창은 목차 + 스크롤 한 페이지에 기능별 2~4줄 설명을 6개 언어로 보이고, 언어를 바꾸면 바로 따라 바뀐다. README 와 스크린샷이 새 화면에 맞는다.
Structure:
- 생김: `ui/help_dialog.py`(`HelpDialog` — QTextBrowser 한 페이지, 비모달), `tests/test_help_dialog.py`, `docs/images/*-v5.png`
- 바뀜: `ui/main_window.py`(`_build_toolbar` 에 `btn_help`, F1 `QShortcut`, `_on_help`, `_retranslate`), `i18n/*.ts`·`.qm`, README 6개(사용법에 도움말 한 줄, 스크린샷 링크 v5), `tools/make_screenshots.py`(v5), `CHANGELOG.md`
Global constraints:
- 창 코드에 색을 직접 쓰지 않는다. `ui/theme.py` 의 `@이름` 만 (D065). 테마가 바뀌면 도움말 창도 따른다
- 화면 문구는 `translate("HelpDialog", …)` 로 감싸고 같은 커밋에 6개 언어 번역·`.qm` (F17). 번역 단위는 절마다 하나(제목·본문)로 나눠 번역문이 길어져도 다루기 쉽게
- 도움말 본문은 README "사용법"·"로그인 쿠키" 와 어긋나지 않게 줄여 쓴다 (D099). 새 동작을 지어내지 않는다
- 창은 하나만: 이미 있으면 `show`·`raise_`·`activateWindow`. 모달 창이 떠 있으면 `_on_help` 가 아무것도 하지 않는다 (D098)
- README 를 바꾸면 6개를 한 커밋에 (D085). 화면이 바뀌면 스크린샷을 다시 찍고 `-v` 숫자와 링크를 올린다 (D089)
Test seam: `MainWindow`(F1 키·`btn_help` 클릭 → `HelpDialog`), `HelpDialog`(목차 앵커, Esc, `LanguageChange`)

## Tasks
- [ ] 1. (일시중지 2026-12-22 — 도움말 스킬 개정 뒤 그 스킬로 적용, 창 모양 미결) 도움말 창과 F1 — `ui/help_dialog.py > HelpDialog`, `ui/main_window.py > _build_toolbar·_on_help`, `i18n/*`
  - 먼저 실패하는 테스트 `tests/test_help_dialog.py`: F1 키(`QTest.keyClick`)와 버튼 클릭이 창을 띄우고 주 창이 모달로 막히지 않음 / 두 번 열어도 `HelpDialog` 하나 / 모달 창(`.open()`)이 떠 있으면 F1 로 안 열림 / 목차 링크 9개(빠른 시작·화질 선택 창·플레이리스트·대기열·재시도와 오류·음량 정규화·로그인 쿠키·자동 업데이트·단축키)가 본문 앵커로 이어짐 / Esc 로 닫힘 / English 로 바꾸면 열린 창 제목·본문이 영어
  - 구현 뒤 `tools/update_translations.py` → 5개 언어 `.ts` 를 채우고 `.qm` 생성. CHANGELOG 항목
  - 확인: `venv\Scripts\python -m pytest tests/test_help_dialog.py tests/test_translations.py -q` 통과, 전체 테스트 통과, ruff 에 새 오류 없음(기존 `core/info_fetcher.py` C414 하나는 별건)
- [ ] 2. README·스크린샷 — README 6개, `tools/make_screenshots.py` (after: 1)
  - 사용법에 "도움말 — 도움말 버튼이나 F1" 한 줄(6개 언어). 스크린샷 생성기를 v5 로 올려 다시 돌리고 README 6개 링크를 v5 로
  - 확인: `venv\Scripts\python -m pytest tests/test_readme.py -q` 통과, 새 `main-*-v5.png` 에 도움말 버튼이 보임(눈으로 그림 확인)
- [ ] 3. 인수 — F18 인수 기준 전체 (after: 2)
  - 확인: 전체 테스트 `venv\Scripts\python -m pytest -q` 통과 | 실기: `venv\Scripts\python main.py` 에서 F1 → 도움말 창, 라이트·다크(가능하면 고대비)에서 글자가 읽힘, 언어 6개로 바꿔 훑어보기·러시아어에서 도구 모음 버튼이 잘리지 않음
  - 스펙 리뷰: 대화 맥락 없는 서브에이전트에 이 계획, PRD F18, `git diff {계획 시작 커밋}..` 를 주고 빠진 것·요청 없이 더한 것·잘못 구현한 것을 받는다

## Self-review
- PRD 기능 누락: 없음 (F18 전부)
- 테스트로 옮기지 못한 인수 기준: 없음. 다만 "라이트·다크·고대비에서 읽힘"·"6개 언어 훑어보기" 는 눈 확인이라 실기로
- 순서 의존: 2 는 1 뒤(버튼이 생겨야 스크린샷이 바뀜), 3 은 2 뒤
- 하지 않는 것: 버전 올리기·빌드·릴리스(끝난 뒤 따로 묻는다), 도움말 창 스크린샷, 버튼 툴팁 보강
