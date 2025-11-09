from aiogram import Router, types, F

# Создаем роутер для текстовых сообщений
message_router = Router()


@message_router.message()
async def handle_text_message(message: types.Message):
    """Обработчик всех текстовых сообщений"""

    # Проверяем, что сообщение содержит текст
    if not message.text:
        await message.answer("📝 Пожалуйста, введите текстовое сообщение")
        return

    user_text = message.text.strip()
    user_name = message.from_user.first_name

    # Создаем базовый ответ
    response = f"👤 {user_name}, вы написали:\n\"{user_text}\"\n\n"

    # Анализ сообщения
    text_length = len(user_text)
    word_count = len(user_text.split())
    char_count = len(user_text.replace(" ", ""))

    response += "📊 Анализ сообщения:\n"
    response += f"• Символов: {text_length}\n"
    response += f"• Букв: {char_count}\n"
    response += f"• Слов: {word_count}\n"

    # Реакция на ключевые слова
    text_lower = user_text.lower()

    if any(word in text_lower for word in ["привет", "здравствуй", "hello", "hi"]):
        response += "\n👋 И тебе привет!"
    elif any(word in text_lower for word in ["спасибо", "благодарю", "thanks"]):
        response += "\n😊 Пожалуйста! Рад помочь!"
    elif any(word in text_lower for word in ["как дела", "как ты", "how are you"]):
        response += "\n🤖 У меня все отлично! А у тебя?"
    elif "?" in user_text:
        response += "\n🤔 Интересный вопрос! К сожалению, я пока не могу на него ответить."
    elif any(word in text_lower for word in ["пока", "до свидания", "bye"]):
        response += "\n👋 До встречи! Буду рад тебя видеть снова!"
    elif text_length > 100:
        response += "\n📖 Длинное сообщение! Ты хорошо умеешь выражать мысли!"
    elif text_length < 10:
        response += "\n💬 Коротко и ясно!"

    await message.answer(response)

    # Логирование в консоль
    print(f"Сообщение от {user_name}: '{user_text}'")


# Дополнительные обработчики для разных типов контента
@message_router.message(F.content_type == 'sticker')
async def handle_sticker(message: types.Message):
    """Обработчик стикеров"""
    await message.answer(f"🎉 Классный стикер! ID: {message.sticker.file_id}")


@message_router.message(F.content_type == 'photo')
async def handle_photo(message: types.Message):
    """Обработчик фотографий"""
    await message.answer("📸 Отличное фото! К сожалению, я пока не умею анализировать изображения.")


@message_router.message(F.content_type == 'document')
async def handle_document(message: types.Message):
    """Обработчик документов"""
    doc_name = message.document.file_name
    await message.answer(f"📄 Получен документ: {doc_name}")


@message_router.message(F.content_type == 'voice')
async def handle_voice(message: types.Message):
    """Обработчик голосовых сообщений"""
    await message.answer("🎤 Голосовое сообщение! Пока я не умею распознавать речь.")


@message_router.message(F.content_type == 'location')
async def handle_location(message: types.Message):
    """Обработчик локаций"""
    lat = message.location.latitude
    lon = message.location.longitude
    await message.answer(f"📍 Координаты: {lat:.4f}, {lon:.4f}")


@message_router.message(F.content_type == 'contact')
async def handle_contact(message: types.Message):
    """Обработчик контактов"""
    contact = message.contact
    await message.answer(f"👤 Контакт: {contact.first_name} {contact.last_name or ''} - {contact.phone_number}")