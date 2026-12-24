# 마흔 번째 계획 — macOS 붙여넣기 한 번 빌드 명령
Status: done | 시작: 2026-12-24 | 끝: 2026-12-24 | 근거: PRD F19 (D106~D113), 시작 커밋 `2da2be8`

목표: README 의 명령 하나를 깨끗한 macOS 14 이상에 붙여넣으면 없는 도구를 서명·해시를 확인해 설치하고, AVD 를 빌드해 `/Applications/AVD.app` 에 넣고 연다. 다시 붙여넣으면 업데이트되고 설정은 남는다. Windows exe 의 동작은 바뀌지 않는다.

시작 조건: CastPlayer 의 macOS 빌드 명령 시험 통과 — 2026-12-24 충족 (Intel macOS 26 VM 사용자 확인, CI macOS 15 Apple Silicon·Intel, D113). 참고 구현: CastPlayer `tools/build_macos.sh`·`CastPlayer.spec` MAC 부분·`core/paths.py`·`.github/workflows/macos.yml` — 베끼지 않고 AVD 결정(D109 릴리스 태그, Node.js)에 맞춘다

구조:
- 바뀜: `utils/config_manager.py`(macOS 빌드 앱의 설정 위치), `main.py`(macOS 빌드 앱의 PATH 보강), `AVD.spec`(macOS 에서 `AVD.app`), `README*.md` 6개, `CHANGELOG.md`
- 새로: `tools/build_macos.sh`, `.github/workflows/macos.yml`
- 테스트: `tests/test_frozen_paths.py` 에 더함 (계획은 새 파일이었으나 설정 경로 테스트가 이미 여기 있어 맞춤)
- 안 바뀜: `gaindb/`(D015 — `find_ffmpeg` 는 PATH 를 먼저 보므로 PATH 보강으로 충분), Windows 빌드·설정 위치(D039)
- 도움말 문구: 설정 파일 위치를 말하는 주제가 없어 바꾸지 않는다 (`ui/`·`i18n/` 에 `config.json` 0건)

전역 제약:
- macOS 분기는 `sys.platform == "darwin"` 이고 frozen 일 때만. 소스 실행과 Windows 는 지금과 같다
- `gaindb/` 무수정, 워커·시그널 규칙(D013) 그대로
- 직접 받는 설치 파일은 모두 확인 뒤 설치: Python·Node.js `.pkg` 는 `pkgutil --check-signature` 로 재단 서명, Intel ffmpeg 는 스크립트에 고정한 SHA-256. 맞지 않으면 멈춘다 (D111, SECURITY_POLICY §2)
- 스크립트는 소스 폴더 안(`AVD.spec` 이 있는 곳)에서 실행하면 그 소스를, 아니면 최신 릴리스 태그의 tar.gz 를 빌드한다 (D109). 그래서 릴리스 전 시험은 브랜치를 받은 폴더에서 돌리고, CI 도 체크아웃한 소스를 빌드한다
- 릴리스는 이 계획에 넣지 않는다. 게시 전에는 README 명령이 옛 릴리스를 빌드하므로 작업 6 의 README 커밋은 v1.10.0 게시와 함께 push 한다 [AI]

시험 접점: `ConfigManager` 의 설정 경로, PATH 보강 함수, 빌드 스크립트(CI·실기)

## 작업
- [x] 1. macOS 빌드 앱의 설정 위치 — `utils/config_manager.py > CONFIG_PATH`
  - 실패하는 테스트 먼저: `tests/test_frozen_paths.py` — frozen·darwin 이면 `~/Library/Application Support/AVD/config.json`, frozen·win32 이면 exe 옆(D039), 소스 실행은 저장소 루트. 폴더가 없을 때 저장하면 폴더를 만든다
  - 확인: `venv\Scripts\python -m pytest tests/test_frozen_paths.py` 통과 / 전체 pytest 통과
  - 결과: 2026-12-24 통과 — 새 테스트 2개 먼저 실패 확인 → 구현 뒤 6 passed, 전체 471 passed (34 s), ruff 통과. 기존 exe 옆 테스트에 `sys.platform = win32` 를 밝힘
