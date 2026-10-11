from datetime import datetime


def format_log(message: str, moment: datetime | None = None) -> str:
    current = moment or datetime.now()
    return f"{current:%Y-%m-%d %H:%M:%S} {message}"
