from aiogram import Router, types, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# Создаем роутер для дополнительных команд
commands_router = Router()


@commands_router.message(Command("about"))
async def cmd_about(message: types.Message):
    """Обработчик команды /about"""

    about_text = """
🤖 <b>О боте</b>

Это демонстрационный Telegram-бот, созданный для показа модульной структуры проекта на aiogram.

<b>📁 Структура проекта:</b>
/handlers/ - обработчики сообщений
  ├── start.py - команда /start
  ├── help.py - команда /help
  ├── commands.py - дополнительные команды
  └── messages.py - обработка текстовых сообщений

<b>⚡ Особенности:</b>
• Модульная архитектура
• Асинхронная обработка
• Легкость расширения
• Чистый код

<b>🛠 Технологии:</b>
• Python 3.7+
• Aiogram 3.x
• Асинхронное программирование

<b>🎯 Цель:</b> демонстрация лучших практик разработки Telegram-ботов.
    """

    await message.answer(about_text)


@commands_router.message(Command("echo"))
async def cmd_echo(message: types.Message, command: CommandObject):
    """Обработчик команды /echo с аргументами"""

    if not command.args:
        await message.answer("❌ <b>Использование:</b> /echo [текст]")
        return

    echo_text = f"🔊 <b>Эхо:</b> {command.args}"
    await message.answer(echo_text)


@commands_router.message(Command("info"))
async def cmd_info(message: types.Message):
    """Обработчик команды /info - информация о пользователе"""

    user = message.from_user
    chat = message.chat

    info_text = f"""
<b>📊 Информация о пользователе:</b>

<b>👤 Пользователь:</b>
• ID: <code>{user.id}</code>
• Имя: {user.first_name or "Не указано"}
• Фамилия: {user.last_name or "Не указана"}
• Username: @{user.username or "Не указан"}
• Язык: {user.language_code or "Не указан"}

<b>💬 Чат:</b>
• Тип: {chat.type}
• ID чата: <code>{chat.id}</code>
    """

    await message.answer(info_text)


@commands_router.message(Command("keyboard"))
async def cmd_keyboard(message: types.Message):
    """Обработчик команды /keyboard - показывает пример клавиатуры"""

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Помощь"), KeyboardButton(text="ℹ️ О боте")],
            [KeyboardButton(text="👤 Инфо"), KeyboardButton(text="🔊 Эхо тест")],
            [KeyboardButton(text="📞 Контакты", request_contact=True)],
            [KeyboardButton(text="📍 Локация", request_location=True)]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(
        "⌨️ <b>Пример клавиатуры:</b>\n\nВыберите одну из кнопок ниже:",
        reply_markup=keyboard
    )


@commands_router.message(Command("inline"))
async def cmd_inline(message: types.Message):
    """Обработчик команды /inline - показывает inline-кнопки"""

    inline_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔗 GitHub", url="https://github.com")],
            [InlineKeyboardButton(text="📚 Документация", url="https://docs.aiogram.dev")],
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh")],
            [
                InlineKeyboardButton(text="✅ Да", callback_data="yes"),
                InlineKeyboardButton(text="❌ Нет", callback_data="no")
            ]
        ]
    )

    await message.answer(
        "🔘 <b>Inline-кнопки:</b>\n\nВыберите действие:",
        reply_markup=inline_keyboard
    )


@commands_router.message(Command("calc"))
async def cmd_calc(message: types.Message, command: CommandObject):
    """Простой калькулятор: /calc 2+2"""

    if not command.args:
        await message.answer("❌ <b>Использование:</b> /calc [выражение]\n\nПример: <code>/calc 2+2*3</code>")
        return

    try:
        # Безопасное вычисление (только базовые операции)
        expression = command.args.strip()
        # Заменяем неподдерживаемые символы для безопасности
        expression = ''.join(c for c in expression if c in '0123456789+-*/.() ')

        if not expression:
            await message.answer("❌ Некорректное выражение")
            return

        result = eval(expression)
        await message.answer(f"🧮 <b>Результат:</b> {expression} = {result}")

    except ZeroDivisionError:
        await message.answer("❌ Ошибка: Деление на ноль")
    except Exception as e:
        await message.answer(f"❌ Ошибка вычисления: {str(e)}")


@commands_router.message(Command("time"))
async def cmd_time(message: types.Message):
    """Показывает текущее время"""
    from datetime import datetime

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    await message.answer(f"🕒 <b>Текущее время:</b> {current_time}")


@commands_router.message(Command("weather"))
async def cmd_weather(message: types.Message, command: CommandObject):
    """Пример команды для погоды (заглушка)"""

    city = command.args or "Москва"
    await message.answer(
        f"🌤 <b>Погода в {city}:</b>\n\nК сожалению, сервис погоды пока не подключен.\nЭто демонстрация команды с аргументами.")


@commands_router.message(Command("clear"))
async def cmd_clear(message: types.Message):
    """Убирает клавиатуру"""
    from aiogram.types import ReplyKeyboardRemove

    await message.answer(
        "⌨️ Клавиатура скрыта. Используйте /keyboard чтобы вернуть её.",
        reply_markup=ReplyKeyboardRemove()
    )


# Обработчики для кнопок клавиатуры
@commands_router.message(F.text == "📋 Помощь")
async def handle_help_button(message: Message):
    await message.answer("🆘 <b>Помощь:</b>\n\nИспользуйте команду /help для получения полной справки.")


@commands_router.message(F.text == "ℹ️ О боте")
async def handle_about_button(message: Message):
    await cmd_about(message)


@commands_router.message(F.text == "👤 Инфо")
async def handle_info_button(message: Message):
    await cmd_info(message)


@commands_router.message(F.text == "🔊 Эхо тест")
async def handle_echo_button(message: Message):
    await message.answer("🔊 <b>Эхо-тест:</b> Это тестовое сообщение от кнопки!")


# Обработчик callback-запросов от inline-кнопок
@commands_router.callback_query(F.data == "refresh")
async def handle_refresh_callback(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "🔄 <b>Сообщение обновлено!</b>\n\nВремя: " +
        callback.message.date.strftime("%H:%M:%S")
    )
    await callback.answer()


@commands_router.callback_query(F.data == "yes")
async def handle_yes_callback(callback: types.CallbackQuery):
    await callback.answer("Вы выбрали ДА! ✅", show_alert=False)


@commands_router.callback_query(F.data == "no")
async def handle_no_callback(callback: types.CallbackQuery):
    await callback.answer("Вы выбрали НЕТ! ❌", show_alert=False)


@commands_router.message(Command("stats"))
async def cmd_stats(message: types.Message):
    """Статистика сообщения"""
    text = message.text or ""
    stats_text = f"""
<b>📈 Статистика команды:</b>

• Длина команды: {len(text)} символов
• Слов в команде: {len(text.split())}
• Команда: {text.split()[0] if text else 'N/A'}
• Аргументы: {' '.join(text.split()[1:]) if len(text.split()) > 1 else 'Нет'}
    """
    await message.answer(stats_text)