"""Клавиатура выбора направлений деятельности"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from bot.data.directions import VOLUNTEER_DIRECTIONS, DIRECTIONS_LIST


def get_directions_keyboard(selected_directions: list[str] = None) -> InlineKeyboardMarkup:
    """Получить клавиатуру выбора направлений с поддержкой множественного выбора"""
    if selected_directions is None:
        selected_directions = []
    
    keyboard = []
    
    # Кнопки направлений с чекбоксами
    for direction_key in DIRECTIONS_LIST:
        direction = VOLUNTEER_DIRECTIONS[direction_key]
        emoji = direction["emoji"]
        name = direction["name"]
        
        # Добавляем галочку, если направление выбрано
        prefix = "✅ " if direction_key in selected_directions else ""
        button_text = f"{prefix}{emoji} {name}"
        
        keyboard.append([
            InlineKeyboardButton(
                button_text,
                callback_data=f"direction_{direction_key}"
            )
        ])
    
    # Кнопка "Другое"
    other_selected = "другое" in selected_directions
    other_prefix = "✅ " if other_selected else ""
    keyboard.append([
        InlineKeyboardButton(
            f"{other_prefix}{VOLUNTEER_DIRECTIONS['другое']['emoji']} {VOLUNTEER_DIRECTIONS['другое']['name']}",
            callback_data="direction_другое"
        )
    ])
    
    # Кнопка "Продолжить" (активна только если выбрано хотя бы одно направление)
    if selected_directions:
        keyboard.append([
            InlineKeyboardButton("➡️ Продолжить", callback_data="directions_continue")
        ])
    
    # Кнопка "Назад"
    keyboard.append([
        InlineKeyboardButton("← Назад", callback_data="back_to_main")
    ])
    
    return InlineKeyboardMarkup(keyboard)

