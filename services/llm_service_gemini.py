# services/llm_service_gemini.py
import aiohttp
import logging
import os
import json
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"

        # ПРАВИЛЬНЫЕ названия моделей Gemini на OpenRouter
        self.available_models = [
            {"id": "google/gemini-2.0-flash-exp:free", "name": "Gemini 2.0 Flash", "free": True},
            {"id": "google/gemini-2.0-flash-thinking-exp:free", "name": "Gemini 2.0 Thinking", "free": True},
            {"id": "google/gemini-pro-1.5", "name": "Gemini Pro 1.5", "free": False},
            {"id": "meta-llama/llama-3.3-70b-instruct:free", "name": "Llama 3.3 70B", "free": True},
        ]

        self.default_model = "google/gemini-2.0-flash-exp:free"
        self.max_tokens = 1000
        self.temperature = 0.7

        self.is_available = bool(self.api_key and self.api_key.startswith('sk-or-v1-'))

        logger.info(f"🤖 Gemini Service: {'✅ Available' if self.is_available else '❌ Disabled'}")
        if self.is_available:
            logger.info(f"🔧 Модель по умолчанию: {self.default_model}")

    async def generate_response(self, user_message: str, model: str = None) -> Optional[str]:
        if not self.is_available:
            return "❌ AI функции отключены. Проверьте OPENROUTER_API_KEY в .env файле"

        model = model or self.default_model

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
                        "content": "Ты полезный AI-ассистент. Отвечай на русском языке кратко и понятно."
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                "max_tokens": self.max_tokens,
                "temperature": self.temperature
            }

            logger.info(f"🤖 Запрос к {model}: {user_message[:50]}...")

            async with aiohttp.ClientSession() as session:
                async with session.post(
                        self.api_url,
                        headers=headers,
                        json=payload,
                        timeout=aiohttp.ClientTimeout(total=30)
                ) as response:

                    response_text = await response.text()
                    logger.info(f"📡 Ответ API: статус {response.status}")

                    if response.status == 200:
                        data = json.loads(response_text)
                        answer = data["choices"][0]["message"]["content"]
                        logger.info(f"✅ Успешный ответ: {answer[:100]}...")
                        return answer
                    else:
                        logger.error(f"❌ Ошибка {response.status}: {response_text}")

                        try:
                            error_data = json.loads(response_text)
                            error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                            return f"❌ Ошибка API ({response.status}): {error_msg}"
                        except:
                            return f"❌ Ошибка API ({response.status})"

        except Exception as e:
            logger.error(f"❌ Ошибка: {e}")
            return f"❌ Ошибка соединения: {str(e)}"

    async def get_available_models(self) -> list:
        return self.available_models

    def is_service_available(self) -> bool:
        return self.is_available


llm_service = LLMService()