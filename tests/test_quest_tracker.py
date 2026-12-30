"""Tests del Quest Tracker: dataset de rutas de tarkov.dev, proyección y planificador de rutas."""
import itertools
import os
import shutil
import tempfile
import unittest

from core.config import DB_PATH
from core.datastore import DataStore
from core.quest_route_data import (
    FOREIGN_EXTRACTS_BY_MAP,
    _build_map_entry,
    build_route_dataset,
    get_tasks_for_map,
    load_route_dataset,
    normalize_quest_name,
    objective_label,
    prettify_extract_name,
    save_route_dataset,
    task_name_from_wiki_link,
    world_to_crs_pixel,
    world_to_image,
)
from core.quest_route_planner import Stop, distance, nearest_index, plan_route, rank_spawns
from core.web_api import TTCWebAPI


def _pos(x, z, y=0.0):
    return {"x": x, "y": y, "z": z}


def _fake_dumps():
    maps_raw = {"data": {"maps": {
        "m1": {
            "normalizedName": "customs",
            "spawns": [
                {"position": _pos(0, 0), "sides": ["pmc"], "categories": ["player"]},
                {"position": _pos(10, 5), "sides": ["pmc"], "categories": ["player"]},
                {"position": _pos(500, 0), "sides": ["all"], "categories": ["player", "bot"]},
                {"position": _pos(250, 250), "sides": ["scav"], "categories": ["player"]},
                {"position": _pos(300, 300), "sides": ["pmc"], "categories": ["boss"]},
            ],
            "extracts": [
                {"name": "ex_customs_pmc_zb1011", "faction": "pmc", "position": _pos(600, 0)},
                {"name": "ex_customs_scav_admin", "faction": "scav", "position": _pos(0, 600)},
                {"name": "ex_customs_secret_voron_boat", "faction": "pmc", "position": _pos(1, 1)},
                {"name": "ex_customs_coop_boiler", "faction": "shared", "position": _pos(-100, 0)},
            ],
        },
        "m2": {"normalizedName": "night-factory", "spawns": [], "extracts": []},
    }}}
    tasks_raw = {"data": {"tasks": {
        "t1": {
            "wikiLink": "https://escapefromtarkov.fandom.com/wiki/Saving_the_Mole",
            "trader": "54cb50c76803fa8b248b4571",
            "objectives": [
                {"type": "visit", "maps": ["m1"], "zones": [{"map": "m1", "position": _pos(100, 100)}]},
                {"type": "findQuestItem", "maps": ["m1"], "possibleLocations": [
                    {"map": "m1", "positions": [_pos(200, 0), _pos(200, 1), _pos(-300, 0)]},
                ]},
                {"type": "plantItem", "maps": ["m2"], "zones": [{"map": "m2", "position": _pos(5, 5)}]},
            ],
        },
        "t3": {
            "wikiLink": "https://escapefromtarkov.fandom.com/wiki/Saving_the_Mole",
            "factionName": "USEC",
            "objectives": [{"type": "visit", "maps": ["m1"], "zones": [{"map": "m1", "position": _pos(-400, -400)}]}],
        },
        "t2": {"wikiLink": "https://escapefromtarkov.fandom.com/wiki/Gunsmith_-_Part_1",
               "objectives": [{"type": "buildWeapon", "maps": []}]},
    }}}
    meta_raw = [
        {"normalizedName": "customs", "maps": [
            {"projection": "2D"},
            {"projection": "interactive", "transform": [0.239, 168.65, 0.239, 136.35],
             "coordinateRotation": 180, "bounds": [[698, -307], [-372, 237]], "tilePath": "t/{z}/{x}/{y}.png"},
        ]},
    ]
    return maps_raw, tasks_raw, meta_raw


