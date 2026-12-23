import ctypes
from ctypes import wintypes


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUTUNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", INPUTUNION)]


user32 = ctypes.WinDLL("user32", use_last_error=True)
SendInput = user32.SendInput
SendInput.argtypes = (wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int)
SendInput.restype = wintypes.UINT

KEYBOARD = 1
KEYUP = 0x0002
UNICODE = 0x0004
VK_RETURN = 0x0D


def send_inputs(inputs: list[INPUT]) -> None:
    if inputs:
        arr = (INPUT * len(inputs))(*inputs)
        if SendInput(len(inputs), arr, ctypes.sizeof(INPUT)) != len(inputs):
            raise ctypes.WinError(ctypes.get_last_error())


def key(vk: int = 0, scan: int = 0, flags: int = 0) -> list[INPUT]:
    return [
        INPUT(
            type=KEYBOARD,
            union=INPUTUNION(ki=KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags)),
        ),
        INPUT(
            type=KEYBOARD,
            union=INPUTUNION(ki=KEYBDINPUT(wVk=vk, wScan=scan, dwFlags=flags | KEYUP)),
        ),
    ]


def send_text(text: str) -> None:
    lines = text.splitlines()

    for i, line in enumerate(lines):
        data = line.encode("utf-16-le")
        chars = (ctypes.c_ushort * (len(data) // 2)).from_buffer_copy(data)

        send_inputs([item for char in chars for item in key(scan=char, flags=UNICODE)])

        if i < len(lines) - 1:
            send_inputs(key(vk=VK_RETURN))
