# PRD — AV_Downloader (AVD)

Status: approved (2026-12-24) | 단계: 8 구현 | 갱신: 2026-12-24

<!-- 상태가 approved (YYYY-MM-DD)가 되기 전에는 코드·뼈대·의존성 설치를 하지 않는다. -->
<!-- 모든 항목 끝에 출처를 단다: [U] 사용자 · [X] 기존 코드·문서 · [AI] AI 기본값. 근거 결정은 (D###). -->

## 1. 목적
- 해결할 문제: yt-dlp 의 영상·오디오 다운로드를 명령줄 없이 GUI 로 — 화질 선택, 동시 다운로드, 한글 파일명·태그 보존, MP3 음량 정규화까지 한 번에. [X] README
- 사용자 (누가, 몇 명, 어떤 기기): 개발자 본인(Windows 11 주 사용, macOS 실행), 그리고 GitHub 무료 공개로 받는 불특정 사용자. [X] CLAUDE §2, README (D012, D028)
- 성공 기준 (관찰 가능한 장면 하나): YouTube URL 붙여넣기 → 화질 선택 → 한글 제목 그대로인 파일이 저장 폴더에 생기고, 탐색기에서 썸네일·한글 태그가 정상으로 보인다 [U] (D021)
  - '정상' 판정: 탐색기 아이콘이 기본 아이콘이 아닌 영상 썸네일 / 파일 속성 > 자세히의 제목이 원제와 같고 한글 깨짐(□·?) 없음 / 파일명 한글이 자모 분리 없이 보임 [U] (D034)
- 기한과 수명 (언제까지, 다 쓰면 폐기/유지): 기한 없음, 계속 유지 [AI→U 확인 Q021]

## 2. 범위
### 2.1 필수 (현재 구현됨)
- 단일 URL 영상/오디오 다운로드, 포맷 선택 다이얼로그 [X]
- 플레이리스트 일괄 다운로드 (D007) [X]
- 동시 다운로드 + 대기열, 진행률·속도·ETA [X]
- 취소·재시도·자동 재시도 (D008), 파일 동시 삭제, 부분 파일 정리 [X]
- 메타데이터·썸네일 임베드 (D004), 한글 NFC 정규화 (D006) [X]
- MP3 음량 정규화 (D009) [X]
- yt-dlp 자동 업데이트 (D002), 클립보드 URL 감지 [X]
### 2.2 있으면 좋음 (로드맵, 순서는 D022)
- [첫 계획] venv 재생성·의존성 상향(F11) → MIT 전환 반영·README 정합(F8) → pytest 특성 테스트(F9) → 2026-07-09 실기 검증·표본 사이트(F10) [U]
- [두 번째 계획] LGPL 배포 산출물 — onedir 빌드, `gaindb/` 평문 배치, THIRD_PARTY_LICENSES, 릴리스 절차 [U] — 네 번째 계획에서 완료, v1.0.0·v1.0.1 게시 (D040) [X]
- [그 뒤] 병합 단계 진행률 표시, 확장자 표시 정직화, macOS 실행 정식화 [X] WORKLOG 3.2 — 병합 진행률·확장자 정직화는 여덟 번째 계획에서 완료 (D051~D053). macOS 는 소스 실행 정식화(F16)로 좁힘 [U] (D081)
- 포맷 선택 UX — "최고 화질" vs "최고 호환" 분리 (ADR-002 Proposed) [X] — F13 으로 (D072, D074) [U] — 스물세 번째 계획에서 완료, v1.4.0 게시 [X]
- 오디오 비트레이트 정책 (ADR-005 Proposed) [X] — F13 으로 (D073, D074) [U] — 스물세 번째 계획에서 완료, v1.4.0 게시 [X]
- Vimeo 공개 영상 지원 (F12) [U] (D067~D071) — 스물한 번째 계획에서 완료, v1.3.0 게시 [X]
- 쿠키(브라우저 로그인) 지원 (F15) [U] (D078~D080) — 스물일곱 번째 계획에서 완료, v1.6.0 게시 [X]
- 다국어 [X] WORKLOG 3.4 — F17 로 (D082~D085) [U] — 서른 번째 계획에서 완료, v1.7.0 게시 [X]
- 앱 안 도움말 창 + F1, macOS 는 ⇧⌘/ 도움말 메뉴도 (F18) [U] (D098, D100~D103)
### 2.3 이번에는 안 함
- 완성된 macOS 앱 배포(서명·공증) — 하지 않는다. Mac 은 각자 빌드하는 명령(F19)과 소스 실행(F16) [U] (D092, D106)
- 다운로드 일시정지/재개 — URL 토큰 만료로 사실상 재시작이 되어 보류 [X] WORKLOG 3.3
### 2.4 반목표 (절대 그렇게 되면 안 되는 동작)
- DRM 우회·유료/인증 전용 콘텐츠 무단 접근 (D012) [X] — TLS 위장(curl_cffi)은 해당 없음 (D070) [U]. 본인 계정 쿠키로 그 계정이 볼 수 있는 것을 받는 것도 해당 없음 (D078) [U]
- 쿠키 도입 시 앱이 쿠키를 복사·저장·로그에 남김 [X] WORKLOG 3.4 — 사용자 cookies.txt 를 고치는 것도 포함. yt-dlp 가 브라우저 쿠키 DB 를 읽으려 임시 복사했다 지우는 것은 제외 (D079) [AI]
- 음량 정규화 실패가 다운로드 실패로 번짐 (D009) [X]
### 2.5 나중을 위해 구조만 준비
- `language` 설정 키 (기본값만 존재) [X] config_manager
### 2.6 제약 (법·라이선스·비용·개인정보)
- 본체 MIT, `gaindb/` LGPL-2.1-or-later, 배포 onedir + 소스 첨부 (D017, D011) [U]
- 저작자 무료 배포, 유료 에디션 없음. 라이선스에 제한을 더하지 않음 (D058) [U]
- 보안: 수준 "기본", 상세는 `docs/SECURITY_POLICY.md` (D043~D048) [U]

## 3. 기능
<!-- F1~F7 은 현행 동작이 기준 (D024). 인수 기준은 계획에서 손대는 작업에만. -->
### F1 단일 URL 다운로드 — 정보 추출 → 포맷 선택 → 다운로드 → 병합/후처리 → 완료 [X]
- 완료 항목: 폴더 열기 · 재생(기본 앱으로 열기, 파일이 없으면 경고) (D049) [U]
- 항목마다 임시 폴더에서 작업을 모두 끝낸 뒤 저장 폴더로 옮긴다. 기존 파일은 작업에 쓰지도 지우지도 않는다 (D056) [U]
- 같은 이름 파일이 있으면 건너뛰지 않고 `제목 (1).ext` 로 둘 다 보관 (D054) [U]
- 링크는 Ctrl+V·끌어다 놓기·여러 줄 붙여넣기로도 추가하고, 화질 선택 창은 하나씩 뜬다 (D063) [U]
### F2 플레이리스트 일괄 다운로드 (D007) [X]
### F3 대기열·동시성 제어 — 병합·정규화 단계는 슬롯 해제 (D005) [X]
### F4 오류 처리 — 자동 재시도, 봇 차단 안내, 취소 시 자식 프로세스 정리 (D008) [X]
- 끝나지 않은 다운로드가 있을 때 창을 닫으면 확인 후 취소·정리를 기다려 종료 (D057) [U]
- 오류는 자동 창 없이 항목에 사유와 함께 남고, "자세히"로 원문을 보며 재시도할 수 있다. 정보 가져오기 실패 항목도 남는다 (D061) [U]
### F5 MP3 음량 정규화 (D009) [X]
### F6 환경설정 — 저장 경로, 동시 수, 자동 업데이트, 음량 정규화 [X]
- 화면 테마: 기본은 Windows 색 모드를 따르고, 다크·라이트로 고정할 수 있다. 저장하면 바로 바뀐다 (D065) [U]
- 테마는 Arche Light/Dark 2.1.3 — 색을 OS 팔레트에서 읽고 Windows 고대비를 따른다. 고대비일 때는 테마 선택을 끄고 "고대비가 켜져 있습니다. 시스템 설정에서 바꾸세요." 를 보인다 (D094) [U]
  - Given 고대비가 켜진 Windows / When 환경설정 > 일반을 연다 / Then 테마 라디오 셋이 꺼져 있고 안내 문구가 보인다
  - Given 고대비 아님 / When 환경설정 > 일반을 연다 / Then 라디오가 켜져 있고 안내는 숨는다
  - Given 앱을 연 채 고대비를 켜고 끈다 / When 화면을 본다 / Then 재시작 없이 대비 색으로 칠해지고, 끄면 저장된 모드로 돌아온다 (실기)
### F7 yt-dlp 자동 업데이트 (D002) [X]
- 소스 실행은 `pip install -U yt-dlp`, exe 는 PyPI wheel 을 받아 sha256 대조 뒤 `_internal\yt_dlp\` 를 통째로 교체 (D038, D047) [X]
- 성공하면 완료 창의 "닫기" 로 앱이 다시 시작한다. 끝나지 않은 항목이 있으면 안내만 (D041) [X]

### F8 [첫 계획 A] MIT 전환 반영·README 정합 (D017, D025)
- 인수 기준:
  - Given 루트 `LICENSE` / When 연다 / Then MIT 전문과 "Copyright (c) 2026 META PUBLIC"
  - Given 루트 `NOTICE`·README `## 라이선스`·`## 면책` 절 / When 읽는다 / Then 본체 MIT·`gaindb/` LGPL 로 표기. 본체 라이선스로서의 "Apache" 표기 없음 (서드파티 고지의 requests 등 Apache-2.0 표기는 유지)
  - Given 변경 후 / When `git diff -- gaindb/` / Then 비어 있음
  - Given README `## 실행`·`## 문서` 절 / When 읽는다 / Then config 위치는 "앱 폴더의 `config.json`", 루트 `CLAUDE.md`·`WORKLOG.md` 링크 없음 (`grep -n "CLAUDE.md\|WORKLOG.md" README.md` 결과가 존재하는 파일만 가리킴)
- 확인 방법: 자동 (grep·git diff)
### F9 [첫 계획 B] pytest 특성 테스트 (D023, D025)
- 인수 기준:
  - Given 테스트 추가 / When `pytest` / Then 다음 함수의 현재 동작 고정 테스트 전부 통과 — `workers/download_worker.py`: `_is_transient_error`, `_parse_eta_secs`, `_format_eta_secs`, `_normalize_size_str`, `_split_size_str`, `_is_unknown_size` / `utils/file_utils.py`: `sanitize_filename`, `normalize_unicode`, `format_duration`
  - 기대값은 특성 테스트 원칙대로 현 코드의 출력에서 얻는다 (PRD 가 정하지 않음)
  - Given F9 커밋 / When 그 커밋의 diff 를 본다 / Then 기존 `.py` 무수정, pytest 는 개발용 의존성 파일로 분리, `requirements.txt` 변경 없음 (상향은 앞선 F11 커밋)
  - Given 대상 함수 동작을 일부러 바꾼다 / When `pytest` / Then 해당 테스트 실패 (한 번 확인 후 원복)
- 확인 방법: 자동
### F10 [첫 계획 C] 2026-07-09 실기 검증 마무리 (D025)
- 인수 기준:
  - Given `docs/VERIFY_2026-07-09.md` / When 사용자가 통과·실패 번호를 알려 준다 / Then 결과 기록, 확인 대기에서 제거
  - Given 실패 항목 / When 기록한다 / Then 고치지 않고 미해결 + 다음 계획 후보
- 마무리: 성공 기준 장면(D021) + 표본 8개 사이트 실기 (D026): YouTube 단일·플레이리스트, SoundCloud, Vimeo, sendvid, Naver TV, Bandcamp, Dailymotion
- 완료 조건 (D033): 성공 기준 장면·F11 기동 확인 실패 = 첫 계획 미완(의존성 상향 되돌림 검토). 나머지 표본 실패 = 기록 후 다음 계획 후보, 원인 판정 불가 = '보류' [U]
- 확인 방법: 실기 (사용자, 절차서 번호별 통과/실패)

### F11 [첫 계획 D, 맨 앞] venv 재생성·의존성 상향 (D027, D028)
- 인수 기준 (D029):
  - Given 깨진 `venv/` / When 설치된 Python 3.15.1(`py -3.15`) 로 재생성 후 `pip install -r requirements.txt` / Then 오류 없이 설치, `pip check` 통과
  - Given 새 venv / When `python main.py` / Then 메인 창이 뜨고, yt-dlp 저버전 핀 때문에 업데이트 진행 모달이 떠서 완료 후 닫힘
  - Given `requirements.txt` diff / When 본다 / Then 바뀐 줄은 정확히 `PySide6`·`PySide6_Addons`·`PySide6_Essentials`·`shiboken6` 6.11.1→6.12.0, `numpy` 2.5.1→2.5.4, `scipy` 1.18.0→1.18.1 뿐 (yt-dlp 등 불변)
  - Given README 요구 사항 / When 읽는다 / Then "Python 3.12 이상" 으로 표기
- 확인 방법: 자동(설치·pip check) + 실기(기동, 성공 기준 장면은 F10 마무리에서)

### F12 [다음 계획] Vimeo 공개 영상 (D067~D070)
- 인수 기준:
  - Given 링크 `https://vimeo.com/22439234` / When 붙여 넣는다 / Then 화질 선택 창이 뜨고 받은 파일이 재생된다
  - Given `vimeo.com/1084537` 꼴 링크 / When 주소 바꾸기 함수 / Then `player.vimeo.com/video/1084537`. 해시가 붙은 링크·다른 사이트 링크는 그대로
  - Given 로그인 필요·비공개 Vimeo 링크 / When 붙여 넣는다 / Then 지금처럼 오류 표시, 앱은 계속 정상
  - Given exe 빌드 / When 기동해 같은 표본을 받는다 / Then 성공, `_internal\curl_cffi.libs` 와 THIRD_PARTY_LICENSES 의 curl_cffi 절이 있다
  - Given `requirements.txt` diff / When 본다 / Then `curl-cffi==0.17.0`·`cffi==2.1.1`·`pycparser==3.11` 세 줄 추가와 `certifi` 2026.10.18→2026.10.23 한 줄 변경뿐 (yt-dlp 핀 불변, D071)
- 확인 방법: 자동(주소 바꾸기·diff) + 실기(Windows 표본·exe). macOS 는 확인 안 함

### F13 [스물세 번째 계획] 최고 호환 영상 · M4A 음원 선택지 (D072~D074)
- 화질 선택 창과 플레이리스트 선택 창에 "최고 호환 (H.264 + AAC)"·"M4A 오디오" 를 더한다. 기존 선택지("최고 화질 (자동 선택)" 첫 줄·기본값, 해상도 행, MP3 192kbps + 음량 정규화)는 그대로 [U]
- 화질 선택 창 순서: 최고 화질 → 최고 호환 → MP3 → M4A → 해상도 행(높은 순). 2160p·4320p 행은 "4K 2160p MP4"·"8K 4320p MP4" 로 적는다 (D075) [U]
- 최고 화질·최고 호환 행에는 yt-dlp 가 고를 형식의 해상도·코덱·크기를 미리 적는다. 못 구하면 "자동" (D076) [U]
- 해상도 행은 그 높이에서 yt-dlp 가 가장 좋게 본 형식을 받고, 합칠 오디오의 코덱·비트레이트와 합친 크기를 같은 방식으로 미리 적는다 (D096) [U]
- 인수 기준:
  - Given 4K 가 있는 YouTube 영상 / When "최고 호환" 으로 받는다 / Then ffprobe 로 영상 `h264`·오디오 `aac` 인 mp4, 재생된다
  - Given 같은 영상 / When "최고 화질 (자동 선택)" 으로 받는다 / Then 전과 같다
  - Given 같은 영상 / When "M4A 오디오" 로 받는다 / Then `aac` 인 m4a, 썸네일 임베드·제목 태그가 있고 비트레이트가 원본 AAC 와 같다 (재인코딩 없음)
  - Given 같은 영상 / When "MP3" 로 받는다 / Then 192kbps + 음량 정규화 그대로
  - Given 원본이 AAC 가 아닌 사이트(SoundCloud 한 곡) / When "M4A 오디오" / Then AAC 로 변환되어 완료
  - Given 플레이리스트 / When 선택 창에서 "최고 호환"·"M4A" 를 각각 고른다 / Then 항목마다 그 형식으로 완료
  - Given 화질 선택 창에서 고정 행(최고 화질·최고 호환·MP3·M4A)을 골랐다 / When 다음 링크의 창이 열린다 / Then 같은 행이 선택돼 있다
- 확인 방법: 자동(행 구성·포맷 문자열 선택 결과·기억) + 실기(Windows, ffprobe). macOS 는 확인 안 함

### F14 [스물다섯 번째 계획] 프로그램 정보 (D077)
- 창 제목에 앱 버전을 적고(`AV Downloader 1.4.0`), 도구 모음 "ⓘ 정보" 버튼으로 정보 창을 연다 [U]
- 인수 기준:
  - Given 앱을 켠다 / When 창 제목을 본다 / Then `AV Downloader {APP_VERSION}`
  - Given 정보 버튼을 누른다 / When 창이 뜬다 / Then 앱 버전, 지금 쓰는 yt-dlp·GaindB·PySide6(Qt) 버전, 저장소 링크, MIT 라이선스와 `THIRD_PARTY_LICENSES` 안내가 보인다
  - Given 정보 창 / When 링크를 누른다 / Then 브라우저로 저장소가 열린다. Enter·Esc 로 닫힌다
- 확인 방법: 자동(제목·창 내용·기본 버튼) + 실기(링크, 라이트 테마)

### F15 [스물일곱 번째 계획] 로그인 쿠키 사용 (D078~D080)
- 환경설정 "로그인 쿠키": 사용 안 함(기본) / Firefox 에서 읽기 / cookies.txt 파일 지정. 고른 쪽의 입력만 보인다. 정보 가져오기·플레이리스트·다운로드에 모두 쓴다 [U] (D080)
- 다른 브라우저(Chrome·Edge 등)는 cookies.txt 로 내보내 쓴다 — Windows Chrome·Edge 는 직접 읽기에 실패 (D080) [U]
- 설정 파일에는 출처(none·firefox·file)와 파일 경로만 저장한다 [AI]
- 인수 기준:
  - Given "사용 안 함" / When 받는다 / Then 지금과 같다 (yt-dlp 옵션에 쿠키 키가 없다)
  - Given 로그인된 Firefox 를 고름 / When 연령 제한 YouTube 영상을 붙여 넣는다 / Then 화질 선택 창이 뜨고 받아진다
  - Given cookies.txt 를 지정 / When 같은 영상을 받는다 / Then 받아지고, 끝난 뒤 cookies.txt 의 내용·수정 시각이 그대로다
  - Given 쿠키를 읽지 못함(Firefox 미설치·프로필 없음, 파일 없음·형식 오류) / When 받는다 / Then 항목에 "로그인 쿠키를 읽지 못했습니다" 와 대처(Firefox 또는 cookies.txt)가 보이고, 앱은 계속 정상
  - Given 쿠키 사용 중 / When `config.json`·오류 "자세히" 창·화면을 본다 / Then 쿠키 값이 없다
  - Given 봇 감지·비공개·연령 제한 안내 / When 읽는다 / Then "추후 지원 예정" 대신 환경설정의 로그인 쿠키를 안내한다
- 확인 방법: 자동(옵션 조립·cookies.txt 무변경·설정 저장·오류 안내) + 실기(Windows, Firefox·cookies.txt 표본). macOS 는 확인 안 함

### F16 [스물아홉 번째 계획] macOS 소스 실행 (D081)
- macOS 에서 venv 로 `python main.py` 를 실행하면 Windows 와 같은 기능으로 동작한다. 완성된 앱 배포는 하지 않는다(각자 빌드하는 명령은 F19) [U]
- 인수 기준:
  - Given macOS 에서 완료된 항목 / When 폴더 열기를 누른다 / Then Finder 가 열리고 그 파일이 선택돼 있다 (`open -R`) [AI]
  - Given macOS 에서 파일이 없어 폴더만 있는 경로 / When 폴더 열기 / Then Finder 로 그 폴더가 열린다 (`open`) [AI]
  - Given macOS 에서 앱을 켠다 / When UI 를 본다 / Then 한글이 macOS 기본 한글 글꼴(Apple SD Gothic Neo)로 보인다 [AI]
  - Given Windows / When 같은 동작 / Then 지금과 같다 (탐색기 `/select,`, 맑은 고딕) [X]
- 확인 방법: 자동(`sys.platform`·`subprocess.run` 을 가로채 명령 확인) + 실기(macOS, 소스 실행) — 2026-12-23 실기 통과(macOS 13.0 Intel VM)

### F17 [서른 번째 계획] 다국어 화면 (D082~D085)
- 앱 화면을 English·한국어·简体中文·日本語·Español·Русский 로 보인다 [U] (D082)
- 방식: 코드의 한글 문구를 원문으로 두고 Qt `tr()`/`QCoreApplication.translate` 로 감싼다. `pyside6-lupdate` 가 언어별 `.ts` 를 만들고 `pyside6-lrelease` 가 `.qm` 을 만든다. `.ts`·`.qm` 둘 다 저장소에 넣어 소스 실행에 빌드 단계가 없게 한다 [U] 방식, [AI] 커밋 (D083)
- 언어 결정: 설정 `ui_language` = system(기본)·en·ko·zh_CN·ja·es·ru. system 이면 OS 언어, 지원하지 않는 언어면 English. 기존 `language` 키(값 "ko" 가 저장돼 있음)는 쓰지 않는다 [U] 규칙, [AI] 새 키 (D084)
- 환경설정에서 언어를 바꾸면 재시작 없이 열린 창·목록 항목의 문구가 바로 바뀐다 [U] (D084)
- 번역 범위: 앱이 만든 문구(창·버튼·상태·안내·오류 안내)와 Qt 기본 버튼(`qtbase_*`). yt-dlp 원문 오류("자세히"), 로그, 파일명, CHANGELOG·릴리스 노트·docs/ 는 번역하지 않는다 [AI]
- 번역문은 AI 번역이다. 영어판은 개발자가 검토하고, 나머지는 사용자 제보로 고친다 [AI]
- 인수 기준:
  - Given OS 언어가 일본어, 설정이 system / When 앱을 켠다 / Then 화면이 日本語 [AI]
  - Given OS 언어가 지원 밖(예: 독일어), 설정이 system / When 앱을 켠다 / Then English [U]
  - Given 다운로드 중인 항목이 있는 창 / When 환경설정에서 English → 한국어 / Then 재시작 없이 메뉴·버튼·항목 상태 문구가 한국어로 바뀌고 진행 중인 다운로드는 계속된다 [U]
  - Given 여섯 언어의 `.ts` / When 테스트 / Then 번역 안 된 문구(`unfinished`) 0개, 코드의 `tr()` 문구가 모두 `.ts` 에 있고, 저장소의 `.qm` 이 `.ts` 로 새로 만든 것과 같다 [AI]
  - Given `ui_language` 가 없는 예전 설정 파일 / When 앱을 켠다 / Then system 으로 동작 [AI]
- 확인 방법: 자동(언어 결정 함수, 번역 완결성, 언어 바꿀 때 위젯 문구 변화) + 실기(Windows: 6개 언어 화면 훑어보기, 중국어·일본어 글꼴 깨짐 없음)

### F18 [서른다섯 번째 계획] 도움말 창 (D098, D100~D103)
- 도구 모음 "도움말" 버튼(정보 버튼 옆)과 F1(모든 OS)로 앱 안 도움말 창을 연다. Windows 는 메뉴 막대가 없고, macOS 는 시스템 메뉴 막대의 "도움말" 메뉴(⇧⌘/ 로 열림, 시스템 도움말 메뉴로 등록)에 "AV Downloader 도움말" 항목을 둔다. 비모달, 창 하나(다시 열면 앞으로), 주 창을 닫으면 함께 닫힌다. 모달 창이 떠 있으면 단축키와 메뉴 항목은 아무것도 하지 않는다 [U] (D098, D103) [X] Designarche Help window (D101), GainDB ce2fd5d (D103)
- 주제(첫 주제가 열릴 때 선택됨): 빠른 시작, 화질 선택 창, 플레이리스트, 대기열·동시 다운로드, 재시도와 오류, MP3 음량 정규화, 로그인 쿠키, yt-dlp 자동 업데이트, 단축키 [U] (D099 주제 목록 유지)
- 내용은 Metarche help.md §2~§4 를 따른다: 주제마다 짧은 문단 1~3개, 화면에 안 보이는 기능·파일을 바꾸는지·되돌릴 수 없는 동작을 넣고, 화면 이름은 글자 그대로, 긴 설명은 README 절로 링크. 문구와 창 배치는 PRD 에 적지 않는다 [X] (D102)
- 6개 언어로 번역하고, 언어나 테마를 바꾸면 열린 창이 바로 따라가며 고른 주제를 유지한다 [U] (D100) [X] (D101). AI 번역 고지는 지금처럼 README "프로젝트 상태" 절에만 둔다 [AI] (D102)
- 인수 기준:
  - Given 주 창 / When F1 또는 "도움말" 버튼 / Then 도움말 창이 뜨고 주 창도 계속 쓸 수 있다
  - Given macOS 주 창 / When ⇧⌘/ 로 연 도움말 메뉴에서 "AV Downloader 도움말" / Then 도움말 창이 뜬다 (Mac 실기)
  - Given 도움말 창이 열려 있음 / When 다시 연다 / Then 창이 하나뿐이고 앞으로 온다
  - Given 화질 선택 창이 떠 있음 / When F1 또는 도움말 메뉴 항목 / Then 도움말 창이 열리지 않는다
  - Given 도움말 창 / When 키보드나 마우스로 주제를 옮긴다 / Then 모든 주제에 갈 수 있고, Esc 로 닫힌다
  - Given 여섯 언어 / When 도움말 창을 연다 / Then 창이 화면의 쓸 수 있는 높이 안에 들어가고, 주제 글이 넘치면 글 영역만 스크롤된다
  - Given 주제를 고른 열린 도움말 창 / When 환경설정에서 언어나 테마를 바꾼다 / Then 글이 바로 바뀌고 고른 주제가 유지된다
  - Given 여섯 언어 / When 테스트 / Then 도움말 문구 unfinished 0개, 도움말이 가리키는 화면 이름(버튼·설정 항목)이 그 언어의 실제 화면 문구와 같다
  - Given 도움말 문구 / When 사용자가 실제 창에서 본다 / Then 승인한다 (Metarche help.md §4)
- 확인 방법: 자동(단축키·버튼·창 하나·모달 중 무시·주제 이동·창 높이·언어·테마 전환·번역 완결성·화면 이름 일치) + 실기(라이트·다크·고대비, 6개 언어 훑어보기, 문구 승인. macOS ⇧⌘/ 도움말 메뉴와 F1 은 Mac 실기 때 — 자동 테스트는 등록만, Metarche help.md §5)

### F19 [마흔 번째 계획] macOS 붙여넣기 한 번 빌드 (D106~D113)
- README 의 명령 하나를 터미널에 붙여넣으면 없는 도구(Python·Node.js·ffmpeg)를 공식 설치 파일의 서명·해시를 확인해 설치하고, 최신 릴리스 태그를 받아 앱을 빌드해 `/Applications/AVD.app` 에 넣고 연다. 서명하지 않은 빌드한 컴퓨터용 앱이다 [U]
- 인수 기준:
  - Given 도구가 없는 깨끗한 macOS 14 이상 (Apple Silicon 은 Homebrew 있음) / When README 명령을 붙여넣는다 / Then ffmpeg·Node.js·Python 이 설치되고 `/Applications/AVD.app` 이 열린다 [U]
  - Given 설정을 바꾼 채 설치된 AVD / When 명령을 다시 붙여넣는다 / Then 앱이 새로 빌드되고 설정(`~/Library/Application Support/AVD/config.json`)이 그대로다 [AI]
  - Given macOS 13 / When 명령 / Then 지원 버전을 알리고 아무것도 설치하지 않고 멈춘다 [AI]
  - Given AVD 가 실행 중 / When 명령 / Then 앱을 끄라고 알리고 멈춘다 [AI]
  - Given Finder 에서 연 빌드 앱 / When YouTube 영상을 MP4 로 받는다 / Then AVD `bin`·Homebrew 폴더의 ffmpeg·node 를 찾아 병합까지 끝난다 [AI]
  - Given 받은 설치 파일의 서명·SHA-256 이 맞지 않음 / When 명령 / Then 설치하지 않고 이유를 알리고 멈춘다 [AI] (D111)
  - Given Windows exe / When 설정을 저장한다 / Then 지금처럼 exe 옆 `config.json` 에 쓴다 [X] (D039)
- 확인 방법: 자동(설정 경로·도구 찾기 함수를 OS·frozen 별로) + 실기(깨끗한 Intel macOS 26 VM) + CI(GitHub Actions macOS 15, Apple Silicon·Intel). macOS 14 는 시험 안 함 (D107, D112)

## 4. 기술 결정
| 항목 | 선택 | 버린 안 (이유) | 근거 |
|---|---|---|---|
| GUI | PySide6 6.12.0 (3.15 대응) | 6.11.1 유지 + Python 3.14 | D001, D027 |
| 다운로드 엔진 | yt-dlp (릴리스마다 최신판 핀 + 자동 업데이트) | 저버전 핀 유지 (pip-audit 보고·첫 실행 업데이트·`pip install -r` 이 venv 를 내리는 함정) | D002, D104 |
| 미디어 처리 | ffmpeg/ffprobe (PATH) | - | D003 |
| 오케스트레이션 | DownloadManager | MainWindow 허브 | D005 |
| 음량 정규화 | 벤더링 GaindB 1.7.3 (SciPy 없음) | 1.2.0 유지 | D009, D093, D097, D114 |
| 화면 테마 | Arche Light/Dark 2.1.3 (OS 팔레트·고대비) | Graphite/Paper 1.4.3 | D065, D094 |
| 배포 | PyInstaller onedir | onefile | D011 |
| 본체 라이선스 | MIT (`gaindb/` 는 LGPL) | Apache-2.0 (단순함 우선) | D017 |
| TLS 위장 | curl_cffi 0.17.0 (yt-dlp 고정 조합) | 넣지 않음 (Vimeo 임베드 401) | D067, D069 |

## 5. 비기능 요구
- 실행 환경 (OS, 언어 버전, 네트워크): Windows 11 정식, macOS 는 붙여넣기 한 번 빌드 명령(F19)과 소스 실행(`python main.py`)을 안내하고 완성된 앱은 배포하지 않음, macOS 14 이상(PySide6 6.12 휠 하한) — 2026-12-23 macOS 13.0 Intel 에서 PySide6 6.11.3 으로 실기 통과 (F16, F19, D081, D092, D105, D106), Python ≥3.12 (개발 3.15), 인터넷 필수 (D028) [X]
- 성능 (시작 시간, 반응 속도, 자원): 별도 목표 없음. 참고 — yt-dlp 단일 프로세스 병렬은 1~3개가 경험상 안정 (기본 2) [X] LESSONS
- README 언어: 영어 `README.md` 기본 + `README.ko.md`·`README.zh-CN.md`·`README.ja.md`·`README.es.md`·`README.ru.md` (번역은 AI 번역, 영어판 우선 안내). 바꿀 때는 여섯 개를 한 커밋에 (D085) [U]
- 사용자 화면: 데스크톱 GUI — README 에 스크린샷 절을 둔다. 저장소의 스크립트가 표본 데이터로 메인 창·화질 선택 창을 라이트·다크로 그려 `docs/images/` 에 PNG 로 쓴다 (metarche readme.md §7, D089) [U]
- 배포 형태: PyInstaller onedir exe (Windows x64) — GitHub Release 에 exe zip + 같은 커밋의 소스 zip, exe 옆 `config.json`, 절차는 `docs/RELEASE.md` (D011, D039, D040) [X]. macOS 는 사용자가 README 명령으로 최신 릴리스 태그를 직접 빌드(`tools/build_macos.sh`, 공식 설치 파일 서명·해시 확인, `/Applications/AVD.app`, 설정은 `~/Library/Application Support/AVD/`) (D106~D113) [U]
- 앱 아이콘: `assets/icons/avd.png`·`avd.ico` 하나로 창·작업표시줄·`AVD.exe` 에 통일 (D042) [X]
- 로그 (위치, 형식, 상세 모드): 앱 로그 체계 없음, 지금은 도입 안 함 [U] (D030)

## 6. 검증과 운영
- 자동 테스트 대상 / 실기기 확인 대상과 결과 전달 방식: pytest — Qt 무관 순수 함수 특성 테스트 (D023). GUI·사이트는 실기 — 절차서 번호별 통과/실패를 채팅으로 (D026, D032) [U]
- 전체 테스트 명령과 걸리는 시간: `pytest` (F9 에서 신설, 수 초 예상) [AI]
- 편집 때 자동 검사 (확장자별 린터·타입 검사 명령): `.py` → `ruff check` (`gaindb/` 제외) 훅 (D031) [U]. VS Code 저장 시 Ruff fixAll 은 기존대로 [X]
- 턴 끝 검사 (파일을 고친 턴이 끝날 때 프로젝트 전체 명령): `venv/Scripts/python -m pytest -q` (`.metarche/hooks/finish.ps1`) [U]
- 에이전트: Claude Code 만 (Codex 안 씀) [U]
- 위험한 명령 (실행 전 확인 대상): `git push`, `gh release`, PyInstaller 릴리스 빌드, `pip install`/업그레이드, venv 삭제 (D032) [U]
- 버전 관리 (커밋 단위, 메시지 형식): Conventional Commits, 의미 단위 즉시 커밋, 작성자 고정 (D014) [X]

## 7. 미결
→ `docs/discovery/OPEN.md` (2026-10-28 기준 미결 0개)

## 8. 변경 이력
| 날짜 | 변경 | 근거 |
|---|---|---|
| 2026-10-28 | adopt 역추출 초안 | Q001~Q013 |
| 2026-10-28 | 본체 라이선스 MIT 전환 결정 | D017 |
| 2026-10-28 | 무맥락 검사 반영 (판정 기준·완료 조건 명시) | Q034, D033, D034 |
| 2026-10-28 | 단계 1~4 질의응답 반영 (성공 기준, 계획 순서, 인수 기준, 표본 사이트, Python 3.15·의존성 상향, 검증 운영) | D021~D032 |
| 2026-10-29 | 네 번째 계획 결과 반영 (F7 exe wheel 교체·재시작, §5 배포 형태·아이콘), 보안 정책 추가 | D038~D048 |
| 2026-11-02 | F1 에 완료 항목 폴더 열기·재생 한 줄 (현행 반영) | D049, Q055 |
| 2026-11-03 | §2.2 [그 뒤] 병합 진행률·확장자 정직화 완료 표시 | D051~D053, Q059 |
| 2026-11-04 | F1 항목별 임시 폴더에서 완료 후 이동, 같은 이름 파일은 번호 붙여 보관 | D054, D056, Q061, Q062 |
| 2026-11-04 | F4 창 닫기 확인·종료 정리 한 줄 (현행 반영) | D057, Q068 |
| 2026-11-04 | §2.6 "비영리 무료" → 저작자 무료 배포 (라이선스에 제한 없음) | D058, Q069 |
| 2026-11-04 | F9 대상에서 삭제한 `get_unique_path` 제외 | Q070 |
| 2026-11-04 | F4 오류를 항목에 남기고 자동 창 제거 | D061, Q072 |
| 2026-11-04 | F1 링크 추가 방법 확대, 파일 없음 경고 (현행 반영) | D063, Q073 |
| 2026-11-04 | F6 화면 테마 추가, §2.2 테마 전환을 이번 범위로 | D065, Q075 |
| 2026-11-11 | §2.2·F12 Vimeo 공개 영상 지원(curl_cffi·임베드 주소), §2.4 TLS 위장 해당 없음, §4 TLS 위장 | D067~D070, Q076~Q080 |
| 2026-11-11 | F12 인수 기준: certifi 2026.10.23 상향 포함 (curl-cffi 요구 조건) | D071, Q081 |
| 2026-11-11 | F12 표본을 76979871 로 (1084537 은 임베드도 401 이 됨) | Q081 결과 |
| 2026-11-11 | F12 표본을 22439234 로 (76979871 은 DRM 형식만 제공) | 계획 작업 5 실기 1차 |
| 2026-11-11 | §2.2 Vimeo 공개 영상(F12) 완료 표시 (v1.3.0) | D067~D071 |
| 2026-11-11 | §2.2 포맷 선택 UX·오디오 비트레이트 정책을 F13 으로 (최고 호환·M4A 선택지 추가) | D072~D074, Q082~Q084 |
| 2026-11-11 | F13 화질 선택 창 순서(고정 행 넷 먼저)·8K·4K 표기 | D075, Q085 |
| 2026-11-11 | F13 최고 화질·최고 호환 행에 해상도·코덱·크기 표시 | D076, Q086 |
| 2026-11-12 | §2.2 포맷 선택 UX·오디오 비트레이트 정책(F13) 완료 표시 (v1.4.0) | D072~D076 |
| 2026-11-12 | F14 프로그램 정보 (창 제목 버전·정보 창) 추가 | D077, Q087 |
| 2026-11-16 | §2.2·§2.4·F15 로그인 쿠키 사용 (본인 계정 해석, 브라우저·cookies.txt, 저장 규칙) | D078, D079, Q088~Q090 |
| 2026-11-16 | F15 브라우저 읽기를 Firefox 하나로, 고른 쪽 입력만 표시 (실기 1차: Chrome·Edge 실패) | D080, Q091 |
| 2026-11-18 | §2.2 쿠키 지원(F15) 완료 표시 (v1.6.0) | D078~D080 |
| 2026-11-18 | §2.2·§5·F16 macOS 정식화를 소스 실행으로 좁힘, .app 배포는 로드맵 | D081, Q092 |
| 2026-11-20 | §6 턴 끝 검사(pytest)·에이전트(Claude Code 만) — metarche upgrade U6·U9 | 사용자 답 (2026-11-20) |
| 2026-11-20 | §2.2·§5·F17 다국어 화면(6개 언어, Qt tr, 즉시 전환), README 6개 언어 | D082~D085, Q093~Q096 |
| 2026-11-23 | §5 사용자 화면(README 스크린샷, 생성 스크립트) | D089, Q100 |
| 2026-11-23 | §2.2 다국어(F17) 완료 표시 (v1.7.0) | D082~D089 |
| 2026-12-02 | §2.2·§2.3·§5 macOS .app 배포 제외, §4·F6 Arche 테마·고대비, §4 GaindB 1.6.0·SciPy 제거 | D092~D094, Q103~Q105 |
| 2026-12-02 | §4·F6 테마 버전 2.0.2 → 2.0.3 (화면 변화 없는 수정판, 스펙 리뷰 지적) | D094 |
| 2026-12-02 | F1·F16 버튼 이름 문구만 정정("📂 폴더 열기 · ▶ 재생" → "폴더 열기 · 재생", 동작 변화 없음) | v1.8.0 실기 의견 |
| 2026-12-07 | F13 해상도 행도 yt-dlp 선택기로 형식·오디오·크기 계산 (v1.8.1 에 먼저 들어간 동작을 문서에 맞춤) | D096, Q106 |
| 2026-12-22 | §2.2·F18 앱 안 도움말 창·F1 추가, §4 GaindB 1.6.0 → 1.6.1 | D097~D100, Q107~Q108 |
| 2026-12-22 | F18 창 배치를 PRD 에서 빼고 인수 기준을 결과로(모든 주제에 갈 수 있음·창 높이·주제 유지·화면 이름 일치), 단축키를 플랫폼 표준(macOS Cmd+?)으로 — Metarche help.md·Designarche Help window 반영 | D101, D102, Q109 |
| 2026-12-23 | §2.2·F18 도움말 단축키: F1 모든 OS, macOS 는 시스템 도움말 메뉴(⇧⌘/, setHelpMenu) — Mac 실기에서 Cmd+? 가 시스템 단축키에 잡힘 | D103, Q110 |
| 2026-12-23 | §4 yt-dlp 핀을 릴리스마다 최신판으로 (자동 업데이트는 그대로) — 업데이트 경로가 여러 릴리스·Mac 실기로 검증됨 | D104, Q111 |
| 2026-12-23 | §5 macOS 소스 실행은 macOS 14 이상(PySide6 6.12 휠 하한), macOS 13 실기 통과 기록 — "실기 미확인" 삭제 | D105, Q112 |
| 2026-12-24 | §2.3·§5·새 F19 macOS 붙여넣기 한 번 빌드 명령(Homebrew, 최신 릴리스 태그, 설정은 앱 밖) — 완성된 앱 배포는 여전히 안 함. Metarche readme.md §8 반영 | D106~D110, Q113~Q116 |
| 2026-12-24 | F19·§5 도구 설치를 Homebrew → 공식 설치 파일 + 서명·SHA-256 확인(Intel 은 Homebrew 완성 파일 없음), CI macOS 15 두 CPU 시험 추가 — CastPlayer 시험 결과 반영 | D111~D113, Q117~Q119 |
| 2026-12-24 | §4·F6 테마 버전 2.0.3 → 2.1.2 (화면 변화 없는 수정판: 아이콘 임시 폴더 정리, `30f63d0`) | D094 |
| 2026-12-24 | §4·F6 테마 버전 2.1.2 → 2.1.3 (macOS 흐린 글자 색 수정판, Windows 화면 변화 없음, `747c0ef`) | D094 |
| 2026-12-24 | §4 GaindB 1.6.1 → 1.7.3 (손상 MP3 분석 멈춤·저장 중 끊김 수정판, AVD 쪽 API 변화 없음, `9b32789`) | D114 |
