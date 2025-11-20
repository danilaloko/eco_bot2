"""Обработчик команды /start"""
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from bot.models import get_session, User
from bot.keyboards.main_menu import get_main_menu_keyboard
from bot.data.messages import WELCOME_MESSAGE
from bot.states import VolunteerStates


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    user = update.effective_user
    
    if not user:
        return
    
    # Сохраняем или обновляем пользователя в БД
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            
            if db_user:
                # Обновляем информацию о пользователе
                db_user.username = user.username
                db_user.first_name = user.first_name
                db_user.last_name = user.last_name
                db_user.current_state = VolunteerStates.MAIN_MENU.value
            else:
                # Создаем нового пользователя
                db_user = User(
                    id=user.id,
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    current_state=VolunteerStates.MAIN_MENU.value
                )
                session.add(db_user)
            
            await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при сохранении пользователя: {e}")
    
    # Отправляем приветственное сообщение и главное меню
    text, keyboard = get_main_menu_keyboard()
    await update.message.reply_text(
        WELCOME_MESSAGE,
        reply_markup=keyboard
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    from bot.data.messages import HELP_MESSAGE
    
    await update.message.reply_text(HELP_MESSAGE)

