# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for portable Acoustic IR Generator desktop builds."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve().parent
APP_VERSION = os.environ.get("ACOUSTIC_IR_VERSION", "1.0.0").lstrip("v")

datas = []
binaries = []
hiddenimports = [
    "matplotlib.backends.backend_tkagg",
    "soundfile",
    "sounddevice",
    "acoustic_ir.gui",
    "acoustic_ir.cli",
    "acoustic_ir.dsp_filters",
    "acoustic_ir.dsp_legacy",
    "acoustic_ir.dsp_merged",
    "acoustic_ir.dsp_octave",
    "acoustic_ir.analysis",
    "acoustic_ir.audition",
    "acoustic_ir.i18n",
    "acoustic_ir.io",
    "acoustic_ir.models",
    "acoustic_ir.registry",
    "acoustic_ir.service",
]

for pkg in ("_soundfile_data", "_sounddevice_data"):
    try:
        pkg_datas, pkg_binaries, pkg_hidden = collect_all(pkg)
        datas += pkg_datas
        binaries += pkg_binaries
        hiddenimports += pkg_hidden
    except Exception:
        pass

excludes = [
    "fastapi",
    "uvicorn",
    "starlette",
    "pydantic",
    "pydantic_core",
    "multipart",
    "python_multipart",
    "pytest",
    "_pytest",
    "pluggy",
    "PyQt5",
    "PyQt6",
    "PySide2",
    "PySide6",
    "IPython",
    "jupyter",
    "notebook",
    "pandas",
    "sphinx",
    "docutils",
    "tornado",
]

a = Analysis(
    [str(ROOT / "packaging" / "launch_gui.py")],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AcousticIRGenerator",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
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
    upx_exclude=[],
    name="AcousticIRGenerator",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="Acoustic IR Generator.app",
        icon=None,
        bundle_identifier="io.github.lj5409.acoustic-ir-generator",
        version=APP_VERSION,
        info_plist={
            "CFBundleDisplayName": "Acoustic IR Generator",
            "CFBundleName": "Acoustic IR Generator",
            "CFBundleShortVersionString": APP_VERSION,
            "CFBundleVersion": APP_VERSION,
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "12.0",
        },
    )
