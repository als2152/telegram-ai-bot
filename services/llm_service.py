# services/llm_service.py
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

        # Используем проверенные рабочие модели
        self.available_models = [
            {"id": "google/gemini-flash-1.5", "name": "Gemini Flash 1.5", "free": True},
            {"id": "meta-llama/llama-3.1-8b-instruct:free", "name": "Llama 3.1 8B", "free": True},
            {"id": "qwen/qwen-2.5-7b-instruct:free", "name": "Qwen 2.5 7B", "free": True},
        ]

        self.default_model = self.available_models[0]['id']
        self.max_tokens = 500
        self.temperature = 0.7

        self.is_available = bool(
            self.api_key and
            len(self.api_key) > 20 and
            self.api_key.startswith('sk-or-v1-')
        )

        logger.info(f"🤖 AI Service: {'✅ Available' if self.is_available else '❌ Disabled'}")

    async def generate_response(self, user_message: str, model: str = None) -> Optional[str]:
        if not self.is_available:
            return "❌ AI функции отключены. Проверьте OPENROUTER_API_KEY в .env файле"

        model = model or self.default_model

        # Проверяем, что модель доступна
        if model not in [m['id'] for m in self.available_models]:
            model = self.default_model

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com",
                "X-Title": "Telegram AI Bot"
            }

            # Упрощенный и корректный промпт
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful assistant. Respond concisely in the same language as the user."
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
                        return data["choices"][0]["message"]["content"]
                    else:
                        logger.error(f"❌ Ошибка {response.status}: {response_text}")

                        # Детальный анализ ошибки
                        try:
                            error_data = json.loads(response_text)
                            error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                            return f"❌ Ошибка API ({response.status}): {error_msg}"
                        except:
                            return f"❌ Ошибка API ({response.status}): {response_text[:100]}"

        except json.JSONDecodeError as e:
            logger.error(f"❌ Ошибка JSON: {e}")
            return "❌ Ошибка обработки ответа от API"
        except Exception as e:
            logger.error(f"❌ Неожиданная ошибка: {e}")
            return f"❌ Ошибка соединения: {str(e)}"

    async def get_available_models(self) -> list:
        return self.available_models

    def is_service_available(self) -> bool:
        return self.is_available


llm_service = LLMService()