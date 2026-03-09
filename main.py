from __future__ import annotations

import logging
import signal
import threading
import time
from pathlib import Path

import pyautogui

from audio import AudioRecorder
from config import AppConfig, DEFAULT_CONFIG_PATH, load_config
from hotkey import PushToTalkHotkey
from tray import AppTray
from transcribe import Transcriber


pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0


class VoiceFlowApp:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self.running = threading.Event()
        self.running.set()
        self._processing_lock = threading.Lock()
        self._is_recording = False

        self.recorder = AudioRecorder(
            sample_rate=self.config.sample_rate,
            device=self.config.microphone_device,
        )
        self.transcriber = Transcriber(config)
        self.tray = AppTray(self.stop)
        self.hotkey = PushToTalkHotkey(
            binding=self.config.hotkey,
            on_press=self.start_recording,
            on_release=self.stop_recording,
        )

    def start(self) -> None:
        self.tray.run()
        self.hotkey.start()
        self.transcriber.preload_async()
        logging.info("VoiceFlow Linux started with config %s", DEFAULT_CONFIG_PATH)

        while self.running.is_set():
            time.sleep(0.2)

    def stop(self) -> None:
        if not self.running.is_set():
            return

        logging.info("Stopping VoiceFlow Linux")
        self.running.clear()
        if self._is_recording:
            self.recorder.stop()
            self._is_recording = False
        self.hotkey.stop()
        self.tray.stop()

    def start_recording(self) -> None:
        if self._is_recording or self._processing_lock.locked():
            return

        try:
            started = self.recorder.start()
        except Exception as exc:
            logging.exception("Failed to start recording: %s", exc)
            self.tray.set_state("error")
            return

        if started:
            logging.debug("Recording started")
            self._is_recording = True
            self.tray.set_state("recording")

    def stop_recording(self) -> None:
        if not self._is_recording:
            return

        self._is_recording = False
        audio, duration = self.recorder.stop()
        self.tray.set_state("processing")
        worker = threading.Thread(
            target=self._transcribe_and_type,
            args=(audio, duration),
            daemon=True,
            name="transcribe-and-type",
        )
        worker.start()

    def _transcribe_and_type(self, audio, duration: float) -> None:
        with self._processing_lock:
            try:
                if duration < self.config.min_record_seconds:
                    logging.debug("Discarded short recording %.3fs", duration)
                    return

                text = self.transcriber.transcribe(audio)
                if not text:
                    logging.info("No speech detected in %.3fs clip", duration)
                    return

                logging.info("Typed %d characters from %.2fs clip", len(text), duration)
                pyautogui.write(text, interval=self.config.typing_interval)
            except Exception as exc:
                logging.exception("Transcription failed: %s", exc)
                self.tray.set_state("error")
                time.sleep(1.0)
            finally:
                self.tray.set_state("idle")


def setup_logging(level: str) -> None:
    log_dir = Path(__file__).resolve().parent / "logs"
    log_dir.mkdir(exist_ok=True)

    handlers = [
        logging.StreamHandler(),
        logging.FileHandler(log_dir / "voiceflow.log"),
    ]
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=handlers,
    )


def main() -> None:
    config = load_config()
    setup_logging(config.log_level)
    app = VoiceFlowApp(config)

    def _shutdown(_signum, _frame) -> None:
        app.stop()

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)
    app.start()


if __name__ == "__main__":
    main()
