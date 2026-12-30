"""
TarkovScope - Gestión de Perfiles por Modo de Juego (PvP / PvE / Seasonal)
Aísla el progreso del usuario (quests, historia, hideout, marcadores, alijo, llaves,
logros, prestigio, checklist pre-raid y planes de Raid Planner) por modo de juego en SQLite.
"""
import json
from typing import Any, Dict, Tuple

from core.config import DB_PATH
from core.user_data import (
    export_user_profile,
    get_user_preference,
    import_user_profile,
    set_user_preference,
)

GAME_MODES: Tuple[str, ...] = ("pvp", "pve", "seasonal")
DEFAULT_GAME_MODE: str = "pvp"

GAME_MODE_META: Dict[str, Dict[str, str]] = {
    "pvp": {
        "title": "PvP",
        "subtitle_es": "PvP Permanente",
        "subtitle_en": "Permanent PvP",
        "short": "PvP",
    },
    "pve": {
        "title": "PvE",
        "subtitle_es": "PvE Permanente",
        "subtitle_en": "Permanent PvE",
        "short": "PvE",
    },
    "seasonal": {
        "title": "Seasonal",
        "subtitle_es": "Season 2 · UNTAR Control",
        "subtitle_en": "Season 2 · UNTAR Control",
        "short": "Seasonal",
    },
}

_PROFILE_PREF_DEFAULTS: Dict[str, str] = {
    "owned_keys": "[]",
    "preraid_checklist": "",
    "progression_plan_config": "",
    "progression_plan_progress": "",
    "quest_tracker_active": "[]",
    "quest_tracker_map": "",
    "lk_ttl_done": "[]",
    "story_endings_done": "[]",
}


def normalize_game_mode(mode: str) -> str:
    """Normaliza un identificador de modo de juego a 'pvp', 'pve' o 'seasonal'."""
    clean = str(mode or "").strip().lower()
    return clean if clean in GAME_MODES else DEFAULT_GAME_MODE


def get_active_game_mode(db_path: str = DB_PATH) -> str:
    """Devuelve el modo de juego activo persistido en SQLite."""
    raw = get_user_preference("active_game_mode", DEFAULT_GAME_MODE, db_path=db_path)
    return normalize_game_mode(raw)


def empty_mode_snapshot() -> Dict[str, Any]:
    """Devuelve un snapshot limpio para inicializar un perfil nuevo sin progreso previo."""
    return {
        "version": "2.0",
        "app": "TarkovScope",
        "completed_quests": [],
        "completed_story_quests": [],
        "completed_hideout": [],
        "map_markers": [],
        "stash_items": {},
        "unlocked_achievements": [],
        "prestige_level": 0,
        "prefs": dict(_PROFILE_PREF_DEFAULTS),
    }


def capture_mode_snapshot(db_path: str = DB_PATH) -> Dict[str, Any]:
    """Captura todo el estado del usuario actual (tablas SQLite + preferencias de perfil)."""
    snap = export_user_profile(db_path=db_path)
    prefs: Dict[str, str] = {}
    for key, default_val in _PROFILE_PREF_DEFAULTS.items():
        prefs[key] = get_user_preference(key, default_val, db_path=db_path)
    snap["prefs"] = prefs
    return snap


def restore_mode_snapshot(snapshot: Dict[str, Any], db_path: str = DB_PATH) -> None:
    """Restaura un snapshot de perfil completo (tablas + preferencias de perfil)."""
    base = empty_mode_snapshot()
    if isinstance(snapshot, dict):
        for key in (
            "completed_quests",
            "completed_story_quests",
            "completed_hideout",
            "map_markers",
            "stash_items",
            "unlocked_achievements",
            "prestige_level",
        ):
            if key in snapshot:
                base[key] = snapshot[key]
        raw_prefs = snapshot.get("prefs")
        if isinstance(raw_prefs, dict):
            for p_key, default_val in _PROFILE_PREF_DEFAULTS.items():
                if p_key in raw_prefs and raw_prefs[p_key] is not None:
                    base["prefs"][p_key] = str(raw_prefs[p_key])
                else:
                    base["prefs"][p_key] = default_val

    import_user_profile(base, db_path=db_path)
    for p_key, p_val in base["prefs"].items():
        set_user_preference(p_key, str(p_val), db_path=db_path)


def switch_game_mode(
    target_mode: str,
    datastore: Any = None,
    db_path: str = DB_PATH,
) -> str:
    """Guarda el perfil del modo actual, carga el del modo destino y refresca DataStore."""
    target = normalize_game_mode(target_mode)
    current = get_active_game_mode(db_path=db_path)
    if target == current:
        return current

    current_snap = capture_mode_snapshot(db_path=db_path)
    set_user_preference(
        f"profile_snapshot_{current}",
        json.dumps(current_snap, ensure_ascii=False),
        db_path=db_path,
    )

    raw_target = get_user_preference(f"profile_snapshot_{target}", "", db_path=db_path)
    target_snap = empty_mode_snapshot()
    if raw_target:
        try:
            parsed = json.loads(raw_target)
            if isinstance(parsed, dict):
                target_snap = parsed
        except (TypeError, ValueError):
            target_snap = empty_mode_snapshot()

    restore_mode_snapshot(target_snap, db_path=db_path)
    set_user_preference("active_game_mode", target, db_path=db_path)

    if datastore is not None and hasattr(datastore, "refresh"):
        datastore.refresh()

    return target
