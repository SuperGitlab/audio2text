# 这是一个提取视频字幕的项目

## 目录 结构
````bash
audio2text/
├── main.py                     # CLI 入口 + 流程编排
├── config.py                   # 全局配置常量
├── pyproject.toml              # uv 依赖 + 构建配置
├── extractor/
│   ├── __init__.py
│   └── audio_extractor.py      # 音频提取
├── transcriber/
│   ├── __init__.py
│   └── whisper_transcriber.py  # 语音识别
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

字幕将输出到 `./output/video.srt`。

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
- 默认使用 `small` 模型，可在 `config.py` 中修改为 `tiny/base/medium/large`。
