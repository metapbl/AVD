# ui/main_window.py
# 메인 윈도우 - 앱의 핵심 화면

import subprocess
import sys
from itertools import pairwise
from pathlib import Path

from PySide6.QtCore import (
    QByteArray,
    QCoreApplication,
    QEvent,
    QLocale,
    Qt,
    QTimer,
)
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from controllers.download_manager import DownloadManager
from controllers.playlist_flow import PlaylistFlow
from core.downloader import cookie_opts
from core.info_fetcher import FormatInfo, VideoInfo
from models.download_item import DownloadItem, DownloadStatus
from ui import about_dialog, theme
from ui.add_link_dialog import AddLinkDialog, extract_urls
from ui.confirm_remove_dialog import ConfirmRemoveDialog
from ui.download_item_widget import DownloadItemWidget
from ui.error_detail_dialog import ErrorDetailDialog
from ui.format_select_dialog import FormatSelectDialog
from ui.help_dialog import HelpDialog
from ui.preferences_dialog import PreferencesDialog
from ui.update_progress_dialog import UpdateProgressDialog
from utils.config_manager import ConfigManager
from utils.file_utils import open_file, open_folder
from utils.i18n import apply_language, resolve_language
from utils.updater import APP_VERSION, restart_command
from workers.info_worker import InfoWorker
from workers.thumbnail_worker import ThumbnailWorker
from workers.update_check_worker import UpdateCheckWorker
from workers.update_worker import UpdateWorker

translate = QCoreApplication.translate


# ── 플레이리스트 URL 판정 ────────────────────────────
# yt-dlp 풀 추출을 돌리기 전에 URL 문자열만으로 플레이리스트 여부를 가른다.
def _is_playlist_url(url: str) -> bool:
    if not url:
        return False
    low = url.lower()
    return ("list=" in low) or ("/playlist" in low)


def _urls_from_mime(mime) -> list[str]:
    """끌어다 놓은 데이터의 링크. 브라우저는 주소와 글자를 함께 주므로 주소를 먼저 본다."""
    if mime.hasUrls():
        return extract_urls(" ".join(url.toString() for url in mime.urls()))
    return extract_urls(mime.text())


def _summary_text(items: dict) -> str:
    """상태 표시줄의 목록 요약. 0개인 묶음은 뺀다."""
    # "목록 요약" 구분: 같은 원문 "취소" 가 배너의 취소 버튼에도 있어 번역이 섞이지 않게 한다
    names = {
        None: translate("MainWindow", "진행", "목록 요약"),
        DownloadStatus.WAITING: translate("MainWindow", "대기", "목록 요약"),
        DownloadStatus.DONE: translate("MainWindow", "완료", "목록 요약"),
        DownloadStatus.ERROR: translate("MainWindow", "오류", "목록 요약"),
        DownloadStatus.CANCELLED: translate("MainWindow", "취소", "목록 요약"),
    }
    counts = dict.fromkeys(names, 0)
    for item in items.values():
        counts[item.status if item.status in names else None] += 1
    return " · ".join(f"{names[key]} {n}" for key, n in counts.items() if n)


# ── 오류 메시지 → 사용자 친화 안내 ───────────────────
# yt-dlp 원문 오류(영어)는 사용자가 원인·대처를 알기 어렵다. 대표적인
# 케이스를 인식해 한국어 제목·설명으로 바꿔 준다. 인식 안 되면 일반 안내.
def _friendly_error(msg: str) -> tuple[str, str]:
    """
    (제목, 설명) 튜플 반환. 설명은 원인 + 대처법.
    """
    low = (msg or "").lower()

    # 쿠키 읽기 실패 — open_ydl 이 원인(Firefox 프로필 없음·DB 잠김·파일 없음)과 상관없이 이 문구로 감싼다
    if "failed to load cookies" in low:
        return (
            translate("MainWindow", "로그인 쿠키를 읽지 못했습니다"),
            (
                translate("MainWindow", "환경설정에서 고른 Firefox 나 cookies.txt 에서 쿠키를 읽지 못했습니다.\n\n대처 방법:\n"
                "  • Firefox: 설치돼 있고 YouTube 등에 로그인했는지 확인하고, "
                "Firefox 를 닫은 뒤 다시 시도하세요.\n"
                "  • cookies.txt: 파일이 그 자리에 있는지 확인하고, "
                "브라우저 확장으로 다시 내보내 지정하세요.")
            ),
        )

    # 연령 제한 — YouTube 원문 "Sign in to confirm your age" 가 아래 봇 감지에 먼저 걸리지 않게 앞에 둔다
    if "confirm your age" in low or ("age" in low and "restrict" in low):
        return (
            translate("MainWindow", "연령 제한 영상입니다"),
            (
                translate("MainWindow", "연령 제한이 걸린 영상이라 로그인이 필요합니다. "
                "환경설정의 로그인 쿠키를 켜고 다시 시도하세요.")
            ),
        )

    # YouTube 봇 감지 / 로그인 요구 — 가장 흔한 대량 실패 원인.
    if "sign in to confirm" in low or "not a bot" in low or "confirm you" in low:
        return (
            translate("MainWindow", "YouTube 봇 감지에 걸렸습니다"),
            (
                translate("MainWindow", "짧은 시간에 많은 영상을 받으면 YouTube 가 자동 접근(봇)으로 의심해 "
                "일시 차단합니다.\n\n대처 방법:\n"
                "  • 몇 분~몇 시간 뒤 다시 시도하세요 (차단은 시간이 지나면 풀립니다).\n"
                "  • 한 번에 받는 영상 수를 줄이고, 동시 다운로드 수도 낮춰 보세요.\n"
                "  • 계속된다면 환경설정의 로그인 쿠키를 켜 보세요.")
            ),
        )
    if "private video" in low:
        return (
            translate("MainWindow", "비공개 영상입니다"),
            (
                translate("MainWindow", "이 영상은 비공개로 설정되어 있습니다. 볼 권한이 있는 계정이라면 "
                "환경설정의 로그인 쿠키를 켜고 다시 시도하세요.")
            ),
        )
    if "members-only" in low or "join this channel" in low:
        return (
            translate("MainWindow", "멤버십 전용 영상입니다"),
            translate("MainWindow", "채널 멤버십 가입자만 볼 수 있는 영상이라 다운로드할 수 없습니다."),
        )
    if "video unavailable" in low or "has been removed" in low or "was deleted" in low:
        return (
            translate("MainWindow", "영상을 찾을 수 없습니다"),
            translate("MainWindow", "삭제되었거나 더 이상 제공되지 않는 영상입니다."),
        )
    if "not available in your country" in low or "blocked it in your country" in low:
        return (
            translate("MainWindow", "지역 차단된 영상입니다"),
            translate("MainWindow", "현재 지역에서는 이 영상을 볼 수 없습니다."),
        )
    if (
        "looks truncated" in low
        or "incomplete youtube id" in low
        or "unsupported url" in low
        or "not a valid url" in low
    ):
        return (
            translate("MainWindow", "주소를 확인해 주세요"),
            translate("MainWindow", "주소 일부가 잘렸거나 지원하지 않는 사이트일 수 있습니다. 전체 주소를 다시 복사해 붙여넣어 보세요."),
        )
    return (
        translate("MainWindow", "다운로드하지 못했습니다"),
        translate("MainWindow", "일시적인 문제일 수 있습니다. 재시도 버튼으로 다시 시도해 보세요."),
    )


def _is_bot_block_error(msg: str) -> bool:
    """봇 감지/로그인 요구 오류인지 — 안내 쿨다운 판정용."""
    low = (msg or "").lower()
    return "sign in to confirm" in low or "not a bot" in low or "confirm you" in low


