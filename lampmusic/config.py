import os
from dataclasses import dataclass

from dotenv import load_dotenv

# Загрузка .env 
load_dotenv()


def _require(name: str) -> str:
    """Вернуть переменную окружения или выбросить исключение, если её нет."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Переменная окружения {name} не задана. "
            f"Скопируйте .env.example в .env и заполните значения."
        )
    return value


@dataclass(frozen=True)
class AudioConfig:
    """п араметры захвата звука."""

    rate: int = 44100
    chunk: int = 1024
    channels: int = 1


@dataclass(frozen=True)
class BrightnessConfig:
    """Лимиты яркости лампы в процентах"""

    minimum: int = int(os.getenv("MIN_BRIGHTNESS", "10"))
    maximum: int = int(os.getenv("MAX_BRIGHTNESS", "50"))


@dataclass(frozen=True)
class HomeAssistantConfig:
    """Настройки бэкенда Home Assistant."""

    url: str
    token: str
    entity_id: str

    @classmethod
    def from_env(cls) -> "HomeAssistantConfig":
        return cls(
            url=_require("HA_URL"),
            token=_require("HA_TOKEN"),
            entity_id=_require("HA_ENTITY_ID"),
        )


@dataclass(frozen=True)
class MiioConfig:
    """Настройки лампы xiaomi (miio_yeelight)"""

    ip: str
    token: str

    @classmethod
    def from_env(cls) -> "MiioConfig":
        return cls(ip=_require("LAMP_IP"), token=_require("LAMP_TOKEN"))


def default_backend() -> str:
    return os.getenv("LAMP_BACKEND", "home_assistant")
