# ui/help_dialog.py
# 도구 모음 "도움말" 버튼, F1, macOS 도움말 메뉴(⇧⌘/)가 여는 도움말 창 (F18, D098·D100~D103)
# 모양·동작은 Designarche "Help window", 내용은 Metarche help.md 를 따른다.

import sys
from html import escape

from PySide6.QtCore import QT_TRANSLATE_NOOP, QCoreApplication, QEvent, Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QListWidget,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
)

from ui import theme
from ui.preferences_dialog import cookie_help_url

translate = QCoreApplication.translate

# 주제 → (제목, 본문, 본문의 {0}{1}… 에 들어갈 화면 이름). 본문의 줄바꿈은 문단을 나눈다.
# 화면 이름은 직접 쓰지 않고 그 화면의 (번역 문맥, 원문)을 끼워 넣어 모든 언어에서 화면과 같게 한다 (help.md §2).
TOPICS = {
    "quick": (
        QT_TRANSLATE_NOOP("HelpDialog", "빠른 시작"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "영상 링크를 복사해 창에서 {paste} 를 누르세요. {0} 버튼을 누르거나 링크를 창으로 "
            "끌어다 놓아도 됩니다. 여러 줄을 한 번에 붙여넣으면 링크마다 항목이 생깁니다.\n"
            "화질을 고르고 {1} 를 누르면 목록에 진행률·속도·남은 시간이 보입니다. "
            "끝나면 {2} 로 저장 폴더를, {3} 으로 파일을 엽니다.\n"
            "같은 이름의 파일은 덮어쓰지 않고 '제목 (1).mp4' 처럼 따로 저장합니다. 항목 오른쪽의 ✕ 표시와 "
            "{4} 는 목록에서만 지웁니다. 확인 창에서 파일 삭제 칸을 체크했을 때만 파일도 지우며, "
            "지운 파일은 되돌릴 수 없습니다."),
        [("MainWindow", QT_TRANSLATE_NOOP("MainWindow", "링크 추가")), ("FormatSelectDialog", QT_TRANSLATE_NOOP("FormatSelectDialog", "다운로드")),
         ("DownloadItemWidget", QT_TRANSLATE_NOOP("DownloadItemWidget", "폴더 열기")), ("DownloadItemWidget", QT_TRANSLATE_NOOP("DownloadItemWidget", "재생")),
         ("MainWindow", QT_TRANSLATE_NOOP("MainWindow", "목록 비우기"))],
    ),
    "format": (
        QT_TRANSLATE_NOOP("HelpDialog", "화질 선택 창"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "{0} 은 yt-dlp 가 가장 좋은 영상과 오디오를 골라 합칩니다. {1} 은 거의 어디서나 "
            "재생되는 MP4 입니다. 해상도별 행은 그 높이에서 가장 좋은 형식과 예상 크기를 보여 줍니다.\n"
            "{2} 와 {3} 은 소리만 저장합니다. 고른 형식은 다음에도 기억합니다."),
        [("InfoFetcher", QT_TRANSLATE_NOOP("InfoFetcher", "최고 화질 (자동 선택)")), ("InfoFetcher", QT_TRANSLATE_NOOP("InfoFetcher", "최고 호환 (H.264 + AAC)")),
         ("InfoFetcher", QT_TRANSLATE_NOOP("InfoFetcher", "MP3 오디오만")), ("InfoFetcher", QT_TRANSLATE_NOOP("InfoFetcher", "M4A 오디오 (원본 그대로)"))],
    ),
    "playlist": (
        QT_TRANSLATE_NOOP("HelpDialog", "플레이리스트"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "플레이리스트 링크를 넣으면 항목 목록이 뜹니다(500개까지). 받을 항목만 체크하고 "
            "창 아래에서 영상이나 MP3·M4A 를 고른 뒤 {0} 를 누르세요. 화질 선택 창은 뜨지 않고, "
            "고른 형태가 모든 항목에 쓰입니다."),
        [("PlaylistSelectDialog", QT_TRANSLATE_NOOP("PlaylistSelectDialog", "추가"))],
    ),
    "queue": (
        QT_TRANSLATE_NOOP("HelpDialog", "대기열과 동시 다운로드"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "동시에 받는 수는 {0} 의 {1} 에서 {2} 로 정합니다(기본 2). 나머지는 대기 중으로 "
            "기다렸다가 차례로 시작합니다.\n"
            "병합·변환 단계에 들어간 항목은 자리를 비워 주어 다음 항목이 먼저 시작합니다."),
        [("MainWindow", QT_TRANSLATE_NOOP("MainWindow", "설정")), ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "다운로드")),
         ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "동시 다운로드 수"))],
    ),
    "errors": (
        QT_TRANSLATE_NOOP("HelpDialog", "재시도와 오류"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "네트워크 끊김 같은 일시적인 오류는 2초·5초·10초 뒤 세 번까지 자동으로 다시 시도합니다. "
            "비공개·삭제된 영상처럼 다시 해도 안 되는 오류는 곧바로 오류로 남습니다.\n"
            "오류 항목의 {0} 로 원문을 보고 {1} 로 다시 받습니다. 받는 중에 창을 닫으면 "
            "확인한 뒤 진행 중인 다운로드를 취소하고 닫습니다."),
        [("DownloadItemWidget", QT_TRANSLATE_NOOP("DownloadItemWidget", "자세히")), ("DownloadItemWidget", QT_TRANSLATE_NOOP("DownloadItemWidget", "재시도"))],
    ),
    "gain": (
        QT_TRANSLATE_NOOP("HelpDialog", "MP3 음량 정규화"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "{0} 의 {1} 에서 {2} 를 켜면 MP3 를 받은 뒤 음량을 {3} 에 맞춥니다. 받은 MP3 파일을 "
            "고치지만 소리를 다시 인코딩하지 않는 무손실 방식(ReplayGain)입니다. AVD 에는 되돌리는 기능이 없습니다.\n"
            "값이 높을수록 커지지만 클리핑(왜곡) 위험이 있습니다. 정규화가 실패해도 받은 파일은 남습니다."),
        [("MainWindow", QT_TRANSLATE_NOOP("MainWindow", "설정")), ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "MP3 음량")),
         ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "MP3 다운로드 시 음량 정규화")), ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "목표 음량"))],
    ),
    "cookies": (
        QT_TRANSLATE_NOOP("HelpDialog", "로그인 쿠키"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "연령 제한처럼 로그인해야 볼 수 있는 영상은 {0} 의 {1} 에서 {2} 나 {3} 을 고릅니다. "
            "기본은 꺼져 있습니다.\n"
            "AVD 는 쿠키를 복사·저장하지 않고 cookies.txt 를 고치지 않습니다. "
            "cookies.txt 만드는 법은 아래 링크의 README 안내를 보세요(인터넷 필요)."),
        [("MainWindow", QT_TRANSLATE_NOOP("MainWindow", "설정")), ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "로그인 쿠키")),
         ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "Firefox 에서 읽기")), ("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "cookies.txt 파일"))],
    ),
    "update": (
        QT_TRANSLATE_NOOP("HelpDialog", "yt-dlp 자동 업데이트"),
        QT_TRANSLATE_NOOP("HelpDialog",
            "앱을 시작할 때 yt-dlp 새 버전이 있으면 업데이트할지 묻습니다. 사이트가 바뀌어 받기가 "
            "실패하면 대부분 업데이트로 해결됩니다. {0} 을 끄면 묻지 않습니다."),
        [("PreferencesDialog", QT_TRANSLATE_NOOP("PreferencesDialog", "앱 시작 시 yt-dlp 자동 업데이트 확인"))],
    ),
    "keys": (
        QT_TRANSLATE_NOOP("HelpDialog", "단축키"),
        "",  # 목록 하나 — _keys_html 이 앱에 등록된 단축키에서 만든다
        [],
    ),
}


