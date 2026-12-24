# 동결(exe) 빌드의 경로 판별 — config.json 은 exe 옆 (D039).
import importlib
import sys
from pathlib import Path

import pytest

from utils import config_manager, updater

REPO_ROOT = Path(config_manager.__file__).parent.parent


@pytest.fixture
def reload_config(monkeypatch):
    yield lambda: importlib.reload(config_manager)
    monkeypatch.undo()
    importlib.reload(config_manager)


def test_config_path_source_run_is_repo_root(reload_config):
    assert reload_config().CONFIG_PATH == REPO_ROOT / "config.json"


def test_config_path_frozen_is_next_to_exe(monkeypatch, tmp_path, reload_config):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "executable", str(tmp_path / "AVD.exe"))
    assert reload_config().CONFIG_PATH == tmp_path / "config.json"


# macOS 빌드 앱은 앱 밖에 둔다 — 앱 안에 두면 다시 빌드할 때 지워진다 (F19, D110)
def test_config_path_frozen_macos_is_application_support(monkeypatch, tmp_path, reload_config):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(sys, "executable", str(tmp_path / "AVD.app" / "Contents" / "MacOS" / "AVD"))
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    assert reload_config().CONFIG_PATH == tmp_path / "home" / "Library" / "Application Support" / "AVD" / "config.json"


def test_save_creates_missing_config_folder(monkeypatch, tmp_path):
    path = tmp_path / "Application Support" / "AVD" / "config.json"
    monkeypatch.setattr(config_manager, "CONFIG_PATH", path)
    config_manager.ConfigManager()  # 첫 실행은 파일을 만든다
    assert path.is_file()


def test_failed_save_keeps_previous_config(monkeypatch, tmp_path):
    # 쓰다 죽어도 이전 설정이 남아야 한다 — 반쯤 쓴 파일이면 다음 실행 때 모든 설정이 기본값이 된다
    path = tmp_path / "config.json"
    monkeypatch.setattr(config_manager, "CONFIG_PATH", path)
    cfg = config_manager.ConfigManager()
    cfg.set("save_path", "D:/videos")

    def broken_dump(obj, f, **kw):
        f.write("{")
        raise OSError("disk full")

    monkeypatch.setattr(config_manager.json, "dump", broken_dump)
    cfg.set("save_path", "E:/other")
    monkeypatch.undo()
    monkeypatch.setattr(config_manager, "CONFIG_PATH", path)
    assert config_manager.ConfigManager().get("save_path") == "D:/videos"


# 업데이트 뒤 재시작 명령 (D041) — exe 는 argv[0] 이 exe 자신이라 빼고, 소스는 main.py 를 넘긴다
def test_restart_command_source_run(monkeypatch):
    monkeypatch.setattr(sys, "executable", r"C:\venv\python.exe")
    monkeypatch.setattr(sys, "argv", ["main.py"])
    assert updater.restart_command() == [r"C:\venv\python.exe", "main.py"]


def test_restart_command_frozen(monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\AVD\AVD.exe")
    monkeypatch.setattr(sys, "argv", [r"C:\AVD\AVD.exe"])
    assert updater.restart_command() == [r"C:\AVD\AVD.exe"]


# macOS 빌드 앱은 Finder 에서 열면 셸 PATH 를 못 본다 — 도구 폴더를 뒤에 붙인다 (F19, D111)
def test_macos_frozen_adds_tool_dirs_once(monkeypatch, tmp_path):
    import main
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("PATH", "/usr/bin:/opt/homebrew/bin")
    main.add_macos_tool_dirs()
    avd_bin = str(tmp_path / "Library" / "Application Support" / "AVD" / "bin")
    assert main.os.environ["PATH"] == f"/usr/bin:/opt/homebrew/bin:{avd_bin}:/usr/local/bin"


@pytest.mark.parametrize("frozen, platform", [(True, "win32"), (False, "darwin")])
def test_other_runs_keep_path(monkeypatch, frozen, platform):
    import main
    monkeypatch.setattr(sys, "frozen", frozen, raising=False)
    monkeypatch.setattr(sys, "platform", platform)
    monkeypatch.setenv("PATH", "/usr/bin")
    main.add_macos_tool_dirs()
    assert main.os.environ["PATH"] == "/usr/bin"
