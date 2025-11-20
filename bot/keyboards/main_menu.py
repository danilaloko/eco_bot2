"""Главное меню"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from bot.data.messages import MAIN_MENU_TEXT


def get_main_menu_keyboard() -> tuple[str, InlineKeyboardMarkup]:
    """Получить главное меню"""
    keyboard = [
        [
            InlineKeyboardButton("📚 Узнать больше", callback_data="info_menu"),
            InlineKeyboardButton("🎯 Стать волонтером", callback_data="volunteer_start")
        ],
        [
            InlineKeyboardButton("💬 Обратная связь", callback_data="feedback_menu")
        ]
    ]
    return MAIN_MENU_TEXT, InlineKeyboardMarkup(keyboard)

