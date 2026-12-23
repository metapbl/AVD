# AVD.spec — PyInstaller onedir 빌드 (D011, D038)
# 빌드: venv\Scripts\pyinstaller AVD.spec --noconfirm
# gaindb(LGPL)·yt_dlp 는 PYZ 에 묶지 않고 _internal\ 아래 평문 .py 로 둔다:
# gaindb 는 사용자가 교체할 수 있어야 하고, yt_dlp 는 앱이 wheel 로 교체한다.
# macOS 에서는 AVD.app 으로 묶는다 — 사용자가 자기 Mac 에서 tools/build_macos.sh 로 빌드 (F19, D106)
import re
import sys

MAC = sys.platform == "darwin"
# avd.icns 는 avd.png(512) 하나를 ic09 항목으로 담았다 — Pillow 없이 PyInstaller 가 쓰는 형식
ICON = "assets/icons/avd.icns" if MAC else "assets/icons/avd.ico"

a = Analysis(
    ["main.py"],
    datas=[
        ("gaindb/LICENSE", "gaindb"),
        ("gaindb/NOTICE", "gaindb"),
        ("gaindb/THIRD_PARTY_LICENSES", "gaindb"),
        ("assets/icons/avd.png", "assets/icons"),
        ("assets/icons/avd.ico", "assets/icons"),
        ("i18n/*.qm", "i18n"),  # 화면 번역 (F17) — .ts 는 원본이라 넣지 않는다
    ],
    module_collection_mode={"gaindb": "py", "yt_dlp": "py"},
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AVD",
    console=False,
    icon=ICON,
)
coll = COLLECT(exe, a.binaries, a.datas, name="AVD")

if MAC:
    version = re.search(r'APP_VERSION = "(.+?)"', open("utils/updater.py", encoding="utf-8").read()).group(1)
    app = BUNDLE(
        coll,
        name="AVD.app",
        icon=ICON,
        version=version,
        bundle_identifier="io.github.metapbl.avd",
        info_plist={"LSMinimumSystemVersion": "14.0", "CFBundleDisplayName": "AV Downloader"},
    )
