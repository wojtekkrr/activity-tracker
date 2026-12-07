import ctypes
from ctypes import wintypes


# Odwzorowanie LASTINPUTINFO z WinAPI: kolejność i typy pól muszą się zgadzać
class _LastInputInfo(ctypes.Structure):  # pylint: disable=too-few-public-methods
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


def idle_seconds() -> float:
    # WinAPI wymaga rozmiaru przed wywołaniem
    info = _LastInputInfo(cbSize=ctypes.sizeof(_LastInputInfo))
    if not ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info)):
        # Musi być wyjątek, bo czasem potrafi nie zapisać po cichu
        raise OSError("Błąd w GetLastInputInfo")

    ms: int = ctypes.windll.kernel32.GetTickCount() - info.dwTime
    return ms / 1000
