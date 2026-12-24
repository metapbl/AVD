# utils/file_utils.py
# 파일 경로, 이름, 확장자 관련 유틸리티 함수 모음

import logging
import os
import re
import shutil
import threading
import time
import unicodedata
from pathlib import Path

_move_lock = threading.Lock()


def normalize_unicode(text: str) -> str:
    """
    문자열을 유니코드 NFC 로 정규화한다.

    SoundCloud · macOS 등 일부 소스에서 한글이 NFD(자모 분리, U+1100~U+11FF)
    로 들어오는 경우가 있다. Windows 탐색기·일부 콘솔 폰트는 NFD 를 NFC 처럼
    합쳐 그려주기 때문에 표시상 같아 보이지만, 바이트 수준에서는 분해되어
    있어 ID3 태그·파일명에서 글자 깨짐을 유발한다. 모든 진입 지점에서
    이 함수를 통과시켜 NFC 로 통일한다.

    None / 비문자열은 안전하게 원형 반환.
    """
    if not isinstance(text, str):
        return text
    return unicodedata.normalize("NFC", text)


def normalize_info_dict(info):
    """
    yt-dlp 가 반환한 info dict 의 모든 문자열 값을 재귀적으로 NFC 로 정규화.

    dict · list · 문자열만 재귀하며, bytes / 숫자 / None 등은 그대로 둔다.
    bytes 는 raw 응답일 수 있어 decode 시도하지 않는다.
    """
    if isinstance(info, dict):
        return {k: normalize_info_dict(v) for k, v in info.items()}
    if isinstance(info, list):
        return [normalize_info_dict(v) for v in info]
    if isinstance(info, str):
        return normalize_unicode(info)
    return info


def ensure_dir(path: str) -> str:
    """
    경로가 존재하지 않으면 폴더를 생성
    생성된(또는 기존) 경로 문자열 반환
    """
    Path(path).mkdir(parents=True, exist_ok=True)
    return path


def move_unique(src: str, save_dir: str) -> str:
    """
    완료된 파일을 저장 폴더로 옮기고 최종 경로를 반환한다 (D054, D056).
    같은 이름이 있으면 "제목 (1).ext" 처럼 번호를 붙이고 기존 파일은 건드리지 않는다.

    "x" 모드로 이름을 먼저 차지하므로 동시에 옮기는 항목끼리 덮어쓰지 않는다.
    실패하면 차지한 빈 파일을 지우고 예외를 그대로 던진다 (src 는 그대로 남음).
    """
    source = Path(src)
    counter = 0
    # Windows 는 replace 중인 이름을 다른 스레드가 열려 하면 replace 를 WinError 5 로 거부한다
    with _move_lock:
        while True:
            name = f"{source.stem} ({counter}){source.suffix}" if counter else source.name
            target = Path(save_dir) / name
            try:
                open(target, "x").close()
            except FileExistsError:
                counter += 1
                continue
            try:
                os.replace(source, target)
            except OSError:
                target.unlink(missing_ok=True)
                raise
            return str(target)


def sweep_stale_temp_dirs(save_dir: str) -> None:
    """
    강제 종료로 남은 항목별 임시 폴더(.avd_*)를 지운다 (D056).
    실행 중인 다른 인스턴스의 작업을 지우지 않도록 수정한 지 1일이 지난 것만 대상이다.
    """
    if not save_dir:
        return
    cutoff = time.time() - 86400
    for path in Path(save_dir).glob(".avd_*"):
        try:
            if path.is_dir() and path.stat().st_mtime < cutoff:
                shutil.rmtree(path, ignore_errors=True)
        except OSError:
            pass


def format_file_size(bytes_size: int) -> str:
    """
    바이트 수를 사람이 읽기 쉬운 문자열로 변환
    예: 1048576 → "1.00 MB"
    """
    if bytes_size <= 0:
        from PySide6.QtCore import QCoreApplication
        return QCoreApplication.translate("FileUtils", "알 수 없음")

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_size < 1024:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024

    return f"{bytes_size:.2f} PB"


