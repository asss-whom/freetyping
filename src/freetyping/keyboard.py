import array
import ctypes

from .winapi import (
    INPUT,
    INPUT_KEYBOARD,
    KEYBDINPUT,
    KEYEVENTF_KEYUP,
    KEYEVENTF_UNICODE,
    VK_RETURN,
    SendInput,
)


def _make_key(vk: int = 0, scan: int = 0, flags: int = 0) -> INPUT:
    inp = INPUT(type=INPUT_KEYBOARD)
    inp.union.ki = KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags)
    return inp


def _key_stroke(vk: int = 0, scan: int = 0, flags: int = 0) -> list[INPUT]:
    return [
        _make_key(vk, scan, flags),
        _make_key(vk, scan, flags | KEYEVENTF_KEYUP),
    ]


def _send_inputs(inputs: list[INPUT]) -> None:
    if len(inputs) == 0:
        return
    arr = (INPUT * len(inputs))(*inputs)
    if SendInput(len(inputs), arr, ctypes.sizeof(INPUT)) != len(inputs):
        raise OSError(ctypes.get_last_error())


def _send_line(text: str) -> None:
    """Send a single line of text (without line breaks)."""
    chars = array.array("H", text.encode("utf-16-le"))
    inputs = [
        inp for char in chars for inp in _key_stroke(scan=char, flags=KEYEVENTF_UNICODE)
    ]
    _send_inputs(inputs)


def _press_enter() -> None:
    """Send an Enter key stroke."""
    _send_inputs(_key_stroke(vk=VK_RETURN))


def send_text(text: str) -> None:
    """Simulate keyboard input for any text, supporting Unicode and multi-line text."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        _send_line(line)
        if i < len(lines) - 1:
            _press_enter()
