# formatter/srt_formatter.py
from pathlib import Path
from typing import List, Dict


def format_time(seconds: float) -> str:
    """把秒数格式化为 SRT 时间格式 HH:MM:SS,mmm。"""
    total_millis = int(round(seconds * 1000))
    hours = total_millis // 3600000
    minutes = (total_millis % 3600000) // 60000
    secs = (total_millis % 60000) // 1000
    millis = total_millis % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def write_srt(segments: List[Dict], output_path: Path) -> Path:
    """将识别片段写入 SRT 文件。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as f:
        for index, segment in enumerate(segments, start=1):
            start = format_time(segment["start"])
            end = format_time(segment["end"])
            f.write(f"{index}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{segment['text']}\n\n")

    return output_path
