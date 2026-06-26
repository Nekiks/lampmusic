"""Точка входа: разбор аргументов, выбор устройства и главный цикл."""

from __future__ import annotations

import argparse
import sys

from . import backends
from .audio import AudioCapture
from .color import Frame, SimpleColorMapper, SmartColorMapper
from .config import AudioConfig, BrightnessConfig, default_backend

# порог изменения цвета, ниже которого кадр не отправляется (иначе перегруз сети)
MIN_COLOR_DELTA = 10


def _select_device(requested: int | None) -> int:
    devices = AudioCapture.list_input_devices()
    if not devices:
        print("Не найдено ни одного аудиовхода.")
        sys.exit(1)

    if requested is not None:
        return requested

    print("ДОСТУПНЫЕ АУДИОВХОДЫ:")
    for dev in devices:
        print(f"[{dev.index}] {dev.name}")
    try:
        return int(input("\nВведите номер устройства (например, BlackHole): "))
    except (ValueError, KeyboardInterrupt):
        sys.exit(0)


def _build_mapper(name: str, brightness: BrightnessConfig):
    if name == "smart":
        return SmartColorMapper(brightness)
    return SimpleColorMapper(brightness)


def _changed_enough(frame: Frame, prev: Frame | None) -> bool:
    if prev is None:
        return True
    return any(
        abs(frame.color[i] - prev.color[i]) >= MIN_COLOR_DELTA for i in range(3)
    )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="lampmusic",
        description="Светомузыка: управление умной лампой в такт звуку.",
    )
    parser.add_argument(
        "-b",
        "--backend",
        choices=backends.AVAILABLE,
        default=default_backend(),
        help="Бэк управления лампой (по умолчанию из LAMP_BACKEND).",
    )
    parser.add_argument(
        "-d",
        "--device",
        type=int,
        default=None,
        help="Индекс аудиовхода (если не указан - спросим интерактивно).",
    )
    parser.add_argument(
        "-m",
        "--mapper",
        choices=("smart", "simple"),
        default="smart",
        help="Алгоритм преобразования звука в цвет (по умолчанию smart).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    brightness = BrightnessConfig()
    device_index = _select_device(args.device)

    try:
        backend = backends.create(args.backend)
    except Exception as e: 
        print(f"Не удалось инициализировать бекенд '{args.backend}': {e}")
        return 1

    mapper = _build_mapper(args.mapper, brightness)

    print(
        f"\nЗапущено. backend={args.backend}, mapper={args.mapper}, "
        f"яркость {brightness.minimum}-{brightness.maximum}%. Ctrl+C - выход."
    )

    prev: Frame | None = None
    try:
        with AudioCapture(device_index, AudioConfig()) as capture:
            for bands in capture.frames():
                frame = mapper.map(bands)
                if not _changed_enough(frame, prev):
                    continue
                prev = frame
                backend.send(frame)
                r, g, b = frame.color
                print(
                    f"🎵 RGB: ({r}, {g}, {b}) | Яркость: {frame.brightness}%      ",
                    end="\r",
                )
    except KeyboardInterrupt:
        print("\n\nВыключение скрипта")
    finally:
        backend.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
