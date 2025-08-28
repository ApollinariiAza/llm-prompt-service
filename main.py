from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import httpx
import os
from contextlib import asynccontextmanager
import logging
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Модели данных
class PromptBlock(BaseModel):
    trigger: str
    message: str

class PromptRequest(BaseModel):
    blocks: List[PromptBlock]
    max_tokens: Optional[int] = 1000
    temperature: Optional[float] = 0.7
    model: Optional[str] = "mistral-small"

class PromptResponse(BaseModel):
    prompt: str
    response: str
    tokens_used: Optional[int] = None

# HTTP клиент для работы с API
httpx_client = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global httpx_client
    httpx_client = httpx.AsyncClient()
    logger.info("FastAPI приложение запущено")
    yield
    await httpx_client.aclose()
    logger.info("FastAPI приложение остановлено")

# Создание FastAPI приложения
app = FastAPI(
    title="LLM Prompt Service",
    description="Сервис для работы с промптами и LLM API (Mistral)",
    version="1.0.0",
    lifespan=lifespan
)

class PromptBuilder:
    """Класс для построения промптов из блоков"""
    
    @staticmethod
    def build_prompt(blocks: List[PromptBlock]) -> str:
        """Собирает промпт из блоков trigger/message"""
        if not blocks:
            raise ValueError("Список блоков не может быть пустым")
        
        prompt_parts = []
        
        for i, block in enumerate(blocks):
            if block.trigger and block.message:
                prompt_parts.append(f"[{block.trigger}]: {block.message}")
            elif block.message:
                prompt_parts.append(block.message)
        
        return "\n\n".join(prompt_parts)

class MistralClient:
    """Клиент для работы с Mistral API"""
    
    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY не найден в переменных окружения")
        
        self.base_url = "https://api.mistral.ai/v1"
    
    async def generate_response(self, prompt: str, max_tokens: int = 1000, 
                              temperature: float = 0.7, model: str = "mistral-small") -> dict:
        """Отправляет запрос к Mistral API и возвращает ответ"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = await httpx_client.post(
                f"{self.base_url}/chat/completions",
                json=payload,
                headers=headers,
                timeout=30.0
            )
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "response": data["choices"][0]["message"]["content"],
                "tokens_used": data.get("usage", {}).get("total_tokens")
            }
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP ошибка при запросе к Mistral API: {e}")
            raise HTTPException(
                status_code=e.response.status_code, 
                detail=f"Ошибка Mistral API: {e.response.text}"
            )
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            raise HTTPException(status_code=500, detail=f"Внутренняя ошибка сервера: {str(e)}")

# Инициализация клиента Mistral
try:
    mistral_client = MistralClient()
except ValueError as e:
    logger.error(f"Ошибка инициализации Mistral клиента: {e}")
    mistral_client = None

@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "LLM Prompt Service",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    return {
        "status": "healthy",
        "mistral_configured": mistral_client is not None
    }

@app.post("/generate", response_model=PromptResponse)
async def generate_prompt_response(request: PromptRequest):
    """
    Основной эндпоинт для генерации ответов
    
    Принимает JSON с блоками (trigger, message), собирает промпт 
    и отправляет запрос к Mistral API
    """
    
    if mistral_client is None:
        raise HTTPException(
            status_code=500, 
            detail="Mistral API не настроен. Проверьте MISTRAL_API_KEY"
        )
    
    try:
        # Построение промпта из блоков
        prompt_builder = PromptBuilder()
        built_prompt = prompt_builder.build_prompt(request.blocks)
        
        logger.info(f"Построен промпт длиной {len(built_prompt)} символов")
        
        # Отправка запроса к Mistral API
        result = await mistral_client.generate_response(
            prompt=built_prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            model=request.model
        )
        
        logger.info(f"Получен ответ от Mistral API, токенов использовано: {result.get('tokens_used', 'N/A')}")
        
        return PromptResponse(
            prompt=built_prompt,
            response=result["response"],
            tokens_used=result.get("tokens_used")
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")

@app.post("/build-prompt")
async def build_prompt_only(blocks: List[PromptBlock]):
    """
    Эндпоинт только для построения промпта без вызова LLM
    Полезен для отладки и тестирования
    """
    try:
        prompt_builder = PromptBuilder()
        built_prompt = prompt_builder.build_prompt(blocks)
        
        return {
            "prompt": built_prompt,
            "blocks_count": len(blocks),
            "prompt_length": len(built_prompt)
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)