- [x] 2. macOS 빌드 앱이 도구를 찾게 — `main.py` (PATH 보강 함수)
  - 실패하는 테스트 먼저: frozen·darwin 이면 PATH 뒤에 `~/Library/Application Support/AVD/bin`·`/opt/homebrew/bin`·`/usr/local/bin` 중 없는 것을 붙인다(두 번 넣지 않음), 다른 경우는 PATH 를 바꾸지 않는다
  - yt-dlp(ffmpeg·node)·gaindb(`find_ffmpeg`) 모두 PATH 를 보므로 한 곳으로 충분하다
  - 확인: pytest 통과
  - 결과: 2026-12-24 통과 — `main.py > add_macos_tool_dirs`, 새 테스트 3개 먼저 실패 확인 → 9 passed, 전체 474 passed (33 s), ruff 통과. yt-dlp 는 macOS 에서 `node` 이름으로 실행해 실행 때 PATH 를 따른다(`utils/_jsruntime.py`)
- [x] 3. `AVD.spec` macOS 분기 — `BUNDLE` 로 `AVD.app` (번들 ID, 아이콘, 버전, `LSMinimumSystemVersion` 14.0)
  - Windows 결과는 같아야 한다: `venv\Scripts\pyinstaller AVD.spec --noconfirm` 뒤 `dist\AVD\AVD.exe` 가 뜨고 `_internal\` 파일 목록이 이전 빌드와 같음
  - 실기·CI 는 작업 4·5 에서 함께
  - 결과: 2026-12-24 Windows 통과 — 임시 폴더 빌드의 파일 목록이 v1.9.1 `dist\AVD` 와 같음(차이 4개 LICENSE·NOTICE·README·THIRD_PARTY_LICENSES 는 `build.ps1` 이 빌드 뒤 복사), 새 AVD.exe 10초 실행 유지. macOS 아이콘은 Pillow 가 없어 `assets/icons/avd.icns`(avd.png 512 를 ic09 하나로) 를 넣음. `AVD.app` 은 작업 5·7 에서 확인
- [x] 4. `tools/build_macos.sh` — Metarche readme.md §8 의 스크립트 규칙, D111 (after: 1, 2, 3)
  - 함수로 감싸 마지막 줄에서 호출(`main </dev/null`). macOS 14 미만 → 안내 뒤 멈춤, AVD 실행 중 → 끄라고 안내 뒤 멈춤
  - Command Line Tools 없으면 설치 창 띄우고 기다림
  - 없는 것만 설치: Python 3.13(python.org `.pkg`, 서명 확인), Node.js LTS(nodejs.org `.pkg`, 서명 확인), ffmpeg·ffprobe(Apple Silicon `brew install ffmpeg` — brew 없으면 안내 뒤 멈춤 / Intel evermeet.cx zip, 고정 SHA-256 → `~/Library/Application Support/AVD/bin`)
  - 소스 폴더면 그 소스, 아니면 GitHub API 로 최신 릴리스 태그 tar.gz. venv 를 만들고 `requirements.txt` + `requirements-dev.txt` 의 PyInstaller 핀으로 빌드, `/Applications`(못 쓰면 `~/Applications`)의 `AVD.app` 을 바꾸고 연다
  - 확인: `bash -n tools/build_macos.sh` 통과 | 실기·CI 는 작업 5·7
  - 결과: 2026-12-24 `bash -n` 통과. shellcheck 는 이 PC 에 없어 안 돌림. 고정 값: Python 3.13.17·ffmpeg 9.1 SHA-256 은 CastPlayer 가 확인한 값, Node.js 26.15.1 은 nodejs.org index.json 의 최신 LTS(2026-12-17). Node.js `.pkg` 서명자 이름 'Node.js Foundation' 은 아직 확인 안 함 — 틀리면 설치하지 않고 멈추므로 작업 5·7 에서 확인. `.gitattributes` 에 `*.sh text eol=lf`, 실행 권한
- [x] 5. CI — `.github/workflows/macos.yml`: macOS 15 Apple Silicon·Intel 러너에서 PATH 를 `/usr/bin:/bin:/usr/sbin:/sbin` 으로 줄여 스크립트 실행 → 앱이 뜸(`pgrep -x AVD`) → 종료 → `~/Library/Application Support/AVD/config.json` 생김. 다시 실행해 설정이 남는지 (after: 4)
  - push 해야 돌아가므로 이 작업의 push 는 그때 따로 묻는다
  - 확인: GitHub Actions 두 러너 모두 통과 (실행 링크를 결과에 적음)
  - 결과: 2026-12-24 통과 — https://github.com/metapbl/AVD/actions/runs/51391124532 . macos-15-intel: Python·Node.js `.pkg` 서명 확인·설치('Node.js Foundation' 맞음), evermeet.cx ffmpeg, 빌드·실행·종료, 설정 파일 앱 밖, codesign 검증, 두 번째 실행은 설치 건너뜀·설정 유지(약 10분). macos-15(Apple Silicon): 첫 시도는 GitHub arm64 러너 부족으로 시작 못 하고 취소 → 실패한 작업만 다시 실행해 같은 단계 모두 통과(ffmpeg 는 brew)
- [x] 6. README 6개 — §8 순서: 명령 앞(macOS 14 이상, 비밀번호·Command Line Tools 창, Apple Silicon 은 ffmpeg 가 없으면 Homebrew 먼저), 명령 블록, 명령 뒤(무엇을 어디에 설치, 업데이트는 다시 붙여넣기, 서명 안 됨·빌드한 컴퓨터용), 그 아래 소스 실행. Intel ffmpeg 링크 martin-riedl → evermeet.cx (D113). Project status 에 Intel macOS 26 VM·CI macOS 15 두 CPU 를 그렇게 밝혀 적고 macOS 14 는 시험 안 함 (after: 5)
  - 확인: Metarche readme.md §6 검사 — 문장 속 명령 0건, `##` 개수 같음, 상대 링크 존재, 시험한 OS·CPU 만 적힘
  - 결과: 2026-12-24 통과 — 6개 파일 문장 속 명령 0건(`curl -fsSL` 포함), `##` 14·`###` 3·코드 블록 경계 22줄로 같음, 상대 링크 모두 있음(`tools/build_macos.sh` 포함), martin-riedl 0건. Project status 의 'Intel macOS 26 VM 에서 빌드 명령 확인' 은 작업 7 실기 통과가 전제 — 실패하면 고친다. push 는 v1.10.0 게시와 함께
