from dateutil.parser import parse


def normalize_deadline(deadline: str) -> str:
    if not deadline:
        return ""

    try:
        dt = parse(deadline, fuzzy=True)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return deadline
