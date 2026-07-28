# main.py
import argparse
from pathlib import Path

from config import OUTPUT_DIR
from extractor.audio_extractor import extract_audio
from transcriber.whisper_transcriber import WhisperTranscriber
from formatter.srt_formatter import write_srt


def process_video(video_path: Path, output_dir: Path = OUTPUT_DIR) -> Path:
    """处理单个视频，生成 SRT 字幕。"""
    video_path = Path(video_path)
    if not video_path.exists():
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    audio_path = output_dir / f"{video_path.stem}.wav"
    srt_path = output_dir / f"{video_path.stem}.srt"

    extract_audio(video_path, audio_path)

    transcriber = WhisperTranscriber()
    segments = transcriber.transcribe(audio_path)

    write_srt(segments, srt_path)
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
