# tests/test_main.py
from pathlib import Path
from unittest.mock import patch, MagicMock
from main import process_video


def test_process_video_orchestrates_flow(tmp_path: Path):
    video_path = tmp_path / "test.mp4"
    video_path.write_text("fake video")

    expected_segments = [
        {"start": 0.0, "end": 2.0, "text": "测试"},
    ]

    with patch("main.extract_audio") as mock_extract, \
         patch("main.WhisperTranscriber") as MockTranscriber, \
         patch("main.write_srt") as mock_write:

        mock_extract.return_value = tmp_path / "audio.wav"
        mock_instance = MagicMock()
        mock_instance.transcribe.return_value = expected_segments
        MockTranscriber.return_value = mock_instance
        mock_write.return_value = tmp_path / "test.srt"

        result = process_video(video_path, output_dir=tmp_path)

        mock_extract.assert_called_once_with(video_path, tmp_path / "test.wav")
        mock_instance.transcribe.assert_called_once_with(tmp_path / "test.wav")
        mock_write.assert_called_once_with(expected_segments, tmp_path / "test.srt")
        assert result == tmp_path / "test.srt"
