# Changelog

이 파일은 AV_Downloader 의 시간 역순 변경 이력을 누적합니다. [Keep a Changelog](https://keepachangelog.com/) 형식을 참고합니다.

각 항목 헤더 끝의 7자리 해시는 GitHub 저장소 `metapbl/AVD` 의 해당 커밋을 가리킵니다. 검증 절차·코드 진단 같은 상세는 git 커밋 메시지에 위임합니다.

로드맵·결정·함정은 [`docs/PROGRESS.md`](./docs/PROGRESS.md)·[`docs/discovery/DECISIONS.md`](./docs/discovery/DECISIONS.md)·[`docs/REFERENCE.md`](./docs/REFERENCE.md) 참고 (2026-10 이전 문서는 git 이력의 `docs/legacy/` — 삭제 직전 커밋 `75e69ca`).

---

## 작성 규칙

- 최신이 위. 한 번 적은 줄은 지우지 않음 (오기 정정은 새 줄로 추가).
- 헤더 형식: `- **`type(scope)`** `7자리해시`: 한 줄 제목.` 해시 없으면 배지 생략.
- 본문 분량은 항목 성격에 따라:
    - **단순 항목** (chore/docs/짧은 fix): 헤더 한 줄로 끝. 본문 없음.
    - **일반 항목** (feat/fix 중간 규모): 본문 1~3줄. "무엇·왜" 만.
    - **결정 항목** (ADR 동반·이전 결정 번복·합의 과정 결정적): 본문 최대 8줄. 검증 절차·코드 진단은 git 커밋 메시지에 위임.
- "한도가 있으니 채우자" 는 금지. 1줄로 끝낼 수 있으면 1줄로 끝낸다.
- ADR 동반·번복은 헤더 끝에 `**(ADR-NNN)**` / `**(YYYY-MM-DD `해시` 부분 번복)**` 명시.
- 날짜 헤더는 `## YYYY-MM-DD`. 같은 날 여러 항목은 한 헤더 아래 묶음.
- 분류가 헷갈리는 항목은 사용자에게 확인 받고 작성.

---

## 2026-12-24

- **`docs`**: README 6개·NOTICE 의 번들 gaindb 버전 표기 1.6.1 → 1.7.3.
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.7.3 으로 갱신 — 손상된 MP3 에서 음량 분석이 멈추던 것, 저장 중 끊기면 MP3 를 잃던 것 수정(임시 파일에 쓴 뒤 교체).
- **`chore(release)`**: v1.10.2 — Arche Light/Dark 2.1.3: 앱을 끈 뒤 아이콘 임시 폴더가 남던 것, macOS 에서 흐린 글자가 검게 보이던 것 수정. 번들 yt-dlp 2026.12.12 (PyPI 최신 그대로).
- **`fix(theme)`**: Arche Light/Dark 2.1.3 — macOS 에서 꺼진 글자·흐린 글자가 회색이 아니라 검게 보이던 것 수정(반투명 시스템 색을 창 바탕에 섞음). Windows 색은 그대로.
- **`fix(theme)`**: Arche Light/Dark 2.1.2 — 앱을 끈 뒤 아이콘 임시 폴더가 남던 것, 켜 둔 동안 그 폴더가 지워지면 테마가 반만 바뀌던 것 수정. 색과 화면은 그대로.
- **`chore`**: metarche upgrade — 훅이 입력을 UTF-8 로 읽고 워크트리에서도 검사, `git -C . push` 처럼 옵션이 앞에 와도 커밋·push 전에 묻는다.
- **`chore(release)`**: v1.10.1 — 동시 다운로드 중 취소·오류가 다른 항목을 실패시키던 것, 설정 저장 원자화, 알림 창 번역, yt-dlp 새 판 확인 개선 등 점검 수정 8건. 번들 yt-dlp 2026.12.12 (PyPI 최신 그대로).
- **`fix(download)`**: 동시 다운로드 중 한 항목을 취소하거나 그 항목에 오류가 나면 다른 항목의 ffmpeg 까지 끄던 것 수정 — 명령줄에 그 항목의 임시 폴더 이름이 든 프로세스만 끈다. 음량 조정 중 지운 항목은 저장 폴더에 남기지 않는다. 쓰지 않는 `sanitize_filename` 삭제.
- **`fix(config)`**: 설정 저장을 임시 파일에 쓴 뒤 바꿔 끼우게 — 쓰다 죽어도 이전 설정이 남는다. 쓰지 않는 `get_all` 삭제.
- **`fix(i18n)`**: 링크 입력 오류·파일 없음·파일 삭제 실패 알림이 모든 언어에서 한국어로 뜨던 것 수정.
- **`fix(update)`**: yt-dlp 새 판 확인을 설치와 같은 PyPI 에서, 판 번호는 숫자로 비교 (GitHub 에만 먼저 올라온 판을 거듭 묻지 않음). 받는 중이면 업데이트를 묻지 않는다. 쓰지 않는 옛 pip 방식 `YtdlpUpdater.update` 삭제.
- **`perf(thumbnail)`**: 미리보기 썸네일 크기 한도(8MB)를 다 받은 뒤가 아니라 받는 중에 지킨다.
- **`docs`**: v1.10.0 게시 — GitHub Release Latest, README macOS 명령을 그대로 실행해 Intel macOS 26 VM 에서 v1.10.0 앱 빌드 확인.
- **`chore(release)`**: v1.10.0 — macOS 앱을 내 Mac 에서 빌드하는 명령 한 줄(F19, macOS 14 이상), README 명령 블록 정리. 번들 yt-dlp 2026.12.12 (PyPI 최신 그대로).
- **`docs`**: F19 macOS 빌드 명령 인수 — Intel macOS 26 VM 실기 4항목(설치·빌드, 다시 실행 설정 유지, 실행 중 거부, Finder 에서 연 앱으로 MP4 병합) 통과, 계획 완료.
- **`fix(macos)`**: 빌드 스크립트가 앱과 같은 폴더에서만 도구를 찾는다 — nvm·MacPorts 등의 node·ffmpeg 를 '있음'으로 보고 건너뛰면 Finder 에서 연 앱이 못 찾았다. 서명 확인을 파이프 대신 변수로 (F19 스펙 리뷰).
- **`docs(readme)`**: macOS 앱을 내 Mac 에서 빌드하는 명령 하나(`tools/build_macos.sh`)를 안내 — 명령 앞에 macOS 14 이상·암호·Command Line Tools·Apple Silicon 은 Homebrew, 뒤에 설치 내용·업데이트·서명 안 됨. Intel Mac 은 Homebrew 대신 evermeet.cx·nodejs.org, 확인 환경(VM·GitHub Actions 러너) 표기 (6개 언어, F19).
- **`ci(macos)`**: GitHub Actions macOS 15 러너(Apple Silicon·Intel)에서 미리 깔린 도구를 숨기고 `tools/build_macos.sh` 를 두 번 돌려 앱 실행·설정 유지를 확인한다 (손으로 시작, F19).
- **`feat(macos)`**: `tools/build_macos.sh` — 붙여넣기 한 번으로 없는 도구(Python·Node.js 는 공식 설치 파일 서명 확인, ffmpeg 는 Apple Silicon Homebrew·Intel evermeet.cx SHA-256)를 설치하고 최신 릴리스를 빌드해 `/Applications/AVD.app` 을 연다. 소스 폴더에서는 그 소스를 빌드 (F19).
- **`build(macos)`**: macOS 에서 `AVD.spec` 이 `AVD.app` 을 만든다(번들 ID, 아이콘 `avd.icns`, 최소 macOS 14). Windows 빌드 결과는 같다 (F19).
- **`feat(macos)`**: 빌드한 macOS 앱을 Finder 에서 열어도 ffmpeg·node 를 찾게, PATH 뒤에 AVD `bin`·`/opt/homebrew/bin`·`/usr/local/bin` 을 붙인다 (F19).
- **`feat(macos)`**: 빌드한 macOS 앱은 설정을 `~/Library/Application Support/AVD/config.json` 에 둔다 — 앱 안에 두면 다시 빌드할 때 지워진다. Windows exe 는 exe 옆 그대로 (F19).
- **`docs(readme)`**: 실행할 명령을 모두 코드 블록으로 — ffmpeg·Node.js 설치(Windows winget, macOS Homebrew·Intel 은 ffmpeg 컴파일이 오래 걸릴 수 있음), 소스 설치·빠른 시작·기여·번역 명령을 Windows/macOS 블록으로 나눔. macOS 확인 환경을 "실제 Mac" 에서 가상 머신(VMware)으로 바로잡음 (6개 언어).

## 2026-12-23

- **`fix(ui)`**: 러시아어에서 창을 가장 좁히면 도구 모음 버튼 글자("Добавить ссылки"·"Очистить список")가 잘리던 것 — 창 최소 폭이 도구 모음에 필요한 폭보다 좁아지지 않게 한다(v1.9.1 exe 확인 때 발견).
- **`chore(release)`**: v1.9.1 — 번들 yt-dlp 2026.12.12(핀도 릴리스마다 최신판, D104), 러시아어 번역 다듬기(재생·목록에서 빼기). macOS 소스 실행: F1 과 메뉴 막대 도움말 메뉴(⇧⌘/), macOS 13 Intel 실기 확인, 요구 macOS 14 이상.
- **`docs(readme)`**: macOS 소스 실행은 macOS 14 이상(PySide6 6.12) — macOS 13 Intel 실기 확인(PySide6 6.11.3)을 적고 "실제 Mac 에서 확인하지 않음" 삭제 (6개 언어, D105).
- **`docs(readme)`**: 도움말 여는 법 — F1, macOS 는 메뉴 막대 도움말 메뉴(⇧⌘/) (6개 언어).
- **`fix(help)`**: macOS 에서 F1 이 도움말 창을 열지 않던 것 — F1 을 도움말 메뉴 항목의 단축키로 둔다(메뉴에 F1 표시).
- **`chore(deps)`**: yt-dlp 핀 2026.3.17 → 2026.12.12 — 일부러 낮게 두던 핀을 그만두고 릴리스마다 최신판으로 맞춘다(자동 업데이트는 그대로, D104). pip-audit 보고 0건.
- **`feat(help)`**: 도움말 단축키 — F1 이 모든 OS 에서 도움말 창을 열고, macOS 는 메뉴 막대의 "도움말" 메뉴를 시스템 도움말 메뉴로 알려 ⇧⌘/ 로 연다 (D103). macOS 에서 Cmd+? 가 시스템 단축키에 먼저 잡혀 열리지 않던 것.
- **`fix(i18n)`**: 러시아어 "재생" 버튼 Играть → Воспроизвести, 목록에서 빼는 동작을 "삭제(Удалить)" 대신 "Убрать" 로 통일.
- **`style(core)`**: 린트 C414 — `reversed` 가 같은 높이에서 좋은 형식을 남기는 데 필요해 코드는 두고 경고만 끔.
- **`test(prefs)`**: 테마 전환 테스트 3개가 환경설정 창을 연 채 끝나 뒤 테스트까지 모달로 남던 것 정리 (T42).
- **`chore(release)`**: v1.9.0 — 앱 안 도움말 창(도구 모음 "도움말" 버튼·F1, macOS Cmd+?): 기능 9개 주제를 6개 언어로, 띄운 채 앱을 쓸 수 있다. 번들 GaindB 1.6.1(APE 태그 머리만 남은 MP3 에 음량을 쓸 때 끝 오디오를 덮던 것 수정).

## 2026-12-22

- **`fix(ui)`**: 도움말 빠른 시작 — "폴더 열기" 는 저장 폴더를 연다고 바로잡고, 붙여넣기 단축키 이름을 등록한 키에서 읽는다(macOS ⌘V). 화면 이름 테스트가 도움말 밖 화면 코드의 문구와 대조한다 (F18 스펙 리뷰).
- **`docs`**: README 6개 사용법에 도움말(버튼·F1, macOS Cmd+?) 한 줄, 스크린샷 v5(도구 모음에 도움말 버튼).
- **`feat(ui)`**: 도움말 창 — 도구 모음 "도움말" 버튼과 F1(macOS Cmd+?)로 연다. 왼쪽 주제 9개(빠른 시작·화질 선택 창·플레이리스트·대기열·재시도와 오류·음량 정규화·로그인 쿠키·자동 업데이트·단축키), 6개 언어, 띄운 채로 앱을 쓸 수 있다 (F18, D101·D102).
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.6.1 로 갱신 — APE 태그 머리만 끝에 남은 MP3 에 음량 정규화를 적용하면 끝 오디오를 덮던 것 수정 (D097).

## 2026-12-07

- **`fix(core)`**: 해상도 행의 오디오 코덱·크기가 실제로 합칠 오디오와 달랐다(AAC 로 적고 Opus 를 받음, 크기는 영상만) — 받을 때와 같은 선택기로 계산한다.
- **`chore(release)`**: v1.8.1 — 화질 선택 창의 해상도 행이 같은 높이에서 가장 좋은 형식을 받고 실제로 합칠 오디오·크기를 적음("최고 화질" 행과 코덱이 같아짐), 옛 설정값으로 환경설정 "적용" 이 켜지던 것 수정, 쓰지 않는 설정 키 정리.
- **`fix(core)`**: 화질 선택 창의 해상도 행이 같은 높이 형식 중 yt-dlp 가 가장 낮게 본 것을 골라, "최고 화질" 행과 같은 높이인데 코덱이 달랐다 — 높이마다 yt-dlp 가 가장 좋게 본 형식을 쓴다(그 행으로 받는 형식도 바뀜).
- **`chore(config)`**: 쓰지 않는 설정 기본값 `default_format`·`default_ext`·`language` 삭제. 옛 설정 파일에 남은 값은 그대로 두고 읽지 않는다.
- **`fix(ui)`**: 옛 설정 파일에 범위 밖 값이 있으면 환경설정을 열자마자 "적용" 이 켜지던 것 — 창을 열 때 보인 값과 비교한다.

## 2026-12-02

- **`fix(ui)`**: 목록 항목 버튼을 모든 행에서 같은 폭으로(가장 긴 이름 기준, 언어를 바꾸면 다시 맞춤) — 행마다 진행 막대 길이가 달랐다.
- **`fix(ui)`**: 완료 항목의 "열기" 를 "폴더 열기" 로(무엇이 열리는지 헷갈림, 6개 언어·README), 항목 버튼 좌우 여백 4 → 8px(러시아어에서 글자가 테두리에 닿음), 음량 설정의 설명 글 10px → 9pt(작아서 읽기 어려움). 스크린샷 v4.
- **`chore(release)`**: v1.8.0 — 화면 테마 Arche Light/Dark(Windows 색·강조색을 따르고 고대비 지원, 고대비에서는 테마 선택을 끄고 안내), GaindB 1.6.0·SciPy 제거(exe 가 작아짐), README macOS 는 소스 실행만. 주 화면 정리(상태 ✓⚠ 기호, 버튼 기호 정리, 창 크기·위치 기억, 대비 개선), 환경설정이 다시 그려질 때 입력값 유지, 화질 선택 창이 테마 변경을 따름. 실기 의견 반영: "열기" → "폴더 열기", 음량 설명 글 크기, 항목 버튼 폭 정렬.
- **`fix(ui)`**: Arche 2.0.3 으로 갱신(화면 변화 없음), 목록 카드 색을 테마 기본으로 되돌림 — 카드를 입력칸 색으로 칠하면 켜진 버튼이 꺼진 회색으로 보였다. 스크린샷 v3 다시 생성. **(D094)**
- **`docs`**: README 6개 — macOS 는 소스 실행만, 앱 없음, 실제 Mac 미확인으로 정리. 스크린샷 v3(Arche 테마). 스크린샷 스크립트는 오프스크린 대신 Windows 화면 플랫폼에서 그린다(오프스크린은 다크가 밝게 나옴). **(D092, D094)**
- **`feat(ui)`**: Windows 고대비가 켜져 있으면 환경설정의 테마 선택을 끄고 "고대비가 켜져 있습니다. 시스템 설정에서 바꾸세요." 를 보인다(6개 언어). **(D094)**
- **`feat(ui)`**: 화면 테마를 Arche Light/Dark 2.0.2 로 — 색을 Windows 팔레트·강조색에서 읽고 고대비를 따른다. 테마 아이콘은 실행 중 그려 `assets/icons` 의 SVG 8개와 spec 줄을 뺐다. 화질 선택 창이 열린 채 테마가 바뀌어도 다시 칠한다. **(D094)**
- **`chore(deps)`**: SciPy 제거 — GaindB 1.5 부터 numpy 만 쓴다. requirements·NOTICE·THIRD_PARTY_LICENSES·README 6개. **(D093)**
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.6.0 으로 갱신 — 상류 그대로. AVD 가 쓰는 `apply_file_track_gain`·`analyze_file` 은 바뀌지 않음. **(D093)**

## 2026-11-24

- **`fix`**: 환경설정 다시 그리기·플레이리스트 선택 창의 지연 호출이 그 사이 지워진 객체를 건드려 오류 트레이스를 남기던 것 — 타이머를 객체 수명에 묶음.
- **`fix(ui)`**: 환경설정 창을 연 채 테마(시스템 밝기 모드)·언어가 바뀌어 다시 그려질 때, 저장하지 않은 입력이 저장된 값으로 되돌아가던 문제.
- **`test`**: 테스트가 만든 주 창이 실제로 yt-dlp 새 버전을 확인해 "업데이트할까요?" 창을 띄운 채 멈추던 문제 — 테스트에서는 확인을 끈다.
- **`fix(ui)`**: 주 화면 디자인 감사 반영 — 라이트 테마에서 대비가 모자라던 "완료" 글자색을 ✓·⚠ 기호로 옮김, 빈 목록 안내 대비 상향, 버튼 앞 기호(+ ⚙ ⓘ 📂 ▶) 제거, 업로더가 없을 때 정보 줄이 "•" 로 시작하던 것, 위험 버튼의 빨간 hover 제거, 창 크기·위치 기억, 글자 크기 px → pt. README 스크린샷 v2.

## 2026-11-23

- **`docs`**: v1.7.1·v1.7.2 게시 완료 기록, 서른두 번째 계획 완료.
- **`chore(release)`**: v1.7.2 — 닫은 환경설정 창이 쌓이던 문제 수정.
- **`fix(ui)`**: 닫은 환경설정 창이 지워지지 않고 쌓여, 테마·언어가 바뀔 때마다 다시 그려지던 문제.
- **`chore(release)`**: v1.7.1 — 환경설정 창을 왼쪽 목록 + 오른쪽 페이지로(높이 약 910px → 425px), "확인 · 취소 · 적용" 버튼(적용은 창을 닫지 않고 바로 반영).
- **`feat(ui)`**: 환경설정 버튼을 "확인 · 취소 · 적용" 으로 — 적용은 창을 닫지 않고 바로 반영해 언어·테마를 바꿔 보며 고를 수 있다. **(D091)**
- **`feat(ui)`**: 환경설정 창을 왼쪽 목록(일반·다운로드·MP3 음량·로그인 쿠키) + 오른쪽 페이지로 — 높이 약 910px → 425px, 칸을 접고 펴도 창 크기가 그대로. **(D090)**
- **`docs`**: v1.7.0 게시 완료 기록 — RELEASE §4 3번 문구(config.json 은 첫 실행에 생김).
- **`chore(release)`**: v1.7.0 — 화면 6개 언어(English·한국어·简体中文·日本語·Español·Русский, 시스템 표시 언어를 따르고 환경설정에서 바로 바꿈), README 6개 언어·스크린샷, macOS 소스 실행, 같은 이름 항목 동시 완료 때 간헐 실패 수정, GaindB 1.2.0.
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.2.0 으로 갱신 — `gaindb/` 는 버전 한 줄만 바뀜(분석·태그는 1.1.2 와 같음).
- **`docs`**: README 6개 언어에 스크린샷(메인 창·화질 선택 창, 라이트·다크) — `tools/make_screenshots.py` 가 표본 데이터로 그린다. **(D089)**
- **`fix(i18n)`**: 시스템 언어를 Windows "형식(지역)" 이 아니라 "표시 언어" 로 판단 (간체 `zh-Hans-*` 만 简体中文). 제거 확인 창 기본 제목이 언어를 따르지 않던 잠복 버그. README 의 번역 상태 문장을 사실대로(한국어 원문, 영어 검토, 나머지 AI 번역). **(F17)**

## 2026-11-21

- **`docs`**: README 를 6개 언어로 재구성 — 영어 `README.md` 기본 + 한국어·简体中文·日本語·Español·Русский 번역, 빠른 시작·프로젝트 상태·기여·보안 절 추가, 디렉터리 구조는 `docs/REFERENCE.md` 로. 환경설정의 "만드는 법 ↗" 링크가 지금 언어의 README 로 간다. **(D085~D088)**
- **`build`**: exe 배포본에 번역 파일(`i18n/*.qm`) 포함. **(F17)**
- **`fix(i18n)`**: 긴 번역문에서 버튼 글자가 잘리던 문제(버튼이 늘어남)와, 일본어·중국어를 맑은 고딕으로 그리던 문제(Yu Gothic UI·Microsoft YaHei UI, macOS 는 Hiragino Sans·PingFang SC). **(F17)**
- **`feat(i18n)`**: 중국어(간체)·일본어·스페인어·러시아어 번역 (AI 번역). 목록 요약의 "취소"와 취소 버튼이 한 번역으로 묶이던 문제 수정. **(F17, D082)**
- **`feat(i18n)`**: 영어 번역 200개 (AI 번역, 개발자 검토 중). **(F17)**

## 2026-11-20

- **`feat(i18n)`**: 환경설정에 "언어" 선택(시스템 설정 따르기·English·한국어·简体中文·日本語·Español·Русский) — 저장하면 재시작 없이 바로 바뀐다. **(F17, D084)**
- **`feat(i18n)`**: 대화 상자 8개(환경설정·화질 선택·플레이리스트·링크 추가·제거 확인·오류 자세히·정보·업데이트) 문구를 번역 대상으로 — 화면 문구 198개 모두. **(F17)**
- **`feat(i18n)`**: 메인 창·목록 항목 문구를 번역 대상으로 하고, 언어가 바뀌면 열린 창의 버튼·상태 문구를 바로 다시 쓴다. **(F17, D084)**
- **`feat(i18n)`**: 상태 이름·화질 행 이름·워커와 업데이트 안내 문구를 번역 대상으로 표시 (화면 문구 42개). **(F17)**
- **`feat(i18n)`**: 번역 파일 장치 — `tools/update_translations.py` 가 코드에서 문구를 모아 `i18n/avd_{en,zh_CN,ja,es,ru}.ts`·`.qm` 을 만들고, 테스트가 감싸지 않은 한글·파일 최신 여부·자리표시자를 검사. **(F17, D083)**
- **`feat(i18n)`**: 화면 언어 결정·번역기 교체 장치 — 새 설정 `ui_language`(기본 system: OS 언어, 지원 밖이면 English). 번역 파일은 다음 작업에서. **(F17, D084)**
- **`chore`**: metarche upgrade — 지침 파일을 `AGENTS.md` 로, 훅을 `.metarche/hooks/` 로 옮기고 턴 끝 테스트 검사 추가.
- **`fix(test)`**: 테스트가 모두 통과해도 pytest 종료 코드가 가끔 실패로 나오던 문제 (Qt 위젯 정리 순서).

## 2026-11-18

- **`feat(macos)`**: macOS 소스 실행 지원 — 완료 항목 📂 가 Finder 에서 파일을 선택해 열고, 기본 글꼴이 Apple SD Gothic Neo. .app 배포본은 없다. **(F16, D081)**
- **`docs`**: PRD 변경 — macOS 정식화를 소스 실행으로 좁히고 .app 배포는 로드맵에 남김. **(D081)**
- **`fix(files)`**: 같은 이름의 항목 여럿이 동시에 끝날 때 Windows 에서 저장 폴더로 옮기기가 가끔 "액세스 거부"로 실패하던 문제 — 옮기기를 한 번에 하나씩 한다.
- **`docs`**: v1.6.0 게시 완료 기록 — PRD §2.2 쿠키 지원 완료 표시.

## 2026-11-16

- **`chore(release)`**: v1.6.0 — 로그인 쿠키 사용(Firefox 에서 읽기 또는 cookies.txt, 기본 꺼짐), 연령 제한 오류 안내 수정.
- **`feat(cookies)`**: 로그인 쿠키 사용 — 환경설정에서 "Firefox 에서 읽기" 또는 "cookies.txt 파일"을 고르면 연령 제한 등 본인 계정이 볼 수 있는 영상을 받는다(기본 꺼짐). Chrome·Edge 는 직접 읽을 수 없어 cookies.txt 로 안내하고, 만드는 법은 README "로그인 쿠키" 절. 사용자 cookies.txt 는 고치지 않는다. 쿠키를 못 읽으면 항목에 이유와 대처를 보인다. 연령 제한 오류가 "봇 감지"로 보이던 문제도 고침. **(F15, D078~D080)**
- **`docs`**: PRD·보안 정책 변경 — 본인 계정의 로그인 쿠키(브라우저에서 읽기 또는 cookies.txt)를 쓰는 선택 기능(F15). 기본은 꺼짐, 앱은 쿠키 값을 저장·기록하지 않고 cookies.txt 를 고치지 않는다. DRM 영상은 계속 받지 않는다. **(D078, D079)**

## 2026-11-12

- **`docs`**: v1.5.0 게시 완료 기록 — 릴리스 절차의 실기기 확인에 "창 제목·정보 창의 버전" 한 줄 추가.
- **`chore(release)`**: v1.5.0 — 프로그램 정보: 창 제목에 앱 버전, 도구 모음 "ⓘ 정보" 버튼으로 여는 정보 창(앱·yt-dlp·GaindB·PySide6 버전, 저장소 링크, 라이선스 안내).
- **`feat(ui)`**: 프로그램 정보 — 창 제목에 앱 버전을 적고, 도구 모음 "ⓘ 정보" 버튼이 앱·yt-dlp·GaindB·PySide6 버전과 저장소 링크, 라이선스 안내를 보이는 창을 연다. **(D077)**
- **`docs`**: v1.4.0 게시 완료 기록 — PRD §2.2 포맷 선택 UX·오디오 비트레이트 정책(F13) 완료 표시.

## 2026-11-11

- **`chore(release)`**: v1.4.0 — 화질 선택 창·플레이리스트 창에 "최고 호환 (H.264 + AAC)"·"M4A 오디오" 선택지, 화질 선택 창 순서(고정 행 넷 먼저)와 8K·4K 표기, 최고 화질·최고 호환 행에 해상도·코덱·크기 표시.
- **`feat(ui)`**: 화질 선택 창의 "최고 화질"·"최고 호환" 행에 해상도·코덱·크기를 미리 보인다 — 다운로드와 같은 규칙으로 고를 형식을 계산한다. 구할 수 없으면 전처럼 "자동". **(D076)**
- **`feat(ui)`**: 화질 선택 창 순서를 최고 화질 → 최고 호환 → MP3 → M4A → 해상도 행으로 — 자주 쓰는 넷이 늘 같은 자리에 있고 음원 행이 스크롤 아래로 밀리지 않는다. 2160p·4320p 행은 "4K 2160p MP4"·"8K 4320p MP4" 로 적는다. **(D075)**
- **`feat(ui)`**: 화질 선택 창과 플레이리스트 창에 선택지 두 개 추가 — "최고 호환 (H.264 + AAC)"(구형 플레이어·TV·편집기용 MP4, YouTube 는 보통 1080p 까지)과 "M4A 오디오 (원본 그대로)"(원본이 AAC 면 재인코딩 없음). "최고 화질 (자동 선택)"·MP3 192kbps 는 그대로이고, 직전에 고른 고정 행을 다음 창에서 기억한다. m4a 에는 챕터를 넣지 않는다(썸네일 임베드 실패 방지, T31). **(D072~D074)**
- **`docs`**: PRD 변경 — 화질 선택 창과 플레이리스트 창에 "최고 호환 (H.264 + AAC)"·"M4A 오디오" 선택지를 더한다(F13). 기존 선택지와 기본값은 그대로. **(D072~D074)**

- **`chore(release)`**: v1.3.0 — Vimeo 공개 영상 지원(`vimeo.com/숫자` 를 임베드 주소로, TLS 위장 `curl_cffi`, DRM 영상은 받지 않음), certifi 2026.10.23, GaindB 1.1.2 동기화.
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.1.2 로 갱신 — 코어 코드는 1.1.1 과 같고 버전 번호만 바뀐다.
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.1.1 로 갱신 — 코어 코드는 1.1.0 과 같고 버전 번호만 바뀐다.
- **`docs`**: REFERENCE 에 Vimeo 경로(임베드 주소 + TLS 위장, yt-dlp 버전별 curl_cffi 허용 범위)와 함정 T28(Vimeo 로그인 필요·401)·T29(`pip install -r` 뒤 위장 대상 unavailable) 추가.
- **`feat(links)`**: Vimeo 공개 영상 링크 `vimeo.com/숫자` 를 임베드 주소 `player.vimeo.com/video/숫자` 로 바꿔 넣는다 — 로그인 없이 받을 수 있는 경로. 해시가 붙은 링크·showcase·다른 사이트는 그대로. **(D067, D068)**
- **`build(deps)`**: 런타임 의존성에 `curl-cffi` 0.17.0·`cffi` 2.1.1·`pycparser` 3.11 추가(TLS 위장, Vimeo 용), `certifi` 2026.10.18 → 2026.10.23(curl-cffi 요구 조건). `THIRD_PARTY_LICENSES` 에 세 패키지와 curl_cffi dll 에 들어간 curl·BoringSSL·zlib·brotli·zstd·c-ares·nghttp2·ngtcp2·nghttp3 고지. **(D069, D071)**
- **`docs`**: PRD 변경 승인 — Vimeo 공개 영상 지원(F12)을 다음 계획으로. `curl_cffi` 를 들이고 `vimeo.com/숫자` 링크는 임베드 주소로 바꿔 쓴다. 비공개·로그인 영상은 계속 받지 않는다. **(D067~D070)**
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.1.0 으로 갱신 — 적용 함수에 선택 인자 `save_timestamp`(파일 날짜 유지)·`track_no_clip`(Track Gain 클리핑 방지)이 추가됐다. 기본값은 꺼짐이라 AVD 의 호출과 동작은 그대로다. 라이선스 3파일은 변경 없음.

## 2026-11-10

- **`chore(release)`**: v1.2.4 — 버튼 모양을 테마 공통 스타일로 통일, 테마 1.4.3(클릭한 버튼에 포커스 고리 없음, 포커스 버튼 Enter), 목록 Tab 순서를 화면 순서로.
- **`fix(ui)`**: 목록의 Tab 순서를 화면 순서(위→아래)로 — 새 항목은 맨 위에 들어가지만 Qt 는 만든 순서를 따라 맨 아래 항목부터 돌았다.
- **`feat(ui)`**: 테마를 Graphite/Paper 템플릿 1.4.3 으로 갱신 — 메인 창에서 포커스를 받은 버튼을 Enter 로도 누른다. 대화상자는 그대로라 삭제 확인 창의 Enter 는 계속 "닫기"를 누른다. **(D065)**
- **`fix(ui)`**: 테마를 Graphite/Paper 템플릿 1.4.2 로 갱신 — Tab 포커스를 받은 버튼의 고리 안에 겹치던 기본 포커스 네모를 지운다. **(D065)**
- **`fix(ui)`**: 버튼 모양을 테마 공통 스타일로 통일 — 항목 카드·대화상자 6곳의 회색 채움 보조 버튼(15개)은 윤곽형으로, 창마다 따로 칠하던 확인 버튼(6개)은 `role="primary"` 로. 빨간 hover(취소·✕·제거)는 유지. 환경설정 동시 다운로드 막대의 직접 쓴 색 3곳을 `@warn`·`@danger` 로. **(D065)**
- **`fix(ui)`**: 테마를 Graphite/Paper 템플릿 1.4.1 로 갱신 — 버튼·체크박스·라디오는 Tab 으로만 포커스를 받아, 마우스로 누른 버튼에 포커스 고리가 남지 않는다. **(D065)**
- **`fix(ui)`**: 완료 항목의 "열기"·"재생" 버튼을 파랑·초록 채움에서 공통 윤곽형으로 — 항목마다 채운 색 버튼이 둘씩 붙어 목록이 색으로 덮였다. 다크의 재생 글자 대비 미달(3.4)도 함께 해소.
- **`fix(ui)`**: 툴바 "완료 지우기"·"목록 비우기"·"설정" 버튼의 회색 채움을 빼고 테마 1.4.0 공통 윤곽형으로 — 채운 회색이 꺼진 버튼처럼 보였다. "목록 비우기"의 빨간 hover 는 유지.
- **`chore(release)`**: v1.2.3 — 정보 가져오는 중 취소(항목·플레이리스트), 테마 1.4.0.
- **`feat(ui)`**: 테마를 Graphite/Paper 템플릿 1.4.0 으로 갱신 — 기본 버튼은 윤곽형, 키보드 포커스는 2px 고리, 토글 버튼 켜짐은 강조색 채움. 흰 바탕 위 윤곽·진행 막대·슬라이더 홈이 보이게 `line2` 로. **(D065)**
- **`fix(playlist)`**: 플레이리스트 정보 가져오는 중 띠에 "취소" 버튼 추가 — 취소한 뒤 늦게 온 목록으로 선택 창이 뜨지 않는다.
- **`docs`**: `docs/legacy/` 삭제 — 코드 주석·REFERENCE 의 옛 ADR·LESSONS 참조를 D·T 번호로 바꾸고, 보류 중이던 ADR-002·005 내용은 OPEN H01·H02 로 옮김. 원문은 `75e69ca` 이전 이력에. **(D066)**
- **`fix(ui)`**: 정보 가져오는 중 "취소" 버튼이 반응하지 않던 문제 — 확인 뒤 항목을 취소됨으로 두고 늦게 온 정보는 버린다. 재시도는 정보 추출부터 다시.
- **`chore(release)`**: v1.2.2 — 기본 저장 경로를 Windows 다운로드 폴더로, GaindB 1.0.0 동기화.
- **`chore(gaindb)`**: 벤더링본을 GaindB 1.0.0 으로 갱신 — 코어 코드는 0.6.0 과 같고 버전 번호와 `THIRD_PARTY_LICENSES`(상류 GUI 테마 고지 추가)만 바뀐다.

## 2026-11-09

- **`fix(config)`**: 기본 저장 경로를 사용자 폴더의 `Downloads` 대신 Windows 가 정한 다운로드 폴더로 — 다운로드 폴더를 옮긴 경우 옮긴 위치. 이미 있는 설정 파일의 경로는 그대로.
- **`chore(release)`**: v1.2.1 — 테마 템플릿 1.2.0 갱신, GaindB 0.6.0 동기화.
- **`feat(ui)`**: 테마를 Graphite/Paper 템플릿 1.2.0 으로 갱신 — 버튼·입력창·목록·슬라이더 등 공통 위젯 스타일, 라이트 테마의 보조 글자·강조 hover 대비 개선, 스핀·콤보 화살표 아이콘. 업데이트 진행 막대의 퍼센트 글자는 숨긴다. **(D065)**
- **`chore(gaindb)`**: 벤더링본을 GaindB 0.6.0 으로 갱신 — PATH 에 없을 때 알려진 설치 폴더에서 ffmpeg 를 찾고, ffmpeg 가 표준 입력을 읽지 않게 한다.

## 2026-11-04

- **`fix(ui)`**: "자세히" 창을 넓은 전용 창으로 바꾸고 안내 문구를 다듬었다.
- **`chore(release)`**: v1.2.0 — 다크·라이트 테마와 전환(D059, D065), 오류를 항목에 남기는 처리(D061, D062), Enter 기본 버튼 수정(D060), 링크 추가 방법 확대(D063), 영상·음성 단계 표시, Qt 소스 안내 보강(D064).
- **`feat(ui)`**: 라이트 테마와 테마 전환 — 기본은 Windows 색 모드를 따르고, 환경설정에서 다크·라이트로 고정할 수 있다. 저장하면 재시작 없이 바뀐다. **(D065)**
- **`docs`**: PySide6·Qt 소스 안내 보강 — 배포 버전의 정확한 소스 경로와 옮겨졌을 때의 경로를 적고, 릴리스 노트에 소스 위치를 넣도록 절차를 고쳤다. **(D064)**
- **`feat(ui)`**: 플레이리스트 확인 중에 도구 모음 아래로 안내 띠와 움직이는 막대를 표시한다.
- **`feat(ui)`**: 화질 목록을 형식·해상도·코덱·크기 열로 정렬해 비교하기 쉽게 했다.
- **`feat(ui)`**: 링크 추가 방법 확대 — Ctrl+V 로 바로 추가, 창으로 끌어다 놓기, 여러 줄 붙여넣기. 여러 링크의 화질 선택 창은 겹치지 않고 하나씩 뜬다. **(D063)**
- **`feat(ui)`**: 상태 표시줄에 목록 요약("진행 2 · 대기 3 · 완료 5")과 저장 폴더를 표시하고, 완료 항목만 목록에서 지우는 "완료 지우기" 버튼을 추가했다. 파일은 지우지 않는다. **(D063)**
- **`fix(ui)`**: "자세히" 창 정리 — 오류 원문을 펼친 채 보여 주고, 맞지 않던 안내 문구를 고치고, 잘못된 주소를 따로 안내한다. Qt 기본 버튼은 한국어로 표시한다.
- **`fix(ui)`**: 시작 시 yt-dlp 버전 확인이 창을 멈출 수 있던 문제 — 백그라운드 스레드에서 확인한다. **(D062)**
- **`feat(ui)`**: 오류를 자동 창 대신 항목에 남긴다 — 상태 라벨에 사유 요약, "자세히" 버튼으로 원문 확인. 정보 가져오기에 실패한 항목도 목록에 남아 재시도할 수 있고, 플레이리스트 항목은 고른 형태를 유지한다. **(D061)**
- **`feat(ui)`**: 진행률이 두 번 도는 이유를 상태 문구로 표시 — 영상·음성을 따로 받을 때 "영상 받는 중", "음성 받는 중"으로 구분한다.
- **`feat(ui)`**: 상태 표시 개선 — 완료는 초록, 대기·취소는 회색으로 구분하고, 완료 시 작업 표시줄을 깜빡이며, 열기·재생·제거 버튼에 툴팁을 단다.
- **`fix(ui)`**: 파일 삭제에 실패하거나 받은 파일이 옮겨졌을 때 아무 안내가 없던 문제 — 이제 경고 창으로 알린다.
- **`fix(ui)`**: 화질 선택 창에서 Enter 를 누르면 다운로드가 취소되고 항목이 사라지던 문제 — Enter 가 첫 버튼을 눌렀다. 화질 선택은 "다운로드", 환경설정은 "저장", 플레이리스트는 "추가"가 눌린다. **(D060)**
- **`feat(ui)`**: Graphite 테마 적용 — 무채색 바탕과 하늘색 강조, 둥근 체크박스·라디오 버튼, 항목 카드 배경, 얇은 진행률 막대. 동작은 그대로다. **(D059)**
- **`chore(utils)`**: 쓰이지 않는 `get_unique_path` 와 그 테스트 삭제 — 같은 이름 처리는 `move_unique` 가 맡는다.
- **`docs`**: 배포 방침의 "비영리 무료 공개"를 "무료 배포"로 정정 — MIT 라이선스에 제한을 더하는 것으로 읽히지 않도록, 저작자 자신의 배포 방식임을 밝힌다. **(D012 부분 번복, D058)**
- **`chore(release)`**: v1.1.0 — 항목별 임시 폴더로 기존 파일 삭제 위험 수정(D056), 같은 이름 번호 보관(D054), 일부 화질 오류 수정(D055), 닫기 확인·종료 정리(D057), 병합 진행률·후처리 단계 표시(D052) 반영.
- **`fix(workers)`**: HLS 등 조각 포맷을 받다 취소하면 임시 폴더와 `.part` 가 남던 문제 — yt-dlp 가 파일을 연 채 남겨 지우지 못했다. 지우기 전에 먼저 수거한다.
- **`fix(ui)`**: 다운로드 중 창을 닫으면 앱이 비정상 종료되고 임시 폴더가 남던 문제 — 끝나지 않은 다운로드가 있으면 확인 창을 띄우고, 취소와 정리를 기다린 뒤 종료한다.
- **`feat(controllers)`**: 앱을 시작할 때 저장 폴더에서 1일이 지난 임시 폴더(`.avd_*`)를 지운다 — 강제 종료로 남은 찌꺼기 정리.
- **`fix(workers)`**: 항목마다 임시 폴더에서 다운로드·병합·후처리·음량 정규화를 끝낸 뒤 저장 폴더로 옮긴다. 같은 이름의 기존 파일이 원본으로 쓰여 지워지거나, 요청 화질과 관계없이 완료 처리되거나, 태그가 덮어써지던 문제를 없앤다. 같은 이름이 있으면 `제목 (1).ext` 로 저장한다.
- **`feat(utils)`**: `move_unique` 추가 — 완료된 파일을 같은 이름을 덮어쓰지 않고 번호를 붙여 저장 폴더로 옮긴다.
- **`fix(core)`**: 일부 YouTube 영상에서 고른 화질이 "Requested format is not available" 로 실패하던 문제 — 다운로드에 JS 런타임 옵션이 없어 정보 추출과 포맷 목록이 달랐다. 세 경로가 같은 옵션을 쓰고 Node·Deno·Bun 을 모두 켠다.
- **`fix(workers)`**: 후처리 단계 표시에서 "MP3 변환 중"·"태그 기록 중" 이 뜨지 않던 문제 — yt-dlp 의 실제 후처리 이름으로 고치고, 다운로드 전에 도는 썸네일 변환은 표시에서 뺐다.

## 2026-11-03

- **`fix(workers)`**: 오류 창 원문에 "[0;31mERROR:[0m" 같은 ANSI 색 코드가 그대로 보이던 문제 — 다운로드·정보 추출·플레이리스트 오류 문자열에서 색 코드를 지운다.
- **`feat(ui)`**: 병합·다운로드가 끝난 뒤 후처리 단계 표시 — "병합 중 100%" 에 멈춘 듯 보이던 동안 상태가 "MP3 변환 중"·"태그 기록 중"·"썸네일 넣는 중" 으로 바뀐다.

## 2026-11-02

- **`fix(ui)`**: 병합이 끝나도 진행률 바가 끝까지 차지 않던 문제 — ffmpeg 의 끝 신호를 100% 로 받고, 바를 라벨과 같게 반올림한다. **(D052)**
- **`fix(core)`**: 진행률 병합기의 후처리 이름이 "Merger" 가 아니어서 "병합 중" 표시·병합 중 슬롯 해제·진행률이 모두 빠지던 회귀 수정. **(D052)**
- **`feat(ui)`**: 병합 단계 진행률 표시 — 진행률 바가 0→100 으로 다시 차고 상태가 "병합 중 42%", 영상 길이를 모르면 "병합 중 1:23" 처럼 처리한 시간을 보인다. **(D052)**
- **`feat(core)`**: 영상+음성 병합 단계가 ffmpeg 진행률(퍼센트·처리한 시간)을 후처리 hook 으로 알린다 — yt-dlp 병합기를 하위 클래스로 바꿔 끼우고, yt-dlp 구조가 바뀌었으면 원래 병합기를 그대로 쓴다. 병합 중 취소도 바로 ffmpeg 를 끝낸다. 화면 표시는 다음 항목. **(D052)**
- **`fix(ui)`**: "최고 화질 (자동 선택)" 항목의 제목 옆 확장자 — 화질 선택 직후 거짓 ".mp4" 를 띄우지 않고, 단일 포맷은 받는 동안·병합 영상은 병합을 시작할 때 실제 확장자(예: SoundCloud ".m4a")로 채운다. 병합 조각(".f137.webm")의 확장자는 표시에 쓰지 않는다. **(D051, D053)**
- **`chore(release)`**: v1.0.2 — certifi·urllib3 보안 핀 상향(D050), 완료 항목 재생 버튼(D049), 보안 정책 후속(D045, D046) 반영.
- **`fix(deps)`**: `certifi` 2026.10.18·`urllib3` 2.8.0 으로 핀 상향 — pip-audit 가 보고한 취약점(PYSEC-2026-4320, PYSEC-2026-4175~4177) 해소. 앱 HTTPS 요청 경로에 쓰인다. **(D050)**
- **`feat(ui)`**: 완료된 항목에 "▶ 재생" 버튼 — 폴더 열기와 ✕ 사이, 받은 파일을 OS 기본 앱(동영상 플레이어·음악 앱)으로 연다. 파일이 옮겨졌거나 지워졌으면 아무 일도 하지 않는다. **(D049)**
- **`fix(ui)`**: yt-dlp 업데이트 창의 워커 시그널 연결 두 개에 `QueuedConnection` 명시 — 프로젝트 규칙(D013) 정리, 동작 변화 없음.
- **`build`**: 개발 의존성에 `pip-audit` 2.10.1 추가, 릴리스 절차의 빌드 앞에 의존성 취약점 검사(`pip-audit -r requirements.txt`) 단계. **(D045)**
- **`fix(ui)`**: 형식 선택 창의 제목·채널명과 플레이리스트 창의 제목을 서식 없는 글자로 표시 — 전에는 HTML 처럼 생긴 제목이 굵은 글씨·링크로 해석됐다. (SECURITY_POLICY §4)
- **`refactor(updater)`**: 쓰이지 않던 앱 자체 업데이트 코드 `AppUpdater` 삭제 — 무결성 검증 없이 exe 를 받아 `shell=True` 배치로 실행하던 코드. **(D046)**

## 2026-10-29

- **`fix(ui)`**: exe 를 새 폴더에서 처음 실행하면 작업표시줄에 Windows 기본 아이콘이 뜨던 문제 — Qt 가 찾는 `IDI_ICON1` 리소스가 PyInstaller exe 에 없어 창 클래스 아이콘이 기본값이었다. 창을 띄우기 전에 클래스 아이콘을 `avd.ico` 로 바꾼다. **(D042)**
- **`chore(release)`**: v1.0.1 — 앱 아이콘(D042) 반영. 앱 정보의 버전도 `APP_VERSION` 하나에서 읽는다.
- **`feat(ui)`**: 앱 아이콘 추가 — 창 제목줄·작업표시줄·Alt+Tab·`AVD.exe` 파일 아이콘이 모두 같은 그림(`assets/icons/avd.png`·`avd.ico`). 소스 실행도 작업표시줄에 python 대신 AVD 아이콘. **(D042)**
- **`chore(release)`**: v1.0.0 — 첫 GitHub Release. Windows x64 배포본(onedir, yt-dlp 2026.10.26 번들)과 같은 커밋의 소스 zip.
- **`docs(release)`**: README 설치 절에 Windows 배포본 안내(zip 풀기 → ffmpeg·Node.js → `AVD.exe`, `config.json`·`_internal\gaindb\` 위치) 추가, 릴리스 절차서 `docs/RELEASE.md` 신설.
- **`feat(updater)`**: yt-dlp 업데이트가 성공하면 완료 창의 "닫기" 를 누를 때 앱이 스스로 다시 시작해 새 버전을 쓴다 (exe·소스 실행 모두). 끝나지 않은 다운로드가 있으면 재시작 대신 안내. **(D041)**
- **`build`**: 빌드 스크립트 `build.ps1` 추가 — 커밋 안 된 변경이 있으면 멈추고, PyInstaller → `LICENSE`·`NOTICE`·`THIRD_PARTY_LICENSES`·`README.md` 동봉 → `release\` 에 exe zip 과 같은 커밋의 소스 zip(`git archive`). **(D011, D040)**
- **`docs(license)`**: 루트 `THIRD_PARTY_LICENSES` 신설 — exe 배포본에 실리는 Python·PyInstaller 부트로더·PySide6/Qt(LGPL-3.0 + GPL-3.0 전문)·yt-dlp·requests·numpy·scipy 등 13절의 라이선스 전문. `NOTICE` 에 이 파일과 배포본 안 `gaindb` 위치(`_internal\gaindb\`) 안내. **(D011)**
- **`fix(updater)`**: exe 배포본에서 yt-dlp 업데이트가 pip 대신 wheel 교체로 동작 — 전에는 `sys.executable -m pip` 이 AVD.exe 를 하나 더 띄웠다. 완료 뒤 "다시 시작하면 적용" 안내. 소스 실행은 그대로 pip. **(D038)**
- **`feat(updater)`**: exe 배포본용 yt-dlp 교체 함수 `install_ytdlp_wheel` 추가 — PyPI 순수 파이썬 wheel 을 받아 sha256 대조 뒤 `yt_dlp` 폴더 교체, 실패하면 기존 폴더 유지. 워커 연결은 다음 커밋. **(D038)**
- **`feat(config)`**: exe 배포본은 `config.json` 을 exe 옆에 둔다 (포터블). 소스 실행 위치는 그대로. **(D039)**
- **`build`**: PyInstaller 6.22.3 onedir 빌드 설정 `AVD.spec` 추가 — `gaindb/`(LGPL)·`yt_dlp` 를 실행 파일에 묶지 않고 `_internal\` 아래 평문 `.py` 로 배치, `gaindb` 라이선스 3파일 동봉. 개발 의존성에 pyinstaller 핀. **(D011, D038)**
- **`docs`**: 세 번째 계획(ruff 기본 규칙) 인수 확인 — pytest 83·ruff 통과, 실기기 다운로드·폴더 열기 정상.
- **`chore(dev)`**: ruff 규칙 고정(`E4·E7·E9·F`) 해제 → 0.17 기본 규칙 채택, `BLE001`·`S110` 만 제외 (워커 예외 경계·정리 단계는 의도된 코드). 앱 코드 위반 0건. **(D037, D035 부분 대체)**
- **`refactor`**: ruff 수동 정리 8건 — 오류 안내 문구의 이어 붙인 문자열 괄호(문구 불변), 탐색기 호출 `check=False` 명시, 중첩 `if` 합치기 등. **(D037)**
- **`refactor`**: ruff 안전 자동 수정 7건 — 0/100 고정을 `max`/`min` 으로, 같은 본문 분기 합치기, 빈 `pass`·중복 타입 제거 (동작 불변). **(D037)**
- **`style`**: import 순서 정리 19개 파일 (ruff `I001` 자동 수정, 동작 불변). **(D037)**
- **`docs`**: 두 번째 계획(PlaylistProbeWorker 시그널 개명) 인수 확인 — 플레이리스트 확인·취소·깨진 URL 실기기 통과, `QThread: Destroyed` 없음.

## 2026-10-28

- **`fix(playlist)`**: `PlaylistProbeWorker` 결과 시그널 `finished`→`probe_ready` — QThread 내장 `finished` 를 가려 스레드 종료 전 `deleteLater` 가 걸릴 수 있던 문제. 정리는 내장 `finished` 에만 연결, 워커가 내장 시그널을 가리지 않음을 테스트로 고정. **(R§4 T2)**
- **`docs`**: 첫 계획 인수 확인 — pytest 77·ruff 통과, gaindb·앱 코드 무변경, 성공 기준 장면 통과. 표본 6/8 통과(Vimeo·Naver TV 는 AVD 밖 원인으로 기록). **(D033, D036)**
- **`docs`**: 2026-07-09 작업분(썸네일 동시성 게이트·자동 재시도) 실기 검증 결과 기록 — 창 없는 하네스 대리 판정, 1-A·1-B·2-A~2-E·3 통과. mp3 의 UTF-8 ID3v1(yt-dlp 기본 동작) 발견. **(D036)**
- **`test`**: 파일 유틸 특성 테스트 23개 — NFD→NFC, Windows 금지 문자·200자 자름, 중복 파일명 `(1)`·`(2)`, 영상 길이 표시 경계. **(D023)**
- **`test`**: 다운로드 워커 파싱 함수 특성 테스트 54개 — 오류 일시/영구 분류(403·429 일시, 포장된 404 영구), ETA·크기 문자열 파싱. **(D023)**

- **`docs(readme)`**: config 위치(앱 폴더)·문서 안내(docs/ 체계)·디렉터리 구조를 현행에 맞춤.

- **`chore`**: 본체 라이선스 Apache-2.0 → MIT 전환 — `LICENSE` MIT 전문(META PUBLIC), `NOTICE`·README 라이선스·면책 절 정정. `gaindb/` 는 LGPL-2.1-or-later 그대로. **(D017, 2026-07-24 `0a85ea5` ADR-009 번복)**

- **`chore(dev)`**: 개발 도구 추가 — `requirements-dev.txt`(pytest 9.2.0·ruff 0.17.3), `pyproject.toml`(ruff 는 gaindb 제외·규칙 E4/E7/E9/F 고정, pytest 경로). **(D035)**

- **`chore(deps)`**: Python 3.15 대응 — PySide6 계열 6.12.0·numpy 2.5.4·scipy 1.18.1, README Python 하한 3.12 로 정정. **(D027, D028)**

- **`docs`**: metarche 문서 체계 완성 — 새 루트 `CLAUDE.md`, `docs/PROGRESS.md`·`docs/REFERENCE.md`(함정 대장 T1~T16), `.claude/settings.json`·훅 3개(PROGRESS 주입·PRD 변경 중 차단·ruff 검사).

- **`docs`**: PRD 승인 — 질의응답 Q014~Q036·결정 D017~D034 반영 (첫 계획: venv 3.15·의존성 상향 → MIT 전환·README 정합 → pytest 특성 테스트 → 실기 검증·표본 8건).

- **`docs`**: metarche 문서 체계로 이관 착수 — `CLAUDE.md`·`WORKLOG.md`·`ADR.md`·`LESSONS.md` 를 `docs/legacy/` 로 이동, `docs/PRD.md` 초안·`docs/discovery/`(QA_LOG·DECISIONS·OPEN·ADOPT_MAP) 신설.
    - 기존 ADR·로드맵·교훈은 DECISIONS D001~D020 과 PRD 초안으로 역추출. 본체 라이선스를 MIT 로 되돌리기로 결정(D017, `gaindb/` 는 LGPL 유지) — 파일 반영은 PRD 승인 후 별도 커밋.
    - 새 루트 `CLAUDE.md` 는 문서 단계에서 작성 예정이라, 그때까지 README·본 파일의 `CLAUDE.md`/`WORKLOG.md` 링크는 끊겨 있음.

## 2026-08-08

- **`chore(gaindb)`**: 벤더링본을 GaindB 0.5.1 로 갱신 — 서브패키지 라이선스 Apache-2.0 → LGPL-2.1-or-later 재정정. **(ADR-010)** **(2026-07-24 `b582bc9` 라이선스 판단 번복)**
    - 상류 GaindB 가 mp3gain(LGPL-2.1-or-later) 파생임을 확인해 LGPL 로 재라이선싱 → 벤더링본도 그 상태로 재반영. `gaindb/` 9개 모듈의 SPDX 헤더가 `LGPL-2.1-or-later` 로 바뀌고 `id3.py`·`tag.py`·`frame.py`·`writer.py`·`analysis.py` 에 mp3gain 원저작자(Glen Sawyer 등) 고지와 원본 대비 변경 내역 헤더가 붙었으며, docstring 의 "독립 구현" 표현이 "개작(파생)" 으로 정정됐다. `LICENSE`(LGPL-2.1 전문)·`NOTICE`(mp3gain attribution·변경 표시·소스 제공처)·`THIRD_PARTY_LICENSES` 3파일을 상류 정본으로 교체.
    - **코드 로직 무변경**을 AST 비교로 검증 — docstring 을 제거한 AST 가 9개 모듈 전부 동일(차이는 헤더 주석·docstring·`__version__` "0.5.0"→"0.5.1" 뿐). 트랙 모드 공개 API(`analyze_file`·`apply_file_track_gain`) 시그니처 불변이라 `download_worker.py` 무수정 호환. `import gaindb`·`import main`·게인 API 스모크 통과.

- **`docs`**: GaindB 라이선스 재정정 반영 — 폴더 경계 이중 라이선스·배포 방침 명문화. **(ADR-010)**
    - ADR-010 신설(ADR-008 의 "mp3gain 독립 구현"·"clean-room" 서술 철회, ADR-009 는 결정 유지·동기 일부 소멸 명기). `ADR.md`·`CHANGELOG.md` 의 기존 본문은 규약(수정 금지·삭제 금지)대로 손대지 않고 새 항목으로만 번복을 기록하되, WORKLOG 섹션 4 인덱스는 오독 방지를 위해 ADR-008/009 요약에 대체 사실을 덧붙였다.
    - 라이선스 서술 정정 4곳 — 루트 `NOTICE`(gaindb 문단을 LGPL 고지·mp3gain 파생·§5 근거·소스 제공처로 재작성), `README.md`(라이선스 절을 이중 라이선스 구조로 개편), `CLAUDE.md` 1(라이선스 줄), `workers/download_worker.py`("GaindB(mp3gain clean-room)" 주석).
    - 배포 방침 명문화 — **비영리 무료 공개**(유료 판매·상업적 재판매 없음)를 `NOTICE`·`README.md` 에, 이용 제한·사용자 책임·무보증(Apache-2.0·LGPL-2.1 양쪽 무보증 조항), **DRM 우회 금지 방침**(우회·무단 접근을 돕는 기능은 도입하지 않음 — 쿠키 지원 보류가 그 첫 사례)을 `README.md` 에 추가. README 잔여였던 게인 기능·numpy/scipy 의존 한 줄도 함께 반영.
    - WORKLOG 3.1 의 재정정 항목은 완료 처리하고, 남은 배포물 요건(PyInstaller onedir 로 `gaindb/` 평문 배치 = 교체 가능성, 릴리스에 소스 아카이브 첨부 = 소스 제공, 의존성 전문 모음 `THIRD_PARTY_LICENSES` 신설)만 후속 항목으로 남겼다. LGPL 준수 5항 중 3항(고지 보존·변경 표시·전문 포함)은 이번 커밋으로 충족.

## 2026-07-29

- **`docs`**: 환경별 파일 참조 규칙(8.1)·커밋 작성자 고정 규약 추가.
    - `CLAUDE.md` 8.1 을 실행 환경 분기로 개정 — 인증된 접근이 있는 환경은 작업 트리 직접 읽기, 웹 채팅은 사용자에게 로컬본 요청. 공개 시절 캐시가 낡은 내용을 성공 응답으로 돌려주는 위험을 명시(이번 세션에서 실제로 오판했음). 비공개 기간 동안의 세션 시작 절차를 11.1 에 추가하고, 7 에 작성자 고정 규약을 넣음. `LESSONS.md` Git 그룹 3건 추가.

- **`chore`** `fbbccbf`: 커밋 작성자 이메일 4종을 `ggoyong2@gmail.com` 으로 통일 (전체 히스토리 재작성).
    - 125개 커밋의 작성자가 gmail·genspark·noreply·naver 4종으로 갈려 있어 `git filter-repo --mailmap` 으로 통일. 전 커밋 해시가 바뀌므로 `CHANGELOG.md`·`ADR.md`·`WORKLOG.md` 가 인용하던 해시를 `.git/filter-repo/commit-map` 으로 일괄 치환(81줄), 인용 해시 67개 전수를 `git cat-file -t` 로 검증. 원인은 전역 `~/.gitconfig` 유실 구간에서 GenSpark 도구·GitHub 웹 편집기가 각자 기본 이메일을 채운 것 — 재발 방지로 AVD·GainDB 양쪽 리포 로컬에 작성자 고정. 사전 백업 `..\AVD-backup.bundle`. 강제 푸시로 원격 반영했으므로 이전 clone 사본과는 히스토리가 갈린다. (메타 파일만 바뀐 커밋이나, 문서 편집이 아니라 리포 전체 해시가 바뀐 사건이라 7 의 메타 커밋 제외 규칙의 예외로 기록.)

## 2026-07-26

- **`chore(gaindb)`**: 벤더링본을 GaindB v5(0.5.0)로 갱신 + 상류 공개 URL 기록. **(ADR-008)**
    - 상류 GaindB 가 <https://github.com/metapbl/GainDB> 로 공개(0.5.0)되고 벤더링 대상 `gaindb/` 에 소규모 개정이 있어 3개 파일 재반영: `__init__.py`(프로그램명/버전 단일 진실원 `__version__`/`PROGNAME` 노출), `decode.py`(ffmpeg/ffprobe 자식 프로세스에 `CREATE_NO_WINDOW` — Windows 콘솔 깜빡임 방지, AVD 도 직접 이득), `id3.py`(내부 에러 상수 `M3G_ERR_*`→`ID3_ERR_*` 명명 정리, 공개 API 무변경). 트랙 모드 API 시그니처 불변 → `download_worker.py` 무수정 호환. 라이선스 3파일은 내용 동일. 컴파일·`import main`·게인 API 스모크 통과. 루트 `NOTICE`·ADR-008 에 벤더링 출처(공개 URL, 버전 0.5.0) 기록.

## 2026-07-24

- **`chore`**: 프로젝트 라이선스 MIT → Apache-2.0 전환. **(ADR-009)**
    - `LICENSE` 를 Apache-2.0 표준 전문으로 교체하고 루트 `NOTICE` 신설(저작권자 `META PUBLIC`; AVD 본체 + 번들 `gaindb/` 서브패키지 + PySide6(LGPL)·yt-dlp·numpy/scipy(BSD)·ffmpeg 외부 호출 고지). 번들 `gaindb/` 가 Apache-2.0 이 되며 갈렸던 본체(MIT) 표기를 통일하고, Apache-2.0 의 명시적 특허 라이선스 조항 보호를 프로젝트 전체로 확장. `README.md`·`CLAUDE.md` 의 "MIT" 표기와 ADR-008 의 "AVD 본체 MIT" 서술을 Apache-2.0 으로 갱신. GitHub 계정 `metapbl` 과 저작권자 `META PUBLIC` 은 별개 층위(식별자 ≠ 저작권 귀속 주체).

- **`chore(gaindb)`** `b582bc9`: 벤더링본을 GaindB v3 최종본으로 갱신 + Apache-2.0 라이선스 동봉. **(ADR-008)**
    - GaindB 최종본(v3) 재벤더링(`gaindb/` 9개 파이썬 파일 전체 교체). upstream 이 `apply_gain.py` 를 리포 루트→`gaindb/` 패키지 안으로 옮겨 AVD 가 매번 하던 import 교정(`from apply_gain` → `from gaindb.apply_gain`)이 불필요해짐 → 원본 무수정 복사. GaindB 가 Apache-2.0 으로 정식 라이선싱(전 파일 SPDX 헤더, "clean-room"→"독립 구현" 문구 정리)됨에 따라 준수를 위해 상류 `LICENSE`·`NOTICE`·`THIRD_PARTY_LICENSES` 를 `gaindb/` 에 동봉(AVD 본체는 MIT 유지, 서브패키지만 Apache-2.0). 라인엔딩은 v3 기준 LF 통일. 트랙 모드 공개 API(`analyze_file`·`apply_file_track_gain`) 시그니처 동일 → `download_worker.py` 무수정 호환(api.py 실질 변경은 주석 문구 정리뿐).

## 2026-07-23

- **`docs`** `6b14ccd`: GaindB 음량 정규화 Windows 실환경 검증 완료 + yt-dlp 핀 정책 명문화. **(ADR-008)**
    - 게인 On/Off·목표 dB 조절·MP3 다운로드 후 음량 반영·완료 라벨을 실기에서 확인(정상). `requirements.txt` 의 yt-dlp 저버전 핀(2026.3.17)은 의도적 유지로 결정 — `pip install` 이 항상 저버전을 설치하게 두면 앱 기동 시 자동 업데이트(`37b6164`)가 반드시 발동해 최신화하므로, 매 설치가 "구버전 설치 → 자동 업데이트 → 최신화" 경로의 리허설이 된다(실기 최신화 확인). WORKLOG 3 에 근거 기록.

- **`chore(gaindb)`** `42b3df7`: 벤더링본을 GaindB v2 안정본으로 갱신 (api·apply_gain·tag). **(ADR-008)**
    - GaindB 가 일부 개정되어(당분간 고정 예정) 변경된 3개 파일만 재벤더링. `api.py` 에 앨범 모드 공개 함수 6종(`group_by_album`·`analyze_album_file`·`album_gain_from_files`·`compute_album_display`·`apply_file_album_gain`·`result_from_album_raw`) 이 신설됐으나 AVD 가 쓰는 트랙 모드 API(`analyze_file`·`apply_file_track_gain`) 시그니처는 동일 → 완전 하위 호환. `apply_gain.py` 는 `_apply_one_album_file` 추출 등 앨범 경로 공유 리팩터. 벤더링 교정(`from apply_gain` → `from gaindb.apply_gain`) 재적용. `__init__`·`analysis`·`decode`·`frame`·`id3`·`writer` 는 v2 와 동일해 변경 없음.

- **`feat(ui)`** `d1d7135`: 환경설정에 MP3 음량 정규화 컨트롤 추가 (접이식 슬라이더+입력창). **(ADR-008)**
    - `ui/preferences_dialog.py` 에 "MP3 음량 정규화" 그룹 추가. 체크박스 ON 시에만 상세(접이식 `QWidget`)가 펼쳐지며 다이얼로그가 `adjustSize()` 로 늘어난다. 목표 dB 는 슬라이더와 입력창(`QLineEdit`+`QDoubleValidator`)이 공존해 서로 동기화하고 0.5dB 단위로 양자화(정수 슬라이더를 ×2 스케일링, 범위 150~210 = 75.0~105.0dB). 이전 `QSpinBox` 초안은 다크 테마 화살표 미표시·레이아웃 깨짐으로 폐기했던 방향을 대체.

- **`feat(gain)`** `86271f6`: 새 GaindB api 연동 + 완료 라벨에 적용 dB·클리핑 표시. **(ADR-008)**
    - `workers/download_worker.py` 가 `gaindb.api.analyze_file`(비파괴 분석, `clip_state` 확보) → `apply_file_track_gain`(seed 재사용 적용) 2단계로 전환. `normalize_done(float, bool)` 시그널로 적용 dB(`steps*DB_PER_STEP`)·클리핑 여부(`clip_state == "definite"`)를 전달. `controllers/download_manager.py` 가 이를 위젯에 배선하고, `ui/download_item_widget.py` 가 완료 라벨을 `완료 · 음량 +4.5dB` / `…(클리핑)` / `완료 (음량 조정 실패)` / `완료` 로 표시(음수는 U+2212 사용). 목표→89 오프셋 변환은 api 안에 캡슐화돼 GUI 는 목표 dB 만 넘긴다.

- **`chore(gaindb)`** `39aeffe`: 벤더링본을 GaindB 최신 리팩터로 교체 (api.py 도입). **(ADR-008)**
    - GaindB 가 CLI·GUI·AVD 공유 순수 함수 API 계층(`gaindb/api.py`)을 도입해 벤더링본 전체를 최신 리팩터로 교체. 원본 루트 모듈 `apply_gain.py` 를 `gaindb/` 패키지 안으로 벤더링하고, `api.py` 의 `from apply_gain import …` 를 `from gaindb.apply_gain import …` 로 교정.

## 2026-07-10

- **`chore`** `00e3db0`: GaindB 패키지 벤더링 (mp3gain 클린룸 재구현) — MP3 음량 정규화용. **(ADR-008)**
    - `gaindb/` 8개 파일(`__init__`·`analysis`·`decode`·`frame`·`id3`·`tag`·`writer`·`apply_gain`)을 별도 프로젝트(GaindB)에서 AVD 루트로 복사. MIT(AVD) 안에 클린룸 재구현 코드를 담되 출처·라이선스 근거는 GaindB 의 `LICENSE_REVIEW.md` 로 소급.

- **`feat`** `417d328`: NORMALIZING 상태 + mp3 게인 설정 키 추가 (음량 정규화 토대). **(ADR-008)**
    - `models/download_item.py` 의 `DownloadStatus` 에 `NORMALIZING = "음량 조정 중"` 추가, `is_active` 에 포함(진행 중으로 카운트). `utils/config_manager.py` `DEFAULT_CONFIG` 에 `mp3_gain_enabled`(bool, 기본 False)·`mp3_gain_db`(float, 기본 89.0, 범위 75.0~105.0) 두 키 추가.

- **`feat`** `c5c4a3c`: 다운로드 후 MP3 음량 정규화 적용 + 병합·정규화 시 동시성 슬롯 해제. **(ADR-008)**
    - `workers/download_worker.py` 에 `normalizing`/`normalize_failed(str)` 시그널과 `_apply_gain_normalization()` 추가. MP3(`ext == "mp3"`) + `gain_enabled` 일 때만 트랙 모드로 `apply_track_gain()` 호출(`db_gain_mod = gain_db - 89.0`). 실패 시 `normalize_failed` emit 후에도 `download_finished` 는 그대로 emit(게인은 부가 기능). `controllers/download_manager.py` 가 `active_count()` 에서 MERGING·NORMALIZING 을 제외해 슬롯을 풀고, `item_normalize_failed` 로 실패를 중계. numpy 2.5.1·scipy 1.18.0(BSD) 을 `requirements.txt` 에 추가(GaindB ReplayGain 분석용).

- **`fix(downloader)`** `21ccde9`: MP3 '주석(comment)' 태그 깨짐 해소 — `meta_comment` 빈 값 **(ADR-004 부분 번복)**.
    - ID3v1 제거(아래 항목) 뒤에도 MP3 '주석' 열만 `?뱀떊怨쇱쓽…` 로 계속 깨진다는 실기 재보고. 제목·아티스트·장르·날짜는 정상. 원인은 별개 문제였다: `_NFCNormalizePP` 가 `meta_comment` 에 YouTube description 을 넣으면 `FFmpegMetadataPP` 가 이를 **비표준 `TXXX:comment` 프레임에 UTF-16 으로** 쓰는데, 한글 Windows 탐색기 '주석' 열이 이 프레임을 CP949 로 오해석해 깨졌다. 표준 `TIT2`/`TPE1`(제목·아티스트)은 영향 없어 "주석만" 깨진 것.
    - 해법: `meta_comment` 를 빈 문자열로 둔다. 빈 값이면 ffmpeg 가 comment 프레임 자체를 만들지 않아(실측 확인) 깨질 텍스트가 남지 않는다. 영상 URL 은 별도로 박히는 `purl` 태그가 보관하므로 정보 손실 없음. (ADR-004 는 여기 description 을 넣도록 했었음 — 그 부분만 번복.)

- **`fix(ui)`** `0383131`: yt-dlp 업데이트 진행바 100% 굳음 해소 — 결정 진행바 + 단계 기반 진행률.
    - 실기에서 업데이트 진행바가 0~100% 로 차오르지 않고 100% 만 보였다. 원인은 busy 인디케이터(`setRange(0,0)`) 가 Fusion 스타일 + 모달 `exec()` 환경의 Windows 에서 애니메이션이 안 돌고 꽉 찬 막대로 굳어 보인 것.
    - 해법: 결정(0~100) 진행바로 바꾸고 pip 출력 단계를 인식해 계단식으로 올린다(Collecting 10 → Downloading 15, 받은/전체 MB 파싱 시 15~55% → Installing 60 → Uninstalled 85 → Installed 95 → done 100). 다운로드 진행 라인이 'downloading' 단어 없이 `1.6/3.2 MB` 형태로만 오는 경우가 많아 크기 패턴을 단어와 무관하게 검사. 단조 증가만 허용하고, 정체 구간은 400ms heartbeat 로 +1 씩 기어가 '멈추지 않음' 을 보장.

- **`fix(ui)`** `c26c0db`: 다운로드 진행 중 ✕(삭제) 버튼 숨김.
    - 실기 피드백에서 진행 중 '취소'(중단) 와 ✕(취소+제거) 가 나란히 보여 혼란스럽다는 지적. `update_status` 의 활성 상태(FETCHING/DOWNLOADING/MERGING) 에서 `btn_remove` 를 숨겨 '취소' 단일 경로로 통일. 비활성 상태(WAITING/DONE/ERROR/CANCELLED) 에서만 ✕ 노출. (참고: '취소를 일시정지로' 는 yt-dlp 다운로드 URL 토큰 만료로 재개 시 이어받기가 대부분 실패해 반쪽 기능이 되므로 보류.)

- **`fix(downloader)`**: MP3 한글 태그 깨짐 해소 — ID3v1 기록 중단.
    - 실기에서 MP4 태그는 정상인데 MP3 만 제목·아티스트가 `?뱀떊怨쇱쓽…` 식으로 깨지는 증상 확인(예: `watch?v=OuRZge0MNEg`). 원인은 `-write_id3v1 1` 옵션. ID3v1 규격은 인코딩 개념이 없어 FFmpeg 가 UTF-8 바이트를 그대로 밀어 넣는데, 한글 Windows 의 탐색기·플레이어가 그 바이트를 CP949 로 디코딩해 mojibake 가 됐다. (sandbox 에서 ID3v1 원바이트를 CP949 로 디코딩하니 사용자가 본 깨짐 문자열과 정확히 일치함을 실측 확인.)
    - 해법: `postprocessor_args.ffmpeg` 에서 `-write_id3v1 1` 제거, `-id3v2_version 3` 만 유지. ID3v2.3 은 UTF-16 으로 한글을 온전히 담고 최신 플레이어가 이를 읽어 정상 표시된다. ID3v1 은 1990년대 규격이라 한글을 원천적으로 표현 못 하므로 손실 없음.

## 2026-07-09

- **`feat(ui)`** `37b6164`: yt-dlp 업데이트 비동기화 — 워커+모달 진행 다이얼로그.
    - 실기에서 업데이트 시 창 전체가 ~10초 얼어붙어 "강제 종료된 것처럼" 보이는 증상 확인. 원인은 `_check_ytdlp_update` 가 `updater.update()`(내부 `subprocess.check_call`) 를 GUI 스레드에서 동기 실행해서였음.
    - 해법: `UpdateWorker(QThread)` 로 pip 을 `subprocess.Popen` 실행하며 stdout 을 `progress_text(str)` 로 한 줄씩 흘리고 완료 시 `done(bool, str)` 방출(내장 `finished` 와 겹치지 않게 명명). `UpdateProgressDialog(QDialog)` 는 `setModal(True)` 로 메인창을 차단하고 진행 중 닫기·ESC·X 를 막아 중간 강제 종료를 방지. pip 은 % 를 안 주므로 진행바는 busy 인디케이터, 상태 라벨에 pip 마지막 출력을 실시간 표시. `_check_ytdlp_update` 는 Yes 시 `_run_ytdlp_update` 로 워커+다이얼로그를 엮어 `exec()` 모달 진입, 워커 참조를 `self` 에 보관해 GC 사망 방지.
    - 검증: ruff/compile/app-boot OK, 워커 시그널 성공(code 0→done True)·실패(code 1→done False, 코드 안내) 경로 시뮬레이션 통과, 다이얼로그 인스턴스화·완료 후 닫기 활성 확인.

- **`fix(thumbnail)`**: 미리보기 썸네일 누락 근본 해소 — 후보 URL 폴백 체인.
    - 실기 검증에서 다운로드는 완료되나 리스트 썸네일이 일부(약 44%) 비는 증상 확인. 원인은 앱이 `info["thumbnail"]` 단일 URL(YouTube `maxresdefault.jpg`)만 시도하는데, 최고화질 원본이 없는 영상(개인 업로드·가사영상 등)은 그 URL 이 404 라 재시도해도 영영 실패였음. #1 의 동시성 게이트는 "요청 폭주 타임아웃" 만 완화했을 뿐 이 404 원인은 별개였음.
    - 해법: `InfoFetcher` 가 `thumbnail` 단일값 대신 `thumbnail_candidates`(화질 내림차순 리스트)를 만든다. (a) yt-dlp `thumbnails` 리스트 상위 후보 + (b) YouTube videoid 로 조립한 표준 URL(maxres→sd→**hqdefault**). `hqdefault` 는 모든 YouTube 영상에 존재하는 최후의 보루. `ThumbnailWorker` 가 후보를 순서대로 시도해 첫 성공에서 멈춘다. 모든 후보 실패 시 마지막 사유를 콘솔에 진단 로그로 남긴다.
    - 검증: 실제 영상 후보 리스트 7개 생성·hqdefault 폴백 포함 확인, 워커 통합(첫 404→다음 후보 성공, 전부 404→failed, 단일 문자열 하위호환) 통과, Qt webp 지원 확인, ruff/compile/app-boot OK.

- **`feat(worker)`**: 다운로드 일시적 오류 자동 재시도·백오프 (무인 회복). **(ADR-007)**
    - `DownloadWorker.run()` 이 `Downloader.download()` 전체를 세션 레벨 재시도 루프로 감쌈. 매 시도 `Downloader` 를 새로 생성(=새 `YoutubeDL` 세션, `extract_info` 재실행)해 만료 토큰을 갱신 — yt-dlp 내부 `retries=10` 이 못 고치는 시작 시점 토큰 만료 403 을 회복.
    - 오류 분류 `_is_transient_error`: 영구 패턴(비공개·삭제·지역차단·연령제한 등) 우선 검사 후 일시 패턴(403·429·5xx·타임아웃·연결 오류 등), 어디에도 안 걸리면 보수적으로 영구(즉시 ERROR). 일시적 오류 한정 지수 백오프(2→5→10초) 최대 3회, 최종 실패 시에만 `error` 1회.
    - 새 시그널 `retrying(현재, 최대)` → `DownloadItemWidget.update_retrying` 이 "재시도 중 (N/M)" 라벨 표시. 백오프 대기는 0.1초 단위 취소 폴링으로 반응성 유지 (대기 중 취소 시 `cancelled` 로 종료).

- **`fix(worker)`**: 영구성 4xx(400/401/404/410) 오분류로 인한 헛재시도 차단. **(ADR-007)**
    - 실제 yt-dlp 오류 문자열을 직접 추출해 대조한 결과, 404 등은 `Unable to download webpage: HTTP Error 404 ...` 로 포장돼 와 일시 패턴 `unable to download webpage` 에 걸려 재시도로 오분류됨(존재하지 않는 영상을 3회 헛시도). `_PERMANENT_PATTERNS` 에 `http error 400/401/404/410`·`not a valid url` 을 추가해 일시 패턴보다 먼저 잡음. 403(토큰 만료)·429(rate-limit) 는 일시 유지.

- **`fix(ui)`**: 플레이리스트 일괄 추가 시 리스트 썸네일(UI 미리보기) 일부 누락 해소.
    - 원인: `_on_info_fetched` 가 정보 추출 완료마다 `ThumbnailWorker` 를 게이트 없이 즉시 `start()` → 60 항목 일괄 추가 시 짧은 시간에 수십 개의 HTTP GET 이 몰려 일부가 `TIMEOUT_SEC=10` 안에 응답 못 받고 `failed` 로 빠진 뒤 재시도 없이 조용히 누락(약 25%). 결과 파일 임베드 썸네일은 정상 — ADR-001 의 두 대상 분리상 UI 경로만의 문제였음.
    - 해법(둘 다): (가) 썸네일 전용 동시성 게이트 신설(`_thumb_pending`/`_thumb_running`, 고정 한도 `THUMB_CONCURRENCY=4`, 다운로드 `max_concurrent` 와 독립 — 썸네일은 순수 I/O 대기라 CPU·디스크 부담 없음). (나) 실패 시 `THUMB_RETRY_DELAY_MS=1500` ms 후 1 회에 한해 지연 재큐잉(`_thumb_retry`), 소진 시 조용히 포기. 슬롯 회수·객체 소멸은 워커 QThread 내장 `finished` 한 곳에서 처리.
    - 검증: 오프스크린 시뮬레이션으로 동시 실행 peak ≤ 4, 일시 실패 항목 1 회 재시도 후 성공, 지속 실패 항목 재시도 1 회로 제한 후 포기, 큐 완전 소진 및 `_thumb_retry` 정리, 제거 흐름(대기·실행 중 항목)에서 게이트 정리·후속 항목 정상 소진 확인.

## 2026-06-03

- chore: 미사용 import 일괄 제거 (Ruff F401) — `main.py`(Qt), `controllers/download_manager.py`(DownloadItem), `controllers/playlist_flow.py`(PlaylistEntry), `ui/add_link_dialog.py`(Qt·QKeyEvent), `ui/download_item_widget.py`(open_folder), `ui/format_select_dialog.py`(QSizePolicy), `ui/main_window.py`(QPixmap), `utils/config_manager.py`(os), `workers/download_worker.py`(os), `workers/info_worker.py`(VideoInfo) 등 11건. 동작 변경 없음.

## 2026-06-02

- **`feat(playlist)`** `6361552`: 플레이리스트 일괄 다운로드 + 워커 QThread 시그널 섀도잉 크래시 해소. **(ADR-006)**
    - 한 URL 로 플레이리스트 N 개 항목 일괄 추가. `controllers/playlist_flow.py` 상태머신이 `PlaylistProbeWorker`(`extract_flat`, 상한 500)→`PlaylistSelectDialog`(체크박스·전체선택/해제·영상/음원 단일 선택)→선택 항목 큐 투입을 단일 소유. 항목별 화질 다이얼로그 생략, 다이얼로그 선택을 전체 적용. 음원 비트레이트는 `core/downloader.py` 단일 출처 위임.
    - 정보추출 동시성을 다운로드 `max_concurrent` 공유 게이트(`_info_pending`/`_info_running`)로 제한 — 단일·플레이리스트 항목 한 경로. 플레이리스트 항목은 목록 하단 삽입(추가 순서 보존), 단일 항목은 상단 유지.
    - 크래시 본수정: `DownloadWorker`/`InfoWorker`/`ThumbnailWorker` 가 QThread 내장 `finished` 를 동명 커스텀 Signal 로 가려, run() 종료 직전 워커가 GC 되며 "Destroyed while thread is still running" 발생. 결과 시그널을 `download_finished`/`info_ready`/`thumb_ready` 로 개명하고 객체·dict 정리를 QThread 내장 `finished` 에 연결. 동시 2 + 60 항목 MP3 완주 검증.
    - 알려진 잔여 버그(단기 과제로 이관): 동시 부하 시 리스트 썸네일 일부 누락(결과 파일은 정상), 403 시 수동 재시도 필요(자동 백오프 미구현).

## 2026-05-30

- **`docs(claude)`** `761a48e`: 작업 흐름 7 에 메타 커밋 CHANGELOG 흡수 예외 명시.
- **`docs(adr)`** `99bc855`: ADR-005 오디오 후처리 정책 재검토 추가 (Proposed).
- **`docs`** `f1707a2`: 단기 1번 완료 — 세 커밋(fc135ad, 0e302a5, b53312b) 을 CHANGELOG 흡수, WORKLOG 섹션 3.2 항목 제거.

- **`feat(ui)`** `fc135ad`: 다운로드 항목 메타 행에 컨테이너·코덱·비트레이트 추가.
  - `FormatInfo` 에 `vcodec`/`acodec`/`abr`/`tbr` 필드 신설. `_select_best_format` 이 고른 video/audio 포맷의 raw 값을 위젯에 전달, 코덱 표기 정규화 헬퍼(`avc1.* → H.264`, `mp4a.* → AAC` 등) 거쳐 "1920x1080 • MP4 • H.264 • Opus 160kbps" 형태로 표기. 오디오 전용 항목은 "MP3 192kbps" 단독.

- **`feat(ui)`** `0e302a5`: "자동" 선택 시 예측 메타 표시.
  - `format_id` 가 비어 있을 때(통합 포맷 `bv*+ba/b` 정책) `_predict_auto_meta` 가 정책 기준 가장 가능성 높은 컨테이너/코덱 조합(MP4+H.264+Opus) 을 예측해 "... • 자동" 접미사와 함께 표시. 사용자가 다운로드 전에 무엇이 받아질지 가늠 가능.

- **`feat(worker)`** `b53312b`: 다운로드 완료 시 코덱·비트레이트 사후 갱신.
  - `DownloadWorker.codec_info_resolved` 시그널 신설, progress hook 의 `finished` 와 postprocess hook 의 각 단계 `finished` 에서 `info_dict` 의 `vcodec`/`acodec`/`ext`/`abr`/`tbr` 추출해 emit. `DownloadItemWidget.update_format_meta_resolved` 가 받아 실제 값으로 덮어쓰고 `_fmt_format_id` 비워 "자동" 분기에서 빠져나옴. `is_audio` 항목은 사후 갱신 거부 (MP3 비트레이트는 `MP3_BITRATE_KBPS` 단일 출처).

### 2026-05-29

- **`feat(ui)`** `58494ee`: 제목 라벨 우측에 파일 확장자 표시 + 두 거짓 라벨 정정.
    - RichText 모드의 제목 라벨에 `#ffd060` 색으로 `.ext` 부착. 폭이 좁아 잘릴 때 확장자는 잘리지 않고 제목만 `ElideRight`, 잘림 시 줄임표 뒤 공백 1칸으로 점 4개 시각 충돌 회피.
    - 동반 정정: (1) `_parse_formats` 의 비디오 라벨이 yt-dlp raw ext (webm 등) 를 보여 주는데 실제 머지는 항상 mp4 인 거짓 라벨 → "1080p MP4" 로 통일. (2) yt-dlp 후처리의 m4a 자동 리네이밍(SoundCloud 등) 대응 — `_on_download_done` 에서 `Path(path).suffix` 로 실제 확장자를 읽어 위젯·항목에 동기화.

- **`docs(worklog)`**: WORKLOG 분량 감량 — ADR/LESSONS 본문을 별도 파일로 분리.
  - WORKLOG.md 의 섹션 4 (ADR) 본문을 신규 `ADR.md` 로 이관, 부록 A (학습된 교훈) 본문을 신규 `LESSONS.md` 로 이관. WORKLOG 섹션 4·5 는 한 줄 요약 + 안정 앵커 링크로 압축한 인덱스만 보유.
  - 압축 강도: ADR 은 결정/이유/결과/대안/관련 다섯 섹션 구조 유지하되 각 섹션 산문을 핵심 문장만 (A1 강도, 약 1/2 분량). LESSONS 는 시간순 번복으로 폐기된 항목을 `[역사적]` 표시로 보존하고 중복 진술 정리 (L1 강도, 약 80% 분량).
  - 안정 앵커 도입: 각 ADR 본문 첫 줄에 `<a id="adr-NNN"></a>`, LESSONS 각 그룹 첫 줄에 `<a id="lessons-그룹키"></a>` 명시. 2026-05-28 `docs(readme)` 의 "한글 헤더 앵커 안정성 미확인" 보류 사항 해소.
  - 두 파일 본문 첫 단락에 작성 규약 명시 — 항목당 분량(ADR 30 줄, LESSON 5 줄), 출처 표기, `[역사적]` 표시 정책, 디버깅 사연은 CHANGELOG 의 영역이라는 경계.
  - WORKLOG 의 잔재였던 Changelog 본문 텍스트도 함께 제거 (이전 분리 작업의 미완료 잔재). 현 WORKLOG 섹션 2 는 "별도 파일 안내" 한 문단만 보유.
  - CLAUDE.md: 섹션 4 폴더 구조에 `ADR.md`/`LESSONS.md` 두 줄 추가, 섹션 11.1 의 로딩 정책에 "기본 두 파일 + 작업 종류별 추가 로딩" 안내와 "자동 펼침 규칙" 한 문단 추가.

- **`docs`** `40214d9`: `CLAUDE.md` 의 헤더·폴더 트리·작업 흐름·새 세션 안내 네 자리에 `CHANGELOG.md` 분리 사실 환기.

- **`docs`** `902a7e3`: Changelog 를 `WORKLOG.md` 섹션 2 에서 `CHANGELOG.md` 로 분리.
    - 어제 약 580줄까지 자란 섹션 2 가 WORKLOG 의 다른 섹션(로드맵·ADR·교훈) 을 묻고 있던 문제 해소. 새 파일 상단에 작성 규칙(단순/일반/결정 3단 분량 한도, 분류 헷갈리면 사용자 확인) 명시.

- **`fix(ui)`** `3de1db7`: Fusion 스타일 적용으로 체크박스 렌더링 통일.
    - 커스텀 `QCheckBox::indicator` 가 체크 마크 글리프를 지정하지 않아 "파란 사각형" 만 보이던 문제를 `app.setStyle("Fusion")` 위임으로 해소. 두 다이얼로그(`preferences_dialog` / `confirm_remove_dialog`) 의 체크박스가 픽셀 단위로 일치.

- **`fix(worker)`** `4221a14`: fragment 다운로드 진행률 출렁임 제거.
    - DASH/HLS fragment 에서 raw pct (현재 fragment 내 진행률) 를 `((index - 1) + raw/100) / count * 100` 로 재계산해 구조적 단조 증가 보장. `_pct_floor` 보조 방어선으로 경계 케이스도 차단.

- **`fix(worker)`** `37036c0`: ETA 막판 수렴 보장, 갱신 주기 단축, 추정 표기 한국어화.
    - EMA 에 비대칭 단조 하향 규칙 추가(raw 가 작으면 즉시 채택), finished 진입 시 ETA 명시 클리어, 스로틀 2초 → 0.5초. 추정 표지 `~` → `약 `. `7992713` 후속 보정.

- **`fix(worker)`** `7992713`: ETA 라벨 출렁임 안정화 — 소스 고정 + 시간 기반 EMA.
    - yt-dlp ETA 와 폴백 추정이 progress 콜백마다 번갈아 들어와 라벨이 분 단위로 튀던 현상을, 다운로드 시작 시 한 번 고른 소스를 끝까지 유지 + 콜백 빈도와 무관한 시정수 기반 EMA(`1 - exp(-dt / tau)`) 로 해소.

- **`fix(ui)`** `6c65843`: 진행률·속도·ETA·크기 라벨 갱신을 DOWNLOADING 상태로 제한.

- **`docs(claude)`** `3301db8`: 새 세션 URL 을 blob 경로에서 raw.githubusercontent.com 으로 전환.

- **`docs(claude)`** `8c9bad7`: CLAUDE.md 준수 원칙을 "9 알려진 함정" 맨 앞에 명시.

## 2026-05-28

- **`docs(readme)`** `f2158cf`: CLAUDE.md / WORKLOG.md 링크와 `controllers/` 구조, 최신 기능 요약 추가.
    - Python 버전 표기를 "3.10 이상 (3.13/3.14 권장)" 으로, OS 표기를 "Windows 11 개발·검증, macOS/Linux 제한적" 으로 명시.

- **`feat(ui)`** `08358fb`: 다운로드 항목에 "현재 / 전체 크기" 표시.
    - `lbl_size` 신설, 같은 단위면 "48.20 / 128.50 MiB" 처럼 앞 단위 생략. 워커는 이전부터 emit 하고 있었으나 받는 슬롯이 없어 무시되던 상태였음.

- **`fix(info_fetcher)`** `111f130`: 썸네일 URL 선정 로직 안전화.
    - `info["thumbnail"]` 단일 필드 대신 `info["thumbnails"]` 배열에서 `(preference, width*height, 인덱스)` 점수로 best 직접 선택. YouTube `maxresdefault.jpg` 404 회귀 방어.

- **`chore`** `6178536`: `run.bat` 제거 — VS Code 통합 터미널 워크플로와 중복.

- **`fix(downloader)`** `aaa5001`: mp3 컨테이너 잔재 메타 선별 제거.
    - ExtractAudio 단계에 `-metadata major_brand= / minor_version= / compatible_brands=` 빈 값 주입으로 ftyp 박스 잔재가 ID3 TXXX 로 복제되는 경로 차단. 2026-05-18 의 `-map_metadata -1` 부작용(TIT2 통째 소실) 없이 선별 제거 달성.

- **`fix(downloader)`** `f53c7df`: YouTube 토큰 만료 회귀 — `process_ie_result` 우회를 PostProcessor 정공법으로 대체. **(ADR-004, 2026-05-18 `000b3a5` 부분 번복)**
    - 2026-05-18 의 NFC 보존 결정(`ydl.download` → `process_ie_result` 우회) 이 YouTube 토큰 정책 강화와 충돌해 `HTTP 403` 회귀. probe 단계에서 받은 format URL 의 nsig/sig 토큰이 download 시점엔 무효.
    - 처방: `ydl.download([url])` 복귀로 토큰 흐름 정상화. NFC 보존은 신규 `_NFCNormalizePP` (when="pre_process") 가 info dict 의 모든 문자열을 재귀적으로 NFC 화. ID3 TIT2 / m4a `©nam` / 파일명까지 NFC 보장.
    - 같은 PP 가 `meta_comment` 사전 주입으로 SoundCloud comment 가 URL 로 덮어쓰이던 문제도 해소. `js_runtimes` 명시 고정 제거(자동 탐지에 위임). 파일명 sanitize 도 yt-dlp 의 `windowsfilenames` + `trim_file_name` 에 위임.

- **`docs(claude/worklog)`** `e4738f4` `019314e`: 두 문서의 형식 규칙 재정의.
    - 헤더 번호 체계(1, 1.1, 깊이 2), 코드 제시 규칙 단순화(함수 2개 이하 → 함수 단위, 그 외 → 파일 전체, 300줄 한도 폐지), 단기 항목 ✅ 누적 정책을 "완료 시 즉시 삭제" 로 변경. ADR-003 신설.

- **`feat(ui)`** `6434bf0`: 동시성 제어 큐 매니저 도입 + `MainWindow` 분할. **(ADR-003)**
    - `MainWindow` 의 워커 오케스트레이션을 신규 `controllers/download_manager.py` 의 `DownloadManager` 로 이관. 환경설정 슬라이더의 `max_concurrent` 가 실제 동시 다운로드 한도로 승격.
    - 정책 P: WAITING 항목은 `lbl_status` 에 "대기 중 (N번째)" 순번 표시(진행 중 항목은 카운트 제외). 정책 Y: WAITING 의 취소 버튼 숨김(진행 중이 아니므로 거짓말), 큐에서 빼기는 ✕ 단일 경로. 정책 A: 재시도도 큐 규칙 준수 — 슬롯 차 있으면 잠시 WAITING.
    - 별도 큐 자료구조 없음. `status == WAITING` 인 것이 곧 대기열이라는 단일 출처 원칙.
    - 합의 과정: 부분 발췌 가독성 문제로 분할 vs 전체 파일 두 안 중 분할 채택. refactor + feat 두 커밋 대신 응답 비용 고려해 단일 feat 커밋 채택.

- **`feat(ui)`** `bc21deb`: 항목 레이아웃 단순화 — 80px 욱여넣기 + 제목 엘라이드.
    - 행별 `setFixedHeight` 로 결정론적 배치(26+16+16+16 + 간격 6 = 80). 진행률 바 두께 6→16, 위젯 전체 `setFixedHeight(96)`. 긴 제목은 `QFontMetrics.elidedText(ElideRight)` 로 라벨 폭에 맞춰 직접 잘라 표시.

- **`chore`** `1f30c65`: GitHub 저장소 이전 (`ggoyong2-ctrl/AV_Downloader` → `metapbl/AVD`), 로컬 폴더명 `AVD` 로 변경.

- **`docs(worklog)`** `412214f`: 2026-05-27 의 환경설정 항목을 최종 구현(`3213111`)에 맞춰 정정 — 단색 3:3:4 컬러 바 사양이 그라데이션 + `ConcurrentSlider` 로 재설계됨을 명기.

## 2026-05-27

- **`feat(ui)`** `3213111`: 환경설정 다이얼로그 정비 — 동시 다운로드 슬라이더 + last_chosen_ext.
    - SpinBox → `ConcurrentSlider` (1~10, 기본 2, 트랙에 위치 안내 점 8개). 슬라이더 위 그라데이션 바(녹/노/빨 5-stop) + "권장/주의/비권장" 라벨. "기본 저장 형식" 콤보 제거 — `FormatSelectDialog` 의 `last_chosen_ext` 로 흡수.
    - 본 단계 슬라이더는 placebo. 실제 동시성 제어는 후속 `6434bf0` 에서 도입. (1차 푸시 `577556e` 후 같은 세션에서 재설계되어 `3213111` 로 재푸시.)

- **`feat(ui)`** `35af559`: 삭제·취소 확인 다이얼로그 통일 + "전체 취소" → "목록 비우기" 재정의.
    - 신규 `ui/confirm_remove_dialog.py` 가 개별 ✕ 와 일괄 정리를 공유. 본질 질문은 "목록에서 제거" 하나로 고정, 디스크 삭제는 옵셔널 체크박스로 분리. 기본 포커스 "닫기" 로 엔터 사고 방어.
    - "전체 취소" 라는 단어가 사용자 멘탈 모델("화면 청소") 과 어긋났던 점, Yes/No 가 두 개의 서로 다른 질문을 욱여넣고 있던 점을 해소. 시스템 정리 경로는 `skip_confirm=True` 로 다이얼로그 우회.

- **`fix(ui)`** `ebfe9dc`: 취소·에러 상태 진입 시 진행률 바를 0 으로 초기화 — 멈춘 막대가 "재시도" 라벨과 모순되던 점 해소.

- **`feat(ux)`** `0d95f77`: 취소·재시작·삭제 동선 정비 (잔여물 정리 + 자식 프로세스 종료 + 재시도 + 조건부 파일 삭제).
    - yt-dlp 두 후크가 알려준 모든 경로를 `_touched_files` 에 누적, 취소·에러 시 `.part`/`.ytdl` 형제와 함께 일괄 삭제. 추측 경로는 안 씀 — 명시적으로 알려준 경로만 신뢰.
    - 워커 진입 시 자식 PID 스냅샷, 종료 시 차분만 `terminate()` → 5초 → `kill()`. 동시 다운로드 환경에서 남의 자식 안 잡는 게 핵심 (psutil).
    - `postprocess_hook` 도 wrap 해서 머지·임베드·MoveFiles 단계 취소 가능. 버튼 라벨이 `item.status` 단일 출처로 "취소"↔"재시도" 토글. `psutil==6.1.0` 추가.

## 2026-05-25

- **`fix(ui)`** `0d19183`: 영상 길이가 항상 `0:00` 으로 표시되던 버그 해결.
    - `update_meta(uploader, duration)` 신설. 위젯 생성 시점엔 InfoWorker 가 끝나기 전이라 `_build_ui` 가 `0:00` 으로 박고, 이후 `lbl_meta` 를 다시 그릴 경로가 없어 굳어 있었음.

## 2026-05-18

- **`fix(downloader)`** `d0271c5`: HLS(SoundCloud 등) 출처에서 남은시간 "Unknown" 해결.
    - `_eta_str` 이 비었거나 unknown placeholder 일 때 `_percent_str` 기반 `pct` 와 측정 `elapsed` 로 ETA 직접 추정해 `~M:SS` 형식으로 emit. HLS 는 `total_bytes` 가 없어 yt-dlp 내부 ETA 산식이 성립하지 않는 게 원인.

- **`fix(downloader)`** `84ad31b`: `fragment_retries` 에 `'infinite'` 문자열 대신 `float('inf')` 사용 — CLI 는 변환하지만 ydl_opts 직접 구성 시는 변환 안 됨.

- **`fix(downloader)`** `972a0c3`: yt-dlp retry/timeout 강화 — `Read timed out` 회복력.
    - `_BASE_OPTS` 에 `socket_timeout=30`, `retries=10`, `fragment_retries='infinite'`, `file_access_retries=5`, 지수 백오프(30s 캡) 추가.

- **`fix(downloader)`** `000b3a5`: NFC 메타데이터를 yt-dlp 의 정상 경로로 흘려보내는 구조로 재구성. **(2026-05-28 `f53c7df` 부분 번복)**
    - 본 다운로드를 `ydl.download` → `process_ie_result(probed, download=True)` 로 교체. `FFmpegMetadataPP` 가 info dict 의 `title`/`artist` 를 그대로 `-metadata` 로 변환하므로 NFC dict 가 후처리 체인에 그대로 흘러감.
    - mp3 분기의 `-map_metadata -1` 제거 — m4a ftyp 잔재를 끊는 본래 목적은 달성했으나 같은 ffmpeg 호출의 `-metadata title=…` 까지 무효화해 TIT2 가 통째로 사라지던 부작용.

- **`fix(downloader)`** (해시 없음, 중간 단계): 모든 오디오 추출에 NFC 메타 우회로 확장 시도 — `if ext == "mp3"` → `if is_audio`. m4a 는 ffmpeg 호출 단계 분리로 미적용, 이후 `000b3a5` 으로 근본 해결.

- **`fix(downloader)`** (해시 없음, 1차 시도): 유니코드 NFC 정규화 + MP3 컨테이너 잔재 메타 제거 첫 시도. `normalize_unicode` / `normalize_info_dict` 헬퍼 도입, mp3 한정 `-map_metadata -1` + `-metadata title=…` 우회로. 이후 `000b3a5` 으로 대체.

- **`docs(claude)`** `ebf2b41`: 코드 제시 규칙을 변경 규모 기준으로 재정의 + 터미널 명령 동반 제시 규칙 신설 + VS Code 통합 터미널 명시.

- **`docs(worklog)`** `d11d317`: 사이드 메모 세 건(파일명·ID3 NFC / MP3 major_brand / Read timed out) 단기 섹션에 기록. 학습된 교훈에 `yt-dlp` / `유니코드·파일명` 카테고리 추가.

## 2026-05-17

- **`docs(claude)`** `08d94c0`: "새 세션 시작 방법" 섹션을 환경별(claude.ai 웹 / Claude Code) 안내로 개정. 웹 채팅은 raw URL 던지기 방식.

- **`fix(ui)`** `4860a1b`: 다운로드 진행률을 "N.N% 다운로드 중" 형식 상태 라벨에 표시.
    - postprocess 후크에서 `Merger` 만 머지로 인식하도록 좁힘 — 기존엔 `ThumbnailsConvertor` 의 `started` 에서도 머지 시그널이 발사돼 라벨이 잠기던 UX 버그. `update_progress` 가드로 DOWNLOADING 상태에서만 갱신.

- **`docs(claude)`** `d6b2bdf`: 코드 제시 규칙에 300줄 기준과 변경 지점 명시 규칙 추가. (이후 `019314e` 가 한도 폐지.)

- **`fix(utils)`** `8316fd2`: `format_duration` float/None 안전 처리 + `strip_ansi` 헬퍼 추가.

- **`fix(ui)`** `1d23bd6`: yt-dlp 진행률 메시지의 ANSI 컬러 코드 제거 — 출구 단계 방어선.

- **`docs(claude)`** `67805bf`: Claude 협업 규약 3줄 추가 (소스 코드 참조 / 코드 들여쓰기 / 코드 제시 전 확인).

- **`feat(downloader)`** `86b392f`: 다운로드 파일에 썸네일·메타데이터 임베드 추가. **(ADR-001)**
    - `EmbedThumbnail` + `FFmpegMetadata` + `FFmpegThumbnailsConvertor` (webp→jpg) 후처리기 체인. MP3 는 `-id3v2_version 3 -write_id3v1 1` 강제 (Windows 탐색기·구형 음악 플레이어 호환).

- **`fix(ui)`** `b2712a6`: 워커 라이프사이클, 스레드 안전성, 취소 가드 정비. **(ADR-001)**
    - 썸네일 워커의 QPixmap 생성을 워커 스레드 → GUI 스레드로 이동, `ThumbnailWorker` 에 `item_id` 추가(늦은 시그널 오배달 방지), `_thumb_workers` list → dict + `cancel()`. `DownloadWorker` 의 취소 예외를 `isinstance(DownloadCancelled)` 로 판정.

- **`chore`** `291369a`: `.vscode/` 를 `.gitignore` 에 추가.

- **`docs`** `abe8622`: 작업 로그 시스템을 Keep a Changelog + ADR 형식으로 재구조화. `CLAUDE.md` 신규 + `WORKLOG.md` 분리. 협업 모델을 Opus 4.7 단일 체계로 명시.

- **`docs`** `63d0ac7`: Node.js 요구사항을 README 에 명시 (yt-dlp EJS 메커니즘).

- **`chore`** `d149581`: 레포 URL 수정, README 본격 작성, `requirements.txt` UTF-8 정상화 (PowerShell `>` 의 UTF-16 LE BOM 사고 복구).

- **`feat`** `c5ada48`: 최초 푸시 (yt-dlp 기반 미디어 다운로더). 초기 골격은 Claude Sonnet 4.6 작업.
