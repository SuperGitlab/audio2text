# main.py
import argparse
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from config import OUTPUT_DIR
from extractor.audio_extractor import extract_audio
from transcriber.whisper_transcriber import WhisperTranscriber
from transcriber.ocr_transcriber import OCRTranscriber
from formatter.srt_formatter import write_srt


def _run_asr(audio_path: Path, srt_path: Path):
    """跑 ASR 并写 SRT，返回 (段数, 耗时)。"""
    start = time.perf_counter()
    segments = WhisperTranscriber().transcribe(audio_path)
    write_srt(segments, srt_path)
    return len(segments), time.perf_counter() - start


def _run_ocr(video_path: Path, srt_path: Path):
    """跑 OCR 并写 SRT，返回 (段数, 耗时)。"""
    start = time.perf_counter()
    segments = OCRTranscriber().transcribe(video_path)
    write_srt(segments, srt_path)
    return len(segments), time.perf_counter() - start


def process_video(video_path: Path, output_dir: Path = OUTPUT_DIR) -> dict:
    """处理单个视频：ASR 人声字幕 + OCR 画面字幕，各输出一个 SRT。

    ASR 和 OCR 并发执行（两者底层库都释放 GIL，可真并行）。
    """
    video_path = Path(video_path)
    if not video_path.exists():
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    audio_path = output_dir / f"{video_path.stem}.wav"
    asr_srt = output_dir / f"{video_path.stem}.srt"
    ocr_srt = output_dir / f"{video_path.stem}_ocr.srt"

    total_start = time.perf_counter()

    # [1] 提取音频（ASR 依赖它；OCR 直接读视频，不依赖音频）
    print("[1] 提取音频...")
    step_start = time.perf_counter()
    extract_audio(video_path, audio_path)
    print(f"    完成，用时 {time.perf_counter() - step_start:.2f}s")

    # [2] ASR + OCR 并发执行
    print("[2] ASR + OCR 并发执行...")
    step_start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        asr_future = pool.submit(_run_asr, audio_path, asr_srt)
        ocr_future = pool.submit(_run_ocr, video_path, ocr_srt)
        asr_count, asr_t = asr_future.result()
        ocr_count, ocr_t = ocr_future.result()
    wall = time.perf_counter() - step_start
    print(f"    并发完成，墙钟用时 {wall:.2f}s"
          f"（顺序跑需要 {asr_t + ocr_t:.2f}s，省了 {asr_t + ocr_t - wall:.2f}s）")
    print(f"    ASR: {asr_count} 段，自身用时 {asr_t:.2f}s → {asr_srt.name}")
    print(f"    OCR: {ocr_count} 段，自身用时 {ocr_t:.2f}s → {ocr_srt.name}")

    print(f"\n总用时 {time.perf_counter() - total_start:.2f}s")
    return {"asr_srt": asr_srt, "ocr_srt": ocr_srt}


def main():
    parser = argparse.ArgumentParser(description="从视频中提取语音 + 画面字幕")
    parser.add_argument("video", type=Path, help="输入视频文件路径")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_DIR,
        help=f"输出目录，默认 {OUTPUT_DIR}",
    )
    args = parser.parse_args()

    result = process_video(args.video, args.output_dir)
    print(f"\n人声字幕: {result['asr_srt']}")
    print(f"画面字幕: {result['ocr_srt']}")


if __name__ == "__main__":
    main()
