import yt_dlp
import os
from typing import List, Dict, Any

# Для работы с Instagram через yt-dlp часто требуется авторизация.
# Рекомендуется использовать переменные окружения для передачи куки или логина/пароля.
# Например: export YTDL_USER="username" YTDL_PASS="password"

def get_latest_reels_urls(instagram_username: str, count: int = 5) -> List[str]:
    """
    Получает URL последних Reels из заданного Instagram-аккаунта с помощью yt-dlp.
    
    ВНИМАНИЕ: Для работы с закрытыми аккаунтами или для обхода ограничений
    Instagram может потребоваться передача куки или данных для входа.
    """
    
    # URL для yt-dlp для получения медиа из профиля
    profile_url = f"https://www.instagram.com/{instagram_username}/"
    
    # Настройки yt-dlp
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True, # Нам нужны только метаданные
        'extract_flat': 'in_playlist', # Извлекать только URL, без полной информации
        'force_generic_extractor': True, # Убедиться, что используется общий экстрактор
        'dump_single_json': True, # Выводить метаданные в JSON
        'playlistend': count, # Ограничить количество последних элементов
        'match_filter': yt_dlp.utils.match_filter_func('is_reel'), # Фильтр только для Reels
    }
    
    reel_urls = []
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # yt-dlp возвращает метаданные для каждого элемента в плейлисте (профиле)
            info = ydl.extract_info(profile_url, download=False)
            
            if 'entries' in info:
                for entry in info['entries']:
                    # Проверяем, что это Reels (хотя мы уже фильтровали)
                    if entry.get('ie_key') == 'Instagram' and 'reel' in entry.get('url', ''):
                        reel_urls.append(entry['url'])
                        
            print(f"Найдено {len(reel_urls)} последних Reels для @{instagram_username}.")
            return reel_urls
            
    except Exception as e:
        print(f"Ошибка при получении Reels с помощью yt-dlp: {e}")
        print("Возможно, требуется авторизация. Попробуйте установить переменные окружения YTDL_USER и YTDL_PASS.")
        return []

if __name__ == '__main__':
    # Пример использования (замените на реальный аккаунт)
    TEST_USERNAME = "instagram" # Пример общедоступного аккаунта
    
    print(f"--- Тест получения Reels для @{TEST_USERNAME} ---")
    urls = get_latest_reels_urls(TEST_USERNAME, count=3)
    
    if urls:
        print("\nПолученные URL Reels:")
        for url in urls:
            print(f"- {url}")
    else:
        print("Не удалось получить URL Reels.")
