# 서른세 번째 계획 — GaindB 1.6.0·SciPy 제거, Arche 테마·고대비, macOS 안내·v1.8.0
Status: done (2026-12-02) | Started: 2026-12-02 | Source: PRD 변경 2026-12-02 (D092~D094, Q103~Q105), PRD F5·F6·F16

Goal: 벤더링 GaindB 를 1.6.0 으로 올리고 SciPy 를 의존에서 뺀다. 화면 테마를 Arche Light/Dark 2.0.2 로 바꿔 색을 OS 팔레트에서 읽고 Windows 고대비를 따르며, 고대비일 때는 테마 선택을 끈다. README 의 macOS 안내를 "소스 실행만, 실기 미확인" 으로 고친다. 끝나면 v1.8.0 으로 배포한다.
Structure:
- 바뀜: `gaindb/`(상류 v1.6.0 그대로 — `*.py`·`LICENSE`·`NOTICE`·`THIRD_PARTY_LICENSES`), `requirements.txt`·루트 `NOTICE`·`THIRD_PARTY_LICENSES`·README 6개(SciPy·macOS·스크린샷), `ui/theme.py`(생성기로 다시 만듦), `AVD.spec`(테마 아이콘 줄 삭제), `ui/preferences_dialog.py`(고대비 안내·라디오 끄기), `i18n/*.ts`·`.qm`, 색 hex 를 비교하는 테스트, `tools/make_screenshots.py`(v3), `CHANGELOG.md`, `utils/updater.py > APP_VERSION`
- 지움: `assets/icons/` 의 테마 SVG 8개(`check_*`·`down_*`·`radio_*`·`up_*`). 앱 아이콘 `avd.ico`·`avd.png` 는 남긴다
- 생김: 테스트(고대비), `docs/images/*-v3.png`, 태그 `v1.8.0`, Release `AVD v1.8.0`
Global constraints:
- `gaindb/` 는 상류 v1.6.0 을 그대로 복사한다. 손대지 않는다 (D015, D017). 본체는 `gaindb.api` 공개 함수만
- `requirements.txt` 의 yt-dlp 핀을 올리지 않는다 (D002). SciPy 줄만 뺀다. 패키지 제거(`pip uninstall`)는 실행 전 확인
- 테마 파일 생성기의 `--force` 는 사용자에게 먼저 묻는다 (Designarche 요청)
- 창 코드에 색을 직접 쓰지 않는다. `@이름`·`theme.color()` 만 (D065). 테스트도 hex 대신 `theme.color(이름)` 으로 비교
- 창을 만들기 전에 `apply_theme` 한다 (Arche 는 적용 전 색이 없어 KeyError). offscreen 에서는 모드를 바꾼 뒤 `current()`·특정 밝기를 단언하지 않는다
- `theme_mode` 설정 키와 기본값 `system` 은 그대로 (D094)
- 상태는 색만이 아니라 기호(✓⚠)와 글자로 (2026-11-24 감사 그대로)
- 화면 문구를 바꾸면 번역 갱신·6개 언어 (F17). README 를 바꾸면 6개를 한 커밋에 (D085)
Test seam: `PreferencesDialog`(고대비일 때 라디오·안내), `DownloadItemWidget`(상태 색 이름), `gaindb.api` 두 함수(`apply_file_track_gain`·`analyze_file`)

## Tasks
- [x] 1. GaindB 1.6.0 교체 — `gaindb/`
  - 상류 `../GaindB` 태그 v1.6.0 의 `gaindb/*.py` 와 루트 `LICENSE`·`NOTICE`·`THIRD_PARTY_LICENSES` 를 그대로 복사 (v1.2.0 때와 같은 방식, 지금 사본은 v1.2.0 과 일치함을 확인했음)
  - 확인: 줄바꿈을 무시한 비교로 상류 v1.6.0 과 차이 없음, `__version__` 1.6.0, 전체 테스트·ruff 통과, 정보 창의 GaindB 버전 1.6.0
  - 결과: 2026-12-02 — `*.py` 9개·LICENSE·NOTICE·THIRD_PARTY_LICENSES 가 상류 v1.6.0 과 일치(바뀐 파일은 6개). `__version__` 1.6.0, 정보 창은 `gaindb.__version__` 을 읽음. 전체 444 통과, ruff 통과. 생성한 -20dB 사인 MP3: 분석 65.3 → 적용 16스텝 → 89.4
