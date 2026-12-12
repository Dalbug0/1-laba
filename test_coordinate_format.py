"""Проверка форматирования координат."""

from coordinate_format import format_coordinates


def test_format_coordinates_keeps_six_digits() -> None:
    """Широта и долгота выводятся с шестью знаками."""
    assert format_coordinates(55.755323, 37.617882) == "55.755323, 37.617882"
