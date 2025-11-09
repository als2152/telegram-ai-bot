# handlers/help.py
from aiogram import Router, types
from aiogram.filters import Command
from services.llm_service import llm_service

help_router = Router()


@help_router.message(Command("help"))
async def cmd_help(message: types.Message):
    ai_status = "✅ ВКЛЮЧЕНЫ" if llm_service.is_service_available() else "❌ ОТКЛЮЧЕНЫ"

    help_text = f"""
📚 Справка по боту

🧠 AI функции: {ai_status}

{get_commands_list()}

💡 Как использовать:
• Напишите любой вопрос - бот ответит через AI
• Используйте /ask для прямых запросов
• Откройте /ai для удобной панели

🛠 Технологии:
• Python + Aiogram
• OpenRouter API
• Множество AI моделей
    """

    await message.answer(help_text)


def get_commands_list():
    from services.llm_service import llm_service

    base_commands = """
🔧 Основные команды:
/start - Начать работу
/help - Эта справка
/info - Информация о пользователе
/echo [текст] - Эхо-сообщение
/keyboard - Показать клавиатуру
"""

    if llm_service.is_service_available():
        ai_commands = """
🤖 AI команды:
/ask [вопрос] - Задать вопрос AI
/ai - AI панель с кнопками
/models - Список AI моделей
"""
        return base_commands + ai_commands
    else:
        return base_commands + "\n❌ AI команды отключены"