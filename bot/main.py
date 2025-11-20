"""Главный файл запуска бота"""
import asyncio
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes
)
from bot.config import config
from bot.models import init_db
from bot.handlers.start import start_command, help_command
from bot.handlers.main_menu import back_to_main_menu
from bot.handlers.volunteer import (
    volunteer_start,
    direction_selected,
    directions_continue,
    volunteer_other_direction_text,
    volunteer_age_input,
    volunteer_region_selected,
    volunteer_region_text,
    volunteer_format_selected,
    volunteer_hours_input,
    volunteer_level_selected,
    volunteer_experience_input
)
from bot.handlers.info import info_menu, info_item
from bot.handlers.feedback import (
    feedback_menu,
    feedback_type_selected,
    feedback_input,
    feedback_cancel
)
from bot.states import VolunteerStates

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=getattr(logging, config.LOG_LEVEL),
    handlers=[
        logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок"""
    logger.error(f"Exception while handling an update: {context.error}", exc_info=context.error)
    
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text(
                "❌ Произошла ошибка. Пожалуйста, попробуйте еще раз или используйте команду /start"
            )
        except Exception:
            pass


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик текстовых сообщений в зависимости от состояния пользователя"""
    user = update.effective_user
    if not user:
        return
    
    # Получаем состояние пользователя из БД
    from bot.models import get_session, User
    from sqlalchemy import select
    
    db_user = None
    async for session in get_session():
        try:
            result = await session.execute(
                select(User).where(User.id == user.id)
            )
            db_user = result.scalar_one_or_none()
            break  # Выходим после получения пользователя
        except Exception as e:
            logger.error(f"Ошибка при получении пользователя из БД: {e}")
    
    if not db_user:
        # Если пользователь не найден, создаем его и отправляем в главное меню
        async for session in get_session():
            try:
                new_user = User(
                    id=user.id,
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name,
                    current_state=VolunteerStates.MAIN_MENU.value
                )
                session.add(new_user)
                await session.commit()
            except Exception as e:
                await session.rollback()
                logger.error(f"Ошибка при создании пользователя: {e}")
        
        await back_to_main_menu(update, context)
        return
    
    # Проверяем состояние
    state = db_user.current_state
    
    if not state:
        # Если состояние не установлено, отправляем в главное меню
        logger.warning(f"Состояние пользователя {user.id} не установлено, отправляем в главное меню")
        await back_to_main_menu(update, context)
        return
    
    logger.debug(f"Обработка текстового сообщения от пользователя {user.id}, состояние: {state}, текст: {update.message.text[:50]}")
    
    # Маршрутизируем в зависимости от состояния
    try:
        if state == VolunteerStates.VOLUNTEER_OTHER_DIRECTION.value:
            await volunteer_other_direction_text(update, context)
        elif state == VolunteerStates.VOLUNTEER_AGE.value:
            await volunteer_age_input(update, context)
        elif state == VolunteerStates.VOLUNTEER_REGION.value:
            await volunteer_region_text(update, context)
        elif state == VolunteerStates.VOLUNTEER_HOURS.value:
            await volunteer_hours_input(update, context)
        elif state == VolunteerStates.VOLUNTEER_EXPERIENCE.value:
            await volunteer_experience_input(update, context)
        elif state == VolunteerStates.FEEDBACK_INPUT.value:
            await feedback_input(update, context)
        elif state == VolunteerStates.MAIN_MENU.value:
            # Если состояние MAIN_MENU, игнорируем текстовое сообщение (пользователь должен использовать кнопки)
            # Но не отправляем главное меню, чтобы не создавать лишних сообщений
            logger.debug(f"Пользователь {user.id} отправил текстовое сообщение в состоянии MAIN_MENU, игнорируем")
            return
        else:
            # Если состояние не распознано, отправляем в главное меню
            logger.warning(f"Неизвестное состояние пользователя {user.id}: {state}")
            await back_to_main_menu(update, context)
    except Exception as e:
        logger.error(f"Ошибка при обработке текстового сообщения для состояния {state}: {e}")
        await update.message.reply_text(
            "❌ Произошла ошибка. Пожалуйста, используйте команду /start"
        )


def main() -> None:
    """Главная функция запуска бота"""
    # Валидация конфигурации
    try:
        config.validate()
    except ValueError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        return
    
    # Функция инициализации БД
    async def post_init(app: Application) -> None:
        """Инициализация после запуска приложения"""
        await init_db()
        logger.info("База данных инициализирована")
    
    # Создание приложения
    application = (
        Application.builder()
        .token(config.BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    
    # Регистрация обработчиков команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Регистрация обработчиков callback-запросов
    application.add_handler(CallbackQueryHandler(back_to_main_menu, pattern="^back_to_main$"))
    application.add_handler(CallbackQueryHandler(volunteer_start, pattern="^volunteer_start$"))
    application.add_handler(CallbackQueryHandler(direction_selected, pattern="^direction_"))
    application.add_handler(CallbackQueryHandler(directions_continue, pattern="^directions_continue$"))
    application.add_handler(CallbackQueryHandler(volunteer_region_selected, pattern="^region_"))
    application.add_handler(CallbackQueryHandler(volunteer_format_selected, pattern="^format_"))
    application.add_handler(CallbackQueryHandler(volunteer_level_selected, pattern="^level_"))
    application.add_handler(CallbackQueryHandler(info_menu, pattern="^info_menu$"))
    application.add_handler(CallbackQueryHandler(info_item, pattern="^info_"))
    application.add_handler(CallbackQueryHandler(feedback_menu, pattern="^feedback_menu$"))
    application.add_handler(CallbackQueryHandler(feedback_type_selected, pattern="^feedback_type_"))
    application.add_handler(CallbackQueryHandler(feedback_cancel, pattern="^feedback_cancel$"))
    
    # Регистрация обработчика текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    
    # Регистрация обработчика ошибок
    application.add_error_handler(error_handler)
    
    # Запуск бота
    logger.info("Бот запущен")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

