# ui/add_link_dialog.py
# URL 입력 팝업 다이얼로그

import re

from PySide6.QtCore import QCoreApplication, Signal
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from ui import theme

translate = QCoreApplication.translate

# yt-dlp 는 로그인 없이 vimeo.com 페이지를 못 읽고 임베드 플레이어만 읽는다 (D068)
_VIMEO_PAGE = re.compile(r"https?://(?:www\.)?vimeo\.com/(\d+)/?(?:[?#].*)?", re.IGNORECASE)


def _embed_url(url: str) -> str:
    m = _VIMEO_PAGE.fullmatch(url)
    return f"https://player.vimeo.com/video/{m[1]}" if m else url


def extract_urls(text: str) -> list[str]:
    """글자에서 http(s) 주소를 차례대로 뽑는다. 같은 주소는 하나만 남긴다."""
    urls = [_embed_url(t) for t in text.split() if t.lower().startswith(("http://", "https://"))]
    return list(dict.fromkeys(urls))


class AddLinkDialog(QDialog):
    """
    URL 입력 팝업 다이얼로그

    시그널:
        link_submitted : 확인 버튼 클릭 시 URL 문자열 전달
    """

    link_submitted = Signal(str)  # URL 전달

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(translate("AddLinkDialog", "링크 붙여넣기"))
        self.setFixedSize(520, 160)
        self.setModal(True)
        self._build_ui()
        self._apply_style()

    def _build_ui(self):
        """UI 구성"""

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)

        # 안내 레이블
        lbl = QLabel(translate("AddLinkDialog", "다운로드할 영상의 URL을 붙여넣으세요."))
        lbl.setObjectName("dialogLabel")
        root.addWidget(lbl)

        # URL 입력창
        self.input_url = QLineEdit()
        self.input_url.setPlaceholderText(
            "https://www.youtube.com/watch?v=..."
        )
        self.input_url.setFixedHeight(36)
        self.input_url.returnPressed.connect(self._on_confirm)
        root.addWidget(self.input_url)

        # 버튼 행
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_row.addStretch()

        # 취소 버튼
        btn_cancel = QPushButton(translate("AddLinkDialog", "취소"))
        btn_cancel.setObjectName("btnCancel")
        btn_cancel.setMinimumWidth(80)  # 긴 번역문이면 늘어난다 (F17)
        btn_cancel.setFixedHeight(32)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_cancel)

        # 확인 버튼
        btn_confirm = QPushButton(translate("AddLinkDialog", "확인"))
        btn_confirm.setObjectName("btnConfirm")
        btn_confirm.setProperty("role", "primary")
        btn_confirm.setMinimumWidth(80)  # 긴 번역문이면 늘어난다 (F17)
        btn_confirm.setFixedHeight(32)
        btn_confirm.clicked.connect(self._on_confirm)
        btn_row.addWidget(btn_confirm)

        root.addLayout(btn_row)

        # 다이얼로그 열릴 때 클립보드 자동 붙여넣기
        self._paste_from_clipboard()

    def _paste_from_clipboard(self):
        """
        클립보드에 URL이 있으면 자동으로 입력창에 붙여넣기
        4K Downloader 와 동일한 UX
        """
        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard().text().strip()
        if clipboard.startswith("http"):
            self.input_url.setText(clipboard)
            self.input_url.selectAll()

    def _on_confirm(self):
        """확인 버튼 처리"""
        url = self.input_url.text().strip()

        if not url:
            QMessageBox.warning(self, translate("AddLinkDialog", "입력 오류"),
                                translate("AddLinkDialog", "URL을 입력해 주세요."))
            return

        urls = extract_urls(url)
        if not urls:
            QMessageBox.warning(
                self, translate("AddLinkDialog", "입력 오류"),
                translate("AddLinkDialog", "올바른 URL 형식이 아닙니다.\n"
                          "http:// 또는 https:// 로 시작해야 합니다.")
            )
            return

        for link in urls:
            self.link_submitted.emit(link)
        self.accept()

    def _apply_style(self):
        """스타일 적용"""
        self.setStyleSheet(theme.qss("""
            QDialog {
                background: @surface;
            }
            QLabel#dialogLabel {
                color: @text2;
                font-size: 13px;
            }
            QLineEdit {
                background: @base;
                color: @text;
                border: 1px solid @line2;
                border-radius: 4px;
                padding: 0 10px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 1px solid @accent;
            }
            QPushButton#btnCancel {
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton#btnConfirm {
                border-radius: 4px;
                font-size: 12px;
            }
        """))