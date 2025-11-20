"""Клавиатура выбора региона"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from bot.data.regions import POPULAR_REGIONS


def get_regions_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру выбора региона"""
    keyboard = []
    
    # Разбиваем регионы на пары для компактности
    for i in range(0, len(POPULAR_REGIONS) - 1, 2):
        row = [
            InlineKeyboardButton(POPULAR_REGIONS[i], callback_data=f"region_{POPULAR_REGIONS[i]}")
        ]
        if i + 1 < len(POPULAR_REGIONS) - 1:
            row.append(
                InlineKeyboardButton(POPULAR_REGIONS[i + 1], callback_data=f"region_{POPULAR_REGIONS[i + 1]}")
            )
        keyboard.append(row)
    
    # Кнопка "Другой регион" (последняя в списке)
    keyboard.append([
        InlineKeyboardButton(
            POPULAR_REGIONS[-1],
            callback_data="region_другой"
        )
    ])
    
    # Кнопка "Назад"
    keyboard.append([
        InlineKeyboardButton("← Назад", callback_data="back_to_main")
    ])
    
    return InlineKeyboardMarkup(keyboard)

