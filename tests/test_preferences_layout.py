"""환경설정 창 — 왼쪽 목록 + 오른쪽 페이지 (D090)."""
import sys

import pytest
from PySide6.QtWidgets import QApplication

from ui.preferences_dialog import PreferencesDialog
from utils.config_manager import DEFAULT_CONFIG
from utils.i18n import LANGUAGES, apply_language

MAX_HEIGHT = 500


class _Config(dict):
    def get(self, key, default=None):
        return super().get(key, default)

    def set(self, key, value):
        self[key] = value


@pytest.fixture
def app():
    return QApplication.instance() or QApplication([])


def _shown(app, **overrides):
    dlg = PreferencesDialog(_Config({**DEFAULT_CONFIG, **overrides}))
    dlg.show()
    app.processEvents()
    return dlg


def test_nav_lists_four_pages_starting_at_general(app):
    dlg = _shown(app)
    assert [dlg.nav.item(i).text() for i in range(dlg.nav.count())] == ["일반", "다운로드", "MP3 음량", "로그인 쿠키"]
    assert dlg.nav.currentRow() == 0
    assert dlg.input_path.isVisible() and dlg.combo_language.isVisible() and dlg.chk_auto_update.isVisible()


@pytest.mark.parametrize("row, shown, hidden", [
    (1, "slider_concurrent", "input_path"),
    (2, "chk_gain", "slider_concurrent"),
    (3, "input_cookie_file", "chk_gain"),
])
def test_choosing_a_page_shows_only_its_settings(app, row, shown, hidden):
    dlg = _shown(app, cookie_source="file")
    dlg.nav.setCurrentRow(row)
    app.processEvents()
    assert getattr(dlg, shown).isVisible()
    assert not getattr(dlg, hidden).isVisible()


def test_window_is_short_and_does_not_jump(app):
    dlg = _shown(app)
    size = dlg.size()
    assert size.height() <= MAX_HEIGHT
    for row in range(dlg.nav.count()):
        dlg.nav.setCurrentRow(row)
        dlg.chk_gain.setChecked(not dlg.chk_gain.isChecked())
        dlg._cookie_radios["file"].setChecked(True)
        app.processEvents()
        assert dlg.size() == size
        dlg._cookie_radios["none"].setChecked(True)
        app.processEvents()
        assert dlg.size() == size


@pytest.mark.parametrize("lang", sorted(LANGUAGES))
def test_every_language_fits(app, lang):
    apply_language(app, lang)
    dlg = _shown(app, mp3_gain_enabled=True, cookie_source="file")
    assert dlg.height() <= MAX_HEIGHT
    room = dlg.nav.viewport().width()
    for i in range(dlg.nav.count()):
        text = dlg.nav.item(i).text()
        assert dlg.nav.fontMetrics().horizontalAdvance(text) + 16 <= room, text  # 16: 항목 좌우 여백


# ── 세 버튼 "확인 · 취소 · 적용" (D091) ──

def _buttons_left_to_right(dlg):
    from PySide6.QtWidgets import QPushButton

    buttons = [b for b in dlg.findChildren(QPushButton) if b.objectName() in ("btnConfirm", "btnCancel", "btnApply")]
    return [b.text() for b in sorted(buttons, key=lambda b: b.mapTo(dlg, b.rect().topLeft()).x())]


def test_buttons_are_ok_cancel_apply_and_enter_is_ok(app):
    dlg = _shown(app)
    assert _buttons_left_to_right(dlg) == ["확인", "취소", "적용"]
    assert dlg.btn_ok.isDefault()


def test_apply_is_enabled_only_while_something_changed(app):
    dlg = _shown(app)
    assert not dlg.btn_apply.isEnabled()
    dlg.chk_auto_update.toggle()
    assert dlg.btn_apply.isEnabled()
    dlg.chk_auto_update.toggle()  # 원래대로 되돌리면 다시 꺼진다
    assert not dlg.btn_apply.isEnabled()


def test_out_of_range_saved_value_does_not_enable_apply(app):
    # 옛 설정 파일의 범위 밖 값은 화면이 고쳐 보여줄 뿐 사용자가 바꾼 것이 아니다
    dlg = _shown(app, max_concurrent=99, mp3_gain_db=200.0, ui_language="xx")
    assert not dlg.btn_apply.isEnabled()


def test_apply_saves_and_keeps_the_window_open(app):
    config = _Config(DEFAULT_CONFIG)
    dlg = PreferencesDialog(config)
    dlg.show()
    saved = []
    dlg.settings_saved.connect(saved.append)
    before = config["auto_update_ytdlp"]
    dlg.chk_auto_update.toggle()
    dlg.btn_apply.click()
    assert config["auto_update_ytdlp"] is (not before)
    assert saved and dlg.isVisible() and not dlg.btn_apply.isEnabled()


def test_cancel_after_apply_keeps_what_was_applied(app):
    config = _Config(DEFAULT_CONFIG)
    dlg = PreferencesDialog(config)
    dlg.show()
    dlg.slider_concurrent.setValue(3)
    dlg.btn_apply.click()
    dlg.btn_cancel.click()
    assert config["max_concurrent"] == 3 and not dlg.isVisible()


