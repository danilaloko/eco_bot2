"""Состояния процесса регистрации волонтера"""
from enum import Enum


class VolunteerStates(str, Enum):
    """Состояния FSM для регистрации волонтера"""
    MAIN_MENU = "main_menu"
    VOLUNTEER_DIRECTIONS = "volunteer_directions"
    VOLUNTEER_OTHER_DIRECTION = "volunteer_other_direction"
    VOLUNTEER_AGE = "volunteer_age"
    VOLUNTEER_REGION = "volunteer_region"
    VOLUNTEER_FORMAT = "volunteer_format"
    VOLUNTEER_HOURS = "volunteer_hours"
    VOLUNTEER_LEVEL = "volunteer_level"
    VOLUNTEER_EXPERIENCE = "volunteer_experience"
    VOLUNTEER_COMPLETE = "volunteer_complete"
    INFO_MENU = "info_menu"
    INFO_ITEM = "info_item"
    FEEDBACK_MENU = "feedback_menu"
    FEEDBACK_INPUT = "feedback_input"

