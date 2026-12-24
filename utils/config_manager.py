# utils/config_manager.py
# 앱 설정을 JSON 파일로 저장하고 불러오는 파일

import json
import os
import sys
from pathlib import Path

from PySide6.QtCore import QStandardPaths

# 설정 파일 저장 위치 (앱 폴더 안에 config.json). exe 배포본은 exe 옆 (D039)
# macOS 빌드 앱은 앱 밖 — 앱 안에 두면 다시 빌드할 때 지워진다 (F19, D110)
if getattr(sys, "frozen", False) and sys.platform == "darwin":
    CONFIG_PATH = Path.home() / "Library" / "Application Support" / "AVD" / "config.json"
else:
    CONFIG_PATH = (
        Path(sys.executable).parent if getattr(sys, "frozen", False)
        else Path(__file__).parent.parent
    ) / "config.json"

# 기본 설정값
DEFAULT_CONFIG = {
    # 기본 저장 경로: Windows 가 정한 다운로드 폴더 (사용자가 옮겼으면 옮긴 위치)
    "save_path"         : str(Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation))),
    "max_concurrent"    : 2,       # 동시 다운로드 최대 개수
    "last_chosen_ext"   : "",      # FormatSelectDialog 가 기억하는 직전 선택 확장자
    "last_chosen_format_id": "",   # 직전에 고른 고정 행(최고 화질·최고 호환·MP3·M4A), 아니면 ""
    "auto_update_ytdlp" : True,    # yt-dlp 자동 업데이트 여부
    "theme_mode"        : "system",  # 화면 테마 (system=Windows 따라가기 / dark / light)
    "ui_language"       : "system",  # 화면 언어 (system=OS 따라가기 / en / ko / zh_CN / ja / es / ru, F17)
    "mp3_gain_enabled"  : False,   # MP3 다운로드 시 음량 정규화 여부
    "mp3_gain_db"       : 89.0,    # 목표 음량 (dB). 75.0~105.0 범위, 기본 89.0
    # 로그인 쿠키 출처 (F15, D079·D080) — 출처·경로만 저장하고 쿠키 값은 저장하지 않는다
    "cookie_source"     : "none",     # none / firefox / file
    "cookie_file"       : "",         # 사용자가 내보낸 cookies.txt 경로
    "window_geometry"   : "",      # 주 창 크기·위치 (QMainWindow.saveGeometry 의 base64)
}


class ConfigManager:
    """앱 설정을 관리하는 클래스"""

    def __init__(self):
        self._config = {}
        self.load()

    def load(self):
        """설정 파일을 불러옴. 없으면 기본값으로 생성"""
        if CONFIG_PATH.exists():
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                # 기본값 기준으로 병합 (새로 추가된 키 누락 방지)
                self._config = {**DEFAULT_CONFIG, **saved}
            except Exception:
                # 파일이 손상된 경우 기본값으로 초기화
                self._config = DEFAULT_CONFIG.copy()
        else:
            self._config = DEFAULT_CONFIG.copy()
            self.save()  # 최초 실행 시 파일 생성

    def save(self):
        """현재 설정을 파일에 저장. 임시 파일에 다 쓴 뒤 바꿔 끼워, 쓰다 죽어도 이전 파일이 남는다"""
        try:
            CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
            tmp = CONFIG_PATH.with_name(CONFIG_PATH.name + ".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self._config, f, ensure_ascii=False, indent=4)
            os.replace(tmp, CONFIG_PATH)
        except Exception as e:
            print(f"[ConfigManager] 설정 저장 실패: {e}")

    def get(self, key: str, fallback=None):
        """설정값 읽기"""
        return self._config.get(key, fallback)

    def set(self, key: str, value):
        """설정값 쓰기 후 자동 저장"""
        self._config[key] = value
        self.save()
