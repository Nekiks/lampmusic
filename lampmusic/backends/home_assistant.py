import requests

from ..color import Frame
from ..config import HomeAssistantConfig
from .base import LampBackend


class HomeAssistantBackend(LampBackend):
    name = "home_assistant"

    def __init__(self, config: HomeAssistantConfig) -> None:
        self.config = config
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Authorization": f"Bearer {config.token}",
                "Content-Type": "application/json",
            }
        )

    def send(self, frame: Frame) -> None:
        payload = {
            "entity_id": self.config.entity_id,
            "rgb_color": list(frame.color),
            "brightness_pct": frame.brightness,
            "transition": 0,
        }
        try:
            # короткий таймаут для стабильной работы
            self._session.post(self.config.url, json=payload, timeout=0.04)
        except requests.exceptions.RequestException:
            pass

    def close(self) -> None:
        self._session.close()
