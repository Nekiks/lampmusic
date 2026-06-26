from collections import deque
from dataclasses import dataclass
from typing import Deque

from .audio import Bands
from .config import BrightnessConfig


class Color(tuple):
    """(r, g, b), 0-255. """

    def __new__(cls, r: int, g: int, b: int) -> "Color":
        return super().__new__(cls, (_clamp(r), _clamp(g), _clamp(b)))

    @property
    def r(self) -> int:
        return self[0]

    @property
    def g(self) -> int:
        return self[1]

    @property
    def b(self) -> int:
        return self[2]


def _clamp(value: int, low: int = 0, high: int = 255) -> int:
    return min(max(int(value), low), high)


@dataclass
class Frame:
    """фрэйм для отправки"""

    color: Color
    brightness: int


class SmartColorMapper:

    def __init__(self, brightness: BrightnessConfig, history_len: int = 80) -> None:
        self.brightness = brightness
        self._bass: Deque[float] = deque(maxlen=history_len)
        self._mid: Deque[float] = deque(maxlen=history_len)
        self._high: Deque[float] = deque(maxlen=history_len)

    def map(self, bands: Bands) -> Frame:
        self._bass.append(bands.bass)
        self._mid.append(bands.mid)
        self._high.append(bands.high)

        avg_bass = _avg(self._bass)
        avg_mid = _avg(self._mid)
        avg_high = _avg(self._high)

        # Коэфф = текущий звук / средний фон трека.
        r = int((bands.bass / avg_bass) * 110)
        g = int((bands.mid / avg_mid) * 90)
        b = int((bands.high / avg_high) * 110)

        r, g, b = self._split_dominant(r, g, b)
        color = Color(r, g, b)

        rel_volume = max(color) / 255 if max(color) > 0 else 0
        brightness = int(rel_volume * self.brightness.maximum)
        brightness = _clamp(brightness, self.brightness.minimum, self.brightness.maximum)

        return Frame(color=color, brightness=brightness)

    @staticmethod
    def _split_dominant(r: int, g: int, b: int) -> tuple[int, int, int]:
        """«Клубное» цветовое разделение по доминирующему диапазону."""
        peak = max(r, g, b)
        if peak <= 0:
            return r, g, b
        if peak == r:  # бас -> чистый красный
            return r, int(g * 0.05), int(b * 0.3)
        if peak == g:  # вокал/инструменты -> зелёный
            return int(r * 0.05), g, int(b * 0.2)
        return int(r * 0.2), int(g * 0.05), b  # высокие -> синий/фиолетовый


class SimpleColorMapper:
    """Простой маппер с фиксированными множителями чувствительности."""

    def __init__(
        self,
        brightness: BrightnessConfig,
        bass_div: float = 5000,
        mid_div: float = 3000,
        high_div: float = 1000,
    ) -> None:
        self.brightness = brightness
        self.bass_div = bass_div
        self.mid_div = mid_div
        self.high_div = high_div

    def map(self, bands: Bands) -> Frame:
        color = Color(
            int(bands.bass / self.bass_div),
            int(bands.mid / self.mid_div),
            int(bands.high / self.high_div),
        )
        rel_volume = max(color) / 255 if max(color) > 0 else 0
        brightness = _clamp(
            int(rel_volume * self.brightness.maximum),
            self.brightness.minimum,
            self.brightness.maximum,
        )
        return Frame(color=color, brightness=brightness)


def _avg(history: Deque[float]) -> float:
    if not history:
        return 1.0
    mean = sum(history) / len(history)
    return mean if mean > 0 else 1.0
