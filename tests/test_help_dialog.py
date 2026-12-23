# 도움말 창 (F18, D098·D100~D103) — 단축키·버튼으로 여는 비모달 창 하나, 왼쪽 주제 목록.
import re
from pathlib import Path

import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog

from ui import theme
from ui.help_dialog import TOPICS, HelpDialog
from ui.main_window import MainWindow
from utils.i18n import apply_language

LANGS = ["ko", "en", "zh_CN", "ja", "es", "ru"]
I18N = Path(__file__).resolve().parent.parent / "i18n"


def _app():
    return QApplication.instance() or QApplication([])


def _helps(window):
    return window.findChildren(HelpDialog)


def _press_help_key(window):
    # 키 이벤트는 창이 활성일 때만 닿아 전체 실행에서 흔들린다 — 등록된 단축키를 직접 누른다
    key = QKeySequence(Qt.Key.Key_F1)  # 모든 OS (D103)
    (shortcut,) = [s for s in window.findChildren(QShortcut) if s.key() == key]
    shortcut.activated.emit()


def test_help_shortcut_opens_help_without_blocking_main_window():
    _app()
    window = MainWindow()
    window.show()
    _press_help_key(window)
    (dlg,) = _helps(window)
    assert dlg.isVisible()
    assert not dlg.isModal()
    assert QApplication.activeModalWidget() is None
    window.close()
    assert not dlg.isVisible()  # 주 창과 함께 닫힌다


def test_button_opens_help_and_second_open_reuses_it():
    _app()
    window = MainWindow()
    window.show()
    window.btn_help.click()
    _press_help_key(window)
    window.btn_help.click()
    (dlg,) = _helps(window)
    assert dlg.isVisible()
    dlg.close()


def test_help_does_nothing_while_modal_dialog_is_open():
    app = _app()
    window = MainWindow()
    window.show()
    modal = QDialog(window)
    modal.setModal(True)
    modal.open()
    app.processEvents()
    try:
        window._on_help()
        assert _helps(window) == []
    finally:
        modal.close()


def test_opens_on_quick_start_and_arrow_keys_reach_every_topic():
    _app()
    dlg = HelpDialog()
    dlg.show()
    assert len(TOPICS) == 9
    assert dlg.topics.currentRow() == 0
    seen = {dlg.browser.toPlainText()}
    for _ in range(len(TOPICS) - 1):
        QTest.keyClick(dlg.topics, Qt.Key.Key_Down)
        seen.add(dlg.browser.toPlainText())
    assert dlg.topics.currentRow() == len(TOPICS) - 1
    assert len(seen) == len(TOPICS)  # 주제마다 다른 글
    QTest.keyClick(dlg, Qt.Key.Key_Escape)
    assert not dlg.isVisible()


@pytest.mark.parametrize("lang", LANGS)
def test_window_fits_screen_in_every_language(lang):
    app = _app()
    try:
        apply_language(app, lang)
        dlg = HelpDialog()
        dlg.show()
        app.processEvents()
        assert dlg.frameGeometry().height() <= dlg.screen().availableGeometry().height()
        # 목록 이름이 잘리지 않는다
        assert dlg.topics.width() >= dlg.topics.sizeHintForColumn(0)
        dlg.close()
    finally:
        apply_language(app, "ko")


def test_language_and_theme_switch_keep_selected_topic():
    app = _app()
    dlg = HelpDialog()
    dlg.show()
    dlg.topics.setCurrentRow(4)
    try:
        apply_language(app, "en")
        app.processEvents()
        assert dlg.windowTitle() == "Help"
        assert dlg.topics.currentRow() == 4
        assert not re.search("[가-힣]", dlg.browser.toPlainText())
        before = dlg.browser.toHtml()
        theme.apply_theme(app, "dark")
        app.processEvents()
        assert dlg.topics.currentRow() == 4
        assert dlg.browser.toHtml() != before  # 링크·글자 색을 다시 칠했다
    finally:
        theme.apply_theme(app, "light")
        apply_language(app, "ko")
        dlg.close()


def _ts_sources(context):
    text = (I18N / "avd_en.ts").read_text(encoding="utf-8")
    block = re.search(rf"<name>{re.escape(context)}</name>(.*?)</context>", text, re.DOTALL)
    return set() if block is None else {
        s.replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        for s in re.findall(r"<source>(.*?)</source>", block.group(1), re.DOTALL)
    }


