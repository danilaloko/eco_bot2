"""Валидация пользовательских данных"""


def validate_age(age_str: str) -> tuple[bool, int | None]:
    """
    Валидация возраста
    Возвращает (валидно ли, возраст или None)
    """
    try:
        age = int(age_str.strip())
        if 14 <= age <= 100:
            return True, age
        return False, None
    except ValueError:
        return False, None


def validate_hours(hours_str: str) -> tuple[bool, int | None]:
    """
    Валидация количества часов в неделю
    Возвращает (валидно ли, часы или None)
    """
    try:
        hours = int(hours_str.strip())
        if 1 <= hours <= 168:  # Максимум часов в неделе
            return True, hours
        return False, None
    except ValueError:
        return False, None


def validate_experience_text(text: str, max_length: int = 400) -> tuple[bool, str | None]:
    """
    Валидация текста опыта волонтерства
    Возвращает (валидно ли, текст или None)
    """
    text = text.strip()
    if len(text) <= max_length:
        return True, text
    return False, None


def get_experience_length(text: str) -> int:
    """Получить длину текста опыта"""
    return len(text.strip())

