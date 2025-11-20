"""Отправка уведомлений администраторам"""
from telegram import Bot
from bot.config import config
from bot.models import User, VolunteerApplication, Feedback
from bot.data.directions import VOLUNTEER_DIRECTIONS


async def send_notification_to_admins(bot: Bot, message: str) -> None:
    """Отправить уведомление всем администраторам"""
    for admin_chat_id in config.ADMIN_CHAT_IDS:
        try:
            await bot.send_message(
                chat_id=admin_chat_id,
                text=message,
                parse_mode="HTML"
            )
        except Exception as e:
            # Логируем ошибку, но не прерываем работу бота
            print(f"Ошибка отправки уведомления админу {admin_chat_id}: {e}")


async def notify_new_application(bot: Bot, user: User, application: VolunteerApplication) -> None:
    """Отправить уведомление о новой заявке волонтера"""
    # Формируем список направлений
    directions_text = []
    for direction_key in application.directions:
        if direction_key in VOLUNTEER_DIRECTIONS:
            direction = VOLUNTEER_DIRECTIONS[direction_key]
            directions_text.append(f"{direction['emoji']} {direction['name']}")
    
    directions_list = "\n".join(f"• {d}" for d in directions_text)
    
    # Формируем сообщение
    message = f"""🎯 <b>Новая заявка волонтера!</b>

👤 <b>Пользователь:</b>
• Имя: {user.first_name} {user.last_name or ''}
• Username: @{user.username or 'не указан'}
• ID: {user.id}
• Профиль: <a href="tg://user?id={user.id}">Открыть профиль</a>

🎯 <b>Направления:</b>
{directions_list}
"""
    
    if application.other_direction:
        message += f"\n💡 <b>Другое направление:</b> {application.other_direction}"
    
    message += f"""
📅 <b>Возраст:</b> {application.age or 'не указан'}
📍 <b>Регион:</b> {application.region or 'не указан'}
💼 <b>Формат работы:</b> {application.work_format or 'не указан'}
⏰ <b>Часов в неделю:</b> {application.hours_per_week or 'не указано'}
🌱 <b>Уровень:</b> {application.experience_level or 'не указан'}
"""
    
    if application.volunteer_experience:
        message += f"\n📝 <b>Опыт волонтерства:</b>\n{application.volunteer_experience}"
    
    message += f"\n\n📊 <b>Статус:</b> {application.status}"
    message += f"\n🕐 <b>Создано:</b> {application.created_at.strftime('%d.%m.%Y %H:%M')}"
    
    await send_notification_to_admins(bot, message)


async def notify_feedback(bot: Bot, user: User, feedback: Feedback) -> None:
    """Отправить уведомление об обратной связи"""
    feedback_type_emoji = "💬" if feedback.type == "feedback" else "🆘"
    feedback_type_text = "Отзыв" if feedback.type == "feedback" else "Запрос поддержки"
    
    message = f"""{feedback_type_emoji} <b>Новая обратная связь: {feedback_type_text}</b>

👤 <b>Пользователь:</b>
• Имя: {user.first_name} {user.last_name or ''}
• Username: @{user.username or 'не указан'}
• ID: {user.id}
• Профиль: <a href="tg://user?id={user.id}">Открыть профиль</a>

💬 <b>Сообщение:</b>
{feedback.message}

🕐 <b>Время:</b> {feedback.created_at.strftime('%d.%m.%Y %H:%M')}
"""
    
    await send_notification_to_admins(bot, message)

