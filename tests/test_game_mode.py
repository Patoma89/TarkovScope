"""
Pruebas unitarias del aislamiento de perfiles por modo de juego (PvP / PvE / Seasonal).
"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.database import init_db, seed_wiki_ammunition
from core.datastore import DataStore
from core.game_mode import (
    GAME_MODES,
    get_active_game_mode,
    normalize_game_mode,
    switch_game_mode,
)
from core.progression_plan_store import load_config, save_config
from core.user_data import (
    add_map_marker,
    get_map_markers,
    get_owned_key_ids,
    get_prestige_level,
    get_unlocked_achievement_ids,
    get_user_preference,
    set_prestige_level,
    toggle_achievement_unlocked,
    toggle_owned_key,
    toggle_quest_progress,
)


class TestGameModeIsolation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        tmp.close()
        self.db = tmp.name
        init_db(self.db)
        seed_wiki_ammunition(self.db)
        self.ds = DataStore(self.db)
        self.ds.ensure_loaded()

    def tearDown(self):
        for suffix in ("", "-wal", "-shm"):
            try:
                os.remove(self.db + suffix)
            except OSError:
                pass

    def test_normalize_and_default_mode(self):
        self.assertEqual(GAME_MODES, ("pvp", "pve", "seasonal"))
        self.assertEqual(normalize_game_mode("PvE"), "pve")
        self.assertEqual(normalize_game_mode("SEASONAL"), "seasonal")
        self.assertEqual(normalize_game_mode("desconocido"), "pvp")
        self.assertEqual(get_active_game_mode(self.db), "pvp")

    def test_switch_game_mode_isolates_all_progress_and_preferences(self):
        # 1. Cargar datos en PvP
        toggle_quest_progress(101, db_path=self.db)
        self.ds.set_stash_count("LEDX", 2)
        add_map_marker(self.ds.get_maps()[0]["key"] if self.ds.get_maps() else "customs", 0.3, 0.4, "PvP Loot", db_path=self.db)
        toggle_owned_key("dorm_314", db_path=self.db)
        toggle_achievement_unlocked("ach_pvp_1", db_path=self.db)
        set_prestige_level(3, db_path=self.db)
        save_config({"faction": "USEC", "player_level": 28, "goals": [{"type": "kappa"}], "reps": {}}, db_path=self.db)
        self.ds.refresh()
        self.assertEqual(self.ds.get_stash_count("LEDX"), 2)

        # 2. Cambiar a PvE: debe iniciar completamente limpio
        res = switch_game_mode("pve", datastore=self.ds, db_path=self.db)
        self.assertEqual(res, "pve")
        self.assertEqual(get_active_game_mode(self.db), "pve")
        self.assertEqual(self.ds.get_stash_count("LEDX"), 0)
        self.assertEqual(get_map_markers("customs", db_path=self.db), [])
        self.assertEqual(get_owned_key_ids(db_path=self.db), set())
        self.assertEqual(get_unlocked_achievement_ids(db_path=self.db), set())
        self.assertEqual(get_prestige_level(db_path=self.db), 0)
        pve_cfg = load_config(db_path=self.db)
        self.assertEqual(pve_cfg["faction"], "BEAR")
        self.assertEqual(pve_cfg["player_level"], 1)

        # Modificar datos en PvE
        self.ds.set_stash_count("GPU", 5)
        toggle_owned_key("labs_violet", db_path=self.db)
        save_config({"faction": "BEAR", "player_level": 42, "goals": [], "reps": {}}, db_path=self.db)

        # 3. Cambiar a Seasonal: también limpio
        self.assertEqual(switch_game_mode("seasonal", datastore=self.ds, db_path=self.db), "seasonal")
        self.assertEqual(self.ds.get_stash_count("GPU"), 0)
        self.assertEqual(self.ds.get_stash_count("LEDX"), 0)
        self.ds.set_stash_count("Bitcoin", 7)

        # 4. Volver a PvP: deben restaurarse sus datos intactos
        self.assertEqual(switch_game_mode("pvp", datastore=self.ds, db_path=self.db), "pvp")
        self.assertEqual(self.ds.get_stash_count("LEDX"), 2)
        self.assertEqual(self.ds.get_stash_count("GPU"), 0)
        self.assertEqual(self.ds.get_stash_count("Bitcoin"), 0)
        self.assertEqual(get_owned_key_ids(db_path=self.db), {"dorm_314"})
        self.assertEqual(get_unlocked_achievement_ids(db_path=self.db), {"ach_pvp_1"})
        self.assertEqual(get_prestige_level(db_path=self.db), 3)
        pvp_cfg = load_config(db_path=self.db)
        self.assertEqual(pvp_cfg["faction"], "USEC")
        self.assertEqual(pvp_cfg["player_level"], 28)

        # Verificar que el progreso de quests volvió también en SQLite
        pvp_snap_raw = get_user_preference("profile_snapshot_pve", "", db_path=self.db)
        pve_snap = json.loads(pvp_snap_raw)
        self.assertEqual(pve_snap["stash_items"].get("GPU"), 5)


if __name__ == "__main__":
    unittest.main()
