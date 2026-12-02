"""
Pruebas Unitarias para el módulo de Bosses, Probabilidades eftboss.com/pve y Coordenadas de Spawns
"""
import copy
import unittest
import os
import sys
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import core.bosses_data as bosses_mod
from core.bosses_data import (
    BOSSES_DATA,
    get_all_bosses,
    get_boss_by_id,
    get_boss_map_spawn_chance,
    get_live_boss_spawn_status,
    sync_live_boss_spawns_from_eftboss,
)


class TestBosses(unittest.TestCase):
    def test_all_bosses_present(self):
        bosses = get_all_bosses()
        self.assertEqual(len(bosses), 13)
        boss_ids = [b["id"] for b in bosses]
        for expected in (
            "reshala", "killa", "tagilla", "cultists", "wedge",
            "shturman", "glukhar", "sanitar", "kaban", "kollontay",
            "the_goons", "partisan", "zryachiy"
        ):
            self.assertIn(expected, boss_ids)

    def test_eftboss_pve_spawn_chances(self):
        """Verifica las probabilidades exactas de spawn en PvE según https://eftboss.com/pve."""
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("reshala"), "Customs", "pve"), "75%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("killa"), "Interchange", "pve"), "75%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("shturman"), "Woods", "pve"), "75%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("glukhar"), "Reserve", "pve"), "60%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("sanitar"), "Shoreline", "pve"), "75%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("kaban"), "Streets of Tarkov", "pve"), "75%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("kollontay"), "Streets of Tarkov", "pve"), "75%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("zryachiy"), "Lighthouse", "pve"), "100%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("partisan"), "Woods", "pve"), "25%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("the_goons"), "Lighthouse", "pve"), "30%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("the_goons"), "Shoreline", "pve"), "30%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("the_goons"), "Customs", "pve"), "25%")
        self.assertEqual(get_boss_map_spawn_chance(get_boss_by_id("the_goons"), "Woods", "pve"), "25%")

    def test_boss_structure_and_spawn_coordinates(self):
        for b in get_all_bosses():
            self.assertTrue(len(b["maps"]) > 0, f"Boss {b['id']} sin mapas")
            for m_name in b["maps"]:
                spawns = b["map_spawns"].get(m_name, [])
                self.assertTrue(len(spawns) > 0, f"Boss {b['id']} sin spawns en {m_name}")
                for sp in spawns:
                    self.assertIn("x", sp)
                    self.assertIn("y", sp)
                    self.assertTrue(0.0 <= sp["x"] <= 1.0)
                    self.assertTrue(0.0 <= sp["y"] <= 1.0)

        killa = get_boss_by_id("killa")
        self.assertEqual(killa["name"], "Killa")
        self.assertEqual(killa["total_hp"], 890)
        self.assertIn("Interchange", killa["maps"])

    def test_wedge_only_spawns_on_icebreaker(self):
        wedge = get_boss_by_id("wedge")
        self.assertEqual(wedge["maps"], ["Icebreaker"])
        self.assertNotIn("The Lab", wedge["map_spawns"])
        self.assertNotIn("The Lab", wedge["map_spawn_chances"])
        self.assertEqual(get_boss_map_spawn_chance(wedge, "Icebreaker", "pve"), "100%")
        self.assertNotIn("Labs", wedge["spawn_chance"])
        self.assertTrue(wedge["map_spawns"]["Icebreaker"])

    def test_sync_live_boss_spawns_handles_zero_multimap_and_night_factory(self):
        """Valida sync live: Kollontay en 0%, night-factory real y resumen multi-mapa."""
        backup_bosses = copy.deepcopy(BOSSES_DATA)
        backup_status = copy.deepcopy(bosses_mod._LIVE_SPAWN_STATUS)

        pve_payload = {
            "data": {
                "maps": {
                    "s": {"normalizedName": "streets-of-tarkov", "bosses": [{"mob": "bossBoar", "spawnChance": 0.75}]},
                    "g": {"normalizedName": "ground-zero-21", "bosses": [{"mob": "sectantPriest", "spawnChance": 0.02}]},
                    "f": {"normalizedName": "factory", "bosses": [{"mob": "bossTagilla", "spawnChance": 0.50}]},
                    "nf": {"normalizedName": "night-factory", "bosses": [{"mob": "bossTagilla", "spawnChance": 0.75}, {"mob": "sectantPriest", "spawnChance": 0.12}]},
                    "i": {"normalizedName": "interchange", "bosses": [{"mob": "bossTagilla", "spawnChance": 0.50}]},
                    "c": {"normalizedName": "customs", "bosses": [{"mob": "bossKnight", "spawnChance": 0.25}, {"mob": "sectantPriest", "spawnChance": 0.30}]},
                    "l": {"normalizedName": "lighthouse", "bosses": [{"mob": "bossKnight", "spawnChance": 0.30}]},
                }
            }
        }
        pvp_payload = {
            "data": {
                "maps": {
                    "s": {"normalizedName": "streets-of-tarkov", "bosses": [{"mob": "bossBoar", "spawnChance": 0.60}]},
                    "g": {"normalizedName": "ground-zero-21", "bosses": [{"mob": "sectantPriest", "spawnChance": 0.02}]},
                    "f": {"normalizedName": "factory", "bosses": [{"mob": "bossTagilla", "spawnChance": 0.35}]},
                    "nf": {"normalizedName": "night-factory", "bosses": [{"mob": "bossTagilla", "spawnChance": 0.60}, {"mob": "sectantPriest", "spawnChance": 0.08}]},
                    "i": {"normalizedName": "interchange", "bosses": [{"mob": "bossTagilla", "spawnChance": 0.35}]},
                    "c": {"normalizedName": "customs", "bosses": [{"mob": "bossKnight", "spawnChance": 0.20}, {"mob": "sectantPriest", "spawnChance": 0.20}]},
                    "l": {"normalizedName": "lighthouse", "bosses": [{"mob": "bossKnight", "spawnChance": 0.20}]},
                }
            }
        }

        def fake_get(url, headers=None, timeout=12):
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = pve_payload if "/pve/" in url else pvp_payload
            return resp

        try:
            with patch("core.bosses_data.requests.get", side_effect=fake_get):
                ok, _ = sync_live_boss_spawns_from_eftboss()
            self.assertTrue(ok)
            self.assertTrue(get_live_boss_spawn_status()["synced"])

            kollontay = get_boss_by_id("kollontay")
            self.assertEqual(kollontay["pve_chance"], "0%")
            self.assertEqual(kollontay["pvp_chance"], "0%")
            self.assertEqual(get_boss_map_spawn_chance(kollontay, "Streets of Tarkov", "pve"), "0%")
            self.assertEqual(get_boss_map_spawn_chance(kollontay, "Ground Zero", "pvp"), "0%")

            tagilla = get_boss_by_id("tagilla")
            self.assertEqual(get_boss_map_spawn_chance(tagilla, "Factory", "pvp"), "35% (Día) / 60% (Noche)")
            self.assertEqual(get_boss_map_spawn_chance(tagilla, "Interchange", "pvp"), "35%")
            self.assertEqual(tagilla["pvp_chance"], "35% (Día) / 60% (Noche)")

            cultists = get_boss_by_id("cultists")
            self.assertEqual(get_boss_map_spawn_chance(cultists, "Factory", "pve"), "12% (Noche)")
            self.assertEqual(get_boss_map_spawn_chance(cultists, "Factory", "pvp"), "8% (Noche)")

            goons = get_boss_by_id("the_goons")
            self.assertEqual(goons["pvp_chance"], "20%")
        finally:
            BOSSES_DATA[:] = backup_bosses
            bosses_mod._LIVE_SPAWN_STATUS.clear()
            bosses_mod._LIVE_SPAWN_STATUS.update(backup_status)


if __name__ == "__main__":
    unittest.main()
