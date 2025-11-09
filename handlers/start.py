# handlers/start.py
from aiogram import Router, types
from aiogram.filters import Command
from services.llm_service import llm_service

start_router = Router()


@start_router.message(Command("start"))
async def cmd_start(message: types.Message):
    user_name = message.from_user.first_name

    # Проверяем статус AI функций
    ai_status = "✅ ВКЛЮЧЕНЫ" if llm_service.is_service_available() else "❌ ОТКЛЮЧЕНЫ"

    welcome_text = f"""
👋 Привет, {user_name}!

🤖 Я AI-бот с интеграцией языковых моделей.

🧠 AI функции: {ai_status}

{get_ai_commands_text()}

📋 Основные команды:
/start - Начало работы
/help - Помощь и информация
/info - Информация о пользователе

💡 Просто напишите мне вопрос, и я постараюсь на него ответить!
    """

    await message.answer(welcome_text)


def get_ai_commands_text():
    """Возвращает текст с AI командами в зависимости от доступности"""
    from services.llm_service import llm_service

    if llm_service.is_service_available():
        return """
🤖 AI команды:
/ask [вопрос] - Задать вопрос AI
/ai - Открыть AI панель
/models - Список доступных моделей
"""
    else:
        return """
❌ AI функции отключены
Для включения добавьте OPENROUTER_API_KEY в .env файл
"""


@start_router.message(Command("restart"))
async def cmd_restart(message: types.Message):
    await cmd_start(message)