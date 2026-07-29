# tests/test_main.py
from pathlib import Path
from unittest.mock import patch, MagicMock
from main import process_video


def test_process_video_orchestrates_flow(tmp_path: Path):
    video_path = tmp_path / "test.mp4"
    video_path.write_text("fake video")

    asr_segments = [{"start": 0.0, "end": 2.0, "text": "人声"}]
    ocr_segments = [{"start": 0.0, "end": 2.0, "text": "画面"}]

    with patch("main.extract_audio") as mock_extract, \
         patch("main.WhisperTranscriber") as MockASR, \
         patch("main.OCRTranscriber") as MockOCR, \
         patch("main.write_srt") as mock_write:

        mock_extract.return_value = tmp_path / "test.wav"

        asr_inst = MagicMock()
        asr_inst.transcribe.return_value = asr_segments
        MockASR.return_value = asr_inst

        ocr_inst = MagicMock()
        ocr_inst.transcribe.return_value = ocr_segments
        MockOCR.return_value = ocr_inst

        result = process_video(video_path, output_dir=tmp_path)

    # ASR 和 OCR 各被调用一次
    asr_inst.transcribe.assert_called_once_with(tmp_path / "test.wav")
    ocr_inst.transcribe.assert_called_once_with(video_path)

    # write_srt 被调两次：人声字幕 + 画面字幕
    assert mock_write.call_count == 2
    written_paths = [call.args[1] for call in mock_write.call_args_list]
    assert tmp_path / "test.srt" in written_paths
    assert tmp_path / "test_ocr.srt" in written_paths

    # 返回两个路径
    assert result["asr_srt"] == tmp_path / "test.srt"
    assert result["ocr_srt"] == tmp_path / "test_ocr.srt"
