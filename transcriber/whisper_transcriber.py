# transcriber/whisper_transcriber.py
from pathlib import Path
from typing import List, Dict, Optional

from faster_whisper import WhisperModel

from config import (
    WHISPER_MODEL_SIZE,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
    WHISPER_DOWNLOAD_ROOT,
)


class WhisperTranscriber:
    def __init__(
        self,
        model_size: str = WHISPER_MODEL_SIZE,
        device: str = WHISPER_DEVICE,
        compute_type: str = WHISPER_COMPUTE_TYPE,
        download_root: Optional[str] = None,
    ):
        # download_root 默认用 config 里的配置；None 表示用系统默认缓存路径
        if download_root is None:
            download_root = str(WHISPER_DOWNLOAD_ROOT) if WHISPER_DOWNLOAD_ROOT else None

        # 若指定了自定义目录，确保它存在
        if download_root:
            Path(download_root).mkdir(parents=True, exist_ok=True)

        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
            download_root=download_root,
        )

    def transcribe(self, audio_path: Path) -> List[Dict]:
        """识别音频，返回 [{'start': float, 'end': float, 'text': str}, ...]。"""
        segments, _ = self.model.transcribe(str(audio_path), language="zh")
        return [
            {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
            }
            for segment in segments
        ]
