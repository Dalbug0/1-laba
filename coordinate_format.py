"""Форматирование географических координат для отображения."""

from __future__ import annotations


def format_coordinates(latitude: float, longitude: float) -> str:
    """Возвращает координаты с шестью знаками после запятой.

    Args:
        latitude: широта.
        longitude: долгота.

    Returns:
        Строка «широта, долгота».
    """
    return f"{latitude:.6f}, {longitude:.6f}"
