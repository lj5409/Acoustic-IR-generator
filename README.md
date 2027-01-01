# Acoustic IR Generator

[English](README.md) | [简体中文](README.zh-CN.md)

A desktop, CLI, and browser DSP toolkit for generating **acoustic guitar Impulse Responses (IRs)**. Feed it a synchronized recording of your guitar's direct pickup/piezo signal and a studio reference microphone, and it computes pedal-ready `.wav` IRs that make your live pickup sound like a mic'd acoustic guitar on hardware IR loaders (HX Stomp, NUX Optima Air / Pulse, Sonicake IR, TC Electronic Impulse, etc.) or DAW convolution plugins.

> Built upon [vicwomg/vics-ir-generator](https://github.com/vicwomg/vics-ir-generator) and Cuki's acoustic IR algorithms, this repository adds a two-stage **Merged (GEQ Hybrid)** algorithm, **9 pure-Python IR variants**, a **bilingual (English / 中文) desktop GUI** with equal-loudness A/B auditioning, a **batch CLI**, and practical recording & hardware loader guides.

---

## Key Features

- **9 Pure-Python IR Algorithms in One Run**: Compare the recommended two-stage `merged` hybrid against `vic_orig`, Cuki Python (`std`, `m`, `bld`), and pure-Python Octave GEQ (`geq`, `mph`, `itp`, `jf45`) variants side by side.
- **Bilingual Desktop GUI (`acoustic-ir-gui`)**: English / 简体中文 switcher, built-in Recording Guide, one-way Gear Presets, preflight checks (clipping, silence, correlation/alignment, sample rate), interactive dual-panel response & residual plots, and real-time equal-loudness A/B auditioning.
- **Headless Batch CLI (`acoustic-ir-cli`)**: Scriptable batch generation exporting normalized mono WAVs, `comparison_plot.png`, `run_summary.json`, and optional A/B preview WAVs.
- **Hardware-Ready Export Presets**: 16-bit / 24-bit PCM or 32-bit Float, `512`–`4096` samples, `44.1` / `48` / `96 kHz` (or source rate), and `Peak -0.45 dBFS (0.95)` or `Unity RMS` normalization.
- **Legacy CLI & Local Browser App Preserved**: The original `vics-ir-generator` CLI, `static/` offline Web Worker UI, Docker image, and Node.js DSP tests remain intact and independently runnable.

---

## Documentation

| Document | English | 简体中文 |
| --- | --- | --- |
| **Project Overview & Usage** | [README.md](README.md) | [README.zh-CN.md](README.zh-CN.md) |
| **60–75 s Recording Guide & FAQ** | [RECORDING_INSTRUCTIONS.md](RECORDING_INSTRUCTIONS.md) | [RECORDING_INSTRUCTIONS.zh-CN.md](RECORDING_INSTRUCTIONS.zh-CN.md) |
| **NUX Optima Air (NAI-5) Loader Notes** | [docs/NUX_OPTIMA_AIR_NAI5_NOTES.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.md) | [docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md) |

---

## Download Prebuilt App (No Coding Needed)

If you just want to use the desktop app without installing Python or touching the command line, download the portable green package from **[GitHub Releases](https://github.com/lj5409/Acoustic-IR-generator/releases/latest)**:

- **Windows (x64)**: Download `Acoustic-IR-Generator-v*-windows-x64.zip`
  1. Extract the entire ZIP archive to a folder (keep `AcousticIRGenerator.exe` together with `_internal/`).
  2. Double-click **`AcousticIRGenerator.exe`** to launch.
  3. If Windows SmartScreen warns *"Windows protected your PC"* (normal for unsigned open-source software), click **More info → Run anyway**.
- **macOS (Apple Silicon / M1–M4)**: Download `Acoustic-IR-Generator-v*-macos-arm64.zip`
  1. Extract the ZIP and drag **`Acoustic IR Generator.app`** into Applications (or run it directly).
  2. On first launch, right-click → **Open** (on macOS Sequoia 15+, go to **System Settings → Privacy & Security → Open Anyway**, or run `xattr -dr com.apple.quarantine "Acoustic IR Generator.app"`).

> Each portable archive already includes `START_HERE_使用说明.txt`, the bilingual Recording Guide, and the NUX Optima Air (NAI-5) notes.

---

## Quick Start (From Source)

### Prerequisites

- Python `>= 3.10`
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/) (recommended for automatic virtual environment & dependency management)
- **Linux only (Debian/Ubuntu)**: install Tk and PortAudio if not already present:
  ```bash
  sudo apt-get install python3-tk libportaudio2
  ```
  *(If `sounddevice`/PortAudio is unavailable, the GUI falls back cleanly to **Export Preview WAVs**.)*

### 1. Launch the Desktop GUI

```bash
uv run acoustic-ir-gui
```

Workflow in the GUI:
1. *(Optional)* Click **`中文`** in the top-right corner to switch to Simplified Chinese, or click **Recording Guide** for a quick checklist.
2. Select your synchronized **Pickup / Piezo WAV** and **Reference Mic WAV** files and review any preflight hints.
3. Choose a **Gear Preset** (e.g., `Universal Pedal: 24-bit / 2048 / 48 kHz`) and check the **IR Algorithms** you want to generate (default: `Merged`, `Vic Original`, `Cuki Py M`, `Octave MPh`).
4. Click **Generate IRs**. Once finished, inspect the dual-panel frequency response & residual plot, check RMSE/MaxDev metrics, and use **A/B Audition** (equal-loudness aligned) to compare Pickup, Mic, and each generated IR.

### 2. Run the Headless Batch CLI

```bash
uv run acoustic-ir-cli <piezo_path.wav> <mic_path.wav> [OPTIONS]
```

Example:

```bash
uv run acoustic-ir-cli ./takes/piezo.wav ./takes/mic.wav \
  --variants default \
  --ir-length 2048 \
  --sample-rate 48000 \
  --bit-depth PCM_24 \
  --normalization peak_095 \
  --export-previews
```

#### Batch CLI Options

| Option | Default | Description |
| --- | --- | --- |
| `--output-dir PATH` | Auto-created next to `piezo_path` | Destination directory (`IR_Output_YYYYMMDD_HHMMSS` when omitted). |
| `--variants SPEC` | `default` | `default` (`merged,vic_orig,cuki_py_m,octave_mph`), `all`, or comma-separated variant IDs. |
| `--ir-length INT` | `2048` | Output IR length in samples (`512`, `1024`, `2048`, `4096`, etc.). |
| `--sample-rate INT` | Source rate | Optional target sample rate in Hz (e.g., `44100` or `48000`). |
| `--bit-depth CHOICE` | `PCM_24` | `PCM_16`, `PCM_24`, or `FLOAT` (32-bit IEEE Float). |
| `--smoothing FLOAT` | `0.3333` (`1/3`) | Fractional-octave smoothing for `merged` and `vic_orig` (`0` disables smoothing). |
| `--normalization CHOICE` | `peak_095` | `peak_095` (peak `-0.45 dBFS`) or `unity_rms` (matched convolution loudness). |
| `--export-previews` | Off | Export equal-loudness A/B audition WAVs under `<output-dir>/previews/`. |
| `--lang CODE` | `en` | Language for plot labels and metadata (`en` or `zh`). |

#### Generated Output Files

Each run writes a clean folder containing:
- `<stem>_<Variant>_<rate>_<len>_<depth>[_uni].wav` — Pedal-ready mono IR WAV for each successful variant
- `comparison_plot.png` — Dual-panel smoothed frequency response (top) and error residual vs. target mic (bottom)
- `run_summary.json` — Full run parameters, preflight diagnostics, per-variant RMSE/MaxDev metrics, and recommended winner
- `previews/` *(optional)* — Equal-loudness A/B clips (`pickup`, `mic`, and convolved IR previews)

---

## Algorithms & Variants (9)

### How the Recommended `merged` Pipeline Works

1. **Preflight & GCC-PHAT Alignment**: Validates audio integrity (clipping, silence, non-finite values, sample rate) and automatically estimates sub-50 ms acoustic lag and polarity between Pickup and Mic.
2. **Stage 1 — Minimum-Phase Welch Spectral Match**: Computes active-frame power spectral ratio with outlier rejection, fractional-octave smoothing (default `1/3` octave), and cepstral minimum-phase reconstruction for zero-latency feel without comb-filtering artifacts.
3. **Stage 2 — 1/3-Octave GEQ Polish**: Convolves the Stage 1 IR with the pickup track and applies bounded 1/3-octave graphic EQ refinement (with sub-bass `< 60 Hz` and ultrasonic `> 18 kHz` boost protection) to closely match the reference mic's tonal balance.
4. **Objective Evaluation**: Scores every generated variant on held-out spectral RMSE and maximum deviation in the guitar frequency band, highlighting the best match while letting your ears decide via equal-loudness A/B auditioning.

### Variant Reference

| Variant ID | Group | Phase / Character | Minimum Duration | Uses `--smoothing` |
| --- | --- | --- | :---: | :---: |
| **`merged`** *(default)* | Recommended | Minimum-phase Welch + 1/3-oct GEQ hybrid; smooth, natural wood tone | ≥ 4 s (30 s+ recommended) | Yes |
| **`vic_orig`** *(default)* | Repo Baselines | Original windowed-FFT minimum-phase spectral match | ≥ 2 s | Yes |
| `cuki_py_std` | Repo Baselines | Linear-phase Cuki spectral match; tight midrange definition | ≥ 20 s | No |
| **`cuki_py_m`** *(default)* | Repo Baselines | Minimum-phase Cuki match; zero pre-ringing, quick attack | ≥ 20 s | No |
| `cuki_py_bld` | Repo Baselines | Blended-phase Cuki IR softening transient edge | ≥ 20 s | No |
| `octave_geq` | Octave Pure-Py | Pure-Python 1/3-octave GEQ match without phase correction | ≥ 20 s | No |
| **`octave_mph`** *(default)* | Octave Pure-Py | Minimum-phase Octave GEQ match; low latency and punchy feel | ≥ 20 s | No |
| `octave_itp` | Octave Pure-Py | Interpolated-phase Octave GEQ smoothing band transitions | ≥ 20 s | No |
| `octave_jf45` | Octave Pure-Py | Long-window 45° phase variant (requires peaks ≥ `-15 dBFS`) | ≥ 51 s (44.1k) / ≥ 47 s (48k) | No |

### Gear Presets (GUI)

| Preset | Bit Depth | IR Length | Sample Rate | Typical Use |
| --- | :---: | :---: | :---: | --- |
| **Keep Original** | 24-bit PCM | 2048 | Source SR | Match your recording session rate without resampling |
| **Universal Pedal** | 24-bit PCM | 2048 | 48 kHz | HX Stomp, NUX Optima Air / Pulse, most modern IR pedals |
| **Classic Pedal** | 24-bit PCM | 2048 | 44.1 kHz | 44.1 kHz-native IR loaders & CD-rate projects |
| **Compact Slot** | 24-bit PCM | 1024 | 48 kHz | Pedals limited to 1024-sample (~21 ms) IR slots |

---

## Recording Guidelines (Quick Checklist)

See the full guide in **[RECORDING_INSTRUCTIONS.md](RECORDING_INSTRUCTIONS.md)** ([中文版](RECORDING_INSTRUCTIONS.zh-CN.md)) for mic placement, gain staging, a 60–75 s playing script, and FAQs (XY stereo summing, DAW normalization).

- **Simultaneous Mono Capture**: Record Pickup/DI (flat EQ, no FX) and Reference Mic (12th–14th fret, 25–40 cm, headphones only) simultaneously in one take; export as **two separate mono WAVs** at **44.1 kHz or 48 kHz / 24-bit PCM** with identical start/end points.
- **Duration (60–75 s)**: Keep **seconds 10–20** full and steady with zero silence (Cuki/Octave GEQ calibrate on seconds 10–20); 60–75 s also satisfies `octave_jf45` (`≥ 51 s`).
- **Levels**: Target peaks at **-12 to -6 dBFS**, **zero clipping** (`< 0.999`), and keep normal playing peaks clearly above **-15 dBFS** (`octave_jf45` floor).
- **Avoid Non-String Noise**: **Do NOT** include body percussion / tapping, slap/chuck mutes, talking, monitor bleed, or shifting your position relative to the mic.

---

## Hardware IR Loader Notes

- **NUX Optima Air (NAI-5)**: See **[docs/NUX_OPTIMA_AIR_NAI5_NOTES.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.md)** ([中文版](docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md)) for measured import normalization behavior (why smooth `merged` IRs import ~8–12 dB quieter on NAI-5 regardless of `Peak`/`Unity` export mode, why 24-bit/48 kHz recording & export is ideal, and why keeping `merged` at `0 dB` while attenuating hotter slots by `-8` to `-16 dB` in NAI-5's 32-bit float editor is completely lossless and prevents clipping).

---

## Legacy CLI, Web Interface & Docker

All original tools from `vicwomg/vics-ir-generator` remain fully functional:

### Original CLI (`vics-ir-generator`)

```bash
uv run vics-ir-generator <piezo_path.wav> <mic_path.wav> --output my_custom_ir.wav --ir-length 2048 --smoothing 0.3333 --plot
```

### Offline Browser Web Interface (`static/`)

All browser DSP runs locally in a Web Worker (no files leave your browser), supporting both the Standard (16-bit WAV) and Cuki (ZIP of three 24-bit WAV variants) algorithms:

```bash
python3 -m http.server 8000 --directory static
```

Then open [http://127.0.0.1:8000](http://127.0.0.1:8000).

### Docker

```bash
docker build -t vics-ir-generator:latest .
docker run -p 8000:80 vics-ir-generator:latest
```

*(The FastAPI reference backend `api.py` and legacy Render redirect helper `redirect_server.py` also remain in the repository for compatibility.)*

---

## Testing & Project Structure

```bash
# Run Python test suite (DSP, I/O, metrics, CLI, i18n, GUI logic)
uv run pytest

# Run dependency-free JavaScript DSP tests (Node.js 20+)
node --test tests/dsp.test.mjs
```

```text
.
├── acoustic_ir/                  # Desktop GUI, batch CLI, 9 DSP variants, I/O, metrics & A/B audition
├── docs/                         # Hardware loader notes (EN/ZH) & technical design documents
├── static/                       # Offline Web Worker browser app
├── tests/                        # JavaScript DSP tests & tests/python/ pytest suite
├── vics_ir_generator.py          # Original single-IR CLI
├── cuki_ir_core.py               # Original Cuki Python core
├── RECORDING_INSTRUCTIONS.md     # Complete recording guide (English)
└── RECORDING_INSTRUCTIONS.zh-CN.md # Complete recording guide (简体中文)
```

---

## Credits & Acknowledgments

- Original project by **Vic** ([vicwomg/vics-ir-generator](https://github.com/vicwomg/vics-ir-generator)). If you appreciate the original project, consider supporting Vic:

  <a href="https://www.buymeacoffee.com/vicwomg" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 45px !important; width: 163px !important" /></a>
- Acoustic IR GEQ & phase-variant methodology inspired by **Cuki's** open acoustic IR scripts.
