from __future__ import annotations

import logging
import os
import re
import shutil
import threading
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

from config import AppConfig


class Transcriber:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._model_lock = threading.Lock()
        self._model: WhisperModel | None = None
        self.device, self.compute_type = self._resolve_runtime()

    def _resolve_runtime(self) -> tuple[str, str]:
        if self.config.enable_gpu and shutil.which("nvidia-smi"):
            return "cuda", "float16"
        return "cpu", "int8"

    def _load_model(self) -> WhisperModel:
        with self._model_lock:
            if self._model is None:
                logging.info(
                    "Loading model=%s device=%s compute_type=%s",
                    self.config.model,
                    self.device,
                    self.compute_type,
                )
                self._model = WhisperModel(
                    self.config.model,
                    device=self.device,
                    compute_type=self.compute_type,
                    cpu_threads=max(os.cpu_count() or 1, 1),
                    download_root=str(Path(self.config.normalized_download_root())),
                )
        return self._model

    def preload_async(self) -> threading.Thread:
        thread = threading.Thread(target=self._load_model, daemon=True, name="whisper-preload")
        thread.start()
        return thread

    def transcribe(self, audio: np.ndarray) -> str:
        if audio.size == 0:
            return ""

        model = self._load_model()
        segments, _info = model.transcribe(
            audio,
            beam_size=1,
            best_of=1,
            patience=1,
            temperature=0.0,
            condition_on_previous_text=False,
            vad_filter=self.config.vad_filter,
            language=self.config.language,
        )
        text = " ".join(segment.text.strip() for segment in segments if segment.text.strip())
        return re.sub(r"\s+", " ", text).strip()
