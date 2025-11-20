"""Обработчик главного меню"""
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from bot.models import get_session, User
from bot.keyboards.main_menu import get_main_menu_keyboard
from bot.states import VolunteerStates


async def back_to_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Возврат в главное меню"""
    query = update.callback_query
    if query:
        await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    # Обновляем состояние пользователя
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.MAIN_MENU.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    # Отправляем главное меню
    text, keyboard = get_main_menu_keyboard()
    
    if query:
        await query.edit_message_text(text=text, reply_markup=keyboard)
    elif update.message:
        await update.message.reply_text(text=text, reply_markup=keyboard)

