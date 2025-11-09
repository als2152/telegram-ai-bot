# config.py
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN не найден!")

OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')


def check_config():
    """Проверяет базовую конфигурацию"""
    print("🔧 Проверка конфигурации:")
    print(f"BOT_TOKEN: {'✅' if BOT_TOKEN else '❌'}")
    print(f"OPENROUTER_API_KEY: {'✅' if OPENROUTER_API_KEY else '❌'}")

    if OPENROUTER_API_KEY:
        print(f"Длина ключа: {len(OPENROUTER_API_KEY)}")
        print(f"Формат: {'✅' if OPENROUTER_API_KEY.startswith('sk-or-v1-') else '❌'}")