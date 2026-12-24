# REFERENCE — AV_Downloader (AVD)
<!-- 필요할 때 검색해 읽는다. 참조는 R§n, 코드 위치는 파일 > 함수. -->

## R§1 아키텍처
- 흐름: URL 입력(클립보드 감지) → `InfoWorker`(정보 추출) → 포맷 선택 다이얼로그 → `DownloadManager.enqueue` → 슬롯이 나면 `DownloadWorker` 시작 → yt-dlp 다운로드·후처리(병합·메타·썸네일 임베드) → MP3 면 `gaindb` 음량 정규화 → 완료
- 진행 시그널은 워커 → 위젯 직결, 라이프사이클(시작·종료·취소)만 매니저 경유 (D005)
- `main.py` — QApplication, Fusion 스타일, `MainWindow` 기동
- `ui/main_window.py` > `MainWindow` — UI 구성·항목 추가·썸네일·제거·업데이터의 시그널 허브 (items/widgets dict 소유)
- `controllers/download_manager.py` > `DownloadManager` — 대기열과 동시성. `active_count` 는 MERGING·NORMALIZING 을 슬롯에서 제외, `_dispatch_next` 로 다음 항목 출발
- `controllers/playlist_flow.py` > `PlaylistFlow` — 플레이리스트 경량 목록(상한 500) → 선택 다이얼로그 → 일괄 등록 (D007)
- `workers/download_worker.py` > `DownloadWorker.run` — 세션 단위 재시도 루프(`_is_transient_error`, 2→5→10초, 최대 3회), 진행률·ETA 파싱, MP3 정규화 호출 (D008, D009) 항목별 임시 폴더(`.avd_*`)에서 작업을 끝낸 뒤 `move_unique` 로 저장 폴더로 옮긴다 (D056)
- `workers/info_worker.py` > `InfoWorker`, `thumbnail_worker.py` > `ThumbnailWorker`, `playlist_probe_worker.py` > `PlaylistProbeWorker`, `update_worker.py` > `UpdateWorker`
- `core/downloader.py` > `Downloader.download` — `YoutubeDL` 옵션 구성, `_NFCNormalizePP`(pre_process) 등록 (D006). `JS_CHALLENGE_OPTS` 는 정보 추출·플레이리스트 확인과 공유 (D055)
- `core/info_fetcher.py` > `InfoFetcher.fetch` — `VideoInfo`/`FormatInfo` 생성
- `utils/config_manager.py` > `ConfigManager` — 앱 폴더 `config.json`, `DEFAULT_CONFIG` 병합
- `utils/updater.py` > `YtdlpUpdater` — 기동 시 yt-dlp 갱신 (D002) / `AppUpdater`
- `ui/theme.py` > `apply_theme` — 다크·라이트 색표, Windows 따라가기, 공통 위젯 스타일 (D065). 창별 QSS 는 각 창의 `_apply_style` 에서 `@이름` 으로 색을 쓴다
- `utils/file_utils.py` — `sanitize_filename`, `normalize_unicode`, `snapshot_child_pids`·`terminate_pids`(취소 시 ffmpeg/Node 정리), `move_unique`(번호 붙여 이동, D054), `sweep_stale_temp_dirs`(기동 시 1일 지난 임시 폴더 삭제)
- `gaindb/api.py` > `apply_file_track_gain`, `analyze_file` — 본체가 부르는 유일한 경계 (D017)
- 디렉터리 구조 (README 에서 옮김, D088):
  ```
  AV_Downloader/
  ├── main.py                       # 진입점
  ├── AGENTS.md                     # 에이전트 지침 (CLAUDE.md 는 @AGENTS.md 연결)
  ├── README*.md                    # 사용자 안내 6개 언어 (D085)
  ├── CHANGELOG.md                  # 변경 이력
  ├── requirements.txt              # 앱 의존성 / requirements-dev.txt 개발 도구
  ├── pyproject.toml                # ruff·pytest 설정
  ├── AVD.spec                      # PyInstaller onedir 빌드
  ├── core/                         # yt-dlp 호출 (downloader, info_fetcher)
  ├── models/                       # DownloadItem, DownloadStatus
  ├── controllers/                  # download_manager(대기열·동시성), playlist_flow
  ├── workers/                      # QThread 워커 (다운로드·정보·썸네일·플레이리스트·업데이트)
  ├── ui/                           # 메인 창·항목 위젯·대화 상자·theme
  ├── utils/                        # 설정·파일·업데이터·i18n
  ├── i18n/                         # 화면 번역 avd_{언어}.ts(원본)·.qm (F17)
  ├── tools/                        # update_translations.py
  ├── gaindb/                       # MP3 음량 정규화 (LGPL-2.1-or-later, 상류 무수정)
  ├── assets/icons/                 # 앱·테마 아이콘
  ├── tests/                        # pytest
  └── docs/                         # PRD·진행·참고·계획·결정
  ```

