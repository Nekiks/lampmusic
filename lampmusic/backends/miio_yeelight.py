from miio import Yeelight

from ..color import Frame
from ..config import MiioConfig
from .base import LampBackend


class MiioYeelightBackend(LampBackend):
    name = "miio_yeelight"

    def __init__(self, config: MiioConfig) -> None:
        self.config = config
        self._lamp = Yeelight(ip=config.ip, token=config.token)
        self._lamp.on()

    def send(self, frame: Frame) -> None:
        r, g, b = frame.color
        color_int = (r << 16) + (g << 8) + b
        try:
            self._lamp.send("set_rgb", [color_int, "sudden", 0])
        except Exception:
            pass
