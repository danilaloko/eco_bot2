"""Обработчик раздела 'Узнать больше'"""
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from bot.models import get_session, User
from bot.keyboards.info import get_info_menu_keyboard, get_info_back_keyboard
from bot.keyboards.main_menu import get_main_menu_keyboard
from bot.data.messages import INFO_MENU_TEXT
from bot.data.info_content import INFO_CONTENT
from bot.states import VolunteerStates


async def info_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показать меню 'Узнать больше'"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    # Обновляем состояние
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.INFO_MENU.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    keyboard = get_info_menu_keyboard()
    await query.edit_message_text(
        text=INFO_MENU_TEXT,
        reply_markup=keyboard
    )


async def info_item(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показать ответ на выбранный вопрос"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    # Извлекаем ключ вопроса из callback_data
    question_key = query.data.replace("info_", "")
    
    if question_key not in INFO_CONTENT:
        await query.answer("Вопрос не найден", show_alert=True)
        return
    
    # Обновляем состояние
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.INFO_ITEM.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    question_data = INFO_CONTENT[question_key]
    answer_text = f"<b>{question_data['question']}</b>\n\n{question_data['answer']}"
    
    keyboard = get_info_back_keyboard()
    await query.edit_message_text(
        text=answer_text,
        reply_markup=keyboard,
        parse_mode="HTML"
    )

