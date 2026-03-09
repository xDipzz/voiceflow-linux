from __future__ import annotations

import logging
import threading
from typing import Any

import numpy as np
import sounddevice as sd


class AudioRecorder:
    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        device: int | str | None = None,
        blocksize: int = 1024,
    ) -> None:
        self.sample_rate = sample_rate
        self.channels = channels
        self.device = device
        self.blocksize = blocksize
        self._lock = threading.Lock()
        self._frames: list[np.ndarray] = []
        self._stream: sd.InputStream | None = None

    def _callback(self, indata: np.ndarray, _frames: int, _time: Any, status: sd.CallbackFlags) -> None:
        if status:
            logging.debug("Audio status: %s", status)
        with self._lock:
            self._frames.append(indata.copy().reshape(-1))

    def start(self) -> bool:
        with self._lock:
            if self._stream is not None:
                return False

            self._frames = []
            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="float32",
                device=self.device,
                blocksize=self.blocksize,
                callback=self._callback,
            )
            self._stream = stream

        try:
            stream.start()
        except Exception:
            with self._lock:
                self._stream = None
            raise
        return True

    def stop(self) -> tuple[np.ndarray, float]:
        with self._lock:
            stream = self._stream
            self._stream = None

        if stream is None:
            return np.empty(0, dtype=np.float32), 0.0

        stream.stop()
        stream.close()

        with self._lock:
            frames = list(self._frames)
            self._frames = []

        if not frames:
            return np.empty(0, dtype=np.float32), 0.0

        audio = np.concatenate(frames).astype(np.float32, copy=False)
        duration = audio.shape[0] / float(self.sample_rate)
        return audio, duration

    @staticmethod
    def list_input_devices() -> list[dict[str, Any]]:
        return [
            device
            for device in sd.query_devices()
            if int(device.get("max_input_channels", 0)) > 0
        ]
