# transcriber/ocr_transcriber.py
"""画面烧录字幕的 OCR 识别模块。

和 WhisperTranscriber 输出同样的 segments 结构，方便上层合并/复用 SRT 输出。
"""
from pathlib import Path
from typing import List, Dict, Optional

import cv2
from rapidocr_onnxruntime import RapidOCR

from config import OCR_SAMPLE_FPS, OCR_USE_CUDA, OCR_MIN_TEXT_LEN


class OCRTranscriber:
    def __init__(
        self,
        sample_fps: float = OCR_SAMPLE_FPS,
        use_cuda: bool = OCR_USE_CUDA,
        min_text_len: int = OCR_MIN_TEXT_LEN,
    ):
        # cls=False：字幕都是水平的，跳过角度分类模型，提速约 1/3。
        self.ocr_engine = RapidOCR(
            det_use_cuda=use_cuda,
            rec_use_cuda=use_cuda,
            cls=False,
        )
        self.sample_fps = sample_fps
        self.min_text_len = min_text_len

    def transcribe(self, video_path: Path) -> List[Dict]:
        """识别视频画面字幕，返回 [{'start','end','text'}, ...]。"""
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise RuntimeError(f"无法打开视频: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        # 每隔 frame_interval 帧做一次 OCR
        frame_interval = max(1, int(round(fps / self.sample_fps)))

        segments: List[Dict] = []
        cur_text: Optional[str] = None
        cur_start = 0.0
        last_ts = 0.0

        frame_idx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            if frame_idx % frame_interval == 0:
                ts = frame_idx / fps
                last_ts = ts
                text = self._ocr_frame(frame)

                # 文字变了 → 把上一段封口，开启新一段
                if text != cur_text:
                    if cur_text:
                        segments.append({
                            "start": round(cur_start, 3),
                            "end": round(ts, 3),
                            "text": cur_text,
                        })
                    cur_text = text
                    cur_start = ts

            frame_idx += 1

        cap.release()

        # 收尾：最后一段
        if cur_text:
            segments.append({
                "start": round(cur_start, 3),
                "end": round(last_ts, 3),
                "text": cur_text,
            })

        # 过滤掉空文本的段（识别不到字的画面）
        return [s for s in segments if s["text"]]

    def _ocr_frame(self, frame) -> str:
        """对一帧做 OCR，把所有检测到的文字框拼成一行。"""
        result, _ = self.ocr_engine(frame)
        if not result:
            return ""
        parts = [
            text
            for _box, text, _score in result
            if len(text) >= self.min_text_len
        ]
        return "".join(parts).strip()
