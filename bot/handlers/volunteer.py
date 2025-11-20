"""Обработчик регистрации волонтера"""
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy import select
from bot.models import get_session, User, VolunteerApplication
from bot.keyboards.directions import get_directions_keyboard
from bot.keyboards.regions import get_regions_keyboard
from bot.keyboards.common import get_work_format_keyboard, get_experience_level_keyboard, get_back_keyboard
from bot.data.messages import (
    VOLUNTEER_START, VOLUNTEER_OTHER_PROMPT, VOLUNTEER_AGE_PROMPT,
    VOLUNTEER_REGION_PROMPT, VOLUNTEER_FORMAT_PROMPT, VOLUNTEER_HOURS_PROMPT,
    VOLUNTEER_LEVEL_PROMPT, VOLUNTEER_EXPERIENCE_PROMPT, VOLUNTEER_COMPLETE,
    ERROR_INVALID_AGE, ERROR_INVALID_HOURS, ERROR_EXPERIENCE_TOO_LONG,
    ERROR_NO_DIRECTIONS
)
from bot.states import VolunteerStates
from bot.utils.validators import validate_age, validate_hours, validate_experience_text, get_experience_length
from bot.utils.notifications import notify_new_application


# Хранилище временных данных пользователей (в продакшене лучше использовать Redis)
user_data_cache = {}


def get_user_data(user_id: int) -> dict:
    """Получить временные данные пользователя"""
    if user_id not in user_data_cache:
        user_data_cache[user_id] = {
            "directions": [],
            "other_direction": None,
            "age": None,
            "region": None,
            "work_format": None,
            "hours_per_week": None,
            "experience_level": None,
            "volunteer_experience": None
        }
    return user_data_cache[user_id]


def clear_user_data(user_id: int) -> None:
    """Очистить временные данные пользователя"""
    if user_id in user_data_cache:
        del user_data_cache[user_id]


async def volunteer_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Начало процесса регистрации волонтера"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    # Очищаем предыдущие данные
    clear_user_data(user.id)
    
    # Обновляем состояние
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_DIRECTIONS.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    keyboard = get_directions_keyboard()
    await query.edit_message_text(
        text=VOLUNTEER_START,
        reply_markup=keyboard
    )


async def direction_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка выбора направления"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    direction_key = query.data.replace("direction_", "")
    user_data = get_user_data(user.id)
    
    # Переключаем выбор направления
    if direction_key == "другое":
        if "другое" in user_data["directions"]:
            user_data["directions"].remove("другое")
        else:
            user_data["directions"].append("другое")
    else:
        if direction_key in user_data["directions"]:
            user_data["directions"].remove(direction_key)
            # Если убираем обычное направление, убираем и "другое" если оно было
            if "другое" in user_data["directions"]:
                user_data["directions"].remove("другое")
        else:
            user_data["directions"].append(direction_key)
    
    # Обновляем клавиатуру
    keyboard = get_directions_keyboard(user_data["directions"])
    await query.edit_message_reply_markup(reply_markup=keyboard)


