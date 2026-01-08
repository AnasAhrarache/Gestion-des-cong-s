from datetime import date


def parse_yyyy_mm_dd(s: str) -> date:
    # raises ValueError if invalid
    return date.fromisoformat(s)


def days_inclusive(date_debut: str, date_fin: str) -> int:
    d1 = parse_yyyy_mm_dd(date_debut)
    d2 = parse_yyyy_mm_dd(date_fin)
    if d2 < d1:
        raise ValueError("date_fin doit etre >= date_debut")
    return (d2 - d1).days + 1