def _warn_if_missing(parent, path: str) -> bool:
    """받은 파일이 없으면 알리고 True 를 돌려준다."""
    if Path(path).exists():
        return False
    QMessageBox.warning(
        parent,
        translate("MainWindow", "파일을 찾을 수 없음"),
        translate("MainWindow", "파일이 옮겨졌거나 삭제되었을 수 있습니다.\n\n{0}").format(path),
    )
    return True


def register_macos_help_menu(title: str) -> bool:
    """메뉴 막대에서 title 메뉴를 찾아 macOS 에 도움말 메뉴로 알린다 (D103). 찾으면 True.

    알리지 않으면 시스템 단축키 ⇧⌘/ (도움말 메뉴 보기)가 이 메뉴를 펼치지 못한다.
    Qt 에는 이 기능이 없어 Objective-C 런타임을 직접 부른다 (GainDB ce2fd5d 와 같은 방법). macOS 전용.
    """
    import ctypes
    from ctypes import c_char_p, c_long, c_void_p

    objc = ctypes.CDLL("/usr/lib/libobjc.dylib")
    objc.objc_getClass.restype = c_void_p
    objc.objc_getClass.argtypes = [c_char_p]
    objc.sel_registerName.restype = c_void_p
    objc.sel_registerName.argtypes = [c_char_p]

    def send(obj, selector, *args, restype=c_void_p, argtypes=()):
        call = ctypes.CFUNCTYPE(restype, c_void_p, c_void_p, *argtypes)(("objc_msgSend", objc))
        return call(obj, objc.sel_registerName(selector), *args)

    app = send(objc.objc_getClass(b"NSApplication"), b"sharedApplication")
    bar = send(app, b"mainMenu")
    for i in range(send(bar, b"numberOfItems", restype=c_long)):
        menu = send(send(bar, b"itemAtIndex:", i, argtypes=(c_long,)), b"submenu")
        name = send(send(menu, b"title"), b"UTF8String", restype=c_char_p)
        if name is not None and name.decode("utf-8") == title:
            send(app, b"setHelpMenu:", menu, restype=None, argtypes=(c_void_p,))
            return True
    return False