async def directions_continue(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Продолжение после выбора направлений"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    user_data = get_user_data(user.id)
    
    if not user_data["directions"]:
        await query.answer(ERROR_NO_DIRECTIONS, show_alert=True)
        return
    
    # Если выбрано "Другое", запрашиваем текст
    if "другое" in user_data["directions"]:
        async for session in get_session():
            try:
                result = await session.execute(
                    select(User).where(User.id == user.id)
                )
                db_user = result.scalar_one_or_none()
                if db_user:
                    db_user.current_state = VolunteerStates.VOLUNTEER_OTHER_DIRECTION.value
                    await session.commit()
            except Exception as e:
                await session.rollback()
                print(f"Ошибка при обновлении состояния: {e}")
        
        await query.edit_message_text(
            text=VOLUNTEER_OTHER_PROMPT,
            reply_markup=get_back_keyboard("volunteer_start")
        )
        # Сохраняем message_id для последующего удаления
        if user.id not in context.user_data:
            context.user_data[user.id] = {}
        context.user_data[user.id]["last_question_message_id"] = query.message.message_id
    else:
        # Переходим к вопросу о возрасте
        state_updated = False
        async for session in get_session():
            try:
                result = await session.execute(
                    select(User).where(User.id == user.id)
                )
                db_user = result.scalar_one_or_none()
                if db_user:
                    db_user.current_state = VolunteerStates.VOLUNTEER_AGE.value
                    await session.commit()
                    state_updated = True
                break
            except Exception as e:
                await session.rollback()
                print(f"Ошибка при обновлении состояния: {e}")
        
        if not state_updated:
            await query.answer("Ошибка при сохранении состояния. Попробуйте еще раз.", show_alert=True)
            return
        
        await query.edit_message_text(
            text=VOLUNTEER_AGE_PROMPT,
            reply_markup=get_back_keyboard("volunteer_start")
        )
        # Сохраняем message_id для последующего удаления
        if user.id not in context.user_data:
            context.user_data[user.id] = {}
        context.user_data[user.id]["last_question_message_id"] = query.message.message_id


async def volunteer_other_direction_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка текста для "Другое" направление"""
    user = update.effective_user
    if not user:
        return
    
    # Удаляем предыдущее сообщение с вопросом
    if update.message.reply_to_message:
        try:
            await update.message.reply_to_message.delete()
        except Exception:
            pass  # Игнорируем ошибки удаления
    
    user_data = get_user_data(user.id)
    user_data["other_direction"] = update.message.text.strip()
    
    # Переходим к вопросу о возрасте
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_AGE.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    sent_message = await update.message.reply_text(
        text=VOLUNTEER_AGE_PROMPT,
        reply_markup=get_back_keyboard("volunteer_start")
    )
    # Сохраняем message_id для последующего удаления
    if user.id not in context.user_data:
        context.user_data[user.id] = {}
    context.user_data[user.id]["last_question_message_id"] = sent_message.message_id


async def volunteer_age_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка ввода возраста"""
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
    
    is_valid, age = validate_age(update.message.text)
    
    if not is_valid:
        await update.message.reply_text(
            text=ERROR_INVALID_AGE,
            reply_markup=get_back_keyboard("volunteer_start")
        )
        return
    
    user_data = get_user_data(user.id)
    user_data["age"] = age
    
    # Переходим к вопросу о регионе
    state_updated = False
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_REGION.value
                await session.commit()
                state_updated = True
            break
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    if not state_updated:
        # Если не удалось обновить состояние, отправляем ошибку
        await update.message.reply_text(
            text="❌ Произошла ошибка при сохранении данных. Пожалуйста, попробуйте еще раз или используйте /start",
            reply_markup=get_back_keyboard("back_to_main")
        )
        return
    
    sent_message = await update.message.reply_text(
        text=VOLUNTEER_REGION_PROMPT,
        reply_markup=get_regions_keyboard()
    )
    # Сохраняем message_id для последующего удаления
    if user.id not in context.user_data:
        context.user_data[user.id] = {}
    context.user_data[user.id]["last_question_message_id"] = sent_message.message_id


async def volunteer_region_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка выбора региона"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    region = query.data.replace("region_", "")
    user_data = get_user_data(user.id)
    
    if region == "другой":
        # Запрашиваем текстовый ввод региона
        await query.edit_message_text(
            text="📍 Напишите ваш регион:",
            reply_markup=get_back_keyboard("volunteer_start")
        )
        # Сохраняем message_id для последующего удаления
        if user.id not in context.user_data:
            context.user_data[user.id] = {}
        # Используем message_id из query.message, так как edit_message_text редактирует существующее сообщение
        context.user_data[user.id]["last_question_message_id"] = query.message.message_id
        return
    
    user_data["region"] = region
    
    # Переходим к вопросу о формате работы
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_FORMAT.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    await query.edit_message_text(
        text=VOLUNTEER_FORMAT_PROMPT,
        reply_markup=get_work_format_keyboard()
    )


async def volunteer_region_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка текстового ввода региона"""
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
    
    user_data = get_user_data(user.id)
    user_data["region"] = update.message.text.strip()
    
    # Переходим к вопросу о формате работы
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_FORMAT.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    sent_message = await update.message.reply_text(
        text=VOLUNTEER_FORMAT_PROMPT,
        reply_markup=get_work_format_keyboard()
    )
    # Сохраняем message_id для последующего удаления
    if user.id not in context.user_data:
        context.user_data[user.id] = {}
    context.user_data[user.id]["last_question_message_id"] = sent_message.message_id


async def volunteer_format_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка выбора формата работы"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    work_format = query.data.replace("format_", "")
    user_data = get_user_data(user.id)
    user_data["work_format"] = work_format
    
    # Переходим к вопросу о часах
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_HOURS.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    await query.edit_message_text(
        text=VOLUNTEER_HOURS_PROMPT,
        reply_markup=get_back_keyboard("volunteer_start")
    )


async def volunteer_hours_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка ввода часов в неделю"""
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
    
    is_valid, hours = validate_hours(update.message.text)
    
    if not is_valid:
        await update.message.reply_text(
            text=ERROR_INVALID_HOURS,
            reply_markup=get_back_keyboard("volunteer_start")
        )
        return
    
    user_data = get_user_data(user.id)
    user_data["hours_per_week"] = hours
    
    # Переходим к вопросу об уровне
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_LEVEL.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    sent_message = await update.message.reply_text(
        text=VOLUNTEER_LEVEL_PROMPT,
        reply_markup=get_experience_level_keyboard()
    )
    # Сохраняем message_id для последующего удаления
    if user.id not in context.user_data:
        context.user_data[user.id] = {}
    context.user_data[user.id]["last_question_message_id"] = sent_message.message_id


async def volunteer_level_selected(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка выбора уровня"""
    query = update.callback_query
    await query.answer()
    
    user = update.effective_user
    if not user:
        return
    
    level = query.data.replace("level_", "")
    user_data = get_user_data(user.id)
    user_data["experience_level"] = level
    
    # Переходим к вопросу об опыте
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            if db_user:
                db_user.current_state = VolunteerStates.VOLUNTEER_EXPERIENCE.value
                await session.commit()
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при обновлении состояния: {e}")
    
    await query.edit_message_text(
        text=VOLUNTEER_EXPERIENCE_PROMPT,
        reply_markup=get_back_keyboard("volunteer_start")
    )
    # Сохраняем message_id для последующего удаления
    if user.id not in context.user_data:
        context.user_data[user.id] = {}
    context.user_data[user.id]["last_question_message_id"] = query.message.message_id


async def volunteer_experience_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка ввода опыта волонтерства"""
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
    
    text = update.message.text
    is_valid, validated_text = validate_experience_text(text)
    
    if not is_valid:
        length = get_experience_length(text)
        await update.message.reply_text(
            text=ERROR_EXPERIENCE_TOO_LONG.format(length=length),
            reply_markup=get_back_keyboard("volunteer_start")
        )
        return
    
    user_data = get_user_data(user.id)
    user_data["volunteer_experience"] = validated_text
    
    # Сохраняем заявку в БД
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            
            if db_user:
                # Создаем заявку
                application = VolunteerApplication(
                    user_id=user.id,
                    directions=user_data["directions"],
                    age=user_data["age"],
                    region=user_data["region"],
                    work_format=user_data["work_format"],
                    hours_per_week=user_data["hours_per_week"],
                    experience_level=user_data["experience_level"],
                    volunteer_experience=user_data["volunteer_experience"],
                    other_direction=user_data["other_direction"],
                    status="pending"
                )
                session.add(application)
                
                # Обновляем пользователя
                db_user.has_active_application = True
                db_user.current_state = VolunteerStates.VOLUNTEER_COMPLETE.value
                
                await session.commit()
                
                # Отправляем уведомление админам
                await notify_new_application(context.bot, db_user, application)
                
        except Exception as e:
            await session.rollback()
            print(f"Ошибка при сохранении заявки: {e}")
            await update.message.reply_text(
                text="❌ Произошла ошибка при сохранении заявки. Пожалуйста, попробуйте позже.",
                reply_markup=get_back_keyboard("back_to_main")
            )
            return
    
    # Очищаем временные данные
    clear_user_data(user.id)
    
    # Отправляем сообщение о завершении
    from bot.keyboards.main_menu import get_main_menu_keyboard
    _, keyboard = get_main_menu_keyboard()
    
    await update.message.reply_text(
        text=VOLUNTEER_COMPLETE,
        reply_markup=keyboard
    )

