from __future__ import annotations

from typing import Optional
from urllib.parse import parse_qsl
from fastapi import Request


def contains_cyrillic(text: str) -> bool:
    return any("\u0400" <= ch <= "\u04FF" for ch in text)


def fix_cyrillic_mojibake(value: Optional[str]) -> Optional[str]:
    """Чиним битую кириллицу в query-параметрах, когда браузер прислал cp1251,
    а сервер решил, что это latin-1.

    Если уже видим кириллицу, ничего не трогаем.
    Иначе воспринимаем текущие символы как байты latin-1 и пробуем декоднуть их как cp1251.
    Возвращаем починенный текст только если после этого там реально кириллица, иначе оставляем как было.
    """
    if value is None:
        return value
    try:
        if contains_cyrillic(value):
            return value
        raw = value.encode("latin-1", errors="strict")
        fixed = raw.decode("cp1251", errors="strict")
        return fixed if contains_cyrillic(fixed) else value
    except Exception:
        return value


def _get_param_cp1251_from_raw(request: Request, key: str) -> Optional[str]:
    """Разбираем сырой query string и вытаскиваем параметр как cp1251, не теряя исходные байты.

    Так обходим авто-починку в utf-8, которая портит строку, когда клиент прислал cp1251.
    """
    try:
        raw = request.scope.get("query_string", b"")
        if not raw:
            return None
        # Decode percent-encoding using latin-1 to preserve raw bytes mapping 1:1
        raw_str = raw.decode("latin-1", errors="ignore")
        pairs = parse_qsl(raw_str, keep_blank_values=True, encoding="latin-1", errors="strict")
        for k, v in pairs:
            if k == key:
                try:
                    return v.encode("latin-1", errors="strict").decode("cp1251", errors="strict")
                except Exception:
                    return None
    except Exception:
        return None
    return None


def normalize_cyrillic_param(request: Request, key: str, current: Optional[str]) -> Optional[str]:
    """Приводим кириллический query-параметр к нормальному виду, по шагам:
    1) Если уже нормальная кириллица без �, просто возвращаем.
    2) Иначе пробуем починить битую кодировку через latin-1 -> cp1251.
    3) Если не помогло, лезем в сырой query string и вытаскиваем cp1251-значение.
    """
    if current:
        fixed = fix_cyrillic_mojibake(current)
        if fixed and contains_cyrillic(fixed) and "\ufffd" not in fixed:
            return fixed

    recovered = _get_param_cp1251_from_raw(request, key)
    if recovered and contains_cyrillic(recovered):
        return recovered

    return current
