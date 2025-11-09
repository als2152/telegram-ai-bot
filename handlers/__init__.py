"""
Пакет handlers - обработчики сообщений и команд бота
"""

from .start import start_router
from .help import help_router
from .messages import message_router
from .commands import commands_router
from .ai import ai_router

# Экспортируем все роутеры для удобного импорта
__all__ = [
    'start_router',
    'help_router',
    'message_router',
    'commands_router',
    'ai_router'
]