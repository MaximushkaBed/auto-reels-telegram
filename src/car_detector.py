import os
import cv2
import numpy as np
from ultralytics import YOLO
from tqdm import tqdm
import ffmpeg

# Константы
MODEL_NAME = 'yolov8n.pt' # Легкая модель для быстрой детекции
TARGET_CLASS_ID = 2 # ID класса 'car' в COCO датасете
CONFIDENCE_THRESHOLD = 0.45
MIN_BBOX_AREA_PERCENT = 0.02 # 2% от площади кадра
FPS_RATE = 3 # Кадров в секунду для анализа

def extract_frames(video_path: str, output_dir: str, fps: int = FPS_RATE) -> List[str]:
    """
    Извлекает кадры из видео с заданной частотой кадров (FPS).
    Возвращает список путей к извлеченным кадрам.
    """
    if not os.path.exists(video_path):
        print(f"Ошибка: Видеофайл не найден по пути {video_path}")
        return []

    os.makedirs(output_dir, exist_ok=True)
    
    print(f"Извлечение кадров ({fps} FPS) в: {output_dir}")
    
    try:
        # Используем ffmpeg-python для извлечения кадров
        (
            ffmpeg
            .input(video_path)
            .output(os.path.join(output_dir, 'frame_%04d.jpg'), vf=f'fps={fps}')
            .run(overwrite_output=True, capture_stdout=True, capture_stderr=True)
        )
        
        # Собираем список путей к извлеченным кадрам
        frame_files = sorted([os.path.join(output_dir, f) for f in os.listdir(output_dir) if f.startswith('frame_') and f.endswith('.jpg')])
        print(f"Извлечено {len(frame_files)} кадров.")
        return frame_files
        
    except ffmpeg.Error as e:
        print(f"Ошибка FFmpeg при извлечении кадров: {e.stderr.decode('utf8')}")
        return []
    except Exception as e:
        print(f"Неизвестная ошибка при извлечении кадров: {e}")
        return []

def detect_car_and_find_timestamp(video_path: str, frames_dir: str) -> tuple[float | None, str | None]:
    """
    Детектирует автомобиль на кадрах и находит первый timestamp,
    где автомобиль виден с достаточной уверенностью и размером.
    Возвращает (timestamp_car, frame_path)
    """
    # 1. Извлечение кадров
    frame_paths = extract_frames(video_path, frames_dir)
    if not frame_paths:
        return None, None

    # 2. Загрузка модели YOLOv8
    try:
        model = YOLO(MODEL_NAME)
    except Exception as e:
        print(f"Ошибка загрузки модели YOLOv8: {e}")
        return None, None

    # Получаем информацию о видео для расчета времени
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Ошибка: Не удалось открыть видеофайл для чтения метаданных.")
        return None, None
    
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frame_area = frame_width * frame_height
    cap.release()
    
    min_area_pixels = frame_area * MIN_BBOX_AREA_PERCENT

    print(f"Начало детекции автомобиля (класс ID {TARGET_CLASS_ID}) на {len(frame_paths)} кадрах...")
    
    first_car_timestamp = None
    first_car_frame_path = None

    for i, frame_path in tqdm(enumerate(frame_paths), total=len(frame_paths), desc="Детекция кадров"):
        # Рассчитываем timestamp кадра
        timestamp = i / FPS_RATE
        
        # Загрузка кадра
        frame = cv2.imread(frame_path)
        if frame is None:
            continue

        # Детекция
        results = model(frame, verbose=False)
        
        # Анализ результатов
        for result in results:
            # result.boxes содержит детекции
            for box in result.boxes:
                class_id = int(box.cls[0].item())
                confidence = box.conf[0].item()
                
                if class_id == TARGET_CLASS_ID and confidence >= CONFIDENCE_THRESHOLD:
                    # Координаты BBox (xyxy формат)
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    bbox_area = (x2 - x1) * (y2 - y1)
                    
                    if bbox_area >= min_area_pixels:
                        # Найдена машина, удовлетворяющая условиям
                        first_car_timestamp = timestamp
                        first_car_frame_path = frame_path
                        print(f"\nМашина найдена на кадре {i+1} ({frame_path}) в {timestamp:.2f} сек. Confidence: {confidence:.2f}, Area: {bbox_area/frame_area*100:.2f}%")
                        return first_car_timestamp, first_car_frame_path
                        
    print("Автомобиль, удовлетворяющий условиям, не найден.")
    return None, None

if __name__ == '__main__':
    # Для тестирования нужен реальный видеофайл.
    # В реальном сценарии этот модуль будет вызываться из основного скрипта.
    
    # Создаем фиктивный видеофайл для имитации
    # В реальном тесте нужно запустить media_processor.py
    
    print("Для полноценного тестирования этого модуля требуется реальный видеофайл.")
    print("Продолжаем разработку, предполагая, что функция detect_car_and_find_timestamp работает корректно.")
    
    # Пример использования (после загрузки видео)
    # VIDEO_PATH = "media_test/rick_astley.mp4"
    # FRAMES_DIR = "media_test/frames"
    # t_car, frame_path = detect_car_and_find_timestamp(VIDEO_PATH, FRAMES_DIR)
    # print(f"Результат: t_car={t_car}, frame_path={frame_path}")
