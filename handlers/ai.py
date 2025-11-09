from aiogram import Router, types, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from services.llm_service_smart import llm_service
import logging

logger = logging.getLogger(__name__)

# Создаем роутер для AI команд
ai_router = Router()


@ai_router.message(Command("ask"))
async def cmd_ask(message: types.Message, command: CommandObject):
    """
    Обработчик команды /ask - задает вопрос AI
    Использование: /ask Ваш вопрос здесь
    """
    if not command.args:
        await message.answer("❌ **Использование:** /ask [ваш вопрос]\n\nПример: `/ask Объясни квантовую физику`")
        return

    if not llm_service.is_service_available():
        await message.answer("🤖 **AI сервис недоступен**\n\nПожалуйста, проверьте настройки API ключа.")
        return

    # Показываем, что бот думает
    thinking_msg = await message.answer("🤔 **Думаю...**")

    try:
        # Отправляем запрос к LLM
        response = await llm_service.generate_response(command.args)

        # Удаляем сообщение "Думаю..."
        await thinking_msg.delete()

        # Отправляем ответ (разбиваем на части если длинный)
        if len(response) > 4000:
            for i in range(0, len(response), 4000):
                await message.answer(response[i:i + 4000])
        else:
            await message.answer(response)

    except Exception as e:
        logger.error(f"Error in /ask command: {e}")
        await thinking_msg.delete()
        await message.answer("❌ **Произошла ошибка** при обработке запроса.")


@ai_router.message(Command("ai"))
async def cmd_ai(message: types.Message):
    """
    Обработчик команды /ai - показывает AI клавиатуру
    """
    if not llm_service.is_service_available():
        await message.answer("🤖 **AI функции недоступны**\n\nДобавьте OPENROUTER_API_KEY в .env файл.")
        return

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🤖 Задать вопрос AI")],
            [KeyboardButton(text="📚 Объясни просто"), KeyboardButton(text="💡 Идеи")],
            [KeyboardButton(text="📝 Конспект"), KeyboardButton(text="🎯 Решение проблемы")],
            [KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "🧠 **AI Ассистент**\n\n"
        "Выберите тип запроса или просто напишите свой вопрос:\n\n"
        "• Используйте /ask для прямых запросов\n"
        "• Или выберите одну из кнопок ниже",
        reply_markup=keyboard
    )


@ai_router.message(Command("models"))
async def cmd_models(message: types.Message):
    """
    Показывает доступные AI модели
    """
    models = await llm_service.get_available_models()

    models_text = "🤖 **Доступные AI модели:**\n\n"

    for model in models:
        free_badge = " 🆓" if model["free"] else " 💰"
        models_text += f"• **{model['name']}**{free_badge}\n"
        models_text += f"  `{model['id']}`\n\n"

    models_text += "Используйте `/ask ваш вопрос` для запроса к AI."

    await message.answer(models_text)


# Обработчики для кнопок AI клавиатуры
@ai_router.message(F.text == "🤖 Задать вопрос AI")
async def handle_ai_question(message: Message):
    await message.answer("💬 **Задайте ваш вопрос:**\n\nПросто напишите вопрос, и AI попробует на него ответить.")


@ai_router.message(F.text == "📚 Объясни просто")
async def handle_explain_simple(message: Message):
    await message.answer(
        "📝 **Что объяснить простыми словами?**\n\nНапишите тему или концепцию, и AI объяснит её доступно.")


@ai_router.message(F.text == "💡 Идеи")
async def handle_ideas(message: Message):
    await message.answer("💭 **На какую тему нужны идеи?**\n\nОпишите область, и AI предложит творческие идеи.")


@ai_router.message(F.text == "📝 Конспект")
async def handle_summary(message: Message):
    await message.answer("📄 **Что нужно сократить или просуммировать?**\n\nОтправьте текст для создания конспекта.")


@ai_router.message(F.text == "🎯 Решение проблемы")
async def handle_problem_solving(message: Message):
    await message.answer("🔧 **Опишите вашу проблему:**\n\nAI попробует предложить возможные решения.")


@ai_router.message(F.text == "🔙 Назад")
async def handle_back(message: Message):
    from aiogram.types import ReplyKeyboardRemove
    await message.answer(
        "🔙 **Возвращаемся в главное меню**\n\nИспользуйте /ai чтобы вернуться к AI функциям.",
        reply_markup=ReplyKeyboardRemove()
    )


# Обработчик текстовых сообщений в AI режиме
@ai_router.message(F.text & ~F.text.startswith('/'))
async def handle_ai_text_message(message: Message):
    """
    Обрабатывает текстовые сообщения как запросы к AI
    (когда пользователь в AI режиме)
    """
    if not llm_service.is_service_available():
        return  # Пропускаем, если сервис недоступен

    # Проверяем, не является ли это коротким сообщением или командой
    if len(message.text.strip()) < 5:
        return

    # Показываем, что бот думает
    thinking_msg = await message.answer("🤔 **Думаю над ответом...**")

    try:
        # Генерируем ответ
        response = await llm_service.generate_response(message.text)

        # Удаляем сообщение "Думаю..."
        await thinking_msg.delete()

        # Отправляем ответ
        if len(response) > 4000:
            for i in range(0, len(response), 4000):
                await message.answer(response[i:i + 4000])
        else:
            await message.answer(response)

    except Exception as e:
        logger.error(f"Error in AI text handler: {e}")
        await thinking_msg.delete()
        await message.answer("❌ **Произошла ошибка** при обработке вашего запроса.")