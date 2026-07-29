# 这是一个提取视频字幕的项目

从视频中提取两类字幕：
- **人声字幕**（ASR）：用 faster-whisper 识别视频里**人说的话**
- **画面字幕**（OCR）：用 RapidOCR 识别**烧录在画面上的文字**（如抖音底部字幕）

两者各输出一个 SRT 文件，互不干扰。

## 目录 结构
````bash
audio2text/
├── main.py                     # CLI 入口 + 流程编排（ASR + OCR）
├── config.py                   # 全局配置常量
├── srt_to_txt.py               # SRT 转 TXT 工具
├── pyproject.toml              # uv 依赖 + 构建配置
├── extractor/
│   ├── __init__.py
│   └── audio_extractor.py      # ffmpeg 音频提取
├── transcriber/
│   ├── __init__.py
│   ├── whisper_transcriber.py  # ASR 语音识别（人声）
│   └── ocr_transcriber.py      # OCR 画面字幕识别
├── formatter/
│   ├── __init__.py
│   └── srt_formatter.py        # SRT 格式化
└── tests/                      # 单元测试

````

## 使用方式

### 1. 安装系统依赖

- 安装 [ffmpeg](https://ffmpeg.org/download.html) 并加入系统 PATH
- 安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)

### 2. 安装项目依赖

```bash
uv sync
```

### 3. 运行

```bash
uv run python main.py /path/to/video.mp4
```

会同时跑 ASR + OCR，输出两个文件到 `./output/`：
- `video.srt` —— 人声字幕（识别说的话）
- `video_ocr.srt` —— 画面字幕（识别画面上的文字）

每个步骤会打印耗时。

### 4. SRT 转 TXT（可选）

```bash
# 默认：输出到同目录同名 .txt（video.srt → video.txt）
uv run python srt_to_txt.py .\output\video.srt

# 指定输出路径
uv run python srt_to_txt.py .\output\video.srt -o .\output\result.txt
```

转换规则：去掉序号、时间戳和空行，每条字幕拼成一行，只保留文字。

### 5. 运行测试

```bash
uv run pytest tests -v
```
部分	含义
uv run	用 uv 临时激活项目虚拟环境，并运行后面的命令
pytest	Python 测试框架，自动发现并运行测试
tests	测试文件所在的目录
-v	--verbose 的缩写，详细模式


## 说明

- 首次运行会从 HuggingFace 自动下载 Whisper 模型，可能需要几分钟。
- 默认使用 `large` 模型，可在 `config.py` 的 `WHISPER_MODEL_SIZE` 改为 `tiny/base/small/medium/large`。
- 已内置 HuggingFace 国内镜像（`hf-mirror.com`），无需额外配置。
- 有 NVIDIA 显卡时会自动用 GPU 加速；Windows 下 CUDA 库由项目内 pip 包提供，无需全局安装 CUDA Toolkit。

## OCR 相关配置（`config.py`）

| 配置 | 默认值 | 说明 |
|------|--------|------|
| `OCR_SAMPLE_FPS` | `1.0` | 抽帧频率（每秒抽几帧做 OCR）。调小更快但时间轴更粗，调大更精细但更慢 |
| `OCR_USE_CUDA` | `True` | 用 GPU 加速 OCR（需 onnxruntime-gpu + CUDA 库） |
| `OCR_MIN_TEXT_LEN` | `2` | 过滤单个字符等噪声 |

例如想让 OCR 更快，把 `OCR_SAMPLE_FPS` 改成 `0.5`（每 2 秒看一眼画面）。

## 抽帧频率（sample_fps）说明

视频本身每秒有几十帧，但字幕通常几秒才变一次，所以不需要每帧都 OCR，而是**抽样**：

- `1.0`（默认）= 每秒抽 1 帧，时间轴精确到 1 秒
- `0.5` = 每 2 秒抽 1 帧，更快，但可能漏掉只出现不到 1 秒的字幕
- `2.0` = 每秒抽 2 帧，更精细，但更慢

抖音字幕一般一屏停 2~4 秒，`1.0` 基本够用。
