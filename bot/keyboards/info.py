"""Клавиатура раздела 'Узнать больше'"""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from bot.data.info_content import INFO_QUESTIONS_ORDER, INFO_CONTENT


def get_info_menu_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру меню 'Узнать больше'"""
    keyboard = []
    
    # Создаем кнопки для каждого вопроса
    for question_key in INFO_QUESTIONS_ORDER:
        question_data = INFO_CONTENT[question_key]
        question_text = question_data["question"]
        # Ограничиваем длину текста кнопки
        if len(question_text) > 50:
            question_text = question_text[:47] + "..."
        keyboard.append([
            InlineKeyboardButton(
                question_text,
                callback_data=f"info_{question_key}"
            )
        ])
    
    # Кнопка "Назад"
    keyboard.append([
        InlineKeyboardButton("← Главное меню", callback_data="back_to_main")
    ])
    
    return InlineKeyboardMarkup(keyboard)


def get_info_back_keyboard() -> InlineKeyboardMarkup:
    """Получить клавиатуру для возврата в меню 'Узнать больше'"""
    keyboard = [
        [
            InlineKeyboardButton("← К вопросам", callback_data="info_menu"),
            InlineKeyboardButton("🏠 Главное меню", callback_data="back_to_main")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