- [x] 2. SciPy 제거 — `requirements.txt`·루트 `NOTICE`·`THIRD_PARTY_LICENSES`·README 6개 (after: 1)
  - venv 에서 SciPy 제거(실행 전 확인)
  - 확인: `gaindb/` 와 본체 코드에 `scipy` import 없음, `docs/`·CHANGELOG 밖에 SciPy 언급 없음, SciPy 없는 venv 에서 전체 테스트 통과(음량 정규화 테스트 포함)
  - 결과: 2026-12-02 — requirements 에서 `scipy==1.18.1`, NOTICE 의 "numpy, scipy" → "numpy", THIRD_PARTY_LICENSES 의 scipy 절(922줄), README 6개의 SciPy 링크 삭제. numpy 의 `libscipy_openblas` 고지는 numpy 것이라 둠. 코드에 scipy import 없음. SciPy import 를 막은 상태(`sys.modules["scipy"]=None`)에서 전체 444 통과. venv 의 SciPy 실제 제거는 사용자 확인 대기(빌드 전 필요, 작업 9)
- [x] 3. 테스트를 테마 무관하게 — `tests/conftest.py`·색 hex 비교 테스트 (구조 변경, 지금 테마에서 통과)
  - 테스트 시작 때 `apply_theme` 도우미, `"#57b884"`·`TOKENS["dark"][...]` 같은 비교를 `theme.color("success2")` 등으로
  - 확인: 1.4.3 테마 그대로 전체 테스트 통과, `tests/` 에 테마 색 hex 없음(표본 썸네일 등 데이터 색은 그대로 두고 목록에 적음)
  - 결과: 2026-12-02 — `tests/conftest.py` 에 세션 시작 때 `apply_theme(app, "light")` 고정 장치, 상태 색 비교(`test_user_feedback.py` 5곳·`test_theme.py` 3곳)를 `theme.color(이름)` 으로. 1.4.3 그대로 전체 444 통과. 남은 hex: `test_theme.py` 의 허용 목록(`#c9a227`·`#b03030`·`#e6b800`) — 스펙 리뷰에서 이 색들이 코드 어디에도 없는 원래부터 죽은 목록으로 확인됨(손대지 않음). `TOKENS` 키·`resolve`·`icon_path` 를 보는 테마 자체 테스트는 1.4.3 전용이라 작업 4에서 바꿈
- [x] 4. Arche 2.0.2 적용 — `ui/theme.py`·`AVD.spec`·`assets/icons/` (after: 3)
  - 빈 임시 폴더에 1.4.3 을 생성해 지금 `ui/theme.py` 와 비교 → AVD 에서 직접 고친 곳이 있으면 창 QSS 로 옮김
  - 앱 루트에 `generate.py --theme ui/theme.py --force` (먼저 묻기). 테마 SVG 8개와 spec 의 테마 아이콘 줄 삭제, spec 에 `qsvg` 제외가 없는지 확인
  - 확인: `python -c "from ui import theme; print(sorted(theme.TOKENS))"` → `['danger', 'success', 'success2', 'warn']`, 색 검색 정규식(pyside6-theme.md 3단계)으로 남은 hex 가 '그대로 둠' 목록뿐, 콘솔에 `Could not parse stylesheet` 없음, 전체 테스트·ruff 통과 | 다크·라이트 스크린샷 확인
  - 결과: 2026-12-02 — 1.4.3 생성기로 다시 만든 것과 지금 `ui/theme.py`·SVG 8개가 같아 옮길 직접 수정 없음. 2.0.2 생성(--force, 사용자 승인), SVG 8개·spec 줄 삭제(qsvg 제외 없음). `sorted(TOKENS)` → ['danger','success','success2','warn']. 테마 테스트를 2.0 에 맞춤(`@이름` 이 모두 있음, 아이콘 실행 중 생성, 고정 모드의 밝기, 전환 알림), 자식 프로세스 테스트에도 apply_theme. 스크린샷에서 둘 발견해 고침: (1) 2.0 은 base(입력칸)·surface(창) 밝기 관계가 1.4.3 과 반대라 목록 바탕을 @surface·카드를 @base·썸네일 바탕을 @surface 로 바꿔 예전 모습 유지 (2) 화질 선택 창이 테마 변경에 다시 칠하지 않던 기존 결함 — notifier 연결, 구분선 색을 창 QSS 로. 이 기기 색 대비: 다크·라이트 모두 text·muted·accent·danger·success2·warn·ext 가 base 위 4.5:1 이상(최저 다크 accent 4.58). 색 검색 남은 값: 스크린샷 표본 썸네일 그라데이션(데이터 색)뿐. 전체 438 통과, ruff 통과