class TestRouteDataset(unittest.TestCase):
    def setUp(self):
        self.ds = build_route_dataset(*_fake_dumps())

    def test_only_pmc_player_spawns_are_kept_and_clustered(self):
        spawns = self.ds["maps"]["customs"]["spawns"]
        # (0,0) y (10,5) forman un grupo; (500,0) "all" es otro; scav y boss quedan fuera.
        self.assertEqual(sorted(s["points"] for s in spawns), [1, 2])
        self.assertTrue(all(s["label"].startswith("Spawn ") for s in spawns))

    def test_extracts_exclude_scav_and_secret(self):
        extracts = self.ds["maps"]["customs"]["extracts"]
        by_name = {e["name"]: e for e in extracts}
        self.assertEqual(sorted(by_name), ["Boiler Room Basement (Co-op)", "ZB-1011"])
        self.assertTrue(by_name["Boiler Room Basement (Co-op)"]["coop"])
        self.assertFalse(by_name["ZB-1011"]["coop"])

    def test_tasks_resolve_name_trader_and_positions(self):
        task = self.ds["tasks"]["Saving the Mole"]
        self.assertEqual(task["trader"], "Prapor")
        customs = [o for o in task["objectives"] if o["map"] == "customs" and o["faction"] == "Any"]
        self.assertEqual(len(customs), 2)
        quest_item = next(o for o in customs if o["type"] == "findQuestItem")
        # Duplicados a < 3 m se fusionan: quedan 2 ubicaciones posibles.
        self.assertEqual(len(quest_item["candidates"]), 2)
        # Objetivo en Night Factory se asigna a la clave interna "factory".
        self.assertTrue(any(o["map"] == "factory" for o in task["objectives"]))

    def test_tasks_without_positions_are_skipped(self):
        self.assertNotIn("Gunsmith - Part 1", self.ds["tasks"])

    def test_faction_variants_are_filtered(self):
        def points(faction):
            task = get_tasks_for_map("customs", self.ds, faction)[0]
            return [c for o in task["objectives"] for c in o["candidates"]]
        usec_only = [-400.0, 0.0, -400.0]
        self.assertIn(usec_only, points("USEC"))
        self.assertNotIn(usec_only, points("BEAR"))

    def test_get_tasks_for_map_filters_objectives(self):
        tasks = get_tasks_for_map("customs", self.ds)
        self.assertEqual([t["name"] for t in tasks], ["Saving the Mole"])
        self.assertTrue(all(o["map"] == "customs" for o in tasks[0]["objectives"]))

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "routes.json")
            save_route_dataset(self.ds, path)
            loaded = load_route_dataset(path, force=True)
            self.assertEqual(set(loaded["tasks"]), set(self.ds["tasks"]))

    def test_helpers(self):
        self.assertEqual(task_name_from_wiki_link("https://x/wiki/Shooting_Cans"), "Shooting Cans")
        self.assertEqual(task_name_from_wiki_link("https://x/wiki/A_Fuel_Matter%3F"), "A Fuel Matter?")
        self.assertEqual(normalize_quest_name("Debut (BEAR)"), normalize_quest_name("debut"))
        self.assertEqual(prettify_extract_name("ex_interchange_pmc_sniper", "interchange"), "Path to River (Flare)")
        self.assertEqual(prettify_extract_name("ex_customs_coop_boiler", "customs"), "Boiler Room Basement (Co-op)")
        self.assertEqual(prettify_extract_name("ex_customs_secret_voron_boat", "customs"), "Smugglers' Boat")
        self.assertEqual(prettify_extract_name("E9_sniper", "streets-of-tarkov"), "Klimov Street (Flare)")
        self.assertEqual(prettify_extract_name("EXFIL_Bunker_D2", "reserve"), "D-2")
        self.assertIn("2 ubicaciones", objective_label({"type": "findQuestItem", "candidates": [1, 2]}))


class TestProjection(unittest.TestCase):
    META = {"transform": [0.239, 168.65, 0.239, 136.35], "coordinateRotation": 180}

    def test_matches_tarkov_dev_leaflet_formula(self):
        # rotación 180: (x, z) -> (-x, -z); luego (0.239*-x + 168.65, -0.239*-z + 136.35)
        px, py = world_to_crs_pixel(100.0, 50.0, self.META, 0)
        self.assertAlmostEqual(px, 0.239 * -100 + 168.65, places=6)
        self.assertAlmostEqual(py, 0.239 * 50 + 136.35, places=6)
        px2, py2 = world_to_crs_pixel(100.0, 50.0, self.META, 3)
        self.assertAlmostEqual(px2, px * 8, places=6)
        self.assertAlmostEqual(py2, py * 8, places=6)

    def test_world_to_image_subtracts_origin(self):
        calib = dict(self.META, zoom=2, origin_px=[100.0, 40.0])
        gx, gy = world_to_crs_pixel(10.0, -20.0, self.META, 2)
        ix, iy = world_to_image(10.0, -20.0, calib)
        self.assertAlmostEqual(ix, gx - 100.0)
        self.assertAlmostEqual(iy, gy - 40.0)


