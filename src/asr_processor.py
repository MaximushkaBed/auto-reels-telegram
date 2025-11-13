import os
import json
from rev_ai import apiclient
from rev_ai.models import JobStatus
from pydantic import BaseModel, Field
from typing import List
import time

# Получение токена rev.ai из переменных окружения
REVAI_ACCESS_TOKEN = os.environ.get("REVAI_ACCESS_TOKEN")

class Word(BaseModel):
    """Модель для отдельного слова с временными метками и уверенностью."""
    text: str = Field(alias="word")
    start: float = Field(alias="start")
    end: float = Field(alias="end")
    confidence: float = Field(alias="confidence")

class TranscriptionResult(BaseModel):
    """Модель для полного результата транскрипции."""
    text: str
    words: List[Word]

def transcribe_audio_revai(audio_path: str) -> TranscriptionResult | None:
    """
    Распознает речь из аудиофайла с помощью rev.ai API.
    Возвращает структурированный результат с временными метками слов.
    """
    if not REVAI_ACCESS_TOKEN:
        print("Ошибка: Не задана переменная окружения REVAI_ACCESS_TOKEN.")
        return None
        
    if not os.path.exists(audio_path):
        print(f"Ошибка: Аудиофайл не найден по пути {audio_path}")
        return None

    print(f"Загрузка и транскрибирование аудио через rev.ai: {audio_path}")

    try:
        client = apiclient.RevAiAPIClient(REVAI_ACCESS_TOKEN)
        
        # 1. Отправка задания
        print("Отправка задания на транскрипцию...")
        job = client.submit_job_local_file(audio_path, language='ru', skip_postprocessing=True) # Используем русский язык
        job_id = job.id
        print(f"Задание отправлено. ID: {job_id}")

        # 2. Ожидание завершения
        while job.status == JobStatus.IN_PROGRESS:
            time.sleep(5)
            job = client.get_job_details(job_id)
            print(f"Статус задания: {job.status.name}")

        if job.status == JobStatus.COMPLETED:
            # 3. Получение результата
            print("Задание завершено. Получение результата...")
            # Получаем результат в формате JSON с временными метками слов
            result_json = client.get_result_object(job_id, json_format=True)
            
            # 4. Обработка результата и маппинг в нашу модель
            full_text = ""
            words_list = []
            
            for element in result_json['monologues'][0]['elements']:
                if element['type'] == 'text':
                    # rev.ai возвращает слова с 'word', 'timestamp', 'confidence'
                    words_list.append(Word(
                        word=element['value'],
                        start=element['timestamp'],
                        end=element['timestamp'] + element['duration'],
                        confidence=element['confidence']
                    ))
                    full_text += element['value'] + " "
            
            # 5. Удаление задания
            client.delete_job(job_id)
            print(f"Задание {job_id} удалено.")
            
            return TranscriptionResult(
                text=full_text.strip(),
                words=words_list
            )
            
        elif job.status == JobStatus.FAILED:
            print(f"Ошибка транскрипции rev.ai: {job.failure_detail}")
            return None
        
        else:
            print(f"Неизвестный статус задания rev.ai: {job.status.name}")
            return None

    except Exception as e:
        print(f"Ошибка при транскрибировании аудио через rev.ai API: {e}")
        return None

if __name__ == '__main__':
    # Для полноценного тестирования этого модуля требуется реальный аудиофайл и токен.
    print("Для полноценного тестирования этого модуля требуется реальный аудиофайл и переменная окружения REVAI_ACCESS_TOKEN.")
    print("Продолжаем разработку, предполагая, что функция transcribe_audio_revai работает корректно.")
    
    # Пример структуры, которую мы ожидаем получить:
    example_result = TranscriptionResult(
        text="Продаю отличный Hyundai Solaris 2018 года за 950 тысяч рублей.",
        words=[
            Word(word="Продаю", start=0.5, end=1.0, confidence=0.99),
            Word(word="отличный", start=1.1, end=1.7, confidence=0.98),
            Word(word="Hyundai", start=1.8, end=2.3, confidence=0.97),
            Word(word="Solaris", start=2.4, end=3.0, confidence=0.99),
            Word(word="2018", start=3.1, end=3.5, confidence=0.96),
            Word(word="года", start=3.6, end=4.0, confidence=0.98),
            Word(word="за", start=4.1, end=4.3, confidence=0.99),
            Word(word="950", start=4.4, end=4.7, confidence=0.99),
            Word(word="тысяч", start=4.8, end=5.2, confidence=0.97),
            Word(word="рублей", start=5.3, end=5.8, confidence=0.98),
        ]
    )
    
    print("\nОжидаемая структура данных:")
    print(json.dumps(example_result.model_dump(by_alias=True), indent=4, ensure_ascii=False))
