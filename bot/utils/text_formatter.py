"""Форматирование текстовых сообщений"""


def format_directions_list(directions: List[str]) -> str:
    """Форматировать список направлений для отображения"""
    from bot.data.directions import VOLUNTEER_DIRECTIONS
    
    formatted = []
    for direction_key in directions:
        if direction_key in VOLUNTEER_DIRECTIONS:
            direction = VOLUNTEER_DIRECTIONS[direction_key]
            formatted.append(f"{direction['emoji']} {direction['name']}")
    
    return "\n".join(f"• {d}" for d in formatted)


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Обрезать текст до указанной длины"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

