import os
import shutil
from src.media_processor import process_media
from src.instagram_fetcher import get_latest_reels_urls
import json
from src.asr_processor import transcribe_audio_revai as transcribe_audio
from src.car_detector import detect_car_and_find_timestamp
from src.nlp_parser import parse_transcription
from src.telegram_publisher import publish_post

# --- Константы ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(BASE_DIR, "media")
FRAMES_DIR = os.path.join(MEDIA_DIR, "frames")

def cleanup_media_dir():
    """Очищает директорию media."""
    if os.path.exists(MEDIA_DIR):
        shutil.rmtree(MEDIA_DIR)
    os.makedirs(MEDIA_DIR, exist_ok=True)
    os.makedirs(FRAMES_DIR, exist_ok=True)

def process_reel(reel_url: str, processed_reels: Dict[str, Any]):
    """
    Полный цикл обработки одного Reels-видео.
    """
    print(f"\n--- Начинаем обработку Reels: {reel_url} ---")
    
    # Проверяем, не был ли этот Reels уже обработан
    if reel_url in processed_reels:
        print("Этот Reels уже был обработан. Пропускаем.")
        return
    
    # 1. Загрузка видео и извлечение аудио
    
    # 1. Загрузка видео и извлечение аудио
    video_path, audio_path = process_media(reel_url, MEDIA_DIR)
    if not video_path or not audio_path:
        print("Ошибка на этапе загрузки/извлечения медиа. Прерываем.")
        return

    # 2. Распознавание речи (ASR)
    transcription = transcribe_audio(audio_path)
    if not transcription:
        print("Ошибка на этапе распознавания речи. Прерываем.")
        return
        
    print(f"Полный текст транскрипции: {transcription.text[:100]}...")

    # 3. Детекция автомобиля и определение ключевого кадра
    t_car, frame_path = detect_car_and_find_timestamp(video_path, FRAMES_DIR)
    if t_car is None or frame_path is None:
        print("Автомобиль не найден или не соответствует критериям. Прерываем.")
        return

    # 4. NLP-парсинг текста и генерация описания
    car_info = parse_transcription(transcription, t_car)
    
    print("\n--- Результаты парсинга ---")
    print(f"Марка/Модель: {car_info.make} {car_info.model}")
    print(f"Год: {car_info.year}")
    print(f"Цена: {car_info.price}")
    print(f"Описание:\n{car_info.description}")

    # 5. Публикация в Telegram
    print("\n--- Публикация в Telegram ---")
    if publish_post(frame_path, car_info.description):
        # 6. Сохранение в историю только при успешной публикации
        processed_reels[reel_url] = {
            "timestamp": time.time(),
            "video_path": video_path,
            "frame_path": frame_path,
            "car_info": car_info.to_dict()
        }
        print("URL Reels добавлен в историю обработанных.")
    
    print("\n--- Обработка завершена ---")

import time
from typing import Dict, Any

PROCESSED_REELS_FILE = os.path.join(BASE_DIR, "processed_reels.json")

def load_processed_reels() -> Dict[str, Any]:
    """Загружает историю обработанных Reels из JSON-файла."""
    if not os.path.exists(PROCESSED_REELS_FILE):
        return {}
    with open(PROCESSED_REELS_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_processed_reels(processed_reels: Dict[str, Any]):
    """Сохраняет историю обработанных Reels в JSON-файл."""
    with open(PROCESSED_REELS_FILE, 'w', encoding='utf-8') as f:
        json.dump(processed_reels, f, indent=4, ensure_ascii=False)

def main_loop(instagram_username: str, reels_count: int = 5):
    """
    Основной цикл: получает новые Reels и запускает обработку.
    """
    print(f"\n--- Запуск цикла для @{instagram_username} ---")
    
    # 1. Загрузка истории
    processed_reels = load_processed_reels()
    
    # 2. Получение последних Reels
    reel_urls = get_latest_reels_urls(instagram_username, reels_count)
    
    if not reel_urls:
        print("Не удалось получить URL Reels. Проверьте имя пользователя и авторизацию yt-dlp.")
        return

    # 3. Обработка новых Reels (в обратном порядке, от старых к новым)
    # Это гарантирует, что мы обрабатываем их в порядке публикации
    for reel_url in reversed(reel_urls):
        # Очистка временной директории перед каждой обработкой
        cleanup_media_dir()
        
        # Запуск сквозной обработки
        process_reel(reel_url, processed_reels)
        
        # Сохранение истории после каждой успешной обработки
        save_processed_reels(processed_reels)
        
    print("\n--- Цикл обработки завершен ---")


if __name__ == '__main__':
    # --- Реальный запуск ---
    
    # ВНИМАНИЕ: Для работы с Instagram через yt-dlp часто требуется авторизация.
    # Рекомендуется установить переменные окружения:
    # export YTDL_USER="username"
    # export YTDL_PASS="password"
    
    # !!! ЗАМЕНИТЕ ЭТО НА РЕАЛЬНЫЙ АККАУНТ !!!
    INSTAGRAM_USERNAME = "instagram" # Пример: "avtosalon_almaty"
    REELS_TO_CHECK = 5 # Количество последних Reels для проверки
    
    main_loop(INSTAGRAM_USERNAME, REELS_TO_CHECK)
    
    print("\nДля реального запуска замените INSTAGRAM_USERNAME и установите переменные окружения:")
    print("export REVAI_ACCESS_TOKEN='ВАШ_ТОКЕН_REVAI'")
    print("export TELEGRAM_BOT_TOKEN='ВАШ_ТОКЕН_TELEGRAM'")
    print("export TELEGRAM_CHANNEL_ID='@ВАШ_КАНАЛ_ИЛИ_ID'")
    print("export YTDL_USER='ВАШ_ЛОГИН_INSTAGRAM'")
    print("export YTDL_PASS='ВАШ_ПАРОЛЬ_INSTAGRAM'")
    print("python3 main.py")
