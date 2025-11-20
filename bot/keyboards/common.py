"""Общие клавиатуры"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_back_keyboard(callback_data: str = "back_to_main") -> InlineKeyboardMarkup:
    """Получить клавиатуру с кнопкой 'Назад'"""
    keyboard = [[InlineKeyboardButton("← Назад", callback_data=callback_data)]]
    return InlineKeyboardMarkup(keyboard)


def get_work_format_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру выбора формата работы"""
    keyboard = [
        [
            InlineKeyboardButton("👥 Очно", callback_data="format_очно"),
            InlineKeyboardButton("💻 Онлайн", callback_data="format_онлайн")
        ],
        [
            InlineKeyboardButton("🔄 Оба варианта", callback_data="format_оба")
        ],
        [
            InlineKeyboardButton("← Назад", callback_data="back_to_main")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_experience_level_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру выбора уровня опыта"""
    keyboard = [
        [
            InlineKeyboardButton("🌱 Новичок", callback_data="level_новичок")
        ],
        [
            InlineKeyboardButton("📖 Знаток", callback_data="level_знаток")
        ],
        [
            InlineKeyboardButton("⭐ Супер-мастер", callback_data="level_супер-мастер")
        ],
        [
            InlineKeyboardButton("← Назад", callback_data="back_to_main")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_yes_no_keyboard(yes_callback: str, no_callback: str) -> InlineKeyboardMarkup:
    """Получить клавиатуру Да/Нет"""
    keyboard = [
        [
            InlineKeyboardButton("✅ Да", callback_data=yes_callback),
            InlineKeyboardButton("❌ Нет", callback_data=no_callback)
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