- [x] 5. 고대비에서 테마 선택 끄기 — `ui/preferences_dialog.py` (after: 4)
  - 테스트 먼저: `theme.high_contrast()` 가 참이면 라디오 셋이 꺼지고 안내 "고대비가 켜져 있습니다. 시스템 설정에서 바꾸세요." 가 보임, 거짓이면 라디오 켜짐·안내 숨김, `notifier.changed` 에 따라 바뀜 (PRD F6 인수 기준 1·2)
  - 번역 갱신, 새 문구 5개 언어
  - 확인: 테스트 빨강 → 초록, 전체·ruff 통과
  - 결과: 2026-12-02 — 테스트 3개(고대비 켬·끔·연 채 켜짐) 빨강 → 초록. 창을 만들 때 `theme.high_contrast()` 로 라디오를 끄고 안내를 보이며, 고대비가 바뀌면 테마의 알림으로 창이 통째로 다시 그려져 따라간다(별도 연결 없음). 새 문구 5개 언어 번역. 안내가 보일 때 창 높이 443(ko·ru). 전체 441 통과, ruff 통과
- [x] 6. README macOS 문구·스크린샷 v3 — README 6개·`tools/make_screenshots.py`·`docs/images/` (after: 2, 5)
  - macOS 는 소스 실행만, 실기 미확인 (D092). 스크린샷 v3 다시 생성, 6개 링크·`tests/test_readme.py` 의 v 올림
  - 확인: `tests/test_readme.py` 통과, 그림을 열어 라이트·다크 확인
  - 결과: 2026-12-02 — README 6개의 요구 사항 줄 "macOS 는 소스에서 실행하면 동작" 을 "소스 실행만, macOS 앱 없음, 실제 Mac 미확인" 으로(119행 안내와 맞춤). 스크린샷 v3 — 처음 오프스크린으로 그린 다크가 밝게 나와(Arche 는 OS 색 모드를 읽음) 스크립트를 Windows 화면 플랫폼으로 바꿔 다시 그림. 다크·라이트 4장 눈 확인. `tests/test_readme.py` v3, 전체 통과
- [x] 6-1. Arche 2.0.3·카드 색 되돌리기 — `ui/theme.py`·`ui/main_window.py`·`ui/download_item_widget.py` (after: 6) — 2026-12-02 Designarche 2.0.3 안내로 추가
  - 결과: 2026-12-02 — 2.0.3 생성(--force, 사용자 승인, lambda→def 만 다름). 작업 4에서 바꾼 목록 바탕 @surface·카드 @base 는 기본 버튼 바탕(@surface)이 흰 카드 위에서 꺼진 회색 버튼으로 보여 테마 기본(목록 @base·카드 @surface·썸네일 @base)으로 되돌림. 스크린샷 v3 다시 생성·눈 확인. 전체 441 통과, ruff 통과