- [x] 7. 인수 — F19 인수 기준 전부 (after: 1~6)
  - 확인: 전체 pytest 통과 / `venv\Scripts\ruff.exe check .` 통과 / 작업 5 CI 두 러너 통과
  - 실기 (깨끗한 Intel macOS 26 VM, 도구 없음, 이 계획의 브랜치를 받은 폴더에서 스크립트 실행):
    - 붙여넣기 → Python·Node.js·ffmpeg 설치, `/Applications/AVD.app` 이 열림
    - 설정을 바꾸고 다시 실행 → 앱이 새로 빌드되고 설정 유지
    - AVD 를 켠 채 실행 → 끄라는 안내 뒤 멈춤
    - Finder 에서 연 앱으로 YouTube 영상 MP4 받기 → 병합까지 끝남
  - 실기 결과 (2026-12-24, Intel macOS 26 VMware VM, main `85bdb55` 소스 폴더에서 `bash tools/build_macos.sh`): 4항목 통과
    - 설치·빌드 → `Done: /Applications/AVD.app`, 앱 열림. Python·Node.js 는 공식 `.pkg` 로 설치. ffmpeg·ffprobe 는 같은 VM 에서 먼저 돈 GainDB 스크립트가 `/usr/local/bin` 에 깔아 두어 건너뜀 — evermeet.cx 받기·SHA-256 경로는 CI Intel 러너에서만 확인
    - 설정 바꾸고 다시 실행 → 다시 빌드한 앱에서 값 그대로 (도구 설치는 건너뛰고 라이브러리는 임시 venv 에 새로 설치 — 설계대로)
    - AVD 켠 채 실행 → `Error: Quit AVD first, then run this again.` 뒤 멈춤
    - Finder 에서 연 앱으로 YouTube MP4 → 병합 완료, ffprobe 로 `h264` 영상·`aac` 오디오·`mjpeg` 표지 확인, QuickTime 재생. 소리가 안 들린 것은 VM 에 소리 출력 장치가 없어서(파일에 AAC 있음)
    - 확인: 전체 pytest 474 passed, ruff 통과, CI 두 러너 통과(run 51460652981)
  - 코드로만 확인하고 그렇게 기록: macOS 13 거부(13 VM 이 있으면 실기), 서명·SHA-256 불일치 시 멈춤
  - 스펙 리뷰: 대화 맥락 없는 서브에이전트에 이 파일·PRD F19·`git diff 2da2be8..` 를 주고 빠진 것·요청 없이 더한 것·잘못 구현한 것을 받는다
  - 스펙 리뷰 결과 (2026-12-24, 처리):
    - 고침: 스크립트가 셸 PATH 전체에서 node·ffmpeg 를 찾아, nvm·MacPorts·conda 에 있으면 설치를 건너뛰지만 Finder 에서 연 앱은 못 찾음 → 스크립트도 앱과 같은 폴더(AVD bin·`/opt/homebrew/bin`·`/usr/local/bin`·시스템)만 본다
    - 고침: `pipefail` 아래 `pkgutil | grep -q` 가 SIGPIPE 로 서명이 맞아도 멈출 수 있음 → 결과를 변수에 담아 확인
    - 그대로: README 의 'Intel macOS 26 VM 확인' 은 실기 전 — push 는 실기 통과·v1.10.0 게시 뒤라 실기 결과로 맞춘다(실패하면 고침)
    - 그대로: 최신 릴리스 태그 경로는 v1.10.0 전에는 옛 AVD.spec 이라 실패 — 계획 전역 제약에 적은 대로, 게시 뒤 README 명령으로 한 번 더 확인
    - 그대로(요청 없이 더함, 해롭지 않음): CI 의 화면 캡처·`codesign --verify`, `CFBundleDisplayName`
    - 그대로(경미): Rosetta 터미널에서는 Apple Silicon 도 Intel 경로(evermeet.cx)로 가지만 동작한다
    - 고친 뒤 CI 다시 실행: 2026-12-24 두 러너 통과 — https://github.com/metapbl/AVD/actions/runs/51460652981
    - 미해결로: 빌드 앱 안에서 yt-dlp 자동 업데이트(F7)가 번들 안 파일을 바꿀 때의 동작은 시험 안 됨 — 새 yt-dlp 가 나와야 시험할 수 있다

CHANGELOG 항목은 작업마다 커밋할 때 함께 넣는다 (D020).

## 자체 검토
- 빠진 PRD 기능: 없음 (F19)
- 테스트로 옮기지 않은 인수 기준: F19 기준 1~6 의 스크립트 동작 → 셸·macOS 가 필요해 CI(작업 5)·실기(작업 7). 설정 경로·PATH 보강은 자동 테스트(작업 1·2), Windows 설정 위치는 작업 1 테스트
- 순서: 4 는 1·2·3 뒤, 5 는 4 뒤, 6 은 5 뒤, 7 은 1~6 뒤
- 남은 위험: Node.js `.pkg` 서명 확인은 CastPlayer 가 시험하지 않은 단계다. macOS 14 는 시험 안 함(D107). Apple Silicon 은 CI 러너만, 실기 없음
