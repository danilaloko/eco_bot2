"""Конфигурация бота"""
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Класс для хранения конфигурации бота"""
    
    # Telegram Bot
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./bot.db")
    
    # Admin notifications
    ADMIN_CHAT_IDS: List[int] = [
        int(chat_id.strip()) 
        for chat_id in os.getenv("ADMIN_CHAT_IDS", "").split(",") 
        if chat_id.strip().isdigit()
    ]
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: str = os.getenv("LOG_FILE", "bot.log")
    
    @classmethod
    def validate(cls) -> None:
        """Проверка обязательных параметров конфигурации"""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN не установлен в переменных окружения")
        
        if not cls.ADMIN_CHAT_IDS:
            raise ValueError("ADMIN_CHAT_IDS не установлены в переменных окружения")


config = Config()

