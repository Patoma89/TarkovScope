"""
TarkovScope - Motor de Horario Oficial In-Raid de Escape from Tarkov
Calcula los dos relojes oficiales de incursión (ciclo 7x respecto al tiempo real,
con +3h MSK en el horario izquierdo y desfase exacto de +12h en el derecho)
y detecta automáticamente la ventana nocturna / aparición de Cultists (22:00-07:00).
"""
import time
from typing import Any, Dict, Optional

TARKOV_TIME_MULTIPLIER = 7
MSK_OFFSET_MS = 3 * 3600 * 1000
RIGHT_CLOCK_OFFSET_MS = 12 * 3600 * 1000
DAY_MS = 24 * 3600 * 1000


def _format_ms_parts(ms_in_day: int) -> tuple[int, int, int, str, str, bool, bool]:
    """Descompone milisegundos del día en (h, m, s, HH:MM:SS, HH:MM, is_night, is_terminal)."""
    total_seconds = (ms_in_day // 1000) % 86400
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    full_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    short_str = f"{hours:02d}:{minutes:02d}"
    is_night = hours >= 22 or hours < 7
    is_terminal = hours >= 21 or hours < 6
    return hours, minutes, seconds, full_str, short_str, is_night, is_terminal


def _format_real_countdown(real_seconds: int) -> str:
    """Formatea segundos reales en texto compacto (ej. '18m 42s' o '42s')."""
    secs = max(0, int(real_seconds))
    mins, rem_s = divmod(secs, 60)
    hours, rem_m = divmod(mins, 60)
    if hours > 0:
        return f"{hours}h {rem_m:02d}m"
    if mins > 0:
        return f"{mins}m {rem_s:02d}s"
    return f"{rem_s}s"


def get_tarkov_raid_times(utc_timestamp: Optional[float] = None) -> Dict[str, Any]:
    """Calcula ambos relojes de incursión de Tarkov, ventana nocturna/Cultists y ventana Terminal."""
    ts = time.time() if utc_timestamp is None else float(utc_timestamp)
    tarkov_ms = int(ts * 1000 * TARKOV_TIME_MULTIPLIER)
    left_ms = (tarkov_ms + MSK_OFFSET_MS) % DAY_MS
    right_ms = (left_ms + RIGHT_CLOCK_OFFSET_MS) % DAY_MS

    l_h, l_m, l_s, left_str, left_short, left_is_night, left_is_terminal = _format_ms_parts(left_ms)
    r_h, r_m, r_s, right_str, right_short, right_is_night, right_is_terminal = _format_ms_parts(right_ms)

    active_slots = []
    if left_is_night:
        active_slots.append("left")
    if right_is_night:
        active_slots.append("right")

    cultists_active = bool(active_slots)
    if cultists_active:
        active_ms = left_ms if left_is_night else right_ms
        rem_tarkov_ms = (7 * 3600 * 1000 - active_ms) % DAY_MS
    else:
        to_22_left = (22 * 3600 * 1000 - left_ms) % DAY_MS
        to_22_right = (22 * 3600 * 1000 - right_ms) % DAY_MS
        rem_tarkov_ms = min(to_22_left, to_22_right)

    next_change_real_sec = max(0, int(round(rem_tarkov_ms / (1000 * TARKOV_TIME_MULTIPLIER))))

    return {
        "left_hour": l_h,
        "left_minute": l_m,
        "left_second": l_s,
        "left_time": left_str,
        "left_short": left_short,
        "left_is_night": left_is_night,
        "left_is_terminal_window": left_is_terminal,
        "right_hour": r_h,
        "right_minute": r_m,
        "right_second": r_s,
        "right_time": right_str,
        "right_short": right_short,
        "right_is_night": right_is_night,
        "right_is_terminal_window": right_is_terminal,
        "cultists_window_active": cultists_active,
        "cultists_active_slots": active_slots,
        "cultists_next_change_real_sec": next_change_real_sec,
        "cultists_next_change_label": _format_real_countdown(next_change_real_sec),
        "terminal_window_active": left_is_terminal or right_is_terminal,
    }
