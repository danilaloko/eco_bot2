"""Обработчик обратной связи"""
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from bot.models import get_session, User, Feedback
from bot.keyboards.feedback import get_feedback_menu_keyboard, get_feedback_cancel_keyboard
from bot.keyboards.main_menu import get_main_menu_keyboard
from bot.data.messages import (
    FEEDBACK_MENU_TEXT, FEEDBACK_PROMPT, SUPPORT_PROMPT,
    FEEDBACK_SENT, SUPPORT_SENT
)
from bot.states import VolunteerStates
from bot.utils.notifications import notify_feedback


# Хранилище типа обратной связи для пользователей
feedback_type_cache = {}


async def feedback_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показать меню обратной связи"""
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
                db_user.current_state = VolunteerStates.FEEDBACK_MENU.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    keyboard = get_feedback_menu_keyboard()
    await query.edit_message_text(
        text=FEEDBACK_MENU_TEXT,
        reply_markup=keyboard
    )


async def feedback_type_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка выбора типа обратной связи"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    feedback_type = query.data.replace("feedback_type_", "")
    
    if feedback_type not in ["feedback", "support"]:
        await query.answer("Неверный тип обратной связи", show_alert=True)
        return
    
    # Сохраняем тип обратной связи
    feedback_type_cache[user.id] = feedback_type
    
    # Обновляем состояние
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.FEEDBACK_INPUT.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    # Показываем соответствующий промпт
    if feedback_type == "feedback":
        prompt_text = FEEDBACK_PROMPT
    else:
        prompt_text = SUPPORT_PROMPT
    
    keyboard = get_feedback_cancel_keyboard()
    await query.edit_message_text(
        text=prompt_text,
        reply_markup=keyboard
    )
    # Сохраняем message_id для последующего удаления
    if user.id not in context.user_data:
        context.user_data[user.id] = {}
    context.user_data[user.id]["last_question_message_id"] = query.message.message_id


async def feedback_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка ввода обратной связи"""
    user = update.effective_user
    if not user:
        return
    
    # Удаляем предыдущее сообщение с вопросом
    if user.id in context.user_data and "last_question_message_id" in context.user_data[user.id]:
        try:
            await context.bot.delete_message(
                chat_id=update.effective_chat.id,
                message_id=context.user_data[user.id]["last_question_message_id"]
            )
        except Exception:
            pass  # Игнорируем ошибки удаления
    
    # Получаем тип обратной связи
    feedback_type = feedback_type_cache.get(user.id, "feedback")
    
    if feedback_type not in ["feedback", "support"]:
        feedback_type = "feedback"
    
    message_text = update.message.text.strip()
    
    if not message_text:
        await update.message.reply_text(
            text="❌ Пожалуйста, введите текст сообщения.",
            reply_markup=get_feedback_cancel_keyboard()
        )
        return
    
    # Сохраняем обратную связь в БД
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            
            if db_user:
                feedback = Feedback(
                    user_id=user.id,
                    message=message_text,
                    type=feedback_type
                )
                session.add(feedback)
                await session.commit()
                
                # Отправляем уведомление админам
                await notify_feedback(context.bot, db_user, feedback)
                
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при сохранении обратной связи: {e}")
            await update.message.reply_text(
                text="❌ Произошла ошибка при отправке сообщения. Пожалуйста, попробуйте позже.",
                reply_markup=get_feedback_cancel_keyboard()
            )
            return
    
    # Очищаем кэш
    if user.id in feedback_type_cache:
        del feedback_type_cache[user.id]
    
    # Отправляем подтверждение
    _, keyboard = get_main_menu_keyboard()
    
    if feedback_type == "feedback":
        confirm_text = FEEDBACK_SENT
    else:
        confirm_text = SUPPORT_SENT
    
    await update.message.reply_text(
        text=confirm_text,
        reply_markup=keyboard
    )


async def feedback_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отмена отправки обратной связи"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    # Очищаем кэш
    if user.id in feedback_type_cache:
        del feedback_type_cache[user.id]
    
    # Возвращаемся в главное меню
    text, keyboard = get_main_menu_keyboard()
    await query.edit_message_text(
        text=text,
        reply_markup=keyboard
    )

