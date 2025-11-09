import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

# Сначала загружаем конфигурацию
from config import BOT_TOKEN, check_config

# Затем импортируем handlers
from handlers import start_router, help_router, message_router, commands_router, ai_router

# Импортируем LLM сервис для проверки
from services.llm_service import llm_service

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Основная функция запуска бота"""

    # Проверяем конфигурацию
    check_config()

    # Проверяем статус AI сервиса ПОСЛЕ инициализации
    ai_status = "✅ доступны" if llm_service.is_service_available() else "❌ отключены"
    logger.info(f"AI функции: {ai_status}")

    # Показываем детальную информацию
    if llm_service.api_key:
        logger.info(f"API ключ: {llm_service.api_key[:10]}... (длина: {len(llm_service.api_key)})")
    else:
        logger.warning("API ключ: не найден")

    # Инициализация бота и диспетчера
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    # Регистрация роутеров
    dp.include_router(start_router)
    dp.include_router(help_router)
    dp.include_router(commands_router)
    dp.include_router(ai_router)
    dp.include_router(message_router)

    logger.info("Бот запущен и готов к работе!")

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())