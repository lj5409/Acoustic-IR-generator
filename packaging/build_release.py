"""Cross-platform portable release builder for Acoustic IR Generator.

Builds a PyInstaller ``onedir`` bundle (Windows ``.exe`` folder or macOS ``.app``),
runs an end-to-end ``--smoke-test`` inside the frozen binary, copies bilingual
guides into the release directory, and creates a distributable ``.zip`` plus
``.sha256`` checksum under ``release_dist/``.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BUNDLED_DOCS: tuple[tuple[str, str], ...] = (
    ("README.md", "README.md"),
    ("README.zh-CN.md", "README.zh-CN.md"),
    ("RECORDING_INSTRUCTIONS.md", "RECORDING_INSTRUCTIONS.md"),
    ("RECORDING_INSTRUCTIONS.zh-CN.md", "RECORDING_INSTRUCTIONS.zh-CN.md"),
    ("docs/NUX_OPTIMA_AIR_NAI5_NOTES.md", "docs/NUX_OPTIMA_AIR_NAI5_NOTES.md"),
    ("docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md", "docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md"),
)


def _read_project_version() -> str:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return str(data["project"]["version"])


def _platform_tag() -> str:
    machine = platform.machine().lower()
    if sys.platform == "win32":
        arch = "arm64" if "arm" in machine else "x64"
        return f"windows-{arch}"
    if sys.platform == "darwin":
        arch = "arm64" if "arm" in machine or "aarch64" in machine else "x64"
        return f"macos-{arch}"
    arch = "arm64" if "arm" in machine or "aarch64" in machine else "x64"
    return f"linux-{arch}"


def _start_here_text(version: str, platform_tag: str) -> str:
    if platform_tag.startswith("windows"):
        launch_zh = (
            "1. 将整个压缩包完整解压到任意目录（不要直接在压缩包预览窗口里双击运行）。\n"
            "2. 双击本文件夹中的 AcousticIRGenerator.exe 即可启动，无需安装 Python 或任何环境。\n"
            "3. 请勿把 AcousticIRGenerator.exe 单独拖出文件夹，它需要与同目录的 _internal 文件夹在一起。\n"
            "4. 若 Windows SmartScreen 弹出「Windows 已保护你的电脑」提示：\n"
            "   因为个人开源软件未购买付费数字签名证书，请点击「更多信息」->「仍要运行」。\n"
        )
        launch_en = (
            "1. Extract the entire ZIP archive to a folder first (do not launch directly inside a ZIP preview).\n"
            "2. Double-click AcousticIRGenerator.exe to start — no Python or command line needed.\n"
            "3. Keep AcousticIRGenerator.exe together with the _internal folder in the same directory.\n"
            "4. If Windows SmartScreen warns 'Windows protected your PC':\n"
            "   This open-source app is unsigned; click 'More info' -> 'Run anyway'.\n"
        )
    elif platform_tag.startswith("macos"):
        launch_zh = (
            "1. 解压压缩包，将 Acoustic IR Generator.app 拖入「应用程序」文件夹（或留在当前文件夹）。\n"
            "2. 首次打开若提示「无法验证开发者」或「无法打开」：\n"
            "   - 方法 A：按住 Control 键点击图标（或右键）-> 选择「打开」-> 再次点「打开」；\n"
            "   - 方法 B（macOS Sequoia 15+）：先尝试打开一次后，进入「系统设置 -> 隐私与安全性」，拉到底部点击「仍要打开」；\n"
            "   - 方法 C（终端）：运行 xattr -dr com.apple.quarantine \"Acoustic IR Generator.app\"。\n"
        )
        launch_en = (
            "1. Extract the ZIP and drag Acoustic IR Generator.app to Applications (or run it in place).\n"
            "2. On first launch, macOS Gatekeeper may warn that the developer cannot be verified:\n"
            "   - Option A: Right-click (or Control-click) the app -> Open -> Open.\n"
            "   - Option B (macOS Sequoia 15+): After attempting to open, go to System Settings -> Privacy & Security -> click 'Open Anyway'.\n"
            "   - Option C (Terminal): run xattr -dr com.apple.quarantine \"Acoustic IR Generator.app\".\n"
        )
    else:
        launch_zh = "1. 解压后运行 AcousticIRGenerator 启动桌面界面。\n"
        launch_en = "1. Extract and run AcousticIRGenerator to launch the desktop GUI.\n"

    return (
        f"Acoustic IR Generator v{version} ({platform_tag})\n"
        "============================================================\n\n"
        "【中文快速上手】\n"
        f"{launch_zh}"
        "\n推荐阅读同目录文档：\n"
        "- RECORDING_INSTRUCTIONS.zh-CN.md ：60–75 秒双轨录音指南与常见 FAQ\n"
        "- docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md ：NUX Optima Air (NAI-5) 效果器实测与增益建议\n"
        "- README.zh-CN.md ：完整功能与算法说明\n\n"
        "------------------------------------------------------------\n\n"
        "[Quick Start - English]\n"
        f"{launch_en}"
        "\nIncluded Guides:\n"
        "- RECORDING_INSTRUCTIONS.md : 60-75 s dual-track recording guide & FAQ\n"
        "- docs/NUX_OPTIMA_AIR_NAI5_NOTES.md : NUX Optima Air (NAI-5) loader behavior & gain staging\n"
        "- README.md : Full feature & algorithm overview\n"
    )


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _create_zip(stage_dir: Path, zip_path: Path) -> None:
    if zip_path.exists():
        zip_path.unlink()
    if sys.platform == "darwin":
        # Preserve macOS .app symlinks & resource metadata cleanly.
        subprocess.run(
            ["ditto", "-c", "-k", "--sequesterRsrc", "--keepParent", str(stage_dir), str(zip_path)],
            check=True,
        )
        return

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for item in sorted(stage_dir.rglob("*")):
            if item.is_file():
                arcname = Path(stage_dir.name) / item.relative_to(stage_dir)
                zf.write(item, arcname=arcname.as_posix())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build portable Acoustic IR Generator release archive.")
    parser.add_argument("--version", default=None, help="Release version without leading 'v' (defaults to pyproject.toml).")
    parser.add_argument("--skip-smoke-test", action="store_true", help="Skip running --smoke-test on the built binary.")
    args = parser.parse_args(argv)

    version = (args.version or _read_project_version()).lstrip("v")
    plat = _platform_tag()
    release_name = f"Acoustic-IR-Generator-v{version}-{plat}"

    dist_dir = ROOT / "dist"
    build_dir = ROOT / "build"
    release_root = ROOT / "release_dist"
    stage_dir = release_root / release_name
    zip_path = release_root / f"{release_name}.zip"

    env = os.environ.copy()
    env["ACOUSTIC_IR_VERSION"] = version

    print(f"==> Building {release_name} with PyInstaller...")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--distpath",
            str(dist_dir),
            "--workpath",
            str(build_dir),
            str(ROOT / "packaging" / "acoustic_ir.spec"),
        ],
        cwd=str(ROOT),
        env=env,
        check=True,
    )

    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    release_root.mkdir(parents=True, exist_ok=True)

    if sys.platform == "darwin":
        built_app = dist_dir / "Acoustic IR Generator.app"
        if not built_app.exists():
            raise FileNotFoundError(f"Expected macOS bundle not found: {built_app}")
        stage_dir.mkdir(parents=True, exist_ok=True)
        staged_app = stage_dir / built_app.name
        shutil.copytree(built_app, staged_app, symlinks=True)
        smoke_bin = staged_app / "Contents" / "MacOS" / "AcousticIRGenerator"
    else:
        built_dir = dist_dir / "AcousticIRGenerator"
        if not built_dir.exists():
            raise FileNotFoundError(f"Expected onedir output not found: {built_dir}")
        shutil.copytree(built_dir, stage_dir, symlinks=True)
        exe_name = "AcousticIRGenerator.exe" if sys.platform == "win32" else "AcousticIRGenerator"
        smoke_bin = stage_dir / exe_name

    if not args.skip_smoke_test:
        marker_file = release_root / f".smoke_{plat}.txt"
        if marker_file.exists():
            marker_file.unlink()
        print(f"==> Running smoke test: {smoke_bin} --smoke-test")
        proc = subprocess.run(
            [str(smoke_bin), "--smoke-test", "--smoke-test-out", str(marker_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        marker_text = marker_file.read_text(encoding="utf-8") if marker_file.is_file() else ""
        if marker_file.exists():
            marker_file.unlink()
        if proc.returncode != 0 or "SMOKE_TEST_OK" not in marker_text:
            print(proc.stdout)
            print(proc.stderr, file=sys.stderr)
            if marker_text:
                print(marker_text, file=sys.stderr)
            raise RuntimeError(f"Smoke test failed with exit code {proc.returncode}")
        print("==> Smoke test passed!")

    # Bundle bilingual guides alongside the portable app.
    for src_rel, dst_rel in BUNDLED_DOCS:
        src = ROOT / src_rel
        if src.is_file():
            dst = stage_dir / dst_rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    (stage_dir / "START_HERE_使用说明.txt").write_text(
        _start_here_text(version, plat),
        encoding="utf-8",
    )

    print(f"==> Creating archive: {zip_path}")
    _create_zip(stage_dir, zip_path)

    digest = _sha256_file(zip_path)
    sha_path = release_root / f"{zip_path.name}.sha256"
    sha_path.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8")

    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"==> Ready: {zip_path.name} ({size_mb:.1f} MB, SHA256={digest[:12]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
