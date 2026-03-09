from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


@dataclass(slots=True)
class AppConfig:
    model: str = "base"
    microphone_device: int | str | None = None
    hotkey: list[str] = field(default_factory=lambda: ["space", "v"])
    enable_gpu: bool = True
    language: str | None = None
    sample_rate: int = 16000
    typing_interval: float = 0.0
    vad_filter: bool = True
    min_record_seconds: float = 0.15
    download_root: str = "~/.cache/voiceflow-linux/models"
    log_level: str = "INFO"

    def normalized_download_root(self) -> str:
        return str(Path(self.download_root).expanduser())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _normalize_hotkey(value: Any) -> list[str]:
    if isinstance(value, str):
        tokens = [token.strip().lower() for token in value.split("+") if token.strip()]
        return tokens or ["space", "v"]
    if isinstance(value, list):
        tokens = [str(token).strip().lower() for token in value if str(token).strip()]
        return tokens or ["space", "v"]
    return ["space", "v"]


def _normalize_model(value: Any) -> str:
    allowed = {"tiny", "base", "small", "medium"}
    model = str(value or "base").strip().lower()
    return model if model in allowed else "base"


def _normalize_device(value: Any) -> int | str | None:
    if value is None or value == "":
        return None
    if isinstance(value, int):
        return value
    text = str(value).strip()
    return int(text) if text.isdigit() else text


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> AppConfig:
    if not path.exists():
        config = AppConfig()
        save_config(config, path)
        return config

    data = json.loads(path.read_text(encoding="utf-8"))
    config = AppConfig(
        model=_normalize_model(data.get("model")),
        microphone_device=_normalize_device(data.get("microphone_device")),
        hotkey=_normalize_hotkey(data.get("hotkey")),
        enable_gpu=bool(data.get("enable_gpu", True)),
        language=data.get("language") or None,
        sample_rate=int(data.get("sample_rate", 16000)),
        typing_interval=float(data.get("typing_interval", 0.0)),
        vad_filter=bool(data.get("vad_filter", True)),
        min_record_seconds=float(data.get("min_record_seconds", 0.15)),
        download_root=str(data.get("download_root", "~/.cache/voiceflow-linux/models")),
        log_level=str(data.get("log_level", "INFO")).upper(),
    )
    save_config(config, path)
    return config


def save_config(config: AppConfig, path: Path = DEFAULT_CONFIG_PATH) -> None:
    path.write_text(json.dumps(config.to_dict(), indent=2), encoding="utf-8")
