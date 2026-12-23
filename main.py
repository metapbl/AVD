# main.py
# 앱 진입점 - 여기서 실행이 시작됨

import os
import sys
from pathlib import Path

from PySide6.QtCore import QLocale
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
from ui.theme import apply_theme
from utils.config_manager import ConfigManager
from utils.i18n import apply_language, resolve_language
from utils.updater import APP_VERSION

# 동결 빌드에서도 main.py 는 _internal\ 에 있다고 보므로 datas 경로와 맞는다 (AVD.spec)
ICON_PATH = Path(__file__).resolve().parent / "assets" / "icons" / "avd.png"


def set_window_class_icon(window):
    """창 클래스 아이콘을 앱 아이콘으로 바꾼다 (Windows).

    Qt 는 exe 의 `IDI_ICON1` 리소스만 찾고 없으면 Windows 기본 아이콘을 넣는데,
    PyInstaller 는 아이콘을 번호 1 로 싣는다. 새 폴더에서 처음 실행할 때 작업표시줄이
    이 클래스 아이콘을 써서 기본 아이콘이 뜬다 (작업 13 실기기). 창을 띄우기 전에 부른다.
    """
    if sys.platform != "win32":
        return
    import ctypes
    user32 = ctypes.windll.user32
    user32.LoadImageW.restype = ctypes.c_void_p
    user32.SetClassLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
    ico = str(ICON_PATH.with_suffix(".ico"))
    hwnd = int(window.winId())  # 네이티브 창을 지금 만든다
    for index, metric in ((-14, 11), (-34, 49)):  # GCLP_HICON·SM_CXICON, GCLP_HICONSM·SM_CXSMICON
        size = user32.GetSystemMetrics(metric)
        hicon = user32.LoadImageW(None, ico, 1, size, size, 0x10)  # IMAGE_ICON, LR_LOADFROMFILE
        if hicon:
            user32.SetClassLongPtrW(hwnd, index, hicon)


def add_macos_tool_dirs():
    """macOS 빌드 앱은 Finder 에서 열면 셸 PATH 를 못 본다 — ffmpeg·node 를 찾을 폴더를 뒤에 붙인다 (F19, D111).

    yt-dlp·gaindb 모두 PATH 에서 찾으므로 여기 한 곳이면 된다. 빌드 스크립트가 Intel 용 ffmpeg 를 AVD bin 에 넣는다.
    """
    if not (getattr(sys, "frozen", False) and sys.platform == "darwin"):
        return
    dirs = [d for d in os.environ.get("PATH", "").split(":") if d]
    avd_bin = str(Path.home() / "Library" / "Application Support" / "AVD" / "bin")
    for d in (avd_bin, "/opt/homebrew/bin", "/usr/local/bin"):
        if d not in dirs:
            dirs.append(d)
    os.environ["PATH"] = ":".join(dirs)


def main():
    add_macos_tool_dirs()

    # 소스 실행 때 작업표시줄이 python.exe 아이콘으로 묶이지 않게 앱 ID 를 따로 준다 (D042)
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("metapbl.AVD")

    # QApplication 생성 - PySide6 앱의 필수 첫 단계
    app = QApplication(sys.argv)

    # 테마가 Fusion 스타일·팔레트·공통 위젯 스타일을 함께 건다 (ui/theme.py, D065)
    config = ConfigManager()
    apply_theme(app, config.get("theme_mode", "system"))
    apply_language(app, resolve_language(config.get("ui_language", "system"), QLocale.system().uiLanguages()[0]))

    # 앱 기본 정보 설정
    app.setApplicationName("AV Downloader")
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("AVDownloader")
    app.setWindowIcon(QIcon(str(ICON_PATH)))

    # 기본 폰트 설정
    # 글꼴 이름은 apply_language 가 언어별로 정한다 (F17 작업 8-1, D081)
    font = app.font()
    font.setPointSize(10)
    app.setFont(font)

    # 메인 윈도우 생성 및 표시
    window = MainWindow()
    set_window_class_icon(window)
    window.show()

    # 앱 이벤트 루프 시작
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
