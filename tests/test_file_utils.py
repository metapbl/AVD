# 특성 테스트: utils/file_utils.py 의 문자열·길이·자식 프로세스 함수.
# 기대값은 2026-10-28 현재 코드의 동작이다 (고칠 때 이 테스트를 함께 바꾼다).
import subprocess
import sys
import unicodedata

import pytest

from utils.file_utils import (
    child_pids_using,
    format_duration,
    normalize_unicode,
)

NFC = "한글 제목"
NFD = unicodedata.normalize("NFD", NFC)


def test_normalize_unicode_nfd_to_nfc():
    # 자모 분리(NFD)는 바이트로 판정한다 — 화면에선 같아 보인다 (T9)
    assert NFD != NFC
    assert normalize_unicode(NFD) == NFC
    assert normalize_unicode(NFC) == NFC


@pytest.mark.parametrize("value", [None, 123, b"bytes"])
def test_normalize_unicode_non_str_passthrough(value):
    assert normalize_unicode(value) is value


@pytest.mark.parametrize("seconds, expected", [
    (None, "0:00"),
    (0, "0:00"),
    (-5, "0:00"),
    ("abc", "0:00"),
    (59, "0:59"),
    (59.9, "0:59"),        # float 는 버림
    (60, "1:00"),
    (3599, "59:59"),
    (3600, "1:00:00"),
    (3661, "1:01:01"),
    (36000, "10:00:00"),
])
def test_format_duration(seconds, expected):
    assert format_duration(seconds) == expected


def test_child_pids_using_picks_only_own_children():
    # 동시 다운로드 중 다른 항목의 ffmpeg 를 끄지 않는다 — 명령줄에 이 항목의 폴더 이름이 있어야 고른다
    sleep = [sys.executable, "-c", "import time; time.sleep(30)"]
    mine = subprocess.Popen([*sleep, r"C:\save\.avd_mine\T.mp4"])
    other = subprocess.Popen([*sleep, r"C:\save\.avd_other\T.mp4"])
    try:
        # venv 의 python.exe 는 실제 python 을 자식으로 한 번 더 띄워 한 명령에 PID 가 둘일 수 있다
        own, others = child_pids_using(".avd_mine"), child_pids_using(".avd_other")
        assert mine.pid in own
        assert other.pid in others
        assert not own & others
    finally:
        mine.kill()
        other.kill()
        mine.wait()
        other.wait()
