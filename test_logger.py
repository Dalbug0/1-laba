"""Проверка форматирования строк журнала."""

from datetime import datetime

from logger import format_log


def test_format_log_uses_given_time() -> None:
    """Метка времени берётся из переданного момента."""
    line = format_log("запрос к сервису", datetime(2026, 10, 11, 12, 0, 0))
    assert line == "2026-10-11 12:00:00 запрос к сервису"
