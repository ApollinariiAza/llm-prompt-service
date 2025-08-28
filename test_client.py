import requests
import json

# Базовый URL вашего сервиса
BASE_URL = "http://localhost:8000"

def test_health():
    """Проверка здоровья сервиса"""
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health check: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    print("-" * 50)

def test_build_prompt():
    """Тест построения промпта"""
    blocks = [
        {
            "trigger": "system",
            "message": "Ты полезный ассистент, который отвечает кратко и по делу."
        },
        {
            "trigger": "user",
            "message": "Объясни что такое FastAPI в двух предложениях."
        }
    ]
    
    response = requests.post(f"{BASE_URL}/build-prompt", json=blocks)
    print(f"Build prompt: {response.status_code}")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    print("-" * 50)

def test_generate_response():
    """Тест полной генерации ответа"""
    request_data = {
        "blocks": [
            {
                "trigger": "system",
                "message": "Ты полезный ассистент, который отвечает кратко и по делу."
            },
            {
                "trigger": "user", 
                "message": "Что такое машинное обучение? Ответь в 2-3 предложениях."
            }
        ],
        "max_tokens": 200,
        "temperature": 0.7,
        "model": "mistral-small"
    }
    
    response = requests.post(f"{BASE_URL}/generate", json=request_data)
    print(f"Generate response: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Промпт:\n{result['prompt']}")
        print(f"\nОтвет:\n{result['response']}")
        print(f"\nТокенов использовано: {result.get('tokens_used', 'N/A')}")
    else:
        print(f"Ошибка: {response.text}")
    
    print("-" * 50)

def test_complex_prompt():
    """Тест сложного промпта с несколькими блоками"""
    request_data = {
        "blocks": [
            {
                "trigger": "context",
                "message": "Вы работаете над проектом веб-приложения для управления задачами."
            },
            {
                "trigger": "role",
                "message": "Вы - senior разработчик Python, специализирующийся на FastAPI."
            },
            {
                "trigger": "task",
                "message": "Предложите архитектуру для системы уведомлений в реальном времени."
            },
            {
                "trigger": "constraints",
                "message": "Учтите масштабируемость до 10000 одновременных пользователей."
            }
        ],
        "max_tokens": 500,
        "temperature": 0.8
    }
    
    response = requests.post(f"{BASE_URL}/generate", json=request_data)
    print(f"Complex prompt: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Сложный промпт:\n{result['prompt']}")
        print(f"\nОтвет:\n{result['response']}")
        print(f"\nТокенов использовано: {result.get('tokens_used', 'N/A')}")
    else:
        print(f"Ошибка: {response.text}")
    
    print("-" * 50)

if __name__ == "__main__":
    print("🚀 Тестирование LLM Prompt Service\n")
    
    # Тесты
    test_health()
    test_build_prompt()
    
    # Эти тесты требуют настроенный MISTRAL_API_KEY
    print("⚠️  Следующие тесты требуют настроенный MISTRAL_API_KEY")
    
    try:
        test_generate_response()
        test_complex_prompt()
    except Exception as e:
        print(f"❌ Ошибка при тестировании с LLM: {e}")
        print("Убедитесь, что MISTRAL_API_KEY настроен правильно")
    
    print("✅ Тестирование завершено")