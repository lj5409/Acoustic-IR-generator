"""Frozen-friendly desktop launcher for Acoustic IR Generator.

Supports ``--smoke-test`` to verify DSP, WAV I/O (libsndfile), audio device
discovery (PortAudio), and matplotlib plotting inside a packaged executable
without requiring an interactive desktop session.
"""

from __future__ import annotations

import os
import sys
import tempfile
import traceback
from pathlib import Path


def _run_smoke_test(marker_path: Path | None = None) -> int:
    """Verify critical native libraries and core DSP pipeline inside frozen builds."""
    import tkinter  # noqa: F401 - verify Tcl/Tk is bundled without opening a window
    import matplotlib

    matplotlib.use("Agg")
    import numpy as np
    import sounddevice as sd
    import soundfile as sf

    from acoustic_ir.models import GenerationRequest
    from acoustic_ir.service import run_generation_job

    # Verify PortAudio loads cleanly (CI runners may have zero audio devices).
    _ = sd.query_devices()

    fs = 48000
    duration_sec = 6.0
    n = int(fs * duration_sec)
    t = np.arange(n, dtype=np.float64) / fs
    rng = np.random.default_rng(42)
    piezo = 0.25 * (
        np.sin(2.0 * np.pi * 110.0 * t)
        + 0.6 * np.sin(2.0 * np.pi * 220.0 * t)
        + 0.4 * np.sin(2.0 * np.pi * 440.0 * t)
        + 0.2 * np.sin(2.0 * np.pi * 1320.0 * t)
        + 0.08 * rng.standard_normal(n)
    )
    # Mild synthetic acoustic body coloring for the reference mic track.
    kernel = np.zeros(64, dtype=np.float64)
    kernel[0] = 0.85
    kernel[4] = 0.22
    kernel[11] = -0.10
    mic = np.convolve(piezo, kernel, mode="same")

    with tempfile.TemporaryDirectory(prefix="acoustic_ir_smoke_") as tmp:
        tmp_path = Path(tmp)
        piezo_wav = tmp_path / "piezo.wav"
        mic_wav = tmp_path / "mic.wav"
        out_dir = tmp_path / "out"
        sf.write(str(piezo_wav), piezo, fs, subtype="PCM_24")
        sf.write(str(mic_wav), mic, fs, subtype="PCM_24")

        req = GenerationRequest(
            piezo_path=piezo_wav,
            mic_path=mic_wav,
            output_dir=out_dir,
            selected_variants=["merged", "vic_orig"],
            ir_length=1024,
            target_sample_rate=48000,
            bit_depth="PCM_24",
            smoothing=1.0 / 3.0,
            normalization="peak_095",
            export_previews=True,
        )
        result = run_generation_job(req)
        if not result.preflight.ok:
            raise RuntimeError(f"Smoke test preflight failed: {result.preflight.errors}")
        ok_ids = [o.spec.id for o in result.outcomes if o.status == "ok"]
        if "merged" not in ok_ids or "vic_orig" not in ok_ids:
            raise RuntimeError(f"Smoke test expected merged & vic_orig OK, got: {ok_ids}")
        if not (out_dir / "comparison_plot.png").is_file():
            raise RuntimeError("Smoke test missing comparison_plot.png")
        if not (out_dir / "run_summary.json").is_file():
            raise RuntimeError("Smoke test missing run_summary.json")

    if marker_path is not None:
        marker_path.parent.mkdir(parents=True, exist_ok=True)
        marker_path.write_text("SMOKE_TEST_OK\n", encoding="utf-8")
    if sys.stdout is not None:
        try:
            print("SMOKE_TEST_OK")
        except Exception:
            pass
    return 0


def _show_fatal_error(details: str) -> None:
    """Persist crash details and display a GUI alert when running window-only."""
    log_path: Path | None = None
    try:
        log_path = Path(tempfile.gettempdir()) / "AcousticIRGenerator_crash.log"
        log_path.write_text(details, encoding="utf-8")
    except Exception:
        log_path = None

    msg = (
        "Acoustic IR Generator encountered an unexpected error on startup.\n"
        "声学吉他 IR 生成器启动时发生意外错误。\n\n"
    )
    if log_path is not None:
        msg += f"Crash log / 错误日志:\n{log_path}\n\n"
    msg += details[-1200:]

    try:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Acoustic IR Generator — Error", msg)
        root.destroy()
        return
    except Exception:
        pass

    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(0, msg, "Acoustic IR Generator — Error", 0x10)
            return
        except Exception:
            pass

    print(msg, file=sys.stderr)


def main() -> int:
    argv = sys.argv[1:]
    if "--smoke-test" in argv:
        marker_path: Path | None = None
        if "--smoke-test-out" in argv:
            idx = argv.index("--smoke-test-out")
            if idx + 1 < len(argv):
                marker_path = Path(argv[idx + 1])
        try:
            return _run_smoke_test(marker_path=marker_path)
        except Exception:
            err = traceback.format_exc()
            if marker_path is not None:
                marker_path.parent.mkdir(parents=True, exist_ok=True)
                marker_path.write_text(f"SMOKE_TEST_FAILED\n{err}", encoding="utf-8")
            if sys.stderr is not None:
                try:
                    print(err, file=sys.stderr)
                except Exception:
                    pass
            return 1

    # Keep matplotlib cache in a writable user/temp folder for frozen bundles.
    if getattr(sys, "frozen", False) and "MPLCONFIGDIR" not in os.environ:
        mpl_dir = Path(tempfile.gettempdir()) / "AcousticIRGenerator_mpl"
        mpl_dir.mkdir(parents=True, exist_ok=True)
        os.environ["MPLCONFIGDIR"] = str(mpl_dir)

    try:
        from acoustic_ir.gui import main as gui_main

        return int(gui_main())
    except Exception:
        _show_fatal_error(traceback.format_exc())
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
