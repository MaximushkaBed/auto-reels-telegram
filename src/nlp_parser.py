import re
import json
from typing import List, Dict, Any
from src.asr_processor import TranscriptionResult, Word # Импортируем модели данных

# --- Модели данных для результата парсинга ---

class CarInfo(object):
    """Класс для хранения извлеченной информации об автомобиле."""
    def __init__(self, make: str = None, model: str = None, year: int = None, 
                 price: str = None, gearbox: str = None, engine: str = None, 
                 mileage: str = None, city: str = None, description: str = None):
        self.make = make
        self.model = model
        self.year = year
        self.price = price
        self.gearbox = gearbox
        self.engine = engine
        self.mileage = mileage
        self.city = city
        self.description = description

    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__

# --- Константы и шаблоны для парсинга ---

# Шаблон для поиска цены (адаптирован из ТЗ)
# \d+[\s\u00A0]?\d*(?:\s?(?:тенге|т|тг|KZT|тыс|млн|руб|рублей|₽))
PRICE_REGEX = re.compile(r'(\d+[\s\u00A0]?\d*(?:\s?(?:тенге|т|тг|KZT|тыс|млн|руб|рублей|₽)))', re.IGNORECASE)

# Шаблоны для извлечения характеристик (упрощенные)
YEAR_REGEX = re.compile(r'(\d{4})\s+(?:года|г\.)', re.IGNORECASE)
MILEAGE_REGEX = re.compile(r'(\d+[\s\u00A0]?\d*)\s+(?:тыс\.\s+)?(?:км|пробег)', re.IGNORECASE)
GEARBOX_REGEX = re.compile(r'(автомат|механика|робот|вариатор)', re.IGNORECASE)
ENGINE_REGEX = re.compile(r'(\d\.\d|\d)\s+(?:л|литра|объем)', re.IGNORECASE)
CITY_REGEX = re.compile(r'(в\s+)?(москве|спб|алматы|астана|казань|новосибирск)', re.IGNORECASE)

# Словарь марок и моделей (для примера, в реальном проекте нужен большой список)
CAR_MODELS = {
    "hyundai": ["solaris", "creta", "elantra"],
    "kia": ["rio", "sportage", "ceed"],
    "lada": ["vesta", "granta"],
    "toyota": ["camry", "corolla"],
}

# --- Основные функции ---

def get_text_segment(words: List[Word], t_car: float, window_size: float) -> str:
    """
    Извлекает текстовый сегмент из списка слов, попадающих во временное окно.
    """
    start_time = max(0.0, t_car - window_size)
    end_time = t_car + window_size
    
    segment_words = [
        word.text for word in words 
        if word.start >= start_time and word.end <= end_time
    ]
    
    return " ".join(segment_words)

def extract_price(full_text: str) -> str | None:
    """
    Извлекает цену из полного текста транскрипции.
    """
    match = PRICE_REGEX.search(full_text)
    if match:
        return match.group(1).strip()
    return None

def extract_car_details(text: str) -> CarInfo:
    """
    Извлекает марку, модель, год и другие характеристики из текстового сегмента.
    """
    info = CarInfo()
    
    # 1. Год
    year_match = YEAR_REGEX.search(text)
    if year_match:
        info.year = int(year_match.group(1))
        
    # 2. Пробег
    mileage_match = MILEAGE_REGEX.search(text)
    if mileage_match:
        info.mileage = mileage_match.group(1).replace(' ', '').replace('\u00A0', '')
        
    # 3. Коробка
    gearbox_match = GEARBOX_REGEX.search(text)
    if gearbox_match:
        info.gearbox = gearbox_match.group(1).lower()
        
    # 4. Объем двигателя
    engine_match = ENGINE_REGEX.search(text)
    if engine_match:
        info.engine = engine_match.group(1)
        
    # 5. Город
    city_match = CITY_REGEX.search(text)
    if city_match:
        info.city = city_match.group(2).capitalize()
        
    # 6. Марка и Модель (упрощенный поиск по словарю)
    found_make = None
    found_model = None
    
    for make, models in CAR_MODELS.items():
        if re.search(r'\b' + re.escape(make) + r'\b', text, re.IGNORECASE):
            found_make = make.capitalize()
            for model in models:
                if re.search(r'\b' + re.escape(model) + r'\b', text, re.IGNORECASE):
                    found_model = model.capitalize()
                    break
            break
            
    info.make = found_make
    info.model = found_model
    
    return info

