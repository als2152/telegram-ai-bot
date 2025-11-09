# services/llm_service_smart.py
import aiohttp
import logging
import os
import json
import asyncio
import random
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"

        # Модели с приоритетом (самые стабильные первыми)
        self.available_models = [
            {"id": "meta-llama/llama-3.3-70b-instruct:free", "name": "Llama 3.3 70B", "free": True},
            {"id": "qwen/qwen-2.5-72b-instruct:free", "name": "Qwen 2.5 72B", "free": True},
            {"id": "google/gemini-2.0-flash-exp:free", "name": "Gemini 2.0 Flash", "free": True},
            {"id": "mistralai/mistral-7b-instruct:free", "name": "Mistral 7B", "free": True},
        ]

        self.current_model_index = 0
        self.max_tokens = 800
        self.temperature = 0.7
        self.last_request_time = 0
        self.request_delay = 3  # Задержка между запросами в секундах

        self.is_available = bool(self.api_key and self.api_key.startswith('sk-or-v1-'))

        logger.info(f"🤖 Smart AI Service: {'✅ Available' if self.is_available else '❌ Disabled'}")

    def get_current_model(self):
        """Возвращает текущую активную модель"""
        return self.available_models[self.current_model_index]

    async def generate_response(self, user_message: str, model: str = None) -> Optional[str]:
        if not self.is_available:
            return "❌ AI функции отключены. Проверьте OPENROUTER_API_KEY в .env файле"

        # Задержка между запросами чтобы избежать 429
        await self._rate_limit_delay()

        if model:
            # Используем указанную модель
            return await self._make_api_request(user_message, model)
        else:
            # Пробуем модели по очереди при ошибках
            return await self._try_models_with_fallback(user_message)

    async def _rate_limit_delay(self):
        """Добавляет задержку между запросами"""
        import time
        current_time = time.time()
        time_since_last = current_time - self.last_request_time

        if time_since_last < self.request_delay:
            wait_time = self.request_delay - time_since_last
            logger.info(f"⏳ Задержка {wait_time:.1f} сек...")
            await asyncio.sleep(wait_time)

        self.last_request_time = time.time()

    async def _try_models_with_fallback(self, user_message: str) -> Optional[str]:
        """Пробует модели по очереди пока не получит ответ"""
        original_model_index = self.current_model_index

        for attempt in range(len(self.available_models)):
            model = self.available_models[self.current_model_index]
            logger.info(f"🔄 Попытка {attempt + 1}: {model['name']}")

            response = await self._make_api_request(user_message, model['id'])

            # Если успех - возвращаем ответ
            if not response.startswith("❌ Ошибка API (429)") and not response.startswith("❌ Ошибка API (5"):
                return response

            # Если ошибка 429 или 5xx - пробуем следующую модель
            logger.warning(f"⚠️  Модель {model['name']} недоступна, пробуем следующую...")
            self.current_model_index = (self.current_model_index + 1) % len(self.available_models)

            # Небольшая задержка перед следующим запросом
            await asyncio.sleep(1)

        # Если все модели не сработали
        self.current_model_index = original_model_index
        return "😴 **Все AI модели временно перегружены**\n\nПопробуйте через 1-2 минуты. Это обычная ситуация для бесплатных моделей."

    async def _make_api_request(self, user_message: str, model: str) -> Optional[str]:
        """Выполняет API запрос с обработкой ошибок"""
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com",
                "X-Title": "Telegram AI Bot"
            }

            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "Ты полезный AI-ассистент. Отвечай на русском языке кратко и понятно. Если не знаешь ответа - так и скажи."
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                "max_tokens": self.max_tokens,
                "temperature": self.temperature
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                        self.api_url,
                        headers=headers,
                        json=payload,
                        timeout=aiohttp.ClientTimeout(total=25)
                ) as response:

                    response_text = await response.text()

                    if response.status == 200:
                        data = json.loads(response_text)
                        answer = data["choices"][0]["message"]["content"]
                        logger.info(f"✅ {model}: Успешный ответ")
                        return answer

                    elif response.status == 429:
                        logger.warning(f"⚠️  {model}: Rate limit (429)")
                        return f"❌ Ошибка API (429): Модель перегружена"

                    elif response.status >= 500:
                        logger.error(f"🚨 {model}: Server error {response.status}")
                        return f"❌ Ошибка API ({response.status}): Проблемы на стороне провайдера"

                    else:
                        logger.error(f"❌ {model}: Error {response.status}")
                        return f"❌ Ошибка API ({response.status})"

        except asyncio.TimeoutError:
            logger.error(f"⏰ {model}: Timeout")
            return "⏰ Таймаут запроса"
        except Exception as e:
            logger.error(f"💥 {model}: Exception - {e}")
            return f"❌ Ошибка: {str(e)}"

    async def get_available_models(self) -> list:
        return self.available_models

    def get_current_model_info(self):
        """Возвращает информацию о текущей активной модели"""
        current = self.get_current_model()
        return f"{current['name']} ({current['id']})"

    def is_service_available(self) -> bool:
        return self.is_available


llm_service = LLMService()