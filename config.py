# config.py
import os
from pathlib import Path

# === HuggingFace 镜像（写在最前面，必须在 faster-whisper 导入前生效）===
# 走国内镜像，避免下载模型时连不上 HuggingFace。
# 设为空字符串 "" 则关闭镜像、使用官方地址。
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# === Whisper 配置 ===
WHISPER_MODEL_SIZE = "large"       # tiny/base/small/medium/large
WHISPER_DEVICE = "auto"            # auto/cuda/cpu
WHISPER_COMPUTE_TYPE = "float16"   # float16/int8/float32

# 模型下载/缓存目录。设为 None 用系统默认缓存路径。
# 指定一个本地目录后，模型会下载到这里，方便离线迁移和管理。
WHISPER_DOWNLOAD_ROOT = Path("./models")

# === 音频配置 ===
AUDIO_SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1

# === 输出配置 ===
OUTPUT_DIR = Path("./output")
