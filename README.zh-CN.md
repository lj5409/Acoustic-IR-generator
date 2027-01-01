# Acoustic IR Generator（声学吉他 IR 生成器）

[English](README.md) | [简体中文](README.zh-CN.md)

一套集**桌面端 GUI、批量命令行（CLI）与离线浏览器网页**于一体的**声学吉他脉冲响应（Impulse Response / IR）生成工具**。只需同步录下吉他的拾音器直录声（Pickup / Piezo）与参考麦克风拾音声，工具即可自动计算并导出可直接导入硬件 IR 效果器（如 HX Stomp、NUX Optima Air / Pulse、Sonicake IR、TC Electronic Impulse 等）或 DAW 卷积插件的 `.wav` IR 文件，让现场拾音器听感逼近真实录音室麦克风。

> 本仓库基于 [vicwomg/vics-ir-generator](https://github.com/vicwomg/vics-ir-generator) 与 Cuki 的声学 IR 算法扩展开发，新增**两阶段 `Merged`（GEQ 融合）算法**、**9 种纯 Python 算法变体**、带**等响度 A/B 盲听**的**中英双语桌面端 GUI**、**批量 CLI**，以及完整的录音实战指南与硬件效果器实测说明。

---

## 核心特性

- **一次运行对比 9 种纯 Python 算法**：支持将推荐的两阶段 `merged` 融合算法，与 `vic_orig`、Cuki Python（`std`、`m`、`bld`）以及纯 Python Octave GEQ（`geq`、`mph`、`itp`、`jf45`）同场生成并客观对比。
- **中英双语桌面端 GUI（`acoustic-ir-gui`）**：一键切换 English / 简体中文、内置录音指南弹窗、效果器参数预设（单向填充）、输入音频预检（削波/静音/相关性与时延对齐/采样率）、双面板频响与残差对比图，以及等响度实时 A/B 试听。
- **无界面批量 CLI（`acoustic-ir-cli`）**：适合批处理与脚本调用，自动导出标准单声道 WAV、`comparison_plot.png`、`run_summary.json` 以及可选的 A/B 试听片段。
- **硬件效果器友好导出**：支持 16-bit / 24-bit PCM 与 32-bit Float、`512`–`4096` 采样点、`44.1` / `48` / `96 kHz`（或保持原采样率），以及 `Peak -0.45 dBFS (0.95)` / `Unity RMS` 两种归一化模式。
- **完整保留原版工具与离线网页版**：原版 `vics-ir-generator` CLI、`static/` 纯前端 Web Worker 网页、Docker 镜像及 Node.js DSP 单元测试均保持独立可用。

---

## 文档导航

| 文档内容 | English | 简体中文 |
| --- | --- | --- |
| **项目总览与使用说明** | [README.md](README.md) | [README.zh-CN.md](README.zh-CN.md) |
| **60–75 秒录音指南与常见 FAQ** | [RECORDING_INSTRUCTIONS.md](RECORDING_INSTRUCTIONS.md) | [RECORDING_INSTRUCTIONS.zh-CN.md](RECORDING_INSTRUCTIONS.zh-CN.md) |
| **NUX Optima Air (NAI-5) 硬件实测说明** | [docs/NUX_OPTIMA_AIR_NAI5_NOTES.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.md) | [docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md) |

---

## 普通用户直接下载（免安装绿色版，无需编程）

如果你只是想直接生成木吉他 IR、不想折腾 Python 或命令行，直接前往 **[GitHub Releases](https://github.com/lj5409/Acoustic-IR-generator/releases/latest)** 下载对应系统的免安装压缩包即可：

- **Windows（64 位）**：下载 `Acoustic-IR-Generator-v*-windows-x64.zip`
  1. 将压缩包**完整解压**到任意目录（请保持 `AcousticIRGenerator.exe` 与同目录的 `_internal` 文件夹在一起）。
  2. 双击 **`AcousticIRGenerator.exe`** 即可打开软件。
  3. 如 Windows SmartScreen 弹出「Windows 已保护你的电脑」（个人开源软件未购买付费数字签名证书的正常提示），点击 **「更多信息」→「仍要运行」**。
- **macOS（Apple Silicon / M1–M4）**：下载 `Acoustic-IR-Generator-v*-macos-arm64.zip`
  1. 解压后将 **`Acoustic IR Generator.app`** 拖入「应用程序」或直接打开。
  2. 首次打开若提示「无法验证开发者」，请右键（或按住 Control 点击）图标 → 选择 **「打开」**；在 macOS Sequoia 15+ 上，尝试打开一次后前往 **「系统设置 → 隐私与安全性」** 拉到底部点击 **「仍要打开」**（或终端执行 `xattr -dr com.apple.quarantine "Acoustic IR Generator.app"`）。

> 压缩包内已自带 `START_HERE_使用说明.txt`、中英文录音指南及 NUX Optima Air (NAI-5) 实测说明。

---

## 开发者快速开始（源码运行）

### 环境要求

- Python `>= 3.10`
- [`uv`](https://docs.astral.sh/uv/getting-started/installation/)（推荐，自动管理虚拟环境与依赖）
- **仅 Linux（Debian/Ubuntu）**：如缺少 Tk 或 PortAudio，请先安装：
  ```bash
  sudo apt-get install python3-tk libportaudio2
  ```
  *（若环境中不可用 `sounddevice`/PortAudio，GUI 会优雅降级为**导出试听 WAV**模式。）*

### 1. 启动桌面端 GUI

```bash
uv run acoustic-ir-gui
```

使用流程：
1. *（可选）* 点击右上角 **`中文`** 切换为中文界面；点击 **录音指南** 查看录音自检要点。
2. 选择同步录制的 **拾音器 / 压电 WAV** 与 **参考麦克风 WAV**，查看下方自动预检状态。
3. 选择合适的 **效果器预设**（如 `通用效果器: 24-bit / 2048 / 48 kHz`），并勾选需要计算的 **IR 算法**（默认已勾选 `Merged`、`Vic Original`、`Cuki Py M`、`Octave MPh`）。
4. 点击左下角 **生成 IR**。计算完成后，可在右侧查看频响与残差对比图、RMSE / MaxDev 指标，并直接使用 **A/B 等响度试听** 切换对比干声、麦克风原声与各条 IR 的实际听感。

### 2. 运行无界面批量 CLI

```bash
uv run acoustic-ir-cli <piezo_path.wav> <mic_path.wav> [OPTIONS]
```

示例：

```bash
uv run acoustic-ir-cli ./takes/piezo.wav ./takes/mic.wav \
  --variants default \
  --ir-length 2048 \
  --sample-rate 48000 \
  --bit-depth PCM_24 \
  --normalization peak_095 \
  --export-previews \
  --lang zh
```

#### 批量 CLI 参数说明

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `--output-dir PATH` | 自动创建在 `piezo_path` 同级目录 | 输出目录（省略时自动生成 `IR_Output_YYYYMMDD_HHMMSS`）。 |
| `--variants SPEC` | `default` | `default`（`merged,vic_orig,cuki_py_m,octave_mph`）、`all` 或逗号分隔的算法 ID。 |
| `--ir-length INT` | `2048` | 输出 IR 长度（采样点数，如 `512`、`1024`、`2048`、`4096`）。 |
| `--sample-rate INT` | 保持源采样率 | 目标采样率（Hz，如 `44100` 或 `48000`）。 |
| `--bit-depth CHOICE` | `PCM_24` | 位深：`PCM_16`、`PCM_24` 或 `FLOAT`（32-bit IEEE Float）。 |
| `--smoothing FLOAT` | `0.3333`（`1/3`） | `merged` 与 `vic_orig` 的分数倍频程平滑系数（`0` 为关闭平滑）。 |
| `--normalization CHOICE` | `peak_095` | 归一化模式：`peak_095`（峰值 `-0.45 dBFS`）或 `unity_rms`（卷积等响度）。 |
| `--export-previews` | 关闭 | 在 `<output-dir>/previews/` 下导出等响度 A/B 试听 WAV。 |
| `--lang CODE` | `en` | 图表与摘要语言（`en` 或 `zh`）。 |

#### 输出目录内容

每次运行会输出一个整洁的结果文件夹：
- `<stem>_<Variant>_<rate>_<len>_<depth>[_uni].wav` — 各成功算法导出的硬件可用单声道 IR WAV
- `comparison_plot.png` — 双面板对比图（上图为响度对齐后的平滑频响，下图为相对目标麦的残差曲线）
- `run_summary.json` — 完整运行参数、预检诊断、各算法 RMSE/MaxDev 指标与自动推荐结果
- `previews/` *（可选）* — 等响度 A/B 试听片段（`pickup`、`mic` 及各 IR 卷积结果）

---

## 算法原理与 9 种变体说明

### 推荐算法 `merged`（GEQ 融合）的两阶段流程

1. **音频预检与 GCC-PHAT 自动对齐**：检查削波、静音、非有限值及采样率，并自动估计 ±50 ms 内的空气传播时延与极性。
2. **第一阶段 — 最小相位 Welch 频谱匹配**：在有效帧上计算功率谱比值并剔除异常帧，经分数倍频程平滑（默认 `1/3` 倍频程）与倒谱最小相位重构，得到零延迟、无预振铃、无梳状滤波毛刺的平滑基础 IR。
3. **第二阶段 — 1/3 倍频程 GEQ 精细润色**：将第一阶段 IR 与拾音器原声实际卷积，通过受限 1/3 倍频程图示均衡进一步贴合目标麦克风的各频段能量分布（同时限制 `< 60 Hz` 超低频与 `> 18 kHz` 超高频的异常增益抬升）。
4. **客观指标评估**：在吉他核心频段计算留出法频响 RMSE 与最大偏差（MaxDev），给出客观推荐，同时结合等响度 A/B 试听以人耳听感最终定稿。

### 9 种算法变体对照表

| 算法 ID | 分组 | 相位与听感特征 | 最低录音时长 | 支持 `--smoothing` |
| --- | --- | --- | :---: | :---: |
| **`merged`** *（默认勾选）* | 推荐 | 最小相位 Welch + 1/3 倍频程 GEQ 融合；箱体共鸣自然顺滑 | ≥ 4 秒（建议 ≥ 30 秒） | 是 |
| **`vic_orig`** *（默认勾选）* | 原仓库基线 | 原版分窗 FFT 最小相位频响匹配 | ≥ 2 秒 | 是 |
| `cuki_py_std` | 原仓库基线 | 线性相位 Cuki 频谱匹配；中频清晰扎实 | ≥ 20 秒 | 否 |
| **`cuki_py_m`** *（默认勾选）* | 原仓库基线 | 最小相位 Cuki 匹配；无预振铃、瞬态响应快 | ≥ 20 秒 | 否 |
| `cuki_py_bld` | 原仓库基线 | 混合相位 Cuki IR，柔和瞬态边缘 | ≥ 20 秒 | 否 |
| `octave_geq` | Octave 纯 Python | 纯 Python 1/3 倍频程图示均衡匹配（不做相位校正） | ≥ 20 秒 | 否 |
| **`octave_mph`** *（默认勾选）* | Octave 纯 Python | 最小相位 Octave GEQ 匹配；低延迟、手感直接有力 | ≥ 20 秒 | 否 |
| `octave_itp` | Octave 纯 Python | 插值相位 Octave GEQ，频段过渡更圆润 | ≥ 20 秒 | 否 |
| `octave_jf45` | Octave 纯 Python | 长窗口 45° 相位变体（需常规峰值 ≥ `-15 dBFS`） | ≥ 51 秒（44.1k）/ ≥ 47 秒（48k） | 否 |

### GUI 效果器预设（单向填充）

| 预设名称 | 位深 | IR 长度 | 采样率 | 适用场景 |
| --- | :---: | :---: | :---: | --- |
| **保持原始 (Keep Original)** | 24-bit PCM | 2048 | 源采样率 | 与录音工程保持一致，不做重采样 |
| **通用效果器 (Universal Pedal)** | 24-bit PCM | 2048 | 48 kHz | HX Stomp、NUX Optima Air / Pulse 等主流 48 kHz 效果器 |
| **经典效果器 (Classic Pedal)** | 24-bit PCM | 2048 | 44.1 kHz | 44.1 kHz 原生 IR 效果器与音频工程 |
| **精简槽位 (Compact Slot)** | 24-bit PCM | 1024 | 48 kHz | 仅支持 1024 采样点（~21 ms）槽位的紧凑型效果器 |

---

## 录音规范速览

完整的麦克风摆位、电平控制、60–75 秒演奏脚本及常见 FAQ（XY 立体声合并、DAW 标准化等）请参阅 **[RECORDING_INSTRUCTIONS.zh-CN.md](RECORDING_INSTRUCTIONS.zh-CN.md)**（[English](RECORDING_INSTRUCTIONS.md)）：

- **双轨同步单声道录制**：同一遍演奏同步录下拾音器直录声（EQ 打平、关效果器）与参考麦克风（对准 12–14 品，25–40 cm，戴封闭式耳机监听），导出为**两个独立单声道 WAV**（推荐 **44.1 kHz 或 48 kHz / 24-bit PCM**），起点与总长度完全一致。
- **录音时长（60–75 秒）**：**第 10–20 秒**务必饱满连贯无停顿（Cuki / Octave GEQ 固定使用第 10–20 秒校准）；60–75 秒也可完整满足 `octave_jf45`（`≥ 51 秒`）的要求。
- **电平控制**：两轨峰值落在 **`-12` 至 `-6 dBFS`**，全程 **0 削波**（`< 0.999`），且常规弹奏峰值明显高于 **`-15 dBFS`**（满足 `octave_jf45` 门槛）。
- **避免非琴弦噪声**：**严禁加入箱体敲击/打板、拍弦切音**、说话、监听音箱串音，并在整段录音中保持坐姿与麦距稳定。

---

## 硬件 IR 效果器实测说明

- **NUX Optima Air (NAI-5)**：详见 **[docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md](docs/NUX_OPTIMA_AIR_NAI5_NOTES.zh-CN.md)**（[English](docs/NUX_OPTIMA_AIR_NAI5_NOTES.md)），完整记录了 NAI-5 导入自动重归一化机制（为何平滑的 `merged` 在 NAI-5 上无论选 `Peak` 还是 `Unity` 都会比其他 IR 轻 8–12 dB）、为何全程使用 `48 kHz / 24-bit PCM` 即可，以及在 NAI-5 32-bit 浮点软件中保持 `merged = 0 dB` 并无损衰减其他过热槽位 `-8 ~ -16 dB` 的最佳增益架构。

---

## 原版 CLI、离线网页端与 Docker

原仓库 `vicwomg/vics-ir-generator` 中的全部工具均原样保留、独立可用：

### 原版单文件 CLI（`vics-ir-generator`）

```bash
uv run vics-ir-generator <piezo_path.wav> <mic_path.wav> --output my_custom_ir.wav --ir-length 2048 --smoothing 0.3333 --plot
```

### 离线浏览器网页版（`static/`）

网页端所有 DSP 均在本地 Web Worker 中完成（录音文件不上传任何服务器），支持原版 Standard（16-bit WAV）与 Cuki（打包 3 个 24-bit WAV 的 ZIP）：

```bash
python3 -m http.server 8000 --directory static
```

启动后在浏览器访问 [http://127.0.0.1:8000](http://127.0.0.1:8000)。

### Docker 部署

```bash
docker build -t vics-ir-generator:latest .
docker run -p 8000:80 vics-ir-generator:latest
```

*（仓库内同时保留 FastAPI 参考实现 `api.py` 与旧版 Render 跳转服务 `redirect_server.py` 以维持兼容。）*

---

## 测试与项目结构

```bash
# 运行 Python 全套单元测试（DSP、I/O、评估指标、CLI、i18n 与 GUI 逻辑）
uv run pytest

# 运行零依赖 JavaScript DSP 单元测试（需 Node.js 20+）
node --test tests/dsp.test.mjs
```

```text
.
├── acoustic_ir/                      # 桌面端 GUI、批量 CLI、9 种算法变体、I/O、频响评估与 A/B 试听
├── docs/                             # 硬件效果器实测说明（中/英）及架构设计文档
├── static/                           # 离线 Web Worker 网页版
├── tests/                            # JS DSP 测试与 tests/python/ pytest 测试集
├── vics_ir_generator.py              # 原版单 IR 命令行工具
├── cuki_ir_core.py                   # 原版 Cuki Python 核心
├── RECORDING_INSTRUCTIONS.md         # 完整录音指南（English）
└── RECORDING_INSTRUCTIONS.zh-CN.md   # 完整录音指南（简体中文）
```

---

## 致谢

- 原始项目由 **Vic**（[vicwomg/vics-ir-generator](https://github.com/vicwomg/vics-ir-generator)）创建。如觉得原项目有帮助，欢迎支持原作者：

  <a href="https://www.buymeacoffee.com/vicwomg" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 45px !important; width: 163px !important" /></a>
- 声学 IR 图示均衡与相位变体方法灵感源自 **Cuki** 的开源声学 IR 脚本。
