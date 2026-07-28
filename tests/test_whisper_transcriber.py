# tests/test_whisper_transcriber.py
from pathlib import Path
from unittest.mock import patch, MagicMock
from transcriber.whisper_transcriber import WhisperTranscriber


def test_transcriber_returns_segments():
    fake_segment = MagicMock()
    fake_segment.start = 1.0
    fake_segment.end = 3.5
    fake_segment.text = "  你好世界  "

    with patch("transcriber.whisper_transcriber.WhisperModel") as MockModel:
        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([fake_segment], None)
        MockModel.return_value = mock_model

        transcriber = WhisperTranscriber(model_size="tiny")
        segments = transcriber.transcribe(Path("audio.wav"))

        assert len(segments) == 1
        assert segments[0]["start"] == 1.0
        assert segments[0]["end"] == 3.5
        assert segments[0]["text"] == "你好世界"
