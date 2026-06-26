Светомузыка для умной лампы Xiaomi: программа слушает звук с аудиовхода, через быстрое преобразование Фурье (FFT) раскладывает его на басы / середину / высокие и в реальном времени транслирует цвет и яркость на лампу. **Для захвата системного звука требуется виртуальное аудиоустройство (протестировано и рекомендую, [BlackHole](https://github.com/ExistentialAudio/BlackHole) на macOS или Stereo Mix на Windows)!**
**Для работы нужен специальный токен лампы. Получить его можно через [Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor)**
---

## Основные возможности

* **Захват звука и FFT-анализ:** Чтение аудиопотока с выбранного входа и разложение каждого фрэйма на три частотных диапазона — басы (20–120 Гц), середину (120–2000 Гц) и высокие (2000–18000 Гц).
* **Умный режим (`smart`):** Автоподстройка чувствительности по истории трека за последние ~2 секунды плюс "клубное" цветовое разделение - лампа реагирует одинаково ярко и на тихих, и на громких записях.
* **Простой режим (`simple`):** Преобразование спектра в цвет по фиксированным множителям чувствительности.
* **Три бэкенда управления лампой:** Единый интерфейс `LampBackend` с реализациями под Home Assistant (REST API), `python-miio` (`set_rgb`) и "сырой" протокол miio.
* **Адаптивная яркость с лимитами:** Яркость вспышек считается относительно громкости фрэйма и жёстко удерживается в заданных пределах `MIN_BRIGHTNESS`–`MAX_BRIGHTNESS` (задается в .env).
* **Экономия сети:** Кадры с незначительным изменением цвета не отправляются, чтобы не перегружать сеть лампы.
* **Конфигурация через `.env`.**

---

## Архитектура проекта

```text
├── lampmusic/                  # Основной пакет
│   ├── cli.py                  # Разбор аргументов и главный цикл
│   ├── config.py               # Загрузка настроек из .env
│   ├── audio.py                # Захват звука + FFT-анализ 
│   ├── color.py                # Маппинг спектра в RGB и яркость (Smart/Simple)
│   ├── backends/               # Реализации управления лампой
│   │   ├── base.py             # Общий интерфейс LampBackend
│   │   ├── home_assistant.py   # REST API Home Assistant 
│   │   ├── miio_yeelight.py    # python-miio, команда set_rgb
│   │   └── miio_raw.py         # Сырой протокол miio 
│   └── __main__.py             # Запуск пакета как python -m lampmusic
├── tools/                      # Вспомогательные утилиты
│   └── miio_handshake.py       # Диагностика связи с лампой Xiaomi по miio
├── main.py                     # Главная точка входа
├── .env.example                # Шаблон конфигурации
├── requirements.txt            # Зависимости проекта
└── .gitignore                  # Исключения Git
```

---

## Быстрый старт

### 1. Подготовка окружения
Убедитесь, что в системе настроено виртуальное аудиоустройство для захвата звука (**BlackHole на macOS или Stereo Mix на Windows**).

Установите необходимые зависимости:
```bash
pip install -r requirements.txt
```

### 2. Настройка конфигурации
Скопируйте шаблон конфигурации и заполните своими значениями:
```bash
cp .env.example .env
```

```ini
# home_assistant | miio_yeelight | miio_raw
LAMP_BACKEND=home_assistant

HA_URL=http://localhost:8123/api/services/light/turn_on
HA_TOKEN=ВАШ_LONG_LIVED_ТОКЕН
HA_ENTITY_ID=light.your_lamp_entity_id

LAMP_IP=192.168.1.50
LAMP_TOKEN=ВАШ_32_СИМВОЛЬНЫЙ_HEX_ТОКЕН

MAX_BRIGHTNESS=50
MIN_BRIGHTNESS=10
```

---

## Выбор бэкенда

Всего есть три доступных backend:
1. `home_assistant`
2. `miio_yeelight`
3. `miio_raw`


**Перед запуском `miio_raw` рекомендуется проверить связь с лампой:**
```bash
python3 -m tools.miio_handshake            # IP берётся из .env
python3 -m tools.miio_handshake 192.168.1.50
```

---

## Использование программы

Запуск:
```bash
python3 main.py
```
Без флага `--device` программа покажет список аудиовходов и спросит номер устройства.

Пример выбора бэкенда, режима и аудиовхода:
```bash
python3 main.py --backend miio_raw --mapper smart --device 2
```
Тот же запуск, но в качестве модуля:
```bash
python3 -m lampmusic --backend home_assistant
```

### Параметры запуска

| Аргумент | Значения | По умолчанию |
|---|---|---|
| `-b, --backend` | `home_assistant`, `miio_yeelight`, `miio_raw` | `LAMP_BACKEND` или `home_assistant` |
| `-m, --mapper` | `smart`, `simple` | `smart` |

Лимиты яркости задаются в `.env` параметрами `MIN_BRIGHTNESS` и `MAX_BRIGHTNESS`.
