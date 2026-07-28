# tests/test_srt_formatter.py
from pathlib import Path
from formatter.srt_formatter import format_time, write_srt


def test_format_time_formats_correctly():
    assert format_time(0.0) == "00:00:00,000"
    assert format_time(61.123) == "00:01:01,123"
    assert format_time(3661.5) == "01:01:01,500"


def test_write_srt_creates_file(tmp_path: Path):
    segments = [
        {"start": 1.0, "end": 3.5, "text": "你好"},
        {"start": 4.0, "end": 6.0, "text": "世界"},
    ]
    output_path = tmp_path / "output.srt"
    write_srt(segments, output_path)

    assert output_path.exists()
    content = output_path.read_text(encoding="utf-8")
    assert "1" in content
    assert "00:00:01,000 --> 00:00:03,500" in content
    assert "你好" in content
    assert "2" in content
    assert "世界" in content
