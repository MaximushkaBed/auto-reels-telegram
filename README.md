# auto-reels-telegram

Automated Telegram publisher for car sales Reels, featuring yt-dlp, rev.ai ASR, YOLOv8 car detection, and NLP parsing.

## Описание

Проект реализует сквозной процесс:
1.  **Загрузка видео** из Instagram Reels (через `yt-dlp`).
2.  **Извлечение аудио** (через `ffmpeg`).
3.  **Распознавание речи** (через rev.ai API) с получением временных меток.
4.  **Детекция автомобиля** на кадрах (через YOLOv8) для определения первого кадра с машиной (`t_car`).
5.  **NLP-парсинг** транскрипции для извлечения марки, модели, года, цены и других характеристик.
6.  **Генерация краткого описания** и публикация поста (фото + текст) в Telegram-канал.

## Установка и запуск

### 1. Требования

*   Python 3.11+
*   Системная утилита `ffmpeg` (уже установлена в окружении, но может потребоваться для локального запуска).

### 2. Клонирование репозитория

```bash
git clone https://github.com/MaximushkaBed/auto-reels-telegram.git
cd auto_reels_bot
```

### 3. Настройка окружения

Создайте и активируйте виртуальное окружение:

```bash
python3.11 -m venv venv
source venv/bin/activate
```

Установите зависимости:

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Для работы программы требуются следующие переменные окружения:

| Переменная | Описание |
| :--- | :--- |
| `REVAI_ACCESS_TOKEN` | Ключ для доступа к rev.ai API. |
| `TELEGRAM_BOT_TOKEN` | Токен вашего Telegram-бота. |
| `TELEGRAM_CHANNEL_ID` | ID вашего Telegram-канала (например, `@my_channel` или `-1001234567890`). |
| `YTDL_USER` | (Опционально) Логин Instagram для авторизации yt-dlp. |
| `YTDL_PASS` | (Опционально) Пароль Instagram для авторизации yt-dlp. |

Вы можете создать файл `.env` или экспортировать переменные в сессии:

```bash
export REVAI_ACCESS_TOKEN='ВАШ_КЛЮЧ_REVAI'
export TELEGRAM_BOT_TOKEN='ВАШ_ТОКЕН'
export TELEGRAM_CHANNEL_ID='ВАШ_ID_КАНАЛА'
export YTDL_USER='ВАШ_ЛОГИН_INSTAGRAM'
export YTDL_PASS='ВАШ_ПАРОЛЬ_INSTAGRAM'
```

### 5. Запуск

Запустите основной скрипт `main.py`.
В файле `main.py` вам нужно будет изменить переменную `INSTAGRAM_USERNAME` на имя целевого аккаунта.

**Внимание:** В текущей версии `main.py` реализована **имитация** полного цикла для демонстрации логики, так как для реального тестирования требуются действующие ключи API и реальный URL Reels-видео с автомобилем.

Для запуска **реального** цикла, вам нужно будет изменить функцию `if __name__ == '__main__':` в `main.py`, заменив имитацию на вызов `process_reel(REAL_REEL_URL)`.

```python
# main.py (пример реального запуска)
if __name__ == '__main__':
    INSTAGRAM_USERNAME = "avtosalon_almaty" # <--- ЗАМЕНИТЕ НА РЕАЛЬНЫЙ АККАУНТ
    REELS_TO_CHECK = 5 # Количество последних Reels для проверки
    main_loop(INSTAGRAM_USERNAME, REELS_TO_CHECK)
```

Запуск:

```bash
python main.py
```

## Структура проекта

```
auto_reels_bot/
├── main.py                 # Основной скрипт, интегрирующий все модули
├── requirements.txt        # Список зависимостей Python
├── README.md               # Этот файл
├── media/                  # Директория для временных файлов (видео, аудио, кадры)
└── src/
    ├── __init__.py
    ├── media_processor.py  # Загрузка видео (yt-dlp) и извлечение аудио (ffmpeg)
    ├── asr_processor.py    # Распознавание речи (rev.ai API)
    ├── car_detector.py     # Детекция автомобиля (YOLOv8) и поиск t_car
    ├── nlp_parser.py       # Парсинг текста и генерация описания
    └── telegram_publisher.py # Публикация в Telegram
```