class MainWindow(QMainWindow):
    """AV Downloader 메인 윈도우"""

    # 썸네일(UI 미리보기) 동시 다운로드 한도. 다운로드 max_concurrent 와
    # 독립된 고정값 — 근거는 __init__ 의 ThumbnailWorker 게이트 주석 참조.
    THUMB_CONCURRENCY = 4
    # 썸네일 실패 시 지연 재시도까지의 대기 (ms). 즉시 재시도하면 폭주
    # 상황이 그대로라 의미가 없어, 잠깐 숨을 돌린 뒤 한 번만 다시 시도한다.
    THUMB_RETRY_DELAY_MS = 1500
    # 썸네일 최대 재시도 횟수 (최초 시도 제외).
    THUMB_MAX_RETRY = 1

    def __init__(self):
        super().__init__()
        self.config         = ConfigManager()
        self.items          : dict[str, DownloadItem]       = {}
        self.widgets        : dict[str, DownloadItemWidget] = {}
        self.info_workers   : dict[str, InfoWorker]         = {}
        self._thumb_workers : dict[str, ThumbnailWorker]    = {}

        # ── InfoWorker 동시성 게이트 ──
        # 단일 항목 경로와 플레이리스트 경로를 같은 게이트로 통일.
        # max_concurrent 를 한도로 정보 추출을 흘려보낸다.
        self._info_pending : list[str] = []
        self._info_running : set[str]  = set()
        # 사용자가 취소한 InfoWorker. run() 이 끝날 때까지 붙잡아 GC 크래시를 막는다.
        self._info_cancelled : set[InfoWorker] = set()

        # ── ThumbnailWorker 동시성 게이트 ──
        # 플레이리스트 일괄 추가 시 InfoWorker 가 (max_concurrent 개씩)
        # 완료될 때마다 썸네일 워커를 즉시 던지면 짧은 시간에 수십 개의
        # HTTP GET 이 몰려 일부가 TIMEOUT_SEC 안에 응답을 못 받고 실패한다
        # (UI 미리보기 누락). 다운로드와 무관한 순수 I/O 대기이므로 전용
        # 고정 한도로 흐름을 제어한다. 다운로드 max_concurrent 와 공유하지
        # 않는다 (썸네일은 CPU·디스크 부담이 없어 더 여유롭게 잡아도 안전).
        self._thumb_pending : list[str]      = []
        self._thumb_running : set[str]       = set()
        # item_id → 재시도 횟수. 실패 시 1 회에 한해 지연 후 재큐잉한다.
        self._thumb_retry   : dict[str, int] = {}

        # ── 플레이리스트 사전결정 항목 ──
        # item_id → (format_id, ext). 정보 추출 완료 시 화질 다이얼로그를
        # 건너뛰고 곧장 큐로 보내는 항목들.
        self._predetermined : dict[str, tuple[str, str]] = {}
        # 정보 가져오기에 실패한 플레이리스트 항목의 사양 — 재시도 때 되살린다 (D061).
        self._failed_specs  : dict[str, tuple[str, str]] = {}

        # 정보 추출이 끝나 화질 선택을 기다리는 항목. 창은 하나씩 띄운다 (D063).
        self._format_pending    : list[tuple[str, VideoInfo]] = []
        self._format_dialog_open: bool = False

        # 버전 확인 워커. 창을 닫을 때 끝나기를 기다린다 (D062).
        self._update_check_worker: UpdateCheckWorker | None = None

        # 다운로드 워커 오케스트레이션은 매니저로 위임.
        self.download_manager = DownloadManager(
            config  = self.config,
            items   = self.items,
            widgets = self.widgets,
            parent  = self,
        )
        self.download_manager.item_done.connect(self._on_download_done)
        self.download_manager.item_error.connect(self._on_download_error)
        self.download_manager.item_cancelled.connect(self._on_download_cancelled)

        # ── 플레이리스트 플로우 (단일 인스턴스) ──
        self.playlist_flow = PlaylistFlow(self)
        self.playlist_flow.entry_ready.connect(self._on_playlist_entry)
        self.playlist_flow.status.connect(self._on_playlist_status)
        self.playlist_flow.finished.connect(self._on_playlist_finished)
        self.playlist_flow.probe_finished.connect(lambda: self.playlist_banner.setVisible(False))

        self.setWindowTitle(f"AV Downloader {APP_VERSION}")
        self.setMinimumSize(800, 600)
        # 지난번 창 크기·위치 (모니터가 바뀌어 화면 밖이면 Qt 가 안으로 옮긴다)
        geometry = self.config.get("window_geometry", "")
        if geometry:
            self.restoreGeometry(QByteArray.fromBase64(geometry.encode("ascii")))
        self.setAcceptDrops(True)
        QShortcut(QKeySequence(QKeySequence.StandardKey.Paste), self, self._on_paste_links)
        self._help: HelpDialog | None = None
        # 도움말은 F1 (모든 OS, D103). macOS 만 메뉴 막대에 도움말 메뉴 — 시스템 ⇧⌘/ 가 이 메뉴를 연다.
        # macOS 에서 F1 은 메뉴 항목의 단축키여야 눌린다 (Mac 실기). 같은 키를 창에도 두면 둘 다 안 눌린다
        self.menu_help = None
        if sys.platform == "darwin":
            self.menu_help = self.menuBar().addMenu("")
            self.act_help = self.menu_help.addAction("", self._on_help)
            self.act_help.setShortcut(QKeySequence(Qt.Key.Key_F1))
            self.act_help.setMenuRole(QAction.MenuRole.NoRole)  # 이름에 따라 앱 메뉴로 옮겨지지 않게
        else:
            QShortcut(QKeySequence(Qt.Key.Key_F1), self, self._on_help)
        self._build_ui()
        self._apply_style()  # 문구보다 먼저 — _retranslate 가 스타일이 걸린 버튼 폭으로 최소 폭을 잰다
        self._retranslate()
        theme.notifier.changed.connect(self._on_theme_changed)

        if self.config.get("auto_update_ytdlp", True):
            self._check_ytdlp_update()

    # ── UI 구성 ──────────────────────────────────────

    def _build_ui(self):
        """전체 UI 구성"""
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_toolbar())
        root.addWidget(self._build_playlist_banner())
        root.addWidget(self._build_list_area(), stretch=1)

        self.status_bar = QStatusBar()
        self.status_bar.setObjectName("mainStatusBar")
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(translate("MainWindow", "준비"))

        self.lbl_summary = QLabel("")
        self.lbl_summary.setObjectName("statusInfo")
        self.status_bar.addPermanentWidget(self.lbl_summary)
        self.lbl_save_path = QLabel("")
        self.lbl_save_path.setObjectName("statusInfo")
        self.status_bar.addPermanentWidget(self.lbl_save_path)
        self._refresh_save_path()

    def _build_playlist_banner(self) -> QWidget:
        """플레이리스트 확인 중 표시. 몇 초씩 걸려 상태 표시줄 글자만으로는 멈춘 것처럼 보인다."""
        self.playlist_banner = QWidget()
        self.playlist_banner.setObjectName("playlistBanner")
        layout = QHBoxLayout(self.playlist_banner)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(12)

        self.lbl_banner = QLabel()
        self.lbl_banner.setObjectName("playlistBannerLabel")
        layout.addWidget(self.lbl_banner)

        bar = QProgressBar()
        bar.setObjectName("playlistBannerBar")
        bar.setRange(0, 0)  # 끝을 모르는 작업
        bar.setFixedHeight(6)
        bar.setTextVisible(False)
        layout.addWidget(bar, stretch=1)

        self.btn_banner_cancel = QPushButton()
        self.btn_banner_cancel.setMinimumWidth(60)  # 긴 번역문이면 늘어난다 (F17)
        self.btn_banner_cancel.setFixedHeight(26)
        self.btn_banner_cancel.clicked.connect(self._on_playlist_cancel)
        layout.addWidget(self.btn_banner_cancel)

        self.playlist_banner.setVisible(False)
        return self.playlist_banner

    def _build_toolbar(self) -> QWidget:
        """상단 툴바 구성"""
        toolbar = QWidget()
        toolbar.setObjectName("toolbar")
        toolbar.setFixedHeight(56)
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(8)

        lbl_title = QLabel("AV Downloader")
        lbl_title.setObjectName("appTitle")
        layout.addWidget(lbl_title)
        layout.addStretch()

        self.btn_add = QPushButton()
        self.btn_add.setObjectName("btnAdd")
        self.btn_add.setProperty("role", "primary")
        self.btn_add.setFixedHeight(36)
        self.btn_add.clicked.connect(self._on_add_link)
        layout.addWidget(self.btn_add)

        self.btn_clear_done = QPushButton()
        self.btn_clear_done.setObjectName("btnClearDone")
        self.btn_clear_done.setFixedHeight(36)
        self.btn_clear_done.clicked.connect(self._on_clear_done)
        layout.addWidget(self.btn_clear_done)

        self.btn_clear_list = QPushButton()
        self.btn_clear_list.setObjectName("btnClearList")
        self.btn_clear_list.setFixedHeight(36)
        self.btn_clear_list.clicked.connect(self._on_clear_list)
        layout.addWidget(self.btn_clear_list)

        self.btn_prefs = QPushButton()
        self.btn_prefs.setObjectName("btnPrefs")
        self.btn_prefs.setFixedHeight(36)
        self.btn_prefs.clicked.connect(self._on_preferences)
        layout.addWidget(self.btn_prefs)

        self.btn_help = QPushButton()
        self.btn_help.setObjectName("btnHelp")
        self.btn_help.setFixedHeight(36)
        self.btn_help.clicked.connect(self._on_help)
        layout.addWidget(self.btn_help)

        self.btn_about = QPushButton()
        self.btn_about.setObjectName("btnAbout")
        self.btn_about.setFixedHeight(36)
        self.btn_about.clicked.connect(self._on_about)
        layout.addWidget(self.btn_about)

        return toolbar

    def _build_list_area(self) -> QScrollArea:
        """다운로드 목록 스크롤 영역 구성"""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("listScroll")
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        container = QWidget()
        self.list_layout = QVBoxLayout(container)
        self.list_layout.setContentsMargins(12, 12, 12, 12)
        self.list_layout.setSpacing(8)
        self.list_layout.addStretch()

        self.lbl_empty = QLabel()
        self.lbl_empty.setObjectName("emptyLabel")
        self.lbl_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.list_layout.insertWidget(0, self.lbl_empty)

        scroll.setWidget(container)
        return scroll

    # ── 항목 라이프사이클 ────────────────────────────

    def _on_add_link(self):
        """링크 추가 버튼 클릭"""
        dialog = AddLinkDialog(self)
        dialog.link_submitted.connect(self._on_link_submitted)
        dialog.exec()

    def _on_paste_links(self):
        """Ctrl+V — 클립보드의 링크를 바로 추가한다."""
        urls = extract_urls(QApplication.clipboard().text())
        if not urls:
            self.status_bar.showMessage(translate("MainWindow", "클립보드에 링크가 없습니다."))
            return
        for url in urls:
            self._on_link_submitted(url)

    def dragEnterEvent(self, event):
        """링크를 끌어 왔을 때만 받는다."""
        if _urls_from_mime(event.mimeData()):
            event.acceptProposedAction()

    def dropEvent(self, event):
        """창에 놓은 링크를 추가한다."""
        for url in _urls_from_mime(event.mimeData()):
            self._on_link_submitted(url)
        event.acceptProposedAction()

    def _on_link_submitted(self, url: str):
        """
        URL 입력 완료.

        플레이리스트 URL 이면 PlaylistFlow 에 위임. 단일 영상 URL 이면
        항목·위젯을 만들고 InfoWorker 게이트에 태운다.
        """
        if _is_playlist_url(url):
            if self.playlist_flow.is_busy:
                self.status_bar.showMessage(
                    translate("MainWindow", "이미 플레이리스트를 처리 중입니다. 잠시 후 다시 시도해 주세요.")
                )
                return
            self.playlist_flow.start(url, cookies=cookie_opts(self.config))
            self.playlist_banner.setVisible(True)
            return

        # 단일 영상 — 맨 위에 추가(기존 동작).
        self._spawn_item(url, predetermined=None, append=False)

    def _spawn_item(
        self,
        url: str,
        predetermined: tuple[str, str] | None,
        append: bool = False,
    ):
        """
        URL 하나에 대해 DownloadItem·위젯을 만들고 InfoWorker 게이트에 태운다.

        predetermined 가 None 이면 정보 추출 후 화질 다이얼로그를 띄우는 기존
        경로. (format_id, ext) 면 플레이리스트 출신으로 다이얼로그를 건너뛴다.

        append: False 면 맨 위(insertWidget 0), True 면 맨 아래(스트레치 앞).
        items dict 삽입 순서(= 다운로드 큐 순서)는 양쪽 모두 호출 순서를
        따르므로, append 는 화면 표시 위치에만 영향을 준다.
        """
        item = DownloadItem(url=url)
        self.items[item.item_id] = item

        widget = DownloadItemWidget(item, self)
        widget.cancel_requested.connect(self._on_cancel)
        widget.retry_requested.connect(self._on_retry)
        widget.open_requested.connect(self._on_open_folder)
        widget.play_requested.connect(self._on_play_file)
        widget.remove_requested.connect(self._on_remove)
        widget.detail_requested.connect(self._on_error_detail)
        widget.status_changed.connect(self._refresh_summary)
        self.widgets[item.item_id] = widget

        self.lbl_empty.setVisible(False)
        if append:
            self.list_layout.insertWidget(self.list_layout.count() - 1, widget)
        else:
            self.list_layout.insertWidget(0, widget)
        self._refresh_tab_order()

        widget.update_status(DownloadStatus.FETCHING)

        if predetermined is not None:
            self._predetermined[item.item_id] = predetermined

        self._enqueue_info(item.item_id)

    def _refresh_tab_order(self):
        """Tab 순서를 목록의 화면 순서(위→아래)로 맞춘다. Qt 는 만든 순서를 따라 맨 위에 넣은 새 항목이 마지막이 된다."""
        buttons = [
            button
            for i in range(self.list_layout.count())
            if isinstance(w := self.list_layout.itemAt(i).widget(), DownloadItemWidget)
            for button in w.findChildren(QPushButton)  # 만든 순서 = 항목 안 배치 순서
        ]
        for a, b in pairwise(buttons):
            QWidget.setTabOrder(a, b)

    # ── InfoWorker 동시성 게이트 ─────────────────────

    def _enqueue_info(self, item_id: str):
        """정보 추출 대기열에 항목을 넣고 디스패치를 깨운다."""
        self._info_pending.append(item_id)
        self._dispatch_info()

    def _dispatch_info(self):
        """대기열의 항목들을 동시성 한도 안에서 InfoWorker 로 출발시킨다."""
        limit = int(self.config.get("max_concurrent", 2))

        while self._info_pending and len(self._info_running) < limit:
            item_id = self._info_pending.pop(0)

            if item_id not in self.items:
                self._predetermined.pop(item_id, None)
                continue

            self._info_running.add(item_id)
            item = self.items[item_id]

            worker = InfoWorker(item.url, cookies=cookie_opts(self.config))
            # "작업 결과" 는 info_ready 로 받는다 (내장 finished 와 다른 이름).
            # 취소·재시도로 현재 워커가 아니게 된 워커의 늦은 결과는 버린다.
            worker.info_ready.connect(
                lambda info, w=worker, iid=item_id:
                    self.info_workers.get(iid) is w and self._on_info_fetched(iid, info),
                Qt.ConnectionType.QueuedConnection,
            )
            worker.error.connect(
                lambda err, w=worker, iid=item_id:
                    self.info_workers.get(iid) is w and self._on_info_error(iid, err),
                Qt.ConnectionType.QueuedConnection,
            )
            # "객체 소멸·dict 정리" 는 QThread 내장 finished 에 건다 — run() 이
            # 진짜로 끝난 시점. 결과 핸들러 안에서 일찍 정리하면 run() 종료 전
            # GC 로 QThread 가 파괴되어 크래시가 난다.
            worker.finished.connect(
                lambda w=worker, iid=item_id: self._on_info_thread_finished(iid, w),
                Qt.ConnectionType.QueuedConnection,
            )
            self.info_workers[item_id] = worker
            worker.start()

    def _release_info_slot(self, item_id: str):
        """
        InfoWorker 한 개의 작업이 끝났을 때 슬롯(running 카운트)을 회수하고
        다음 대기 항목을 깨운다.

        주의: 여기서 워커 객체를 제거하지 않는다. 객체 소멸은 QThread 내장
        finished 에 연결된 _on_info_thread_finished 가 run() 종료 시점에
        한다. 슬롯 회수(작업 결과 시점)와 객체 수명(스레드 종료 시점)을
        분리해 크래시를 막는다.
        """
        self._info_running.discard(item_id)
        self._dispatch_info()

    def _on_info_thread_finished(self, item_id: str, worker):
        """
        InfoWorker 의 QThread 내장 finished — 스레드가 진짜로 종료된 시점.
        이때 객체를 안전하게 소멸시킨다. dict 의 현재 워커가 넘겨받은 worker
        와 동일할 때만 pop (재시도로 새 워커가 붙은 경우 보존).
        """
        current = self.info_workers.get(item_id)
        if current is worker:
            self.info_workers.pop(item_id, None)
        self._info_cancelled.discard(worker)
        try:
            worker.deleteLater()
        except Exception:
            pass

    def _on_info_fetched(self, item_id: str, info: VideoInfo):
        """영상 정보 추출 완료"""
        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if not item or not widget:
            self._predetermined.pop(item_id, None)
            self._release_info_slot(item_id)
            return

        item.title     = info.title
        item.uploader  = info.uploader
        item.duration  = info.duration
        item.thumbnail = info.thumbnail
        item.thumbnail_candidates = list(info.thumbnail_candidates or [])

        widget.update_title(info.title)
        widget.update_meta(info.uploader, info.duration)

        # ── 썸네일 다운로드 (동시성 게이트에 태운다) ──
        # 단일 URL 이 아니라 후보 리스트로 태운다 — 첫 후보 404 시 폴백.
        if item.thumbnail_candidates:
            self._enqueue_thumb(item_id, item.thumbnail_candidates)

        # ── 사전결정 항목 (플레이리스트 출신) ──
        predetermined = self._predetermined.pop(item_id, None)
        if predetermined is not None:
            format_id, ext = predetermined
            self._apply_format(item_id, format_id, ext, info)
            self._release_info_slot(item_id)
            return

        # ── 단일 항목 경로 — 화질 선택 다이얼로그 ──
        widget.update_status(DownloadStatus.WAITING)
        self.status_bar.showMessage(translate("MainWindow", "화질을 선택해 주세요."))

        # 창을 띄우기 전에 슬롯을 회수 — 사용자가 오래 열어둬도 다음 추출이
        # 막히지 않게 한다. (정보 추출은 이미 끝났다.)
        self._release_info_slot(item_id)
        self._format_pending.append((item_id, info))
        self._show_format_dialogs()

    def _show_format_dialogs(self):
        """기다리는 화질 선택 창을 하나씩 띄운다. 이미 열려 있으면 그 창의 반복문이 이어받는다."""
        if self._format_dialog_open:
            return
        self._format_dialog_open = True
        while self._format_pending:
            item_id, info = self._format_pending.pop(0)
            if item_id not in self.items:
                continue
            dialog = FormatSelectDialog(info, self.config, self)
            dialog.format_selected.connect(
                lambda fmt, iid=item_id: self._on_format_selected(iid, fmt)
            )
            dialog.rejected.connect(
                lambda iid=item_id: self._on_remove(iid, skip_confirm=True)
            )
            dialog.exec()
        self._format_dialog_open = False

    def _apply_format(
        self, item_id: str, format_id: str, ext: str, info: VideoInfo
    ):
        """
        화질/형태가 정해진 항목에 사양을 박고 큐에 진입시킨다.
        사전결정 경로(_on_info_fetched)와 _on_format_selected 의 공통 처리.
        """
        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if not item or not widget:
            return

        item.format_id = format_id
        item.ext       = ext
        item.save_path = self.config.get("save_path", "")
        item.status    = DownloadStatus.WAITING

        widget.update_ext(ext)

        matched = next(
            (f for f in info.formats if f.format_id == format_id), None
        )
        if matched is not None:
            widget.update_format_meta(
                format_id = matched.format_id,
                vcodec    = matched.vcodec,
                acodec    = matched.acodec,
                ext       = matched.ext,
                abr       = matched.abr,
                tbr       = matched.tbr,
                is_audio  = matched.is_audio,
            )
        else:
            widget.update_format_meta(
                format_id = format_id,
                vcodec    = "",
                acodec    = "",
                ext       = ext,
                abr       = 0.0,
                tbr       = 0.0,
                is_audio  = ext in ("mp3", "m4a"),
            )

        widget.update_status(DownloadStatus.WAITING)
        self.status_bar.showMessage(translate("MainWindow", "대기열에 추가: {0}").format(item.title))
        self.download_manager.enqueue(item_id)

    # ── ThumbnailWorker 동시성 게이트 ─────────────────

    def _enqueue_thumb(self, item_id: str, urls=None):
        """
        썸네일 대기열에 항목을 넣고 디스패치를 깨운다.

        같은 item_id 로 이미 진행/대기 중인 워커가 있으면 무효화한다
        (정보가 갱신되어 썸네일 URL 이 바뀐 재요청 케이스 방어).
        후보 URL 리스트는 item.thumbnail_candidates 에 이미 저장되어 있으므로
        디스패치 시점에 거기서 다시 읽는다 — 대기 중 갱신을 자연히 반영.
        (urls 인자는 하위호환용이며 무시된다.)
        """
        prev = self._thumb_workers.pop(item_id, None) if isinstance(
            getattr(self, "_thumb_workers", None), dict
        ) else None
        if prev is not None:
            try:
                prev.cancel()
            except Exception:
                pass

        self._thumb_retry[item_id] = 0
        if item_id not in self._thumb_pending:
            self._thumb_pending.append(item_id)
        self._dispatch_thumb()

    def _dispatch_thumb(self):
        """대기열의 항목들을 THUMB_CONCURRENCY 한도 안에서 출발시킨다."""
        if not isinstance(getattr(self, "_thumb_workers", None), dict):
            self._thumb_workers = {}

        while (
            self._thumb_pending
            and len(self._thumb_running) < self.THUMB_CONCURRENCY
        ):
            item_id = self._thumb_pending.pop(0)

            item = self.items.get(item_id)
            candidates = list(getattr(item, "thumbnail_candidates", []) or []) if item else []
            if not candidates and item and getattr(item, "thumbnail", ""):
                candidates = [item.thumbnail]
            if item is None or not candidates:
                # 항목이 사라졌거나 썸네일 URL 이 없어졌으면 건너뛴다.
                self._thumb_retry.pop(item_id, None)
                continue

            self._thumb_running.add(item_id)

            worker = ThumbnailWorker(item_id, candidates)
            worker.thumb_ready.connect(
                self._on_thumb_ready, Qt.ConnectionType.QueuedConnection
            )
            worker.failed.connect(
                self._on_thumb_failed, Qt.ConnectionType.QueuedConnection
            )
            # 슬롯 회수 + 객체 소멸을 QThread 내장 finished 한 곳에서 처리.
            # 썸네일 워커는 결과 emit 직후 run() 이 끝나므로, InfoWorker
            # 게이트처럼 슬롯 회수 시점과 객체 소멸 시점을 나눌 필요가 없다
            # (REFERENCE T2 의 GC 크래시 회피 원칙은 내장 finished 를 쓰는 것으로
            # 이미 충족).
            worker.finished.connect(
                lambda w=worker, iid=item_id: self._on_thumb_thread_finished(iid, w),
                Qt.ConnectionType.QueuedConnection,
            )
            self._thumb_workers[item_id] = worker
            worker.start()

    def _on_thumb_ready(self, item_id: str, data: bytes):
        """썸네일 워커 완료 — GUI 스레드에서 QPixmap 생성하여 위젯에 전달."""
        self._thumb_retry.pop(item_id, None)
        widget = self.widgets.get(item_id)
        if widget is None:
            return
        try:
            widget.update_thumbnail(data)
        except RuntimeError:
            pass

    def _on_thumb_failed(self, item_id: str, reason: str):
        """
        썸네일 다운로드 실패 — 최대 THUMB_MAX_RETRY 회에 한해 지연 후 재큐잉.
        재시도 소진 시에는 라벨의 기본 이모지를 유지한 채 조용히 포기한다
        (미리보기일 뿐이라 사용자에게 오류를 알리지 않는다 — D004).
        """
        tried = self._thumb_retry.get(item_id, 0)
        if tried >= self.THUMB_MAX_RETRY:
            self._thumb_retry.pop(item_id, None)
            return

        self._thumb_retry[item_id] = tried + 1
        # 지연 재큐잉. 항목이 그새 사라졌으면 _dispatch_thumb 가 건너뛴다.
        QTimer.singleShot(self.THUMB_RETRY_DELAY_MS, lambda iid=item_id: self._requeue_thumb(iid))

    def _requeue_thumb(self, item_id: str):
        """지연 만료 후 재시도 — 항목이 아직 살아 있을 때만 대기열에 재삽입."""
        if item_id not in self.items:
            self._thumb_retry.pop(item_id, None)
            return
        if item_id in self._thumb_running or item_id in self._thumb_pending:
            return
        self._thumb_pending.append(item_id)
        self._dispatch_thumb()

    def _on_thumb_thread_finished(self, item_id: str, worker):
        """
        썸네일 워커의 QThread 내장 finished — 스레드가 진짜로 종료된 시점.
        슬롯을 회수하고 다음 대기 항목을 깨운 뒤 객체를 소멸시킨다. dict 의
        현재 워커가 넘겨받은 worker 와 동일할 때만 pop (재요청으로 새 워커가
        붙은 경우 보존).
        """
        self._thumb_running.discard(item_id)

        if (
            isinstance(getattr(self, "_thumb_workers", None), dict)
            and self._thumb_workers.get(item_id) is worker
        ):
            self._thumb_workers.pop(item_id, None)
        try:
            worker.deleteLater()
        except Exception:
            pass

        self._dispatch_thumb()

    def _mark_error(self, item_id: str, err: str):
        """항목을 오류 상태로 두고 사유를 남긴다. "자세히" 가 이 원문을 보여 준다 (D061)."""
        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if item:
            item.error_msg = err
        if widget:
            widget.update_status(DownloadStatus.ERROR)
            widget.update_error_summary(_friendly_error(err)[0])

    def _on_info_error(self, item_id: str, err: str):
        """
        영상 정보 추출 실패. 항목은 목록에 남겨 재시도할 수 있게 한다 (D061).

        제목을 아직 모르므로 URL 을 제목 자리에 보인다. 플레이리스트 출신은
        고른 형태를 잃지 않게 사양을 보관한다.
        """
        spec = self._predetermined.pop(item_id, None)
        if spec is not None:
            self._failed_specs[item_id] = spec

        self._mark_error(item_id, err)

        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if item and widget:
            widget.update_title(item.url)

        self._release_info_slot(item_id)
        self.status_bar.showMessage(translate("MainWindow", "영상 정보를 가져오지 못했습니다."))

    def _on_error_detail(self, item_id: str):
        """"자세히" 버튼 — 원인·대처법과 오류 원문을 보여 준다."""
        item = self.items.get(item_id)
        if item is None:
            return
        title, desc = _friendly_error(item.error_msg)
        ErrorDetailDialog(title, desc, item.error_msg, self).exec()

    # ── 플레이리스트 플로우 콜백 ─────────────────────

    def _on_playlist_entry(self, url: str, format_id: str, ext: str):
        """
        PlaylistFlow 가 펼친 항목 하나 — 사전결정 사양과 함께 게이트에 태운다.
        append=True — 원래 순서대로 목록 맨 아래로 차례차례 쌓는다.
        """
        self._spawn_item(url, predetermined=(format_id, ext), append=True)

    def _on_playlist_status(self, message: str):
        """PlaylistFlow 상태 메시지 → 상태바."""
        self.status_bar.showMessage(message)

    def _on_playlist_cancel(self):
        """플레이리스트 확인 띠의 '취소'. 잃을 작업이 없어 확인을 묻지 않는다."""
        self.playlist_flow.cancel()
        self.playlist_banner.setVisible(False)
        self.status_bar.showMessage(translate("MainWindow", "플레이리스트 가져오기를 취소했습니다."))

    def _on_playlist_finished(self):
        """PlaylistFlow 종료 — 항목들은 이미 게이트에 올라갔다."""

    # ── 다운로드 워커 매니저 위임 진입점 ──────────────

    def _on_format_selected(self, item_id: str, fmt: FormatInfo):
        """화질 선택 완료 (단일 항목 다이얼로그 경로)."""
        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if not item or not widget:
            return

        item.format_id = fmt.format_id
        item.ext       = fmt.ext
        item.save_path = self.config.get("save_path", "")
        item.status    = DownloadStatus.WAITING

        widget.update_ext(fmt.ext)

        widget.update_format_meta(
            format_id = fmt.format_id,
            vcodec    = fmt.vcodec,
            acodec    = fmt.acodec,
            ext       = fmt.ext,
            abr       = fmt.abr,
            tbr       = fmt.tbr,
            is_audio  = fmt.is_audio,
        )

        widget.update_status(DownloadStatus.WAITING)
        self.status_bar.showMessage(translate("MainWindow", "대기열에 추가: {0}").format(item.title))

        self.download_manager.enqueue(item_id)

    def _on_retry(self, item_id: str):
        """
        재시도 버튼 클릭.

        정보 추출조차 끝나지 않은(제목 기본값) 플레이리스트 항목의 재시도는
        정보 추출부터 다시. 그 외는 같은 format_id 로 다운로드 재시도.
        """
        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if not item or not widget:
            return

        never_fetched = (item.duration == 0 and not item.uploader)
        if never_fetched:
            # 단일 영상은 사양이 없어 정보 추출 뒤 화질 선택 창이 뜬다.
            spec = self._failed_specs.pop(item_id, None)
            if spec is not None:
                self._predetermined[item_id] = spec
            widget.update_status(DownloadStatus.FETCHING)
            self.status_bar.showMessage(translate("MainWindow", "정보 재요청: {0}").format(item.url))
            self._enqueue_info(item_id)
            return

        item.status = DownloadStatus.WAITING
        widget.update_status(DownloadStatus.WAITING)
        self.status_bar.showMessage(translate("MainWindow", "재시도 대기열: {0}").format(item.title))

        self.download_manager.retry(item_id)

    def _on_cancel(self, item_id: str):
        """항목 '취소' 버튼 클릭. 정보 가져오는 중이면 정보 추출을 그만둔다."""
        fetching = item_id in self._info_running or item_id in self._info_pending
        if not fetching and not self.download_manager.is_active(item_id):
            return

        reply = QMessageBox.question(
            self,
            translate("MainWindow", "다운로드 취소"),
            translate("MainWindow", "이 다운로드를 취소하시겠습니까?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        if fetching:
            self._cancel_info(item_id)
        else:
            self.download_manager.cancel(item_id)

    def _cancel_info(self, item_id: str):
        """
        정보 추출 취소. yt-dlp 추출은 중간에 끊을 수 없어 워커는 끝까지 돌게
        두고, 현재 워커 자리에서 빼 결과를 버린다. 재시도는 정보 추출부터
        하므로 플레이리스트 출신의 사양은 _on_info_error 처럼 보관한다.
        """
        if item_id in self._info_pending:
            self._info_pending.remove(item_id)
        worker = self.info_workers.pop(item_id, None)
        if worker is not None:
            self._info_cancelled.add(worker)

        spec = self._predetermined.pop(item_id, None)
        if spec is not None:
            self._failed_specs[item_id] = spec

        widget = self.widgets.get(item_id)
        if widget:
            widget.update_status(DownloadStatus.CANCELLED)
        self._release_info_slot(item_id)
        self.status_bar.showMessage(translate("MainWindow", "취소됨"))

    # ── 매니저 시그널 핸들러 ─────────────────────────

    def _on_download_done(self, item_id: str, path: str):
        """다운로드 완료 (매니저 시그널)."""
        item   = self.items.get(item_id)
        widget = self.widgets.get(item_id)
        if not item or not widget:
            return

        item.status    = DownloadStatus.DONE
        item.save_path = path

        actual_ext = Path(path).suffix.lstrip(".") if path else ""
        if actual_ext:
            item.ext = actual_ext
            widget.update_ext(actual_ext)

        widget.update_status(DownloadStatus.DONE)
        self.status_bar.showMessage(translate("MainWindow", "완료: {0}").format(item.title))
        # 다른 창을 보고 있어도 끝난 것을 알 수 있게 작업 표시줄을 깜빡인다.
        QApplication.alert(self)

    def _on_download_error(self, item_id: str, err: str):
        """다운로드 오류 (매니저 시그널). 창을 띄우지 않고 항목에 남긴다 (D061)."""
        self._mark_error(item_id, err)

        if _is_bot_block_error(err):
            self.status_bar.showMessage(
                translate("MainWindow", "YouTube 봇 감지로 일부 다운로드가 차단되었습니다. 잠시 후 다시 시도하세요.")
            )
        else:
            self.status_bar.showMessage(translate("MainWindow", "다운로드하지 못한 항목이 있습니다."))
        QApplication.alert(self)

    def _on_download_cancelled(self, item_id: str):
        """다운로드 취소 완료 (매니저 시그널)"""
        widget = self.widgets.get(item_id)
        if widget:
            widget.update_status(DownloadStatus.CANCELLED)
        self.status_bar.showMessage(translate("MainWindow", "취소됨"))

    # ── 항목 제거 ────────────────────────────────────

    def _on_clear_list(self):
        """'목록 비우기' 버튼 클릭."""
        if not self.items:
            self.status_bar.showMessage(translate("MainWindow", "목록이 비어 있습니다."))
            return

        active_count = self.download_manager.active_count()
        done_with_file_count = sum(
            1 for it in self.items.values()
            if it.status == DownloadStatus.DONE
            and it.save_path
            and Path(it.save_path).is_file()
        )

        message = translate("MainWindow", "목록의 모든 항목을 제거하시겠습니까?")
        if active_count > 0:
            message += translate("MainWindow", "\n\n진행 중인 다운로드 {0}개는 취소됩니다.").format(active_count)

        checkbox_text = (
            translate("MainWindow", "다운로드된 파일들 일괄 삭제")
            if done_with_file_count > 0
            else None
        )

        dlg = ConfirmRemoveDialog(
            self,
            title         = translate("MainWindow", "목록 비우기"),
            message       = message,
            checkbox_text = checkbox_text,
        )
        dlg.exec()
        if not dlg.confirmed:
            return

        self.download_manager.cancel_all()

        if dlg.delete_disk_files:
            self._delete_files([
                it.save_path for it in self.items.values()
                if (
                    it.status == DownloadStatus.DONE
                    and it.save_path
                    and Path(it.save_path).is_file()
                )
            ])

        for item_id in list(self.items.keys()):
            self._remove_item_quiet(item_id)

        self.lbl_empty.setVisible(True)
        self.status_bar.showMessage(translate("MainWindow", "목록을 비웠습니다."))

    def _on_clear_done(self):
        """'완료 지우기' 버튼 — 목록에서만 지우고 파일은 그대로 둔다 (D063)."""
        done = [i for i, it in self.items.items() if it.status == DownloadStatus.DONE]
        if not done:
            self.status_bar.showMessage(translate("MainWindow", "완료된 항목이 없습니다."))
            return
        for item_id in done:
            self._remove_item_quiet(item_id)
        if not self.widgets:
            self.lbl_empty.setVisible(True)
        self.status_bar.showMessage(translate("MainWindow", "완료 항목 {0}개를 목록에서 지웠습니다.").format(len(done)))

    def _refresh_summary(self):
        """상태 표시줄의 목록 요약을 다시 쓴다."""
        self.lbl_summary.setText(_summary_text(self.items))

    def _refresh_save_path(self):
        """상태 표시줄의 저장 폴더를 다시 쓴다. 긴 경로는 가운데를 줄이고 툴팁에 전체를 둔다."""
        path = self.config.get("save_path", "")
        elided = self.lbl_save_path.fontMetrics().elidedText(
            path, Qt.TextElideMode.ElideMiddle, 320
        )
        self.lbl_save_path.setText(translate("MainWindow", "저장: {0}").format(elided))
        self.lbl_save_path.setToolTip(path)

    def _remove_item_quiet(self, item_id: str):
        """다이얼로그·확인 없이 항목을 정리하는 내부 헬퍼."""
        # 진행 중 썸네일 워커 무효화 (객체 소멸은 내장 finished 가 처리).
        tw_dict = getattr(self, "_thumb_workers", None)
        if isinstance(tw_dict, dict):
            tw = tw_dict.get(item_id)
            if tw is not None:
                try:
                    tw.cancel()
                except Exception:
                    pass

        # 썸네일 게이트에서도 제거. 대기 중이면 빼고, 실행 중 슬롯은 내장
        # finished 슬롯이 회수한다. 재시도 카운트도 함께 정리.
        if item_id in self._thumb_pending:
            self._thumb_pending.remove(item_id)
        self._thumb_running.discard(item_id)
        self._thumb_retry.pop(item_id, None)

        # 정보 추출 게이트에서 제거. InfoWorker 객체 소멸은 내장 finished
        # 슬롯이 처리하므로 여기서 강제 종료하지 않는다.
        if item_id in self._info_pending:
            self._info_pending.remove(item_id)
        self._info_running.discard(item_id)
        self._predetermined.pop(item_id, None)
        self._failed_specs.pop(item_id, None)

        widget = self.widgets.pop(item_id, None)
        if widget:
            self.list_layout.removeWidget(widget)
            widget.deleteLater()

        self.items.pop(item_id, None)
        self.download_manager.forget(item_id)

        self._refresh_summary()

        # 게이트 슬롯이 풀렸을 수 있으니 다음 대기 항목을 깨운다.
        self._dispatch_info()

    def _delete_files(self, paths: list[str]):
        """받은 파일을 지운다. 지우지 못한 파일은 사용자에게 알린다."""
        failed = []
        for path in paths:
            try:
                Path(path).unlink(missing_ok=True)
            except OSError:
                failed.append(path)
        if failed:
            QMessageBox.warning(
                self,
                translate("MainWindow", "파일 삭제 실패"),
                translate("MainWindow", "다음 파일을 삭제하지 못했습니다. 다른 프로그램에서 열려 있을 수 있습니다.\n\n{0}")
                .format("\n".join(failed)),
            )

    def _on_open_folder(self, item_id: str):
        """폴더 열기 버튼 클릭"""
        item = self.items.get(item_id)
        if item and item.save_path:
            if _warn_if_missing(self, item.save_path):
                return
            open_folder(item.save_path)

    def _on_play_file(self, item_id: str):
        """재생 버튼 클릭 — 받은 파일을 기본 앱으로 (D049)"""
        item = self.items.get(item_id)
        if item and item.save_path:
            if _warn_if_missing(self, item.save_path):
                return
            open_file(item.save_path)

    def _on_remove(self, item_id: str, skip_confirm: bool = False):
        """항목 ✕ 버튼 클릭."""
        item = self.items.get(item_id)
        if item is None:
            return

        is_active = self.download_manager.is_active(item_id)

        is_done_with_file = (
            item.status == DownloadStatus.DONE
            and bool(item.save_path)
            and Path(item.save_path).is_file()
        )

        delete_file = False
        if not skip_confirm:
            if is_active:
                message       = (
                    translate("MainWindow", "진행 중인 다운로드를 취소하고 목록에서 제거하시겠습니까?")
                )
                checkbox_text = None
            elif is_done_with_file:
                message       = translate("MainWindow", "이 항목을 목록에서 제거하시겠습니까?")
                checkbox_text = translate("MainWindow", "다운로드된 파일 삭제")
            else:
                message       = translate("MainWindow", "이 항목을 목록에서 제거하시겠습니까?")
                checkbox_text = None

            dlg = ConfirmRemoveDialog(
                self,
                title         = translate("MainWindow", "항목 제거"),
                message       = message,
                checkbox_text = checkbox_text,
            )
            dlg.exec()
            if not dlg.confirmed:
                return
            delete_file = dlg.delete_disk_files

        if is_active:
            self.download_manager.cancel(item_id)

        if delete_file and is_done_with_file:
            self._delete_files([item.save_path])

        self._remove_item_quiet(item_id)

        if not self.widgets:
            self.lbl_empty.setVisible(True)

        self.download_manager.enqueue(item_id)

    def _on_preferences(self):
        """환경설정 버튼 클릭"""
        dialog = PreferencesDialog(self.config, self)
        # 확인·적용 때마다 바로 반영한다 — 적용은 창이 열린 채 (D091)
        dialog.settings_saved.connect(self._apply_settings)
        dialog.exec()
        dialog.deleteLater()  # 닫은 창이 남으면 테마·언어가 바뀔 때마다 다시 그려진다

    def _apply_settings(self, _settings: dict):
        """저장된 설정을 반영한다: 저장 경로 표시, 테마, 언어."""
        self._refresh_save_path()
        theme.apply_theme(QApplication.instance(), self.config.get("theme_mode", "system"))
        # 열린 창은 LanguageChange 로 문구를 다시 쓴다 — 재시작 없음 (D084)
        apply_language(QApplication.instance(),
                       resolve_language(self.config.get("ui_language", "system"), QLocale.system().uiLanguages()[0]))

    def _on_help(self):
        """도움말 버튼·도움말 단축키 — 비모달 창 하나. 다른 창이 떠 있으면 열지 않는다 (D098)"""
        if QApplication.activeModalWidget() is not None:
            return
        if self._help is None:
            self._help = HelpDialog(self)
        self._help.show()
        self._help.raise_()
        self._help.activateWindow()

    def _on_about(self):
        """정보 버튼 클릭 (D077)"""
        about_dialog.AboutDialog(self).exec()

    def _on_theme_changed(self):
        """테마가 바뀌면 메인 창과 항목을 다시 칠한다 (D065)."""
        self._apply_style()
        for widget in self.widgets.values():
            widget.refresh_theme()

    def _check_ytdlp_update(self):
        """앱 시작 3초 뒤 yt-dlp 새 버전을 확인한다 (D062).

        네트워크를 쓰므로 워커에서 돌린다. 업데이트 자체도 UpdateWorker
        (백그라운드 스레드) + 모달 진행 다이얼로그로 처리한다.
        """
        QTimer.singleShot(3000, self._start_update_check)

    def _start_update_check(self):
        """버전 확인 워커를 띄운다. 창을 닫을 때 끝나기를 기다리므로 지우지 않고 둔다."""
        worker = UpdateCheckWorker(self)
        worker.checked.connect(
            self._on_update_checked, Qt.ConnectionType.QueuedConnection
        )
        self._update_check_worker = worker
        worker.start()

    def _on_update_checked(self, needed: bool, current: str, latest: str):
        """버전 확인 결과 — 새 버전이 있으면 업데이트할지 묻는다."""
        # 받는 중에 폴더를 바꾸면 도는 앱이 옛 판·새 판 모듈을 섞어 쓴다 — 다음 실행 때 묻는다
        if not needed or self.download_manager.unfinished_count():
            return
        reply = QMessageBox.question(
            self,
            translate("MainWindow", "yt-dlp 업데이트"),
            translate("MainWindow", "yt-dlp 새 버전이 있습니다.\n\n"
                      "현재: {0}\n"
                      "최신: {1}\n\n"
                      "지금 업데이트 하시겠습니까?").format(current, latest),
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._run_ytdlp_update(current, latest)

    def _run_ytdlp_update(self, current: str, latest: str):
        """업데이트를 워커+모달 다이얼로그로 실행(메인창 차단, 비동기)."""
        dialog = UpdateProgressDialog(current, latest, self)
        worker = UpdateWorker(self)

        # 워커 참조를 self 에 보관해야 GC 로 스레드가 중간에 죽지 않는다.
        self._update_worker = worker
        self._update_dialog = dialog

        worker.progress_text.connect(
            dialog.append_line, Qt.ConnectionType.QueuedConnection
        )

        result = {"success": False}

        def _on_done(success: bool, message: str):
            result["success"] = success
            dialog.on_done(success, message)
            # 워커 정리(다이얼로그는 사용자가 '닫기' 누를 때까지 유지).
            worker.quit()
            worker.wait(2000)

        worker.done.connect(_on_done, Qt.ConnectionType.QueuedConnection)
        worker.start()

        # 모달 진입: 여기서 메인창 입력이 막힌다. 사용자가 완료 후 '닫기'.
        dialog.exec()

        # 다이얼로그 종료 후 참조 해제.
        self._update_worker = None
        self._update_dialog = None

        if result["success"]:
            self._restart_after_update()

    def _restart_after_update(self):
        """새 yt-dlp 를 쓰도록 앱을 다시 띄운다 (D041). 끝나지 않은 항목이 있으면 안내만."""
        finished = (DownloadStatus.DONE, DownloadStatus.ERROR, DownloadStatus.CANCELLED)
        if any(item.status not in finished for item in self.items.values()):
            QMessageBox.information(
                self,
                translate("MainWindow", "yt-dlp 업데이트"),
                translate("MainWindow", "진행 중인 다운로드가 있어 지금은 다시 시작하지 않습니다.\n"
                "다운로드가 끝난 뒤 앱을 다시 시작하면 새 버전이 적용됩니다."),
            )
            return
        subprocess.Popen(restart_command())
        QApplication.quit()

    def closeEvent(self, event):
        """창 닫기 — 끝나지 않은 다운로드가 있으면 묻고, 취소·정리를 기다린 뒤 닫는다 (D057)."""
        count = self.download_manager.unfinished_count()
        if count:
            reply = QMessageBox.question(
                self,
                translate("MainWindow", "앱 종료"),
                translate("MainWindow", "끝나지 않은 다운로드 {0}개를 취소하고 종료하시겠습니까?").format(count),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        if self._help is not None:
            self._help.close()  # 도움말 창은 주 창과 함께 닫힌다 (D101)
        self.config.set("window_geometry", self.saveGeometry().toBase64().data().decode("ascii"))
        if count:
            self.hide()
        self.download_manager.shutdown()
        if self._update_check_worker is not None:
            # 도는 중인 QThread 가 소멸하면 앱이 죽는다. 요청 제한시간 5초에 여유를 둔 값.
            self.hide()
            self._update_check_worker.wait(15000)
        event.accept()

    # ── 스타일 ───────────────────────────────────────

    def _retranslate(self):
        """고정 문구를 지금 언어로 쓴다. 언어를 바꾸면 changeEvent 가 다시 부른다 (F17)."""
        self.btn_add.setText(translate("MainWindow", "링크 추가"))
        self.btn_clear_done.setText(translate("MainWindow", "완료 지우기"))
        self.btn_clear_done.setToolTip(translate("MainWindow", "완료된 항목을 목록에서 지웁니다. 파일은 지우지 않습니다."))
        self.btn_clear_list.setText(translate("MainWindow", "목록 비우기"))
        self.btn_prefs.setText(translate("MainWindow", "설정"))
        self.btn_help.setText(translate("MainWindow", "도움말"))
        if self.menu_help is not None:
            self.menu_help.setTitle(translate("MainWindow", "도움말"))
            self.act_help.setText(translate("MainWindow", "AV Downloader 도움말"))
        self.btn_about.setText(translate("MainWindow", "정보"))
        self.lbl_banner.setText(translate("MainWindow", "플레이리스트 정보를 가져오는 중입니다..."))
        self.btn_banner_cancel.setText(translate("MainWindow", "취소"))
        self.lbl_empty.setText(translate(
            "MainWindow",
            "다운로드할 링크를 추가하세요\n\n"
            "링크 추가 버튼을 클릭하거나\n"
            "링크를 복사한 뒤 Ctrl+V 를 누르거나 창으로 끌어다 놓으세요",
        ))
        self._refresh_summary()
        self._refresh_save_path()
        # 긴 번역문(러시아어)이면 800 보다 넓혀 도구 모음 버튼이 잘리지 않게 (setMinimumSize 가 레이아웃 최소를 덮는다)
        self.setMinimumWidth(max(800, self.btn_add.parentWidget().minimumSizeHint().width()))

    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        elif (event.type() == QEvent.Type.ActivationChange and self.menu_help is not None
              and self.isActiveWindow()):
            # 메뉴 막대는 창이 활성화될 때 채워진다 — 다음 이벤트 루프에서 찾는다 (D103)
            QTimer.singleShot(0, lambda: register_macos_help_menu(self.menu_help.title()))
        super().changeEvent(event)

    def _apply_style(self):
        """전체 앱 스타일 적용"""
        self.setStyleSheet(theme.qss("""
            QMainWindow {
                background: @base;
            }
            QWidget#toolbar {
                background: @surface;
                border-bottom: 1px solid @line;
            }
            QLabel#appTitle {
                color: @text;
                font-size: 12pt;
                font-weight: bold;
            }
            QWidget#playlistBanner {
                background: @surface;
                border-bottom: 1px solid @line;
            }
            QLabel#playlistBannerLabel {
                color: @text;
                font-size: 9.75pt;
            }
            QProgressBar#playlistBannerBar {
                background: @track;
                border: none;
                border-radius: 3px;
            }
            QProgressBar#playlistBannerBar::chunk {
                background: @accent;
                border-radius: 3px;
            }
            QPushButton#btnAdd {
                border-radius: 6px;
                padding: 0 16px;
                font-size: 9.75pt;
            }
            /* 툴바 보조 버튼 바탕·hover 는 공통 윤곽형 (테마 1.4.0 — 회색 채움은 꺼진 버튼으로 읽힌다) */
            QPushButton#btnClearList {
                color: @text2;
                border-radius: 6px;
                padding: 0 12px;
                font-size: 9pt;
            }
            QPushButton#btnClearDone {
                color: @text2;
                border-radius: 6px;
                padding: 0 12px;
                font-size: 9pt;
            }
            QPushButton#btnPrefs, QPushButton#btnHelp, QPushButton#btnAbout {
                color: @text2;
                border-radius: 6px;
                padding: 0 12px;
                font-size: 9pt;
            }
            QScrollArea#listScroll {
                background: @base;
                border: none;
            }
            QScrollArea#listScroll > QWidget > QWidget {
                background: @base;
            }
            QLabel#emptyLabel {
                color: @muted;
                font-size: 10.5pt;
                line-height: 1.8;
            }
            QStatusBar#mainStatusBar::item { border: none; }
            QLabel#statusInfo {
                color: @muted;
                font-size: 8.25pt;
                padding: 0 8px;
            }
            QStatusBar#mainStatusBar {
                background: @surface;
                color: @muted;
                font-size: 8.25pt;
            }
        """))
