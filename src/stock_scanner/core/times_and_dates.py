from datetime import datetime, time
from zoneinfo import ZoneInfo


def format_timestamp(ts: int | None) -> str:
    if not ts:
        return ""
    try:
        ts = int(ts)
    except (ValueError, TypeError):
        return ""

    dt = datetime.fromtimestamp(ts)
    return dt.strftime("%d %b %H:%M:%S")


def get_actual_time() -> str:
    now = datetime.now()
    return now.strftime("%H:%M:%S")


def gpw_hours() -> bool:
    now = datetime.now(ZoneInfo("Europe/Warsaw"))
    return now.weekday() < 5 and time(9, 0) <= now.time() <= time(17, 0)