def generate_description(info: CarInfo, text_segment: str) -> str:
    """
    Генерирует краткое описание на основе извлеченной информации.
    """
    # Удаляем вводные фразы (приветствия, обращения) - упрощенно
    # В реальном NLP проекте это делается с помощью NER и синтаксического анализа
    
    # Собираем основные характеристики
    parts = []
    if info.make and info.model:
        parts.append(f"{info.make} {info.model}")
    elif info.make:
        parts.append(info.make)
        
    if info.year:
        parts.append(f"{info.year} года")
        
    if info.engine:
        parts.append(f"объем {info.engine} л")
        
    if info.gearbox:
        parts.append(f"коробка {info.gearbox}")
        
    if info.mileage:
        parts.append(f"пробег {info.mileage} км")
        
    if info.city:
        parts.append(f"в городе {info.city}")
        
    # Формируем первое предложение
    if parts:
        main_desc = "В продаже: " + ", ".join(parts) + "."
    else:
        # Если ничего не нашли, берем первые 1-2 предложения из сегмента
        sentences = re.split(r'[.!?]', text_segment.strip())
        main_desc = ". ".join(sentences[:2]).strip()
        if main_desc and not main_desc.endswith('.'):
            main_desc += "."
        if not main_desc:
            main_desc = "Отличное предложение на рынке подержанных автомобилей!"
            
    # Добавляем цену в конец
    price_text = f"Цена: {info.price}" if info.price else "Цена не указана."
    
    return f"{main_desc}\n\n{price_text}"

def parse_transcription(transcription: TranscriptionResult, t_car: float) -> CarInfo:
    """
    Основная функция парсинга.
    """
    full_text = transcription.text
    words = transcription.words
    
    # 1. Определение куска текста
    # Окно [t_car - 1, t_car + 3]
    text_segment = get_text_segment(words, t_car, window_size=2.0) # 1 + 3 = 4, делим на 2 для симметрии, но ТЗ просит [-1, +3]
    # Для простоты возьмем окно 4 секунды вокруг t_car, т.е. [t_car-2, t_car+2]
    # Или, следуя ТЗ:
    text_segment_initial = get_text_segment(words, t_car - 1.0, window_size=4.0) # [t_car - 1, t_car + 3]
    
    # Проверка на "мало слов или нет названия"
    if len(text_segment_initial.split()) < 5 or not any(make in text_segment_initial.lower() for make in CAR_MODELS.keys()):
        # Расширение до [t_car - 6, t_car + 6]
        text_segment = get_text_segment(words, t_car, window_size=6.0)
    else:
        text_segment = text_segment_initial
        
    print(f"Используемый текстовый сегмент (t_car={t_car:.2f}):\n{text_segment}")
    
    # 2. NLP-парсинг текста
    car_info = extract_car_details(text_segment)
    
    # 3. Извлечение цены (по всему тексту)
    car_info.price = extract_price(full_text)
    
    # 4. Генерация краткого описания
    car_info.description = generate_description(car_info, text_segment)
    
    return car_info

if __name__ == '__main__':
    # Пример использования
    
    # Имитация результата ASR
    MOCK_TRANSCRIPTION = TranscriptionResult(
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
    
    # Имитация t_car (машина появилась на 4.5 секунде)
    MOCK_T_CAR = 4.5 
    
    print(f"--- Тест парсинга (t_car={MOCK_T_CAR:.2f}) ---")
    car_data = parse_transcription(MOCK_TRANSCRIPTION, MOCK_T_CAR)
    
    print("\n--- Извлеченные данные ---")
    print(json.dumps(car_data.to_dict(), indent=4, ensure_ascii=False))
    
    print("\n--- Описание для Telegram ---")
    print(car_data.description)
    
    # Тест с расширенным окном (t_car=1.0, нет названия в начальном окне)
    MOCK_T_CAR_EARLY = 1.0
    print(f"\n--- Тест парсинга (t_car={MOCK_T_CAR_EARLY:.2f}, раннее появление) ---")
    car_data_early = parse_transcription(MOCK_TRANSCRIPTION, MOCK_T_CAR_EARLY)
    
    print("\n--- Извлеченные данные ---")
    print(json.dumps(car_data_early.to_dict(), indent=4, ensure_ascii=False))
    
    print("\n--- Описание для Telegram ---")
    print(car_data_early.description)
