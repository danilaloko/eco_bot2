"""Клавиатура обратной связи"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_feedback_menu_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру меню обратной связи"""
    keyboard = [
        [
            InlineKeyboardButton("💬 Оставить отзыв", callback_data="feedback_type_feedback")
        ],
        [
            InlineKeyboardButton("🆘 Техническая поддержка", callback_data="feedback_type_support")
        ],
        [
            InlineKeyboardButton("← Главное меню", callback_data="back_to_main")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_feedback_cancel_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру для отмены отправки обратной связи"""
    keyboard = [
        [
            InlineKeyboardButton("❌ Отмена", callback_data="feedback_cancel")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

