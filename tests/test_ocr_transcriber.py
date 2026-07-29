# tests/test_ocr_transcriber.py
from pathlib import Path
from unittest.mock import patch, MagicMock

from transcriber.ocr_transcriber import OCRTranscriber


def _make_transcriber(ocr_side_effect, sample_fps=1.0):
    """构造一个跳过真实 RapidOCR 加载的 OCRTranscriber。"""
    with patch("transcriber.ocr_transcriber.RapidOCR"):
        t = OCRTranscriber(sample_fps=sample_fps)
    t.ocr_engine = MagicMock(side_effect=ocr_side_effect)
    return t


def _mock_video(cap_get_value, frames):
    """构造一个假的 cv2.VideoCapture 上下文。"""
    patcher = patch("transcriber.ocr_transcriber.cv2.VideoCapture")
    mock_cap_cls = patcher.start()
    cap = MagicMock()
    cap.isOpened.return_value = True
    cap.get.return_value = cap_get_value  # fps
    cap.read.side_effect = [(True, f) for f in frames] + [(False, None)]
    mock_cap_cls.return_value = cap
    return patcher


def test_transcribe_dedups_consecutive_same_text():
    # fps=2, sample_fps=1 → 每 2 帧 OCR 一次：f0, f2, f4
    # f0=你好, f2=你好(相同), f4=世界
    ocr_results = [
        ([["box", "你好", 0.9]], None),
        ([["box", "你好", 0.9]], None),
        ([["box", "世界", 0.9]], None),
    ]
    t = _make_transcriber(ocr_results)
    frames = [MagicMock() for _ in range(5)]

    patcher = _mock_video(2.0, frames)
    try:
        segs = t.transcribe(Path("video.mp4"))
    finally:
        patcher.stop()

    texts = [s["text"] for s in segs]
    assert texts == ["你好", "世界"]
    assert segs[0]["start"] == 0.0
    assert segs[0]["end"] == 2.0   # 文字在第 5 帧(ts=2)变成"世界"，所以"你好"段到 2.0


def test_transcribe_filters_short_noise():
    # 单字符噪声被过滤（min_text_len=2，只保留"你好"）
    ocr_results = [
        ([["box", "A", 0.9], ["box", "你好", 0.9]], None),
    ]
    t = _make_transcriber(ocr_results)
    frames = [MagicMock()]

    patcher = _mock_video(1.0, frames)
    try:
        segs = t.transcribe(Path("video.mp4"))
    finally:
        patcher.stop()

    assert len(segs) == 1
    assert segs[0]["text"] == "你好"


def test_transcribe_empty_when_no_text():
    ocr_results = [([], None)]   # 什么都识别不到
    t = _make_transcriber(ocr_results)
    frames = [MagicMock()]

    patcher = _mock_video(1.0, frames)
    try:
        segs = t.transcribe(Path("video.mp4"))
    finally:
        patcher.stop()

    assert segs == []
