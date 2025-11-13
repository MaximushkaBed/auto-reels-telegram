import os
from telegram import Bot
from telegram.error import TelegramError
from src.nlp_parser import CarInfo

# Получение токена бота и ID канала из переменных окружения
# В реальном проекте пользователь должен будет предоставить эти данные
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID = os.environ.get("TELEGRAM_CHANNEL_ID") # Может быть @username или -100xxxxxxxxxx

def publish_post(photo_path: str, caption: str) -> bool:
    """
    Публикует фото с подписью в Telegram-канал.
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHANNEL_ID:
        print("Ошибка: Не заданы переменные окружения TELEGRAM_BOT_TOKEN или TELEGRAM_CHANNEL_ID.")
        print("Публикация в Telegram пропущена.")
        return False

    if not os.path.exists(photo_path):
        print(f"Ошибка: Файл фото не найден по пути {photo_path}")
        return False

    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        
        print(f"Публикация фото {photo_path} в канал {TELEGRAM_CHANNEL_ID}...")
        
        with open(photo_path, 'rb') as photo_file:
            bot.send_photo(
                chat_id=TELEGRAM_CHANNEL_ID,
                photo=photo_file,
                caption=caption,
                parse_mode='Markdown' # Используем Markdown для форматирования
            )
        
        print("Пост успешно опубликован.")
        return True
        
    except TelegramError as e:
        print(f"Ошибка Telegram API: {e}")
        return False
    except Exception as e:
        print(f"Неизвестная ошибка при публикации в Telegram: {e}")
        return False

if __name__ == '__main__':
    # Пример использования
    
    # Имитация данных
    MOCK_PHOTO_PATH = "mock_car_frame.jpg"
    MOCK_CAPTION = "В продаже: Hyundai Solaris 2018 года, объем 1.6 л, коробка автомат, пробег 50000 км.\n\nЦена: 950 тысяч рублей"
    
    # Создаем фиктивный файл для теста
    try:
        from PIL import Image
        img = Image.new('RGB', (600, 400), color = 'red')
        img.save(MOCK_PHOTO_PATH)
        print(f"Создан фиктивный файл: {MOCK_PHOTO_PATH}")
    except ImportError:
        print("PIL не установлен. Создайте фиктивный файл вручную для теста.")
        
    print("\n--- Тест публикации ---")
    print("Для успешного теста необходимо установить переменные окружения:")
    print("export TELEGRAM_BOT_TOKEN='ВАШ_ТОКЕН'")
    print("export TELEGRAM_CHANNEL_ID='@ВАШ_КАНАЛ_ИЛИ_ID'")
    
    # publish_post(MOCK_PHOTO_PATH, MOCK_CAPTION)
    
    # Очистка
    if os.path.exists(MOCK_PHOTO_PATH):
        os.remove(MOCK_PHOTO_PATH)
        print(f"Удален фиктивный файл: {MOCK_PHOTO_PATH}")
