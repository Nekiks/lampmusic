"""Захват звука и частотный анализ (FFT).

Общий для всех backend'ов слой: открывает аудиовход, читает кадры и
раскладывает каждый кадр на три частотных диапазона — басы, середину и высокие.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, List, NamedTuple, Tuple

import numpy as np
import pyaudio

from .config import AudioConfig

# Границы частотных диапазонов в Гц: (низ, верх).
BASS_BAND: Tuple[int, int] = (20, 120)      # бас
MID_BAND: Tuple[int, int] = (120, 2000)     # вокал и мелодия
HIGH_BAND: Tuple[int, int] = (2000, 18000)  # например тарелки


class Bands(NamedTuple):
    """Усреднённая энергия по трём частотным диапазонам """

    bass: float
    mid: float
    high: float


@dataclass
class InputDevice:
    """Доступный аудиовход"""

    index: int
    name: str


class AudioCapture:
    """Контекстный менеджер над PyAudio потоком ввода """

    def __init__(self, device_index: int, config: AudioConfig | None = None) -> None:
        self.config = config or AudioConfig()
        self._pa = pyaudio.PyAudio()
        self._stream = self._pa.open(
            format=pyaudio.paInt16,
            channels=self.config.channels,
            rate=self.config.rate,
            input=True,
            input_device_index=device_index,
            frames_per_buffer=self.config.chunk,
        )

    @staticmethod
    def list_input_devices() -> List[InputDevice]:
        """Список доступных устройств записи."""
        pa = pyaudio.PyAudio()
        try:
            devices = []
            for i in range(pa.get_device_count()):
                info = pa.get_device_info_by_index(i)
                if info["maxInputChannels"] > 0:
                    devices.append(InputDevice(index=i, name=str(info["name"])))
            return devices
        finally:
            pa.terminate()

    def frames(self) -> Iterator[Bands]:
        """Бесконечный поток проанализированных фрэймлв"""
        chunk = self.config.chunk
        rate = self.config.rate
        while True:
            data = self._stream.read(chunk, exception_on_overflow=False)
            samples = np.frombuffer(data, dtype=np.int16)
            yield analyze(samples, rate)

    def close(self) -> None:
        self._stream.stop_stream()
        self._stream.close()
        self._pa.terminate()

    def __enter__(self) -> "AudioCapture":
        return self

    def __exit__(self, *_exc) -> None:
        self.close()


def analyze(samples: np.ndarray, rate: int) -> Bands:
    """Разложить фрэйм на басы / середину / высокие через FFT."""
    fft = np.abs(np.fft.rfft(samples))
    freqs = np.fft.rfftfreq(len(samples), d=1.0 / rate)

    def band(low: int, high: int) -> float:
        value = np.mean(fft[(freqs >= low) & (freqs <= high)])
        return 0.0 if np.isnan(value) else float(value)

    return Bands(
        bass=band(*BASS_BAND),
        mid=band(*MID_BAND),
        high=band(*HIGH_BAND),
    )