def test_theme_change_redraws_open_window_on_same_page(app):
    from ui import theme

    theme.apply_theme(app, "light")  # 다른 테스트가 남긴 테마와 상관없이 실제로 바뀌게
    dlg = _shown(app)
    dlg.nav.setCurrentRow(3)
    old_nav = dlg.nav
    size = dlg.size()
    try:
        theme.apply_theme(app, "dark")
        for _ in range(3):
            app.processEvents()
        assert dlg.nav is not old_nav and dlg.nav.currentRow() == 3 and dlg.isVisible()
        assert dlg.size() == size  # 다시 그린 뒤에도 창이 납작해지지 않는다 (실기에서 발견)
    finally:
        theme.apply_theme(app, "light")
        dlg.close()  # 모달 창이 남으면 뒤 테스트의 activeModalWidget 가드가 막힌다 (T42)


def test_redraw_keeps_values_being_edited(app):
    # 테마 "시스템" 에서 창을 연 채 Windows 밝기 모드가 바뀌면 다시 그려진다 — 입력 중인 값이 남아야 한다
    from ui import theme

    theme.apply_theme(app, "light")
    dlg = _shown(app)
    dlg.input_path.setText("D:/edited")
    dlg.chk_gain.setChecked(True)
    try:
        theme.apply_theme(app, "dark")
        for _ in range(3):
            app.processEvents()
        assert dlg.input_path.text() == "D:/edited"
        assert dlg.chk_gain.isChecked()
        assert dlg.btn_apply.isEnabled()  # 아직 저장 안 한 값이니 적용할 수 있다
    finally:
        theme.apply_theme(app, "light")
        dlg.close()  # 모달 창이 남으면 뒤 테스트의 activeModalWidget 가드가 막힌다 (T42)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows DWM 제목 표시줄")
def test_title_bar_follows_theme_applied_while_open(app):
    # 라이트로 적용했다가 다크로 적용하면 열린 환경설정 창의 제목 표시줄이 흰색으로 남았다 (실기, T37)
    import ctypes

    from ui import theme

    def dark_title_bar(widget):
        value = ctypes.c_int(-1)
        ctypes.windll.dwmapi.DwmGetWindowAttribute(int(widget.winId()), 20, ctypes.byref(value), 4)
        return value.value

    theme.apply_theme(app, "dark")
    dlg = _shown(app)
    try:
        for mode, expected in (("light", 0), ("dark", 1)):
            theme.apply_theme(app, mode)
            for _ in range(5):
                app.processEvents()
            assert dark_title_bar(dlg) == expected, mode
    finally:
        theme.apply_theme(app, "light")
        dlg.close()  # 모달 창이 남으면 뒤 테스트의 activeModalWidget 가드가 막힌다 (T42)


def test_closed_preferences_windows_do_not_pile_up(app, tmp_path, monkeypatch):
    # 닫은 창이 메인 창 밑에 남아 테마·언어가 바뀔 때마다 다시 그려졌다 (명세 검토 지적)
    from PySide6.QtCore import QCoreApplication, QEvent

    from ui import main_window as mw
    from utils import config_manager

    monkeypatch.setattr(config_manager, "CONFIG_PATH", tmp_path / "config.json")
    window = mw.MainWindow()

    class Dialog(PreferencesDialog):
        def exec(self):
            return 0

    monkeypatch.setattr(mw, "PreferencesDialog", Dialog)
    for _ in range(3):
        window._on_preferences()
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    assert window.findChildren(PreferencesDialog) == []


def test_rebuild_scheduled_then_window_deleted_does_nothing(app, monkeypatch):
    # 다시 그리기를 예약한 뒤 창이 지워지면 예약도 취소된다 (지워진 위젯을 건드려 RuntimeError 가 나던 것)
    import shiboken6

    errors = []
    monkeypatch.setattr(sys, "excepthook", lambda *exc: errors.append(exc))
    dlg = _shown(app)
    dlg._schedule_rebuild()
    shiboken6.delete(dlg)
    app.processEvents()
    assert errors == []


def test_high_contrast_disables_theme_choice(app, monkeypatch):
    # PRD F6 — 고대비에서는 OS 색이 먼저라 테마 선택을 끄고 이유를 보인다 (D094)
    from ui import theme

    monkeypatch.setattr(theme, "high_contrast", lambda: True)
    dlg = _shown(app)
    assert not any(r.isEnabled() for r in dlg._theme_radios.values())
    assert dlg.lbl_contrast_note.isVisible()
    assert dlg.lbl_contrast_note.text() == "고대비가 켜져 있습니다. 시스템 설정에서 바꾸세요."


def test_theme_choice_enabled_without_high_contrast(app, monkeypatch):
    from ui import theme

    monkeypatch.setattr(theme, "high_contrast", lambda: False)
    dlg = _shown(app)
    assert all(r.isEnabled() for r in dlg._theme_radios.values())
    assert dlg.lbl_contrast_note.isHidden()


def test_high_contrast_turned_on_while_open(app, monkeypatch):
    from ui import theme

    monkeypatch.setattr(theme, "high_contrast", lambda: False)
    dlg = _shown(app)
    monkeypatch.setattr(theme, "high_contrast", lambda: True)
    theme.notifier.changed.emit()  # OS 가 고대비를 켜면 테마가 다시 칠하며 알린다
    for _ in range(3):
        app.processEvents()
    assert not any(r.isEnabled() for r in dlg._theme_radios.values())
    assert dlg.lbl_contrast_note.isVisible()
