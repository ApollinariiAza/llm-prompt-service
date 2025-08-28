# LLM Prompt Service

FastAPI-сервис для работы с промпт-инжинирингом и LLM API (Mistral). Принимает JSON с блоками (trigger, message), собирает промпт и вызывает Mistral API для генерации ответов.

## Возможности

- **Конструктор промптов**: Собирает структурированные промпты из блоков
- **Mistral API интеграция**: Поддерживает различные модели Mistral
- **Настраиваемые параметры**: temperature, max_tokens, выбор модели
- **Докеризация**: Готов для развертывания в контейнерах
- **API документация**: Автоматическая OpenAPI документация
- **Логирование**: Подробные логи для отладки

## Технологии

- **Python 3.11**
- **FastAPI** - веб-фреймворк
- **Pydantic** - валидация данных
- **httpx** - асинхронный HTTP клиент
- **Docker** - контейнеризация
- **Mistral API** - генерация текста

## Установка

### Локальная установка

1. **Клонируйте репозиторий**:
```bash
git clone <repository-url>
cd llm-prompt-service
```

2. **Создайте виртуальное окружение**:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
```

3. **Установите зависимости**:
```bash
pip install -r requirements.txt
```

4. **Настройте переменные окружения**:
```bash
cp .env.example .env
# Отредактируйте .env и добавьте ваш MISTRAL_API_KEY
```

5. **Запустите сервис**:
```bash
python main.py
```

### Установка с Docker

1. **Создайте файл .env**:
```bash
cp .env.example .env
# Добавьте ваш MISTRAL_API_KEY
```

2. **Запустите с Docker Compose**:
```bash
docker-compose up --build
```

## 🔧 Конфигурация

### Переменные окружения

- `MISTRAL_API_KEY` - **Обязательно**: API ключ от Mistral AI
- `LOG_LEVEL` - Уровень логирования (по умолчанию: INFO)

### Получение Mistral API ключа

1. Зарегистрируйтесь на [Mistral AI](https://mistral.ai/)
2. Перейдите в раздел API Keys
3. Создайте новый ключ
4. Добавьте его в файл `.env`

## Использование

### API Endpoints

#### `GET /` - Информация о сервисе
```bash
curl http://localhost:8000/
```

#### `GET /health` - Проверка состояния
```bash
curl http://localhost:8000/health
```

#### `POST /build-prompt` - Построение промпта
```bash
curl -X POST "http://localhost:8000/build-prompt" \
  -H "Content-Type: application/json" \
  -d '[
    {"trigger": "system", "message": "Ты полезный ассистент"},
    {"trigger": "user", "message": "Привет!"}
  ]'
```

#### `POST /generate` - Генерация ответа
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "blocks": [
      {"trigger": "system", "message": "Ты полезный ассистент"},
      {"trigger": "user", "message": "Что такое FastAPI?"}
    ],
    "max_tokens": 200,
    "temperature": 0.7,
    "model": "mistral-small"
  }'
```

### Структура запроса

```json
{
  "blocks": [
    {
      "trigger": "system",
      "message": "Системное сообщение"
    },
    {
      "trigger": "user", 
      "message": "Вопрос пользователя"
    }
  ],
  "max_tokens": 1000,
  "temperature": 0.7,
  "model": "mistral-small"
}
```

### Примеры блоков

```python
# Простой диалог
blocks = [
    {"trigger": "system", "message": "Ты эксперт по программированию"},
    {"trigger": "user", "message": "Объясни что такое API"}
]

# Сложный контекстный промпт
blocks = [
    {"trigger": "context", "message": "Проект: веб-приложение для e-commerce"},
    {"trigger": "role", "message": "Senior Python разработчик"},
    {"trigger": "task", "message": "Создай архитектуру системы платежей"},
    {"trigger": "constraints", "message": "Поддержка 1000 TPS, PCI DSS"}
]
```

## Тестирование

### Автоматическое тестирование
```bash
python test_client.py
```

### Ручное тестирование
```bash
# Проверка здоровья
curl http://localhost:8000/health

# Построение промпта
curl -X POST http://localhost:8000/build-prompt \
  -H "Content-Type: application/json" \
  -d '[{"trigger":"user","message":"Привет"}]'
```

## API Документация

После запуска сервиса документация доступна по адресам:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Архитектура

```
llm-prompt-service/
├── main.py              # Основной FastAPI сервис
├── requirements.txt     # Зависимости Python
├── Dockerfile          # Конфигурация Docker
├── docker-compose.yml  # Оркестрация контейнеров
├── .env.example        # Пример переменных окружения
├── test_client.py      # Тестовый клиент
└── README.md          # Документация
```

### Основные компоненты

- **PromptBuilder**: Класс для построения промптов из блоков
- **MistralClient**: Клиент для работы с Mistral API
- **FastAPI endpoints**: REST API интерфейс
- **Pydantic models**: Валидация входных/выходных данных

## Безопасность

- API ключи хранятся в переменных окружения
- Валидация всех входных данных через Pydantic
- Таймауты для внешних API запросов
- Логирование для аудита

## Производительность

- Асинхронные HTTP запросы через httpx
- Переиспользование HTTP соединений
- Graceful shutdown с правильным закрытием ресурсов

## Отладка

### Логи
```bash
# При запуске через Docker Compose
docker-compose logs -f llm-prompt-service

# При локальном запуске логи выводятся в консоль
```

### Частые проблемы

1. **"MISTRAL_API_KEY не найден"**
   - Убедитесь, что создали файл `.env`
   - Проверьте, что API ключ правильно указан

2. **Ошибки подключения к Mistral API**
   - Проверьте интернет соединение
   - Убедитесь в корректности API ключа
   - Проверьте лимиты на аккаунте Mistral

3. **Порт 8000 занят**
   - Измените порт в docker-compose.yml или при запуске uvicorn

## Развитие проекта

### Планируемые функции
- [ ] Поддержка других LLM провайдеров (OpenAI, Claude)
- [ ] Кэширование ответов
- [ ] Батчевая обработка запросов
- [ ] Метрики и мониторинг
- [ ] Аутентификация и авторизация

### Вклад в проект
1. Fork репозитория
2. Создайте feature branch
3. Внесите изменения
4. Добавьте тесты
5. Создайте Pull Request

## Лицензия

MIT License

## Поддержка

При возникновении проблем:
1. Проверьте логи сервиса
2. Убедитесь в правильности конфигурации
3. Создайте issue в репозитории с описанием проблемы
