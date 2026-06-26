import os
import socket
import sys

from dotenv import load_dotenv

PORT = 54321
HANDSHAKE_PACKET = bytes([0xFF] * 32)


def main(argv: list[str]) -> int:
    load_dotenv()
    lamp_ip = argv[0] if argv else os.getenv("LAMP_IP")
    if not lamp_ip:
        print("Укажите IP аргументом или задайте LAMP_IP в .env")
        return 1

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)

    print(f"Отправка handshake на {lamp_ip}:{PORT}...")
    try:
        sock.sendto(HANDSHAKE_PACKET, (lamp_ip, PORT))
        res, _ = sock.recvfrom(1024)
    except socket.timeout:
        print("Лампа не ответила (timeout).")
        return 1
    finally:
        sock.close()

    print(f"Ответ получен, {len(res)} байт.")
    print(f"-> ID устройства: {res[8:12].hex()}")
    print(f"-> Время лампы (Unix): {int.from_bytes(res[12:16], 'big')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