- [x] 7. 실기 확인 (Windows, 소스 실행) (after: 6)
  - 결과: 2026-12-02 통과 — 사용자 "모두 예" (1~4, 2.0.3·카드 색 되돌림 뒤)
  1. 다크·라이트·시스템에서 주 창·환경설정·화질 선택 창의 글자·체크·라디오가 잘 보인다 (강조색은 Windows 강조색)
  2. 설정 > 접근성 > 대비 테마를 켜고 앱을 연 채: 대비 색으로 다시 칠해지고, 환경설정의 테마 라디오가 꺼지고 안내가 보임. 대비 테마를 바꾸면 재시작 없이 다시 칠함, 끄면 저장된 모드로 돌아옴 (PRD F6 인수 기준 3)
  3. MP3 받기 + 음량 정규화가 1.2.0 때처럼 된다 ("완료 · 음량 ±xdB")
  4. 지난 감사 반영 확인: 완료 ✓, 창 크기·위치 기억, 테마를 바꿔도 환경설정 입력값 유지
- [x] 8. Acceptance — PRD F5·F6·F16 인수 기준과 이번 결정(D092~D094) (after: 7)
  - 확인: 전체 테스트 통과 | 실기 7 통과
  - Spec review: 맥락 없는 서브에이전트에게 이 계획·PRD F5·F6·F16·`git diff b4a6b8f..` 를 주고 빠진 것·요청 없이 더한 것·잘못 구현한 것을 받음
  - 결과: 2026-12-02 — 전체 441 통과, 실기 7 통과. 스펙 리뷰(맥락 없는 서브에이전트): 요구 대비 구현 결함 없음. 지적 3건 처리 — PRD·D094 의 테마 버전 2.0.2 → 2.0.3, PROGRESS 머리 갱신, 작업 3 결과의 허용 목록 설명 정정(원래부터 죽은 목록, 손대지 않음). 요청 밖 추가로 짚힌 것(화질 선택 창 다시 칠하기·스크린샷 플랫폼 변경)은 결과란에 이유 기록됨. 남은 것: venv SciPy 제거·APP_VERSION 은 작업 9
- [x] 9. v1.8.0 빌드·게시 — `utils/updater.py > APP_VERSION`, `docs/RELEASE.md` 절차 (after: 8)
  - 확인: 빌드에 SciPy 없음·테마 체크 표시 보임(빌드에서 비면 qsvg 누락), exe 실기(사람), 태그·Release
  - 빌드: 2026-12-02 — venv SciPy 제거(사용자 승인), `chore(release): v1.8.0` 5b16168. pip-audit yt-dlp 핀 9건만(기록, D002), venv yt-dlp 2026.11.23 = PyPI 최신. win64 73,933,351 B(v1.7.1 107,898,245 B 에서 줄어듦)·src 992,445 B. `_internal` 에 scipy 없음, qsvg 플러그인 있음, assets/icons 는 앱 아이콘만, gaindb 1.6.0, 번들 yt-dlp 2026.11.23, .qm 5개. `%USERPROFILE%\AVD-test-1.8.0` 에 풂. exe 실기 대기
  - 첫 빌드 exe 실기: 2026-12-02 사용자 "모두 예"(6항목) + 의견 2건 → 게시 전에 반영: "열기" → "폴더 열기"(시안 비교 뒤 사용자 선택), 음량 설명 글 10px → 9pt, 항목 버튼 여백 4 → 8px(80dc602), 항목 버튼을 모든 행에서 같은 폭(f3450c8, 스크린샷에서 발견·사용자 승인). 스크린샷 v4. 태그는 마지막 커밋에 단다
  - 게시: 2026-12-02 — 다시 빌드(win64 73,934,912 B·src 993,779 B, scipy 없음), exe 재확인 사용자 "모두 예"(4항목). 태그 `v1.8.0` = `5131c3e`, main push(6587f86..5131c3e), Qt 링크 200, Release Latest·자산 크기 로컬과 같음 — https://github.com/metapbl/AVD/releases/tag/v1.8.0

## Self-review
- PRD features missing: 없음 — D092(README 문구, 작업 6), D093(작업 1·2), D094(작업 3·4·5, 실기 7)
- Acceptance criteria not turned into tests: F6 인수 기준 3(실행 중 고대비 켜고 끄기)·Windows 강조색 → OS 대비 테마가 필요해 실기(작업 7-2)로 대신
- Order dependencies: 2 after 1, 4 after 3, 5 after 4, 6 after 2·5, 7 after 6, 8 after 7, 9 after 8