def format_duration(seconds: float | None) -> str:
    """
    초 단위 영상 길이를 시:분:초 형태로 변환
    예: 3661 → "1:01:01"

    yt-dlp 의 duration 은 영상에 따라 int 또는 float 로 반환되며,
    라이브/일부 플랫폼에서는 None 일 수도 있다. 경계에서 정규화한다.
    """
    if seconds is None:
        return "0:00"
    try:
        total = int(seconds)
    except (TypeError, ValueError):
        return "0:00"
    if total <= 0:
        return "0:00"

    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60

    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def strip_ansi(text: str) -> str:
    """
    yt-dlp 가 진행률 메시지에 섞어 보내는 ANSI 컬러 이스케이프 시퀀스를 제거한다.
    CLI 에서는 색상 표시지만 GUI 의 QLabel 은 해석하지 못해
    □[0;32m 처럼 깨져 보인다. 출구(워커 → GUI) 단계에서 한 번 통과시킨다.
    """
    if not text:
        return text
    return _ANSI_ESCAPE_RE.sub("", text)


def open_folder(path: str):
    """
    해당 경로를 Windows 탐색기(macOS 는 Finder)로 열기 (D081)
    """
    import subprocess
    import sys
    if sys.platform == "darwin":
        if os.path.exists(path):
            subprocess.run(["open", "-R", path] if os.path.isfile(path) else ["open", path], check=False)
    elif os.path.isfile(path):
        # 파일이면 해당 파일을 탐색기에서 선택한 채로 열기
        subprocess.run(["explorer", "/select,", path], check=False)  # explorer 는 성공해도 1 을 돌려줄 수 있다
    elif os.path.isdir(path):
        # 폴더면 그냥 열기
        subprocess.run(["explorer", path], check=False)


def open_file(path: str):
    """
    파일을 OS 기본 앱으로 열기 (D049). 파일이 없으면 아무것도 하지 않는다
    """
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QDesktopServices
    if os.path.isfile(path):
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))


# ── 자식 프로세스 정리 헬퍼 ─────────────────────────────────
# yt-dlp 는 다운로드/후처리 과정에서 ffmpeg 를 자식 프로세스로 띄운다.
# 사용자가 취소를 누른 직후에도 이 자식이 살아 있으면 Windows 의 파일
# 잠금 때문에 임시 폴더 삭제가 실패한다.
#
# 동시 다운로드 중 다른 워커의 자식까지 죽이면 그쪽 다운로드가 망가지므로,
# 명령줄에 이 항목의 임시 폴더 이름(.avd_무작위)이 들어간 프로세스만 고른다.
# 이 항목의 ffmpeg 는 모두 그 폴더의 파일을 다룬다.

_psutil_logger = logging.getLogger(__name__)


def child_pids_using(marker: str) -> set[int]:
    """
    명령줄 인자에 marker 가 들어간, 우리 파이썬 프로세스의 자손 PID 집합.

    psutil 이 없거나 (선택 의존성) 조회가 실패하면 빈 집합을 반환한다.
    """
    try:
        import psutil
    except ImportError:
        _psutil_logger.warning(
            "psutil 이 설치되어 있지 않아 자식 프로세스 추적을 건너뜁니다."
        )
        return set()

    try:
        children = psutil.Process(os.getpid()).children(recursive=True)
    except psutil.Error:
        return set()
    pids = set()
    for child in children:
        try:
            if any(marker in arg for arg in child.cmdline()):
                pids.add(child.pid)
        except psutil.Error:
            # NoSuchProcess / AccessDenied — 이미 끝났거나 볼 수 없음
            continue
    return pids


def terminate_pids(pids: set[int], grace_seconds: float = 5.0) -> None:
    """
    주어진 PID 집합의 프로세스들을 우아하게 종료시킨다.

    먼저 terminate() 로 SIGTERM 상당의 신호를 보내고, grace_seconds 안에
    종료되지 않으면 kill() 로 강제 종료한다. 동시에 여러 PID 를 처리하므로
    개별 PID 의 wait 가 직렬로 누적되지 않도록 일괄 terminate 후 일괄 wait
    하는 패턴을 쓴다.

    psutil 미설치 / 빈 집합 / 이미 죽은 PID 는 조용히 통과한다.
    """
    if not pids:
        return

    try:
        import psutil
    except ImportError:
        return

    procs: list = []
    for pid in pids:
        try:
            procs.append(psutil.Process(pid))
        except psutil.NoSuchProcess:
            continue
        except psutil.Error:
            continue

    # 1단계: 일괄 terminate
    for p in procs:
        try:
            p.terminate()
        except psutil.Error:
            pass

    # 2단계: 일괄 대기
    _gone, alive = psutil.wait_procs(procs, timeout=grace_seconds)

    # 3단계: 여전히 살아 있으면 강제 종료
    for p in alive:
        try:
            p.kill()
        except psutil.Error:
            pass
