"""Простое форматирование строк журнала для окна программы."""

from __future__ import annotations

from datetime import datetime


def format_log(message: str, moment: datetime | None = None) -> str:
    """Форматирует сообщение с меткой времени.

    Args:
        message: текст события.
        moment: момент времени; если не задан, берётся текущий.

    Returns:
        Строка вида «ГГГГ-ММ-ДД ЧЧ:ММ:СС сообщение».
    """
    current = moment or datetime.now()
    return f"{current:%Y-%m-%d %H:%M:%S} {message}"
