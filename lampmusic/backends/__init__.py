from .base import LampBackend

# фабрика
AVAILABLE = ("home_assistant", "miio_yeelight", "miio_raw")


def create(name: str) -> LampBackend:

    if name == "home_assistant":
        from ..config import HomeAssistantConfig
        from .home_assistant import HomeAssistantBackend

        return HomeAssistantBackend(HomeAssistantConfig.from_env())

    if name == "miio_yeelight":
        from ..config import MiioConfig
        from .miio_yeelight import MiioYeelightBackend

        return MiioYeelightBackend(MiioConfig.from_env())

    if name == "miio_raw":
        from ..config import MiioConfig
        from .miio_raw import MiioRawBackend

        return MiioRawBackend(MiioConfig.from_env())

    raise ValueError(f"Неизвестный backend: {name!r}. Доступны: {', '.join(AVAILABLE)}")


__all__ = ["LampBackend", "AVAILABLE", "create"]
