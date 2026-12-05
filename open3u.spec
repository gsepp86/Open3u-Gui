# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build definition for Open3u (Linux, macOS, Windows).

Build on the target platform with:

    pyinstaller --noconfirm --clean open3u.spec
"""

import sys
import sysconfig
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files

ROOT = Path(SPECPATH)
ASSETS = ROOT / "assets"

icon = None
if sys.platform == "win32" and (ASSETS / "icon.ico").is_file():
    icon = str(ASSETS / "icon.ico")
elif sys.platform == "darwin" and (ASSETS / "icon.icns").is_file():
    icon = str(ASSETS / "icon.icns")
elif (ASSETS / "icon.png").is_file():
    icon = str(ASSETS / "icon.png")

datas = []
for name in ("icon.png", "icon.ico", "icon.icns"):
    if (ASSETS / name).is_file():
        datas.append((str(ASSETS / name), "assets"))
datas += collect_data_files("customtkinter")

binaries = []
if sys.platform.startswith("linux"):
    # Tk links against the X client libraries: bundle them so the frozen binary
    # also starts on systems where those development packages are not installed.
    libdir = Path(sysconfig.get_config_var("LIBDIR") or "/usr/lib")
    for pattern in (
        "libxcb*.so.1",
        "libX11*.so*",
        "libXau*.so*",
        "libXdmcp*.so*",
        "libXext*.so*",
        "libXft*.so*",
        "libXrender*.so*",
        "libXinerama*.so*",
        "libXrandr*.so*",
        "libfontconfig*.so*",
        "libexpat*.so*",
    ):
        for lib in sorted(libdir.glob(pattern)):
            # keep the (possibly symlinked) soname, that is the name the loader wants
            if lib.is_file():
                binaries.append((str(lib), "."))

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=["PIL._tkinter_finder"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter.test", "pydoc_data"],
    noarchive=False,
)

pyz = PYZ(a.pure)

if sys.platform == "darwin":
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name="Open3u",
        debug=False,
        strip=False,
        upx=False,
        console=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        name="Open3u",
    )
    app = BUNDLE(
        coll,
        name="Open3u.app",
        icon=icon,
        bundle_identifier="io.github.gsepp86.open3u",
        info_plist={
            "CFBundleName": "Open3u",
            "CFBundleDisplayName": "Open3u",
            "CFBundleShortVersionString": "1.0.0",
            "CFBundleVersion": "1.0.0",
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "11.0",
        },
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name="Open3u",
        debug=False,
        strip=False,
        upx=False,
        runtime_tmpdir=None,
        console=False,
        icon=icon,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
    )
