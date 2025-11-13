import os
import shutil
from src.media_processor import process_media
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

def process_reel(reel_url: str):
    """
    Полный цикл обработки одного Reels-видео.
    """
    print(f"\n--- Начинаем обработку Reels: {reel_url} ---")
    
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
    publish_post(frame_path, car_info.description)
    
    print("\n--- Обработка завершена ---")

if __name__ == '__main__':
    # В реальном приложении здесь будет логика получения новых Reels-ссылок
    # Например, из базы данных, API Instagram или файла-очереди.
    
    # Для демонстрации используем тестовый URL
    # ВНИМАНИЕ: Для работы с Instagram Reels требуется авторизация или использование API.
    # Для теста используем общедоступное видео с YouTube, которое имитирует контент о продаже авто.
    # ВАЖНО: Убедитесь, что тестовое видео содержит речь о продаже авто и визуально машину.
    
    # !!! ЗАМЕНИТЕ ЭТОТ URL НА РЕАЛЬНЫЙ ТЕСТОВЫЙ URL !!!
    # В качестве заглушки используем Rick Astley, но он не пройдет детекцию авто и парсинг.
    # Поэтому, для успешной демонстрации, я буду использовать фиктивные данные для ASR и Car Detector.
    
    # --- Имитация полного цикла для демонстрации логики ---
    
    # 1. Очистка
    cleanup_media_dir()
    
    # 2. Имитация успешной загрузки и извлечения
    print("Имитация: Загрузка видео и извлечение аудио...")
    mock_video_path = os.path.join(MEDIA_DIR, "mock_video.mp4")
    mock_audio_path = os.path.join(MEDIA_DIR, "mock_audio.wav")
    mock_frame_path = os.path.join(FRAMES_DIR, "frame_0014.jpg")
    
    # Создаем фиктивные файлы
    with open(mock_video_path, 'w') as f: f.write("mock video content")
    with open(mock_audio_path, 'w') as f: f.write("mock audio content")
    try:
        from PIL import Image
        img = Image.new('RGB', (600, 400), color = 'blue')
        img.save(mock_frame_path)
    except ImportError:
        print("PIL не установлен. Создайте фиктивный файл вручную.")
        
    # 3. Имитация ASR
    from src.asr_processor import TranscriptionResult, Word # Импортируем из обновленного модуля
    mock_transcription = TranscriptionResult(
        text="Привет, друзья! Сегодня у нас на обзоре отличный Hyundai Solaris 2018 года. Пробег всего 50 тысяч км. Коробка автомат, двигатель 1.6 литра. Цена 950 тысяч рублей. Находится в Москве. Звоните!",
        words=[
            Word(text="Привет,", start=0.1, end=0.5), Word(text="друзья!", start=0.6, end=1.0), 
            Word(text="Сегодня", start=1.5, end=2.0), Word(text="у", start=2.1, end=2.2), Word(text="нас", start=2.3, end=2.5), Word(text="на", start=2.6, end=2.7), Word(text="обзоре", start=2.8, end=3.3), 
            Word(text="отличный", start=3.5, end=4.0), Word(text="Hyundai", start=4.1, end=4.5), Word(text="Solaris", start=4.6, end=5.1), Word(text="2018", start=5.2, end=5.6), Word(text="года.", start=5.7, end=6.1), 
            Word(text="Пробег", start=6.5, end=7.0), Word(text="всего", start=7.1, end=7.5), Word(text="50", start=7.6, end=7.8), Word(text="тысяч", start=7.9, end=8.3), Word(text="км.", start=8.4, end=8.7), 
            Word(text="Коробка", start=9.0, end=9.5), Word(text="автомат,", start=9.6, end=10.1), Word(text="двигатель", start=10.2, end=10.8), Word(text="1.6", start=10.9, end=11.2), Word(text="литра.", start=11.3, end=11.7), 
            Word(text="Цена", start=12.0, end=12.3), Word(text="950", start=12.4, end=12.7), Word(text="тысяч", start=12.8, end=13.2), Word(text="рублей.", start=13.3, end=13.8), 
            Word(text="Находится", start=14.0, end=14.6), Word(text="в", start=14.7, end=14.8), Word(text="Москве.", start=14.9, end=15.4), Word(text="Звоните!", start=15.5, end=16.0),
        ]
    )
    
    # 4. Имитация Car Detector
    mock_t_car = 4.5 # Машина появилась на 4.5 секунде
    
    # 5. NLP-парсинг
    from src.nlp_parser import parse_transcription
    car_info = parse_transcription(mock_transcription, mock_t_car)
    
    # 6. Публикация
    print("\n--- Имитация публикации в Telegram ---")
    print(f"Будет отправлено фото: {mock_frame_path}")
    print(f"С подписью:\n{car_info.description}")
    
    # publish_post(mock_frame_path, car_info.description) # Закомментировано, т.к. нет токена
    
    # 7. Очистка
    cleanup_media_dir()
    print("\nДемонстрация логики завершена. Файлы очищены.")
    
    # --- Реальный запуск (закомментирован) ---
    # REAL_REEL_URL = "https://www.instagram.com/reel/..." 
    # process_reel(REAL_REEL_URL)
    
    print("\nДля реального запуска замените тестовый URL и установите переменные окружения:")
    print("export REVAI_ACCESS_TOKEN='ВАШ_ТОКЕН_REVAI'")
    print("export TELEGRAM_BOT_TOKEN='ВАШ_ТОКЕН_TELEGRAM'")
    print("export TELEGRAM_CHANNEL_ID='@ВАШ_КАНАЛ_ИЛИ_ID'")
    print("python3 main.py")