def test_screen_names_in_help_are_real_screen_texts():
    # 도움말은 화면 이름을 직접 쓰지 않고 화면의 번역 문구를 그대로 끼워 넣는다 (help.md §2)
    # .ts 에는 도움말 자신의 QT_TRANSLATE_NOOP 도 들어가므로, 도움말 밖 화면 코드에 같은 문구가 있는지도 본다
    root = I18N.parent
    screen_code = "".join(
        p.read_text(encoding="utf-8") for d in ("ui", "core") for p in (root / d).glob("*.py")
        if p.name != "help_dialog.py"
    )
    for _title, _body, names in TOPICS.values():
        for context, source in names:
            assert source in _ts_sources(context), (context, source)
            assert f'"{source}"' in screen_code, (context, source)


@pytest.mark.parametrize("lang", LANGS)
def test_help_shows_screen_names_as_translated_on_screen(lang):
    from PySide6.QtCore import QCoreApplication
    app = _app()
    try:
        apply_language(app, lang)
        dlg = HelpDialog()
        for row, (_title, _body, names) in enumerate(TOPICS.values()):
            dlg.topics.setCurrentRow(row)
            text = dlg.browser.toPlainText()
            for context, source in names:
                assert QCoreApplication.translate(context, source) in text, (lang, source)
    finally:
        apply_language(app, "ko")


@pytest.fixture
def mac(monkeypatch):
    # macOS 흉내: 메뉴 막대를 만들고, 시스템 도움말 메뉴 등록은 호출만 기록한다
    from ui import main_window as mw

    calls = []
    monkeypatch.setattr(mw.sys, "platform", "darwin")
    monkeypatch.setattr(mw, "register_macos_help_menu", lambda title: calls.append(title) or True)
    return calls


def _menu_help(window):
    (menu,) = [a.menu() for a in window.menuBar().actions() if a.menu()]
    return menu


def test_macos_help_menu_opens_help(mac):
    _app()
    window = MainWindow()
    window.show()
    menu = _menu_help(window)
    (action,) = menu.actions()
    assert (menu.title(), action.text()) == ("도움말", "AV Downloader 도움말")
    # macOS 에서 F1 은 메뉴 항목의 단축키여야 눌린다 (Mac 실기: 창의 QShortcut 은 안 됨, GainDB 는 됨).
    # 같은 키를 창에도 두면 둘 다 안 눌린다
    assert action.shortcut() == QKeySequence(Qt.Key.Key_F1)
    assert [s for s in window.findChildren(QShortcut) if s.key() == QKeySequence(Qt.Key.Key_F1)] == []
    action.trigger()
    (dlg,) = _helps(window)
    assert dlg.isVisible()
    window.close()


def test_macos_help_menu_does_nothing_while_modal_dialog_is_open(mac):
    app = _app()
    window = MainWindow()
    window.show()
    modal = QDialog(window)
    modal.setModal(True)
    modal.open()
    app.processEvents()
    try:
        _menu_help(window).actions()[0].trigger()
        assert _helps(window) == []
    finally:
        modal.close()
        window.close()


def test_macos_help_menu_is_registered_when_window_activates(mac):
    # ⇧⌘/ 는 시스템이 먼저 받는다 — 시스템 도움말 메뉴로 알려야 이 메뉴가 열린다 (D103)
    app = _app()
    window = MainWindow()
    window.isActiveWindow = lambda: True
    try:
        app.sendEvent(window, QEvent(QEvent.Type.ActivationChange))
        app.processEvents()
        assert mac[-1:] == ["도움말"]
        apply_language(app, "en")  # 언어를 바꾸면 환경설정 창을 닫으며 주 창이 다시 활성화된다
        app.sendEvent(window, QEvent(QEvent.Type.ActivationChange))
        app.processEvents()
        assert mac[-1] == "Help"
        assert _menu_help(window).actions()[0].text() == "AV Downloader Help"
    finally:
        apply_language(app, "ko")
        window.close()


def test_no_menu_bar_on_windows(monkeypatch):
    from ui import main_window as mw

    monkeypatch.setattr(mw.sys, "platform", "win32")
    _app()
    window = MainWindow()
    assert window.menuBar().actions() == []
    window.close()


def test_keys_topic_lists_f1_and_macos_help_menu(monkeypatch):
    from ui import help_dialog as hd

    _app()
    monkeypatch.setattr(hd.sys, "platform", "win32")
    assert "<b>F1</b>" in hd._keys_html() and "도움말 메뉴" not in hd._keys_html()
    monkeypatch.setattr(hd.sys, "platform", "darwin")
    assert "<b>F1</b>" in hd._keys_html() and "도움말 메뉴" in hd._keys_html()
