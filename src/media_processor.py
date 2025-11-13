import os
import subprocess
import yt_dlp
import ffmpeg

# Настройки для FFmpeg
FFMPEG_AUDIO_OPTS = {
    'acodec': 'pcm_s16le',
    'ar': '16000',
    'vn': None # Отключить видео
}

def download_video(url: str, output_dir: str) -> str:
    """
    Загружает видео с заданного URL с помощью yt-dlp.
    Возвращает путь к загруженному видеофайлу.
    """
    print(f"Загрузка видео с URL: {url}")
    
    # Создаем временную директорию для yt-dlp
    temp_dir = os.path.join(output_dir, "temp_download")
    os.makedirs(temp_dir, exist_ok=True)
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': os.path.join(temp_dir, '%(id)s.%(ext)s'),
        'quiet': True,
        'no_warnings': True,
        'merge_output_format': 'mp4',
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            # yt-dlp может вернуть список файлов, если это плейлист, но для Reels это обычно один файл
            # Находим имя файла, которое создал yt-dlp
            if 'entries' in info:
                video_id = info['entries'][0]['id']
            else:
                video_id = info['id']
            
            # Предполагаем, что файл будет иметь расширение mp4
            video_path = os.path.join(temp_dir, f"{video_id}.mp4")
            
            # Переименовываем файл в более простое имя и перемещаем в output_dir
            final_video_path = os.path.join(output_dir, f"{video_id}.mp4")
            
            # yt-dlp может создать файл с другим именем, поэтому ищем его
            downloaded_files = [os.path.join(temp_dir, f) for f in os.listdir(temp_dir) if f.endswith('.mp4')]
            if not downloaded_files:
                raise FileNotFoundError("Не удалось найти загруженный видеофайл.")
            
            os.rename(downloaded_files[0], final_video_path)
            
            # Удаляем временную директорию
            os.rmdir(temp_dir)
            
            print(f"Видео успешно загружено: {final_video_path}")
            return final_video_path
            
    except Exception as e:
        print(f"Ошибка при загрузке видео: {e}")
        return None

def extract_audio(video_path: str, output_dir: str) -> str:
    """
    Извлекает аудио из видеофайла с помощью FFmpeg.
    Сохраняет аудио в формате WAV (PCM, 16kHz).
    Возвращает путь к аудиофайлу.
    """
    if not os.path.exists(video_path):
        print(f"Ошибка: Видеофайл не найден по пути {video_path}")
        return None
        
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    audio_path = os.path.join(output_dir, f"{base_name}.wav")
    
    print(f"Извлечение аудио в: {audio_path}")
    
    try:
        # Используем ffmpeg-python для построения команды
        (
            ffmpeg
            .input(video_path)
            .output(audio_path, **FFMPEG_AUDIO_OPTS)
            .run(overwrite_output=True, capture_stdout=True, capture_stderr=True)
        )
        print("Аудио успешно извлечено.")
        return audio_path
    except ffmpeg.Error as e:
        print(f"Ошибка FFmpeg при извлечении аудио: {e.stderr.decode('utf8')}")
        return None
    except Exception as e:
        print(f"Неизвестная ошибка при извлечении аудио: {e}")
        return None

def process_media(url: str, output_dir: str):
    """
    Полный цикл обработки медиа: загрузка видео и извлечение аудио.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    video_path = download_video(url, output_dir)
    if not video_path:
        return None, None
        
    audio_path = extract_audio(video_path, output_dir)
    
    return video_path, audio_path

if __name__ == '__main__':
    # Пример использования (замените на реальный URL Reels)
    # Внимание: yt-dlp может не работать без авторизации для некоторых Instagram Reels.
    # Для целей тестирования используем общедоступное видео с YouTube.
    # В реальном проекте потребуется использовать Instagram Graph API или настроить yt-dlp с куками/логином.
    TEST_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ" # Rick Astley - Never Gonna Give You Up (для теста)
    OUTPUT_DIR = "media_test"
    
    # Создаем директорию для теста
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    video_file, audio_file = process_media(TEST_URL, OUTPUT_DIR)
    
    if video_file and audio_file:
        print("\n--- Результат ---")
        print(f"Видео: {video_file}")
        print(f"Аудио: {audio_file}")
        
        # Очистка
        # os.remove(video_file)
        # os.remove(audio_file)
        # os.rmdir(OUTPUT_DIR)
        # print("Тестовые файлы удалены.")
    else:
        print("\n--- Результат ---")
        print("Обработка медиа завершилась с ошибкой.")
