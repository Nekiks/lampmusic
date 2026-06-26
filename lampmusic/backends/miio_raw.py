import codecs
import hashlib
import socket
import time

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from ..color import Frame
from ..config import MiioConfig
from .base import LampBackend

PORT = 54321
HANDSHAKE_PACKET = bytes([0xFF] * 32)

# siid/piid свойства цвета у bedside lamp.
COLOR_SIID = 2
COLOR_PIID = 5


class MiioHandshakeError(RuntimeError):
    """Лампа не ответила на handshake """


class MiioRawBackend(LampBackend):
    name = "miio_raw"

    def __init__(self, config: MiioConfig) -> None:
        self.config = config
        self._token = codecs.decode(config.token, "hex")
        self._key = hashlib.md5(self._token).digest()
        self._iv = hashlib.md5(self._key + self._token).digest()

        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.settimeout(2.0)
        self._device_id, lamp_ts = self._handshake()

        # синхронизируемся со внутренним временем лампы.
        self._time_offset = lamp_ts - int(time.time())
        self._msg_id = 1

    def _handshake(self) -> tuple[bytes, int]:
        try:
            self._sock.sendto(HANDSHAKE_PACKET, (self.config.ip, PORT))
            res, _ = self._sock.recvfrom(1024)
        except socket.timeout as exc:
            raise MiioHandshakeError(
                f"Лампа {self.config.ip} не ответила на handshake. "
                "Проверьте IP, перезагрузите лампу"
            ) from exc

        device_id = res[8:12]
        lamp_timestamp = int.from_bytes(res[12:16], "big")
        return device_id, lamp_timestamp

    def _encrypt(self, data: bytes) -> bytes:
        pad_len = 16 - (len(data) % 16)
        data += bytes([pad_len] * pad_len)
        cipher = Cipher(algorithms.AES(self._key), modes.CBC(self._iv), backend=default_backend())
        encryptor = cipher.encryptor()
        return encryptor.update(data) + encryptor.finalize()

    def _build_packet(self, command_json: str, timestamp: int) -> bytes:
        payload = self._encrypt(command_json.encode())
        header = bytearray(32)
        header[0:2] = [0x21, 0x31]
        header[2:4] = (len(payload) + 32).to_bytes(2, "big")
        header[4:8] = [0x00, 0x00, 0x00, 0x00]
        header[8:12] = self._device_id
        header[12:16] = timestamp.to_bytes(4, "big")
        header[16:32] = hashlib.md5(header[0:16] + self._token + payload).digest()
        return bytes(header + payload)

    def send(self, frame: Frame) -> None:
        r, g, b = frame.color
        color_int = (r << 16) + (g << 8) + b
        timestamp = int(time.time()) + self._time_offset
        command = (
            f'{{"id":{self._msg_id},"method":"set_properties",'
            f'"params":[{{"siid":{COLOR_SIID},"piid":{COLOR_PIID},"value":{color_int}}}]}}'
        )
        try:
            self._sock.sendto(self._build_packet(command, timestamp), (self.config.ip, PORT))
        except OSError:
            pass
        self._msg_id += 1

    def close(self) -> None:
        self._sock.close()
