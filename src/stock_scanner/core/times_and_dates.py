from datetime import datetime, time
from zoneinfo import ZoneInfo


def gpw_hours() -> bool:
    now = datetime.now(ZoneInfo("Europe/Warsaw"))
    return now.weekday() < 5 and time(9, 0) <= now.time() <= time(17, 0)