## R§2 외부 사양·제약
- yt-dlp (핀 2026.3.17, 기동 시 최신화): YouTube 는 JS 런타임(Node/Deno/Bun) 필요. `js_runtimes` 를 빼면 Deno 만 켜지므로 셋을 모두 켜서 특정 런타임에 고정하지 않는다 (D055, 출처: https://github.com/yt-dlp/yt-dlp/wiki/EJS)
- yt-dlp 후처리 체인 (2026.3.17 기준): `ThumbnailsConvertor → Merger → Metadata → EmbedThumbnail → MoveFiles`. `postprocessor_hook` 은 started/finished 만, 퍼센트 없음
- yt-dlp `retries` 는 세션 내 HTTP 재시도일 뿐 — 토큰 만료 403 은 새 `YoutubeDL` 세션으로만 회복 (D008)
- yt-dlp 지원 사이트: https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md — sendvid 는 전용 추출기 없음, 범용 추출기 (Q026, 2026-10-28)
- Vimeo (yt-dlp 2026.10.26 · curl_cffi 0.17.0 기준): 비로그인으로 읽히는 경로는 임베드 `player.vimeo.com/video/ID` 뿐이고 TLS 위장(curl_cffi)이 필요하다. `vimeo.com/ID` 는 링크 입력 때 임베드 주소로 바꾼다(`ui/add_link_dialog.py > extract_urls`). yt-dlp 가 받아들이는 curl_cffi 범위는 버전마다 다르다 — 2026.10.26 은 `>=0.10,<0.18`, 핀 2026.3.17 은 `<0.15`. 범위 밖이면 오류 없이 위장만 꺼진다 (D067~D069, Q076)
- ffmpeg/ffprobe: 번들하지 않음, PATH 필수. 병합·변환·메타·썸네일 임베드
- PySide6 6.12.0 (LGPLv3, 동적 링크), `requires_python <3.16,>=3.10` (PyPI, Q030)
- numpy 2.5.x·scipy 1.18.x: `requires_python >=3.12` → AVD 하한 3.12 (D028)
- gaindb 1.7.3 (LGPL-2.1-or-later, 상류 https://github.com/metapbl/GainDB): 배포 시 평문 `.py`·소스 첨부 의무 (D011)

## R§3 설계 근거
<!-- 내용은 docs/discovery/DECISIONS.md에 있다. 여기는 색인만. -->
- D002 — yt-dlp 저버전 핀 유지, 기동 시 자동 업데이트로 최신화
- D004 — 썸네일: UI 미리보기(GUI 스레드)와 파일 임베드(postprocessor) 분리
- D005 — 라이프사이클은 DownloadManager, 진행 시그널은 워커→위젯 직결
- D006 — NFC 는 `pre_process` PostProcessor, `ydl.download([url])` 사용
- D007 — 플레이리스트: 상한 500 경량 목록, 단일 포맷 일괄
- D008 — 세션 단위 재시도, 일시적 오류만 2→5→10초 최대 3회
- D009 — MP3 음량 정규화(GaindB 트랙 모드 89dB), 실패해도 다운로드는 성공
- D011 — 배포 PyInstaller onedir, gaindb 평문, 릴리스마다 소스 첨부
- D013 — 워커는 bytes 까지, QueuedConnection 명시
- D015 — gaindb 상류 무수정
- D017 — 본체 MIT, gaindb LGPL (폴더 경계 이중 라이선스)
- D023 — pytest 는 Qt 무관 순수 함수 특성 테스트부터
- D027 — Python 3.15 venv, PySide6 6.12.0·numpy 2.5.4·scipy 1.18.1
- D028 — 지원 Python 하한 3.12
- D033 — 첫 계획 완료 조건 (성공 기준·F11 기동 실패만 미완)
- D055 — JS 런타임 옵션을 세 경로가 공유, Node·Deno·Bun 모두 켬
- D056 — 항목별 임시 폴더에서 완료 후 저장 폴더로 이동, 같은 이름은 번호 보관 (D054)
- D079·D080 — 로그인 쿠키는 Firefox·cookies.txt 출처만 yt-dlp 에 넘기고 `open_ydl` 로 연다 (사용자 파일 무수정)

## R§4 함정 대장
| ID | 증상 | 원인 | 대처 | 근거 |
|---|---|---|---|---|
| T1 | 썸네일 QLabel 이 빈 화면, `isNull()` 은 False | 워커 스레드에서 QPixmap 생성 | 워커는 bytes 만 emit, GUI 스레드에서 변환 | D004 |
| T2 | "QThread: Destroyed while thread is still running" 크래시 | 커스텀 Signal `finished` 가 내장 시그널을 가려 run() 종료 전 GC | 결과 시그널은 `download_finished` 등으로 명명, 정리는 내장 `finished` 에 연결 | D007 |
| T3 | 같은 세션 재시도가 계속 403 | YouTube 토큰 만료는 `retries`(HTTP 재시도)로 안 풀림 | 새 `YoutubeDL` 세션으로 전체 재시작 | D008 |
| T4 | 404 영상을 헛재시도 | `Unable to download webpage: HTTP Error 404` 가 일시 패턴에 걸림 | 영구 4xx(400/401/404/410)를 일시 패턴보다 먼저 검사. 403·429 는 일시 | D008 |
| T5 | 사전 가공한 info dict 가 무시되거나 403 회귀 | `ydl.download` 가 `extract_info` 재실행 / `process_ie_result` 우회는 토큰 만료 | `pre_process` PostProcessor 로 가공 | D006 |
| T6 | 미리보기 썸네일이 영영 빔 | `maxresdefault.jpg` 가 없는 영상에서 404 | 후보 리스트 순차 폴백, 최후 `hqdefault` | 2026-07-09 |
| T7 | MP3 한글 태그가 `?뱀떊…` 로 깨짐 | `-write_id3v1 1` — ID3v1 은 인코딩 필드 없음, 한글 Windows 가 CP949 로 읽음 | ID3v1 기록 안 함 (v2.3 UTF-16 만). 단 yt-dlp 자체가 mp3 에 `-write_id3v1 1` 을 붙여 v1 은 남는다 — 탐색기는 v2 를 읽어 정상 (2026-10-28 확인) | 37855ee |
| T8 | MP3 '주석'만 깨짐 | ffmpeg 가 comment 를 비표준 `TXXX:comment` 로 씀 | `meta_comment` 를 빈 문자열로 → 프레임 미생성 | 21ccde9 |
| T9 | 한글이 자모로 분리됨 | 소스 사이트·OS 경계에서 NFD 유입 | info dict 진입점 NFC 통일. 판정은 파일 원본 바이트로 (콘솔·VS Code 는 결합해 보여 속는다) | D006 |
| T10 | m4a→mp3 에 엉뚱한 TXXX(major_brand 등) | ExtractAudio 의 기본 `-map_metadata 0` | `-map_metadata -1` 은 TIT2 까지 지움 → `meta_<key>` 주입으로 선별 | 2026-10 이전 |
| T11 | 커밋 작성자가 도구 내장 주소로 바뀜 (25개 누적) | 전역 `user.email` 없음 → 도구가 자기 주소 사용 | 리포 로컬 작성자 고정 + push 전 `git log -1 --format="%an <%ae>"`. 리포 로컬 `user.name` 이 비면 전역 `METAPBL` 로 커밋된다 → 로컬 `user.name`·`user.email` 둘 다 고정 (2026-11-02 재고정) | fbbccbf |
| T12 | git 이 requirements.txt 를 바이너리로 봄 | PowerShell `>` 가 UTF-16 LE BOM 으로 씀 | `Out-File -Encoding utf8` | 2026-10 이전 |
| T13 | 백업 브랜치까지 재작성됨, origin 사라짐 | `git filter-repo` 동작 | `git bundle create ..\repo.bundle --all` 로 리포 밖 백업 | fbbccbf |
| T14 | 문서 속 커밋 해시가 유령 참조 | 히스토리 재작성 | `commit-map` 으로 일괄 치환 후 `git cat-file -t` 전수 확인 | fbbccbf |
| T15 | HLS 에서 ETA 안 나옴 | `total_bytes`·`total_bytes_estimate` 모두 없음 | placeholder 감지 + 진행률×경과시간 추정 `~M:SS` | 2026-10 이전 |
| T16 | 체크박스 ✓ 가 안 그려짐 | `QCheckBox::indicator` 직접 스타일링 | `setStyle("Fusion")` 먼저, indicator 스타일링 피함 | 2026-05-29 |
| T17 | exe 에서 yt-dlp 업데이트하면 AVD.exe 가 하나 더 뜸 | 동결 빌드의 `sys.executable` 은 AVD.exe → `[sys.executable, "-m", "pip", …]` 가 앱 실행 | `sys.frozen` 이면 pip 대신 `install_ytdlp_wheel` (D038). `sys.executable` 로 하위 파이썬을 띄우는 코드는 frozen 분기 필수 | 2026-10-29 |
| T18 | 안내한 exe 실행 명령이 경로 문자열만 출력하고 앱이 안 뜸 | PowerShell 은 따옴표로 감싼 경로를 문자열 식으로 본다 | 사용자 안내는 `& "경로\AVD.exe"` (호출 연산자) 또는 `Start-Process` | 2026-10-29 |
| T19 | 새 폴더에서 exe 첫 실행 때 작업표시줄이 기본 아이콘 | PyInstaller 가 exe 아이콘 리소스를 번호 1 로 넣어 Qt(`IDI_ICON1`)가 못 찾음 | 창 클래스 아이콘을 직접 지정 `main.py > set_window_class_icon` | c21cbbb |
| T20 | 소스 실행 업데이트 리허설에서 pip 가 '이미 최신' | `version.py` 문자열만 바꾸면 pip 는 dist-info 버전을 본다 | 실제 옛 버전 설치 `pip install yt-dlp==…` 로 리허설 | 2026-11-02 |
| T21 | 배포본에 옛 yt-dlp 가 실림 | 릴리스 전 `pip install -r requirements.txt` 가 venv yt-dlp 를 핀(D002)으로 내림 | 올릴 패키지만 지정해 설치, 빌드 전 `pip show yt-dlp` 확인. D104 이후 핀이 릴리스 때 최신판이라 크게 내려가진 않지만, 릴리스 사이에 venv 가 더 새로우면 여전히 내린다 | 3391c06 |
| T22 | yt-dlp PostProcessor 하위 클래스로 바꾸자 hook 이름 비교·`postprocessor_args` 가 안 맞음, started/finished 가 두 번 | `pp_key()` 가 클래스 이름에서 만들어지고 "FFmpeg" 접두사·"PP" 가 빠짐(`FFmpegMetadataPP` → `Metadata`). hook 이름을 문자열로 비교하는 테스트는 실제 클래스의 `pp_key()` 로 쓴다 / `PostProcessorMetaClass` 가 하위 클래스 `run` 을 다시 감쌈 | `pp_key` 를 부모 값으로 고정, `run` 은 오버라이드하지 않음 | 389a1b4 |
| T23 | 목록에 보인 화질이 다운로드 때 "Requested format is not available" | `js_runtimes` 를 빼면 자동 탐지가 아니라 Deno 만 켜진다. Node 만 있는 PC 는 JS 챌린지를 못 풀어 일부 포맷을 잃고, 옵션이 있는 정보 추출과 목록이 달라진다 | 세 경로가 `JS_CHALLENGE_OPTS` 를 공유, 포맷 개수는 응답마다 달라지므로 해당 포맷 유무로 확인 | D055 |
| T24 | 저장 폴더의 같은 이름 파일이 삭제되거나 태그가 바뀌고, 요청과 다른 화질인데 완료 처리 | 기본 `overwrites` 에서 yt-dlp 는 같은 이름 파일을 받은 것으로 보고 후처리한다. MP3 변환은 그 파일을 원본으로 쓰고 지운다 | 저장 폴더를 yt-dlp 에 넘기지 않고 항목별 임시 폴더에서 작업 | D056 |
| T25 | 취소·앱 종료 뒤 항목은 취소됨인데 `.avd_*` 와 `.part` 가 남음 (HLS 등 조각 포맷만, 예: YouTube 312) | 조각 다운로더가 취소 예외 때 `dest_stream` 을 닫지 않고 참조 순환에 남겨 GC 전까지 이 프로세스가 파일을 잠금. `rmtree(ignore_errors=True)` 는 조용히 실패 | 지우기 전에 `gc.collect()`. 취소 시험은 조각 포맷으로도 한다 | D056 |
| T26 | 화질 선택 창에서 Enter 를 누르면 다운로드 대신 취소되고 항목이 사라짐. 환경설정 입력창의 Enter 는 폴더 선택 창을 엶 | 기본 버튼을 정하지 않으면 QDialog 가 첫 autoDefault 버튼(먼저 추가한 "취소"·"찾아보기")을 기본으로 삼는다 | 입력 다이얼로그는 주 동작 버튼에 `setDefault(True)`. 삭제 확인처럼 위험한 창은 안전한 버튼을 기본으로 둔다 | D060, 50f6702 |
| T27 | QMessageBox 의 안내가 좁게 줄바꿈돼 읽기 어렵고, "자세히 보기"를 한 번 더 눌러야 원문이 보임 | QMessageBox 는 폭을 직접 정할 수 없고 문구 길이에 맞춰 잡는다 | 긴 안내·오류 원문은 폭을 고정한 전용 QDialog 로 띄운다 (`ui/error_detail_dialog.py`) | c4e22b9 |
| T28 | Vimeo 링크가 "로그인 필요" 또는 401 | `vimeo.com/ID` 는 추출기의 비로그인 클라이언트가 없어 위장해도 로그인 필요. 임베드 주소도 위장(curl_cffi)이 없으면 401. 특정 영상이 나중에 임베드 401 이 되기도 한다(1084537, 2026-11-11) | 임베드 주소로 바꿔 넣고 curl_cffi 를 런타임 의존성으로 둔다. 영상 하나가 401 이면 다른 공개 영상으로 위장 동작부터 가린다 | D067, D068, Q076 |
| T29 | curl_cffi 를 깔았는데 `--list-impersonate-targets` 가 모두 unavailable | `pip install -r requirements.txt` 가 venv 의 yt-dlp 를 일부러 낮은 핀(2026.3.17)으로 내리고, 그 버전은 curl_cffi `<0.15` 만 받는다 | 앱을 한 번 기동해 yt-dlp 를 최신화하거나 `pip install yt-dlp==<최신>`. 빌드 전 venv yt-dlp 버전을 확인 (D002). D104 이후 핀이 릴리스 때 최신판이라 크게 내려가진 않지만, 릴리스 사이에 venv 가 더 새로우면 여전히 내린다 | D071 |
| T30 | Vimeo 항목이 정보·화질 창까지 되고 다운로드만 "다운로드하지 못했습니다" (자세히: This format is DRM protected) | 영상마다 Vimeo 가 DRM 형식(HLS 목록 주소에 `/playlist/drm/cbcs`)만 줄 수 있다. 추출 단계의 `has_drm` 은 False 로 나오고 목록을 받을 때 판정된다 (76979871, 2026-11-11) | 받지 않는 것이 맞다(D012·D070). 표본은 DRM 이 아닌 영상(22439234)으로 고른다 | 계획 작업 5 |
| T31 | YouTube 를 m4a 로 받으면 "Unable to embed using ffprobe & ffmpeg; Conversion failed!" | 챕터가 있는 영상은 `FFmpegMetadata` 가 m4a 에 챕터 텍스트 트랙(`bin_data`)을 만들고, ffmpeg 의 m4a(ipod) 출력이 그 트랙을 복사하지 못한다(`Tag text incompatible`). mp4 는 된다. mutagen 이 있으면 yt-dlp 가 그쪽으로 임베드해 안 생기지만 AVD 는 mutagen 을 넣지 않는다 (jNQXAC9IVRw, 2026-11-11) | `core/downloader.py` 가 m4a 일 때 `add_chapters=False` | 스물세 번째 계획 작업 7 |
| T32 | cookies.txt 를 지정해 받고 나면 사용자 파일 내용·수정 시각이 바뀜. 없는 경로를 지정하면 그 자리에 파일이 새로 생김 | yt-dlp 는 `close()` 때 `save_cookies()` 로 `cookiefile` 에 쿠키를 다시 쓴다. 파일이 없으면 읽기를 조용히 건너뛰고 닫을 때 만든다 | 세 경로 모두 `open_ydl` 로 연다: 없는 파일은 앞에서 실패, 쿠키를 미리 불러온 뒤 `params["cookiefile"]=None`. 불러오기 실패 때 `close()` 를 부르지 않는다 | D079 |
| T33 | 쿠키를 못 읽었는데 항목에 일반 문구 "다운로드하지 못했습니다" | yt-dlp 의 `cookiejar` 는 원인 문구(`could not find … cookies database`, DPAPI 등)만 담은 `DownloadError` 를 던진다. `failed to load cookies` 는 그 안의 `CookieLoadError` 에만 있다 | `open_ydl` 이 불러오기 예외를 `CookieLoadError("failed to load cookies: …")` 로 감싼다. 오류 판별 테스트는 yt-dlp 가 실제로 던지는 예외로 쓴다 | 스물일곱 번째 계획 작업 4 |
| T34 | 전체 테스트가 가끔 `test_concurrent_moves_do_not_overwrite` 에서 PermissionError(WinError 5) | Windows 는 한 스레드가 자리표시 파일 위로 `os.replace` 하는 동안 다른 스레드가 같은 이름을 `open(..., "x")` 하면 replace 를 거부한다 (2,400회 중 4회 재현, 2026-11-18) | `move_unique` 를 모듈 잠금으로 직렬화. 다른 프로세스와는 여전히 "x" 선점만 막는다 | 2026-11-18 fix |
| T35 | pytest 가 "337 passed" 를 찍고도 종료 코드가 0 이 아님(bash 127, pwsh -1073740791 = 0xC0000409). 파일마다 몇 번에 한 번 | 테스트가 지역 변수로 만든 Qt 위젯이 프로세스 종료 때 QApplication 보다 늦게 파괴된다. 터미널 출력만 보면 통과로 보여 몰랐고, 턴 끝 검사 훅(종료 코드로 판정)이 처음 잡았다 (2026-11-20) | `tests/conftest.py > pytest_unconfigure` 가 남은 최상위 위젯을 닫고 `deleteLater` → `processEvents` → `gc.collect`. `QCoreApplication.shutdown()` 은 오히려 segfault | 2026-11-20 upgrade |
| T36 | 환경설정에서 "적용" 을 누르면 창이 제목 표시줄만 남고 납작해짐(680×40) | 이미 떠 있는 창에 새로 붙인 자식 위젯은 `show()` 하기 전까지 숨은 상태라 레이아웃 `sizeHint` 에서 빠진다. 다시 그리기(`_rebuild`) 뒤 그 값으로 `setFixedSize` 를 했다. 오프스크린 테스트는 위젯 존재만 보고 크기를 안 봐서 놓쳤다 (2026-11-23 실기) | 다시 만든 뒤 직접 자식을 `show()` 하고 크기를 잰다. 테스트는 다시 그린 뒤 창 크기가 같은지 본다 | D091 |
| T37 | 환경설정에서 라이트로 "적용" 했다가 다크로 "적용" 하면 환경설정 창 제목 표시줄만 흰색으로 남음 | `QStyleHints.setColorScheme` 이 바뀔 때 Qt 는 메인 창의 DWM 다크 제목 표시줄은 되돌리지만, 열려 있는 모달 대화 상자는 라이트→다크에서 되돌리지 못한다(DwmGetWindowAttribute 20 이 0 으로 남음, 2026-11-23 실제 창으로 확인). 오프스크린 테스트로는 보이지 않는다 | 환경설정이 테마 때문에 다시 그릴 때 `DwmSetWindowAttribute(hwnd, 20, 1/0)` 로 직접 맞춘다(`_sync_title_bar`). Windows 테스트가 실제 창의 값을 읽는다. 테마 템플릿(designarche)에도 같은 문제가 있을 수 있음 | D091 |
| T38 | 전체 테스트가 중간(예: 환경설정 언어 테스트)에서 끝나지 않고 멈춤. 따로 돌리면 통과 | 테스트가 만든 주 창이 실제 네트워크로 yt-dlp 새 버전을 확인하고, 결과가 오면 모달 "업데이트할까요?" 창을 띄워 기다린다. 핀이 일부러 낮아(D002) 늘 새 버전이 있고, 응답 시간에 따라 어느 테스트에서 걸릴지 달라진다 | `tests/conftest.py` 가 모든 테스트에서 `MainWindow._check_ytdlp_update` 를 막는다. 멈추면 `-o faulthandler_timeout=60` 으로 스택을 본다 | 0b23dac |
| T39 | 창을 만드는 테스트·스크립트가 `KeyError: 'base'` (자식 프로세스로 도는 테스트 포함) | Arche 테마(2.0~)는 `apply_theme` 전에는 색이 없다(1.4.3 은 다크 기본값이 있었음) | 창을 만들기 전에 `apply_theme` — 테스트는 `tests/conftest.py` 의 세션 장치, 자식 프로세스·도구 스크립트는 직접 부른다 | cc6b7c4, D094 |
| T40 | README 스크린샷의 "다크" 그림이 밝게 나옴 | 오프스크린 플랫폼에는 색 모드가 없어 Arche 가 OS 팔레트를 다크로 바꾸지 못한다 | `tools/make_screenshots.py` 는 Windows 화면 플랫폼에서 돈다(창이 잠깐 뜸, 강조색은 그 PC 의 것). 그림을 열어 다크인지 본다 | 8c249cb, D094 |
| T41 | 화질 선택 창의 해상도 행이 "최고 화질" 행과 같은 높이인데 코덱이 다름, AAC 로 적었는데 Opus 를 받음 | yt-dlp `formats` 는 나쁜 것→좋은 것 순이라 같은 높이 중 첫 항목은 가장 나쁜 것이다. `bestaudio` 는 비트레이트보다 코덱(Opus)을 먼저 본다 | 형식을 직접 골라 적지 말고 받을 때와 같은 포맷 문자열을 `InfoFetcher._predict`(yt-dlp 선택기)에 넣어 계산한다. 같은 높이는 목록 뒤의 것을 쓴다 | 68a8827, e0fe7e6, D096 |
| T42 | 도움말 단축키 테스트가 따로 돌리면 통과하고 전체 실행에서만 실패(`_helps` 비어 있음) | 앞 테스트(`test_playlist_enter_adds_and_keeps_unchecked_rows`)가 `PlaylistSelectDialog` 를 연 채 끝나, `_on_help` 의 `QApplication.activeModalWidget()` 가드가 뒤 테스트에서도 계속 막음 | 창을 여는 테스트는 끝에 `dlg.close()`. 진단: 테스트마다 `activeModalWidget()` 을 기록하는 pytest 플러그인(같은 방식으로 `test_preferences_layout.py` 3개도 남김 발견, PROGRESS 다음 할 일 1) | 4b7e748 |
| T43 | 러시아어에서 창을 가장 좁히면 도구 모음 버튼 글자가 잘림("Добавить ссылки"·"Очистить список") | `setMinimumSize(800, 600)` 처럼 최소 크기를 직접 주면 레이아웃의 최소 크기(`minimumSizeHint`)를 덮어, 도구 모음이 841px 필요한 언어에서도 창이 800px 까지 줄고 버튼이 눌린다. 최소 폭을 스타일 적용 전에 재면 QSS 의 padding·글자 크기가 빠져 작게 나온다(814px) | 문구를 정한 뒤 `setMinimumWidth(max(800, 도구 모음.minimumSizeHint().width()))`, `_apply_style` 을 `_retranslate` 앞에. 테스트 `test_toolbar_fits_at_minimum_width_in_every_language` | 74fa151 |
| T44 | macOS 에서 F1 을 눌러도(fn+F1 도) 도움말 창이 안 열림. 같은 VM 의 GainDB 는 열림 | macOS 는 메뉴 막대가 키를 먼저 받는다. 창에 붙인 `QShortcut(F1)` 은 Mac 실기에서 반응하지 않았고, 메뉴 항목(`QAction.setShortcut`)에 붙인 키는 눌렸다. 같은 키를 창과 메뉴 둘 다에 두면 모호해져 둘 다 안 눌린다 | macOS 는 도움말 메뉴 항목에 `setShortcut(F1)`, 창 `QShortcut` 은 Windows 만. 메뉴 옆에 F1 이 보인다. 단축키는 OS 마다 실기로 확인(Metarche help.md §5) | e53596c |
| T45 | 폭을 재는 테스트에서 첫 언어만 버튼이 2px 좁게 나옴(`width 91 < sizeHint 93`) | 창을 만든 뒤 `apply_language` 가 앱 글꼴을 바꾸면(이름 "맑은 고딕"→"Malgun Gothic") `sizeHint` 는 새 글꼴로 바뀌지만 레이아웃이 다시 돌지 않는다. 수정 전 코드에서도 같음. 앱은 창을 만들기 전에 글꼴을 정해 생기지 않는다 | 위젯 폭을 재는 테스트는 언어마다 `apply_language` 뒤 창을 새로 만든다 | 74fa151 |

## R§5 환경·도구
- Windows 11, PowerShell 7 (`pwsh`), VS Code (Ruff 저장 시 fixAll, `.vscode/settings.json`)
- Python: 이 PC 에는 3.15.1 하나 (`py -0p`, Python install manager). venv 는 `py -3.15 -m venv venv`
- `.gitignore` 는 이미 추적 중인 파일에 무효 → `git rm --cached <path>`
- `git diff` 가 `:` 에서 멈추면 페이저 — `git --no-pager diff`
- 동시 다운로드는 단일 프로세스 yt-dlp 특성상 1~3개가 안정 (기본 2)
- 영구 오류 시험용 YouTube 주소 (VERIFY 2-D): 없는 영상 `zzzzzzzzzzz`, 비공개 `yZIXLfi8CZQ`, 멤버십 전용 `BeuiNvD3mzg`, 업로더 삭제 `SCDYe0WwHJU` (`watch?v=` 뒤에 붙인다)

## R§6 UI·작업 원칙 (D019)
- 같은 낱말이 두 대상을 가리키면 대상부터 확정한다 ("썸네일" — D004)
- 진단 코드(print·임시 파일)는 가설 검증 후 즉시 제거, 커밋에 섞지 않는다
- 가설은 한 번에 하나씩 검증한다
- 확인 다이얼로그는 질문 하나 + 부가 옵션(체크박스). 두 결정을 Yes/No 하나로 묶지 않는다
- 버튼 라벨은 실제 동작대로 쓴다 ("전체 취소"가 진행 중만 취소하던 사례)
