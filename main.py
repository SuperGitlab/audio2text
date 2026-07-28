# main.py
import argparse
import time
from pathlib import Path

from config import OUTPUT_DIR
from extractor.audio_extractor import extract_audio
from transcriber.whisper_transcriber import WhisperTranscriber
from formatter.srt_formatter import write_srt


def process_video(video_path: Path, output_dir: Path = OUTPUT_DIR) -> Path:
    """处理单个视频，生成 SRT 字幕。返回 SRT 路径。"""
    video_path = Path(video_path)
    if not video_path.exists():
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    audio_path = output_dir / f"{video_path.stem}.wav"
    srt_path = output_dir / f"{video_path.stem}.srt"

    total_start = time.perf_counter()

    print("[1/3] 提取音频...")
    step_start = time.perf_counter()
    extract_audio(video_path, audio_path)
    print(f"      完成，用时 {time.perf_counter() - step_start:.2f}s")

    print("[2/3] 语音识别（加载模型 + 转写）...")
    step_start = time.perf_counter()
    transcriber = WhisperTranscriber()
    segments = transcriber.transcribe(audio_path)
    print(f"      完成，用时 {time.perf_counter() - step_start:.2f}s，"
          f"识别出 {len(segments)} 段")

    print("[3/3] 写入 SRT...")
    step_start = time.perf_counter()
    write_srt(segments, srt_path)
    print(f"      完成，用时 {time.perf_counter() - step_start:.2f}s")

    print(f"\n总用时 {time.perf_counter() - total_start:.2f}s")
    return srt_path


def main():
    parser = argparse.ArgumentParser(description="从视频中提取语音字幕")
    parser.add_argument("video", type=Path, help="输入视频文件路径")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_DIR,
        help=f"输出目录，默认 {OUTPUT_DIR}",
    )
    args = parser.parse_args()

    srt_path = process_video(args.video, args.output_dir)
    print(f"字幕已生成: {srt_path}")


if __name__ == "__main__":
    main()
