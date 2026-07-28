# tests/test_audio_extractor.py
from pathlib import Path
import pytest
from unittest.mock import patch, MagicMock
from extractor.audio_extractor import extract_audio, check_ffmpeg

def test_check_ffmpeg_returns_true_when_available():
    with patch("extractor.audio_extractor.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        assert check_ffmpeg() is True

def test_check_ffmpeg_returns_false_when_missing():
    with patch("extractor.audio_extractor.subprocess.run") as mock_run:
        mock_run.side_effect = FileNotFoundError()
        assert check_ffmpeg() is False

def test_extract_audio_builds_correct_command():
    with patch("extractor.audio_extractor.subprocess.run") as mock_run, \
         patch("extractor.audio_extractor.check_ffmpeg", return_value=True):
        mock_run.return_value = MagicMock(returncode=0)
        extract_audio(Path("input.mp4"), Path("output.wav"))
        args, kwargs = mock_run.call_args
        cmd = args[0]
        assert "ffmpeg" in cmd
        assert "input.mp4" in cmd
        assert "output.wav" in cmd
        assert "-ar" in cmd and "16000" in cmd
        assert "-ac" in cmd and "1" in cmd