def _keys_html() -> str:
    # 단축키 이름은 손으로 쓰지 않고 등록한 키에서 읽는다 (help.md §2) — macOS 에서는 ⌘ 표기
    native = QKeySequence.SequenceFormat.NativeText
    rows = [
        (QKeySequence(QKeySequence.StandardKey.Paste).toString(native),
         translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "클립보드의 링크 추가"))),
        (QKeySequence(Qt.Key.Key_F1).toString(native),
         translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "이 도움말"))),
        ("Enter", translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "열린 창의 기본 버튼"))),
        ("Esc", translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "열린 창 닫기"))),
    ]
    if sys.platform == "darwin":
        # ⇧⌘/ 는 앱이 아니라 시스템이 받아 메뉴 막대의 도움말 메뉴를 연다 (D103)
        rows.insert(2, (QKeySequence("Shift+Ctrl+/").toString(native),
                        translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "도움말 메뉴"))))
    return "<ul>" + "".join(f"<li><b>{escape(k)}</b> — {escape(t)}</li>" for k, t in rows) + "</ul>"


class HelpDialog(QDialog):
    """왼쪽 주제 목록 + 오른쪽 주제 하나. 비모달이라 띄워 둔 채 앱을 쓸 수 있다."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setModal(False)
        self.resize(640, 440)  # 6개 언어 모두 스크롤 없이 들어가는 높이 (러시아어가 가장 길다)

        root = QVBoxLayout(self)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(12)

        body = QHBoxLayout()
        body.setSpacing(16)
        self.topics = QListWidget()
        self.topics.setObjectName("helpTopics")
        self.topics.addItems([""] * len(TOPICS))
        self.topics.currentRowChanged.connect(self._show_topic)
        body.addWidget(self.topics)
        self.browser = QTextBrowser()
        self.browser.setObjectName("helpBrowser")
        self.browser.setOpenExternalLinks(True)  # README 링크는 브라우저로
        body.addWidget(self.browser, 1)
        root.addLayout(body, 1)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.btn_close = QPushButton()
        self.btn_close.setObjectName("btnClose")
        self.btn_close.setProperty("role", "primary")
        self.btn_close.setMinimumWidth(80)
        self.btn_close.setFixedHeight(32)
        self.btn_close.setDefault(True)
        self.btn_close.clicked.connect(self.accept)
        btn_row.addWidget(self.btn_close)
        root.addLayout(btn_row)

        self._apply_style()
        self._retranslate()
        self.topics.setCurrentRow(0)  # 첫 주제(빠른 시작)로 연다
        self.topics.setFocus()
        theme.notifier.changed.connect(self._on_theme_changed)

    def _retranslate(self):
        self.setWindowTitle(translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "도움말")))
        self.btn_close.setText(translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "닫기")))
        for row, (title, _, _) in enumerate(TOPICS.values()):
            self.topics.item(row).setText(translate("HelpDialog", title))
        # 목록 폭은 지금 언어의 가장 긴 주제 이름에 맞춘다 (최소 150, 환경설정과 같다)
        self.topics.setFixedWidth(
            max(150, self.topics.sizeHintForColumn(0) + 2 * self.topics.frameWidth() + 24))
        self._show_topic(self.topics.currentRow())

    def _show_topic(self, row: int):
        if row < 0:
            return
        key, (title, body, names) = list(TOPICS.items())[row]
        html = f"<h3>{escape(translate('HelpDialog', title))}</h3>"
        if key == "keys":
            html += _keys_html()
        else:
            paste = QKeySequence(QKeySequence.StandardKey.Paste).toString(QKeySequence.SequenceFormat.NativeText)
            shown = [f"<b>{escape(translate(ctx, src))}</b>" for ctx, src in names]
            for para in translate("HelpDialog", body).split("\n"):
                html += f"<p>{escape(para).format(*shown, paste=paste)}</p>"
        if key == "cookies":
            html += f'<p><a href="{escape(cookie_help_url())}">{escape(translate("HelpDialog", QT_TRANSLATE_NOOP("HelpDialog", "README 의 로그인 쿠키 안내 열기")))}</a></p>'
        self.browser.setHtml(html)

    def _on_theme_changed(self):
        # QTextBrowser 는 setHtml 때 링크 색을 정한다 — 고른 주제로 다시 쓴다 (Designarche)
        self._apply_style()
        self._show_topic(self.topics.currentRow())

    def _apply_style(self):
        self.setStyleSheet(theme.qss("""
            QDialog {
                background: @surface;
            }
            QTextBrowser#helpBrowser {
                background: @surface;
                color: @text;
                border: none;
                font-size: 13px;
            }
            QPushButton#btnClose {
                border-radius: 4px;
                font-size: 12px;
            }
        """))

    def changeEvent(self, event):
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        super().changeEvent(event)
