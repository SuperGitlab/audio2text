# extractor/audio_extractor.py
import subprocess
from pathlib import Path

from config import AUDIO_SAMPLE_RATE, AUDIO_CHANNELS


def check_ffmpeg() -> bool:
    """检查系统是否已安装 ffmpeg。"""
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False


def extract_audio(video_path: Path, audio_path: Path) -> Path:
    """从视频提取单声道 16kHz WAV 音频。"""
    if not check_ffmpeg():
        raise RuntimeError("ffmpeg 未安装或不在 PATH 中，请先安装 ffmpeg。")

    audio_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(video_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        str(AUDIO_SAMPLE_RATE),
        "-ac",
        str(AUDIO_CHANNELS),
        str(audio_path),
    ]

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg 提取音频失败: {result.stderr}")

    return audio_path