class TestPlanner(unittest.TestCase):
    def _brute_force(self, start, stops, extracts):
        best = float("inf")
        for perm in itertools.permutations(stops):
            for choice in itertools.product(*[range(len(s.candidates)) for s in perm]):
                cur, total = start, 0.0
                for s, ci in zip(perm, choice):
                    total += distance(cur, s.candidates[ci])
                    cur = s.candidates[ci]
                if extracts:
                    total += min(distance(cur, p) for _, p in extracts)
                best = min(best, total)
        return best

    def test_line_is_visited_in_order(self):
        stops = [Stop(str(i), f"S{i}", "Q", [(x, 0.0, 0.0)]) for i, x in enumerate([300, 100, 200])]
        plan = plan_route((0.0, 0.0, 0.0), stops, [("Far", (1000.0, 0.0, 0.0)), ("Near", (350.0, 0.0, 0.0))])
        self.assertEqual([leg.point[0] for leg in plan.stop_legs], [100, 200, 300])
        self.assertEqual(plan.extract_name, "Near")
        self.assertAlmostEqual(plan.total_distance, 350.0)

    def test_matches_brute_force_with_alternative_locations(self):
        start = (0.0, 0.0, 0.0)
        stops = [
            Stop("a", "A", "Q1", [(120.0, 0.0, 40.0), (-80.0, 0.0, 10.0)]),
            Stop("b", "B", "Q2", [(60.0, 3.0, -90.0)]),
            Stop("c", "C", "Q3", [(-150.0, 0.0, -60.0), (200.0, 0.0, 200.0)]),
            Stop("d", "D", "Q4", [(30.0, 8.0, 160.0)]),
        ]
        extracts = [("E1", (250.0, 0.0, 0.0)), ("E2", (-250.0, 0.0, 0.0))]
        plan = plan_route(start, stops, extracts)
        self.assertTrue(plan.exact)
        self.assertAlmostEqual(plan.total_distance, self._brute_force(start, stops, extracts), places=6)
        self.assertEqual(len(plan.stop_legs), 4)
        self.assertEqual(plan.legs[-1].stop, None)

    def test_heuristic_used_for_many_stops_and_visits_all(self):
        stops = [Stop(str(i), str(i), "Q", [(float(i * 37 % 500), 0.0, float(i * 91 % 400))]) for i in range(15)]
        plan = plan_route((0.0, 0.0, 0.0), stops, [("E", (0.0, 0.0, 500.0))])
        self.assertFalse(plan.exact)
        self.assertEqual(sorted(leg.stop.key for leg in plan.stop_legs), sorted(s.key for s in stops))

    def test_no_stops_goes_straight_to_extract(self):
        plan = plan_route((0.0, 0.0, 0.0), [], [("E", (30.0, 0.0, 40.0))])
        self.assertAlmostEqual(plan.total_distance, 50.0)
        self.assertEqual(plan.extract_name, "E")

    def test_rank_spawns_prefers_closer_spawn(self):
        stops = [Stop("a", "A", "Q", [(500.0, 0.0, 0.0)])]
        ranking = rank_spawns([("Lejos", (0.0, 0.0, 0.0)), ("Cerca", (450.0, 0.0, 0.0))], stops)
        self.assertEqual(ranking[0][0], "Cerca")

    def test_nearest_index(self):
        pts = [(0.0, 0.0, 0.0), (100.0, 0.0, 100.0)]
        self.assertEqual(nearest_index((90.0, 95.0), pts), 1)
        self.assertEqual(nearest_index((0.0, 0.0), []), -1)

    def test_foreign_extracts_filtered_on_groundzero(self):
        self.assertEqual(FOREIGN_EXTRACTS_BY_MAP.get("groundzero"), {"Exit_E10_coop", "UN Roadblock"})
        entry = _build_map_entry(
            "groundzero",
            {
                "normalizedName": "ground-zero",
                "spawns": [],
                "extracts": [
                    {"name": "Exit_E10_coop", "faction": "shared", "position": _pos(10, 10)},
                    {"name": "UN Roadblock", "faction": "pmc", "position": _pos(-527, 288)},
                    {"name": "Unity_free_exit", "faction": "shared", "position": _pos(151, -97)},
                ],
            },
            {"coordinateRotation": 180},
        )
        self.assertEqual([e["name"] for e in entry["extracts"]], ["Emercom Checkpoint"])


class TestExtractDataAndRoutingRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp_dir = tempfile.TemporaryDirectory()
        cls._tmp_db = os.path.join(cls._tmp_dir.name, "tarkov_data.db")
        if os.path.isfile(DB_PATH):
            shutil.copy2(DB_PATH, cls._tmp_db)
        cls._ds = DataStore(db_path=cls._tmp_db)
        cls._ds.ensure_loaded()
        cls._api = TTCWebAPI(datastore=cls._ds, db_path=cls._tmp_db)

    @classmethod
    def tearDownClass(cls):
        cls._tmp_dir.cleanup()

    def test_customs_bad_rep_evidence_route_uses_valid_pmc_extract(self):
        api = self._api
        plan = api.compute_optimal_route("customs", ["Bad Rep Evidence"], -1)
        self.assertTrue(plan["ok"])
        ext_name = plan["extract_name"]
        self.assertNotIn("Co-op", ext_name)
        self.assertNotIn("Boiler Room Basement", ext_name)
        self.assertNotEqual(ext_name, "Smuggler's Boat")
        ext = plan["extract"]
        self.assertIsNotNone(ext)
        self.assertGreaterEqual(ext["x_pct"], 0.0)
        self.assertLessEqual(ext["x_pct"], 100.0)
        self.assertGreaterEqual(ext["y_pct"], 0.0)
        self.assertLessEqual(ext["y_pct"], 100.0)

    def test_cached_route_and_2d_layer_extracts_are_accurate(self):
        import json

        ds = load_route_dataset(force=True)
        customs_ext = {e["name"]: e for e in ds["maps"]["customs"]["extracts"]}
        self.assertIn("Boiler Room Basement (Co-op)", customs_ext)
        self.assertTrue(customs_ext["Boiler Room Basement (Co-op)"]["coop"])
        self.assertNotIn("Smuggler's Boat", customs_ext)
        gz_names = {e["name"] for e in ds["maps"]["groundzero"]["extracts"]}
        self.assertNotIn("UN Roadblock", gz_names)
        self.assertNotIn("Exit E10 Coop", gz_names)
        self.assertNotIn("Pinewood Basement (Co-Op)", gz_names)

        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(repo_root, "data", "tarkov_dev_map_layers.json"), "r", encoding="utf-8") as fh:
            layers = json.load(fh)
        smugglers = next(e for e in layers["customs"]["extracts"] if e["name"] == "Smugglers' Boat")
        self.assertGreaterEqual(smugglers["x"], 0.65)
        self.assertLessEqual(smugglers["x"], 0.74)
        self.assertGreaterEqual(smugglers["y"], 0.74)
        self.assertLessEqual(smugglers["y"], 0.84)
        gz_layer_names = {e["name"] for e in layers["groundzero"]["extracts"]}
        self.assertNotIn("UN Roadblock", gz_layer_names)
        self.assertNotIn("Pinewood Basement (Co-Op)", gz_layer_names)

    def test_2d_map_locks_expose_exact_key_names(self):
        import json

        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(repo_root, "data", "tarkov_dev_map_layers.json"), "r", encoding="utf-8") as fh:
            layers = json.load(fh)
        self.assertEqual(len(layers), 10)
        for mk, mp in layers.items():
            locks = mp.get("locks") or []
            self.assertGreater(len(locks), 0, mk)
            for lk in locks:
                self.assertNotEqual(lk.get("name"), "Puerta con Llave")
                self.assertTrue(lk.get("name"))
                self.assertTrue(lk.get("short_name"))
                self.assertTrue(lk.get("label"))
                self.assertTrue(lk.get("key_id"))
                self.assertGreaterEqual(lk["x"], 0.0)
                self.assertLessEqual(lk["x"], 1.0)
                self.assertGreaterEqual(lk["y"], 0.0)
                self.assertLessEqual(lk["y"], 1.0)

        customs_keys = {lk["name"] for lk in layers["customs"]["locks"]}
        for expected in ("Dorm room 314 marked key", "Machinery key", "Portable bunkhouse key", "ZB-1013 key"):
            self.assertIn(expected, customs_keys)

        detail = self._api.get_map_detail("customs")
        poi_names = {p.get("name") for p in detail.get("pois_on_map") or []}
        self.assertIn("Dorm room 314 marked key", poi_names)
        self.assertNotIn("Puerta con Llave", poi_names)

    def test_quest_routes_have_objective_descriptions(self):
        ds = load_route_dataset(force=True)
        tot = 0
        with_desc = 0
        for task in ds["tasks"].values():
            for obj in task.get("objectives", []):
                tot += 1
                if str(obj.get("description") or "").strip():
                    with_desc += 1
        self.assertGreater(tot, 500)
        self.assertGreaterEqual(with_desc / tot, 0.95)

    def test_multi_map_quests_any_location_and_lightkeeper_maps(self):
        api = self._api
        quests_by_title = {q["title"]: q for q in api._ds().get_quests(progression_mode="ALL")}

        delivery = api.get_quest_guide(quests_by_title["Delivery From the Past"]["id"])
        self.assertTrue(delivery["ok"])
        d_keys = [m["map_key"] for m in delivery["quest_maps"]]
        self.assertEqual(d_keys, ["customs", "factory"])
        self.assertTrue(all(len(m["pins"]) >= 1 for m in delivery["quest_maps"]))
        self.assertIn("Tarcone", delivery["quest_maps"][0]["pins"][0]["label"])
        self.assertIn("Gate 3", delivery["quest_maps"][1]["pins"][0]["label"])

        snatch = api.get_quest_guide(quests_by_title["Snatch"]["id"])
        self.assertEqual([m["map_key"] for m in snatch["quest_maps"]], ["lighthouse", "reserve"])

        side_job = api.get_quest_guide(quests_by_title["Simple Side Job"]["id"])
        self.assertEqual([m["map_key"] for m in side_job["quest_maps"]], ["reserve", "woods"])

        order_out = api.get_quest_guide(quests_by_title["Order From Outside"]["id"])
        self.assertEqual([m["map_key"] for m in order_out["quest_maps"]], ["reserve", "woods"])

        # Any Location sin coordenadas GPS no debe caer a customs.png
        make_imp = api.get_quest_guide(quests_by_title["Make an Impression"]["id"])
        self.assertEqual(make_imp["quest_maps"], [])
        self.assertEqual(make_imp["map_image_url"], "")
        grenadier = api.get_quest_guide(quests_by_title["Grenadier"]["id"])
        self.assertEqual(grenadier["quest_maps"], [])
        self.assertEqual(grenadier["map_image_url"], "")

        lk = api.get_lightkeeper_data()
        steps_by_id = {s["id"]: s for s in lk["to_the_light"]}
        self.assertGreaterEqual(len(steps_by_id["ttl_01"]["references"]), 3)
        self.assertGreaterEqual(len(steps_by_id["ttl_02"]["references"]), 4)
        self.assertGreaterEqual(len(steps_by_id["ttl_03"]["references"]), 5)
        self.assertGreaterEqual(len(steps_by_id["ttl_08"]["references"]), 5)
        self.assertGreaterEqual(len(steps_by_id["ttl_09"]["references"]), 4)
        ttl03_urls = " ".join(rf["url"] for rf in steps_by_id["ttl_03"]["references"])
        self.assertIn("Clip_Their_Wings_Woods_Map.png", ttl03_urls)
        self.assertIn("Clip_Their_Wings_Customs_Map.png", ttl03_urls)
        self.assertIn("Clip_Their_Wings_Shoreline_Map.png", ttl03_urls)
        repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for st in lk["to_the_light"]:
            for rf in st.get("references") or []:
                self.assertNotIn(".webp", rf["url"])
                rel = rf["url"].lstrip("/").replace("/", os.sep)
                self.assertTrue(os.path.isfile(os.path.join(repo_root, rel)), rf["url"])
        for sid in ("ttl_04", "ttl_05", "ttl_07"):
            refs = steps_by_id[sid]["references"]
            self.assertEqual(len(refs), 0)

        # Base route maps use crisp 2D SVGs for all 9 outdoor maps + HD illustrated map mode in Mapas 2D
        import json as _json
        for mk in ("customs", "woods", "shoreline", "reserve", "interchange", "factory", "groundzero", "lighthouse", "streetsoftarkov"):
            cpath = os.path.join(repo_root, "cache", "route_maps", f"{mk}.json")
            with open(cpath, "r", encoding="utf-8") as fh:
                cal = _json.load(fh)
            self.assertEqual(cal.get("source"), "svg", mk)
        det = api.get_map_detail("customs")
        self.assertEqual(det.get("hd_illustrated_url"), "/cache/maps/customs.png")


if __name__ == "__main__":
    unittest.main()
