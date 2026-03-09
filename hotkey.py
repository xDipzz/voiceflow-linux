from __future__ import annotations

import logging
from typing import Callable

from pynput import keyboard


def _normalize_token(token: str) -> str:
    token = token.strip().lower()
    aliases = {
        " ": "space",
        "spacebar": "space",
        "return": "enter",
        "control": "ctrl",
        "control_l": "ctrl",
        "control_r": "ctrl",
        "alt_l": "alt",
        "alt_r": "alt",
        "shift_l": "shift",
        "shift_r": "shift",
    }
    return aliases.get(token, token)


def _normalize_key(key: keyboard.Key | keyboard.KeyCode | None) -> str | None:
    if key is None:
        return None
    if isinstance(key, keyboard.KeyCode):
        if key.char:
            return _normalize_token(key.char)
        return None
    if isinstance(key, keyboard.Key):
        name = key.name or str(key)
        return _normalize_token(name.replace("Key.", ""))
    return None


class PushToTalkHotkey:
    def __init__(
        self,
        binding: list[str],
        on_press: Callable[[], None],
        on_release: Callable[[], None],
    ) -> None:
        self.binding = [_normalize_token(token) for token in binding]
        self.required_keys = set(self.binding)
        self.on_press = on_press
        self.on_release = on_release
        self._active = False
        self._pressed: set[str] = set()
        self._listener = keyboard.Listener(on_press=self._handle_press, on_release=self._handle_release)

    def start(self) -> None:
        logging.info("Listening for push-to-talk hotkey: %s", " + ".join(self.binding))
        self._listener.start()

    def stop(self) -> None:
        self._listener.stop()

    def _handle_press(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        normalized = _normalize_key(key)
        if normalized is None:
            return

        self._pressed.add(normalized)
        if not self._active and self.required_keys.issubset(self._pressed):
            self._active = True
            self.on_press()

    def _handle_release(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        normalized = _normalize_key(key)
        if normalized is None:
            return

        was_active = self._active
        self._pressed.discard(normalized)
        if was_active and not self.required_keys.issubset(self._pressed):
            self._active = False
            self.on_release()
