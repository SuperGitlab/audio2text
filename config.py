# config.py
import os
import sys
import site
from pathlib import Path


# === 注册 NVIDIA CUDA DLL（Windows 专属）===
# pip/uv 装的 nvidia-cublas-cu12、nvidia-cudnn-cu12 把 DLL 放在
# site-packages/nvidia/*/bin/ 下，但不在系统 PATH，ctranslate2 加载时找不到。
# 注意：os.add_dll_directory 对 ctranslate2 这种用老 LoadLibrary 的底层库常常不生效，
# 所以这里把绝对路径塞进 PATH 开头（双保险）。必须在加载模型前执行。
def _register_nvidia_dlls():
    if sys.platform != "win32":
        return
    candidate_dirs = [Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"]
    for sp in site.getsitepackages():
        candidate_dirs.append(Path(sp) / "nvidia")
    extra_path = []
    for nvidia_dir in candidate_dirs:
        if not nvidia_dir.is_dir():
            continue
        for bin_dir in nvidia_dir.glob("*/bin"):
            if bin_dir.is_dir():
                abs_dir = str(bin_dir.resolve())
                os.add_dll_directory(abs_dir)
                extra_path.append(abs_dir)
    if extra_path:
        os.environ["PATH"] = os.pathsep.join(extra_path) + os.pathsep + os.environ["PATH"]


_register_nvidia_dlls()


# === HuggingFace 镜像（写在最前面，必须在 faster-whisper 导入前生效）===
# 走国内镜像，避免下载模型时连不上 HuggingFace。
# 设为空字符串 "" 则关闭镜像、使用官方地址。
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

# 禁用 Xet 下载后端：大文件会绕过镜像直连 cas-server.xethub.hf.co，导致 401。
# 禁用后强制走普通 HTTP 下载，正常走上面的镜像。
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

# 静音 Windows 不支持符号链接的警告（无害，只是缓存多占点空间）。
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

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

# === OCR 配置（画面烧录字幕）===
OCR_SAMPLE_FPS = 1.0          # 抽帧频率（每秒取几帧）；越小越快，但时间轴越粗
OCR_USE_CUDA = True           # 用 GPU 加速（需 onnxruntime-gpu + CUDA 库）
OCR_MIN_TEXT_LEN = 2          # 过滤掉单个字符等噪声

# === 输出配置 ===
OUTPUT_DIR = Path("./output")
