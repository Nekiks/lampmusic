"""Базовый интерфейс backend'а лампы."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..color import Frame


class LampBackend(ABC):
    """Общий интерфейс: принять кадр (цвет + яркость) и доставить на лампу."""

    name: str = "base"

    @abstractmethod
    def send(self, frame: Frame) -> None:
        """Отправить цвет и яркость на лампу"""

    def close(self) -> None:
        pass