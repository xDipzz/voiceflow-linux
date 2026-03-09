from __future__ import annotations

import threading
from typing import Callable

import pystray
from PIL import Image, ImageDraw


STATE_COLORS = {
    "idle": "#2a9d8f",
    "recording": "#d62828",
    "processing": "#f4a261",
    "error": "#6d597a",
}


class AppTray:
    def __init__(self, on_quit: Callable[[], None]) -> None:
        self._state = "idle"
        self._on_quit = on_quit
        self._icon = pystray.Icon(
            "voiceflow-linux",
            self._build_image(self._state),
            "VoiceFlow Linux",
            menu=pystray.Menu(
                pystray.MenuItem("VoiceFlow Linux", None, enabled=False),
                pystray.MenuItem("Quit", self._quit_clicked),
            ),
        )

    def run(self) -> None:
        threading.Thread(target=self._icon.run, daemon=True, name="tray-icon").start()

    def stop(self) -> None:
        self._icon.stop()

    def set_state(self, state: str) -> None:
        self._state = state if state in STATE_COLORS else "idle"
        self._icon.icon = self._build_image(self._state)
        self._icon.title = f"VoiceFlow Linux [{self._state}]"
        self._icon.update_menu()

    def _quit_clicked(self, _icon: pystray.Icon, _item: pystray.MenuItem) -> None:
        threading.Thread(target=self._on_quit, daemon=True, name="tray-quit").start()

    @staticmethod
    def _build_image(state: str) -> Image.Image:
        bg = "#101418"
        color = STATE_COLORS.get(state, STATE_COLORS["idle"])
        image = Image.new("RGBA", (64, 64), bg)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((8, 8, 56, 56), radius=16, fill=bg, outline="#24303a", width=2)
        draw.ellipse((16, 14, 48, 46), fill=color)
        draw.rounded_rectangle((28, 38, 36, 52), radius=4, fill=color)
        draw.rounded_rectangle((20, 50, 44, 54), radius=2, fill="#dfe7ec")
        return image
