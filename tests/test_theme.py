# 다크·라이트 테마 — OS 팔레트 색, Windows 따라가기, 전환 (D059, D065, D094).
import re
from pathlib import Path

import pytest
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication

from models.download_item import DownloadItem, DownloadStatus
from ui import theme
from ui.download_item_widget import DownloadItemWidget
from ui.preferences_dialog import PreferencesDialog

_REPO = Path(__file__).resolve().parent.parent


@pytest.fixture
def app():
    app = QApplication.instance() or QApplication([])
    yield app
    theme.apply_theme(app, "light")  # conftest 의 시작 테마로 되돌린다


def test_every_color_name_in_ui_exists():
    # 창 QSS 의 @이름 이 테마에 없으면 그 창을 열 때 KeyError
    names = set()
    for path in (_REPO / "ui").glob("*.py"):
        if path.name != "theme.py":
            names |= set(re.findall(r"@([a-z_0-9]+)", path.read_text(encoding="utf-8")))
    for name in names:
        assert theme.color(name).startswith("#"), name


@pytest.mark.parametrize("kind", ["check", "radio"])
def test_indicator_icons_are_drawn_at_runtime(kind):
    # 2.0 은 아이콘을 실행 중 임시 폴더에 그린다 — 저장소·spec 에 테마 아이콘이 없다
    assert not QImage(str(theme.icon_path(kind))).isNull()
    assert not list((_REPO / "assets" / "icons").glob("*.svg"))


@pytest.mark.skipif(theme.high_contrast(), reason="고대비에서는 저장된 모드보다 OS 색이 먼저")
@pytest.mark.parametrize("mode", ["dark", "light"])
def test_fixed_mode_paints_that_brightness(app, mode):
    theme.apply_theme(app, mode)
    assert theme.current() == mode


def test_config_default_follows_windows():
    from utils.config_manager import DEFAULT_CONFIG
    assert DEFAULT_CONFIG["theme_mode"] == "system"


def test_ui_files_use_palette_names_only():
    # 창 코드에 색을 직접 쓰면 라이트 테마에서 안 보이는 글자가 생긴다.
    allowed = {"#c9a227", "#b03030", "#e6b800"}  # 동시 다운로드 위험 구간 색 — 테마와 무관
    for path in (_REPO / "ui").glob("*.py"):
        if path.name == "theme.py":
            continue
        code = "\n".join(
            line.split(" #")[0] if line.lstrip().startswith("#") is False else ""
            for line in path.read_text(encoding="utf-8").splitlines()
        )
        found = set(re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", code)) - allowed
        assert not found, (path.name, found)


def test_switch_changes_palette_and_notifies(app):
    theme.apply_theme(app, "dark")
    got = []
    theme.notifier.changed.connect(lambda: got.append(True))
    theme.apply_theme(app, "light")
    assert app.palette().color(app.palette().ColorRole.Window).name() == theme.color("surface")
    assert got == [True]
    theme.apply_theme(app, "light")  # 같은 테마면 다시 칠하지 않는다
    assert got == [True]


def test_item_recolors_status_on_switch(app):
    theme.apply_theme(app, "dark")
    w = DownloadItemWidget(DownloadItem(url="u", title="t"))
    w.update_status(DownloadStatus.DONE)
    assert theme.color("success2") in w.lbl_status_mark.styleSheet()
    theme.apply_theme(app, "light")
    w.refresh_theme()
    assert theme.color("success2") in w.lbl_status_mark.styleSheet()
    assert theme.color("surface") in w.styleSheet()


class _Config:
    def __init__(self, mode="system"):
        self.values = {"theme_mode": mode}

    def get(self, key, default=None):
        return self.values.get(key, default)

    def set(self, key, value):
        self.values[key] = value


@pytest.mark.parametrize("mode", ["system", "dark", "light"])
def test_preferences_shows_and_saves_mode(app, mode):
    config = _Config(mode)
    dlg = PreferencesDialog(config)
    assert dlg._theme_radios[mode].isChecked()
    other = "light" if mode != "light" else "dark"
    dlg._theme_radios[other].setChecked(True)
    dlg._on_save()
    assert config.values["theme_mode"] == other
