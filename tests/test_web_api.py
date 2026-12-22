"""
Pruebas unitarias de core/web_api.py (Backend puro para TTC v2.0 Next-Gen WebView2).
Verifica aislamiento de UI, bootstrap, Centro de Mando, toggles persistentes,
cambio de skins, búsqueda global y protección contra path traversal en /cache/.
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import core.web_api as web_api
from core.database import init_db
from core.datastore import DataStore
from core.web_api import TTCWebAPI, resolve_web_asset_path


class TestWebApiLayer(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        init_db(self.db_path)
        self.ds = DataStore(self.db_path)
        self.ds.ensure_loaded()
        self.api = TTCWebAPI(datastore=self.ds, db_path=self.db_path)

    def tearDown(self):
        for suffix in ("", "-wal", "-shm"):
            p = self.db_path + suffix
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass

    def test_web_api_core_module_has_no_ui_imports(self):
        from core import web_api_combat, web_api_economy, web_api_incursion, web_api_progression

        for mod in (web_api, web_api_incursion, web_api_progression, web_api_combat, web_api_economy):
            with open(mod.__file__, "r", encoding="utf-8") as fh:
                src = fh.read().lower()
            self.assertNotIn("import tkinter", src, mod.__name__)
            self.assertNotIn("import customtkinter", src, mod.__name__)
            self.assertNotIn("import webview", src, mod.__name__)

    def test_bootstrap_and_command_center_structure(self):
        boot = self.api.get_bootstrap()
        self.assertIn("version", boot)
        self.assertIn("skins", boot)
        self.assertEqual(len(boot["skins_meta"]), 8)

        cc = boot["command_center"]
        self.assertIn("kpis", cc)
        self.assertIn("next_quests", cc)
        self.assertIn("kappa_items", cc)
        self.assertIn("bosses_radar", cc)
        self.assertIn("hideout_ready_list", cc)
        self.assertIn("missing_quest_keys", cc)
        self.assertIn("campaign_progress", cc)
        self.assertIn("raid_clock", cc)
        self.assertEqual(len(cc["kappa_items"]), 44)
        self.assertGreaterEqual(len(cc["bosses_radar"]), 6)

    def test_toggle_kappa_and_skin_persistence(self):
        first_item = self.api.get_command_center_data()["kappa_items"][0]["name"]
        res_on = self.api.toggle_kappa_item(first_item)
        self.assertTrue(res_on["ok"])
        self.assertTrue(res_on["collected"])
        self.assertEqual(res_on["command_center"]["kpis"]["kappa"]["done"], 1)

        res_off = self.api.toggle_kappa_item(first_item)
        self.assertFalse(res_off["collected"])
        self.assertEqual(res_off["command_center"]["kpis"]["kappa"]["done"], 0)

        skin_res = self.api.set_skin("modern_obsidian")
        self.assertTrue(skin_res["ok"])
        self.assertEqual(self.api.get_bootstrap()["skin_id"], "modern_obsidian")
        self.assertFalse(self.api.set_skin("nonexistent_skin")["ok"])

        lvl_res = self.api.set_pmc_level(42)
        self.assertTrue(lvl_res["ok"])
        self.assertEqual(lvl_res["pmc_level"], 42)
        self.assertEqual(self.api.get_bootstrap()["pmc_level"], 42)

        lang_res = self.api.set_lang("en")
        self.assertTrue(lang_res["ok"])
        self.assertEqual(self.api.get_bootstrap()["lang"], "en")
        self.api.set_lang("es")

        self.assertFalse(self.api.open_external_url("javascript:alert(1)")["ok"])

    def test_global_search_and_patch_notes(self):
        hits = self.api.global_search("M80A1")
        self.assertIsInstance(hits, list)
        notes = self.api.get_patch_notes("es")
        self.assertGreaterEqual(len(notes), 5)
        self.assertEqual(notes[0]["version"], "3.0.2")

    def test_resolve_web_asset_path_blocks_traversal(self):
        self.assertIsNone(resolve_web_asset_path("../TarkovScope.py"))
        self.assertIsNone(resolve_web_asset_path("../../Windows/win.ini"))
        self.assertIsNone(resolve_web_asset_path(""))
        avatar_path = resolve_web_asset_path("avatars/prapor.png")
        self.assertIsNotNone(avatar_path)
        self.assertTrue(os.path.isfile(avatar_path))

    def test_all_domain_endpoints_return_valid_payloads(self):
        maps = self.api.get_maps_catalog()
        self.assertGreaterEqual(len(maps), 10)
        customs_det = self.api.get_map_detail("customs")
        self.assertEqual(customs_det["key"], "customs")
        self.assertTrue(customs_det["calibrated_tarkov_dev"])
        self.assertGreaterEqual(len(customs_det["extractions"]), 6)

        # Docs Pase de Temporada (Season 1: Kord Breach)
        bp = self.api.get_season_pass_docs_data()
        self.assertGreaterEqual(len(bp["docs"]), 8)
        self.assertTrue(self.api.set_season_pass_doc_count("financial_docs", 5)["ok"])
        self.assertEqual(self.api.get_season_pass_docs_data()["total_collected"], 5)
        self.api.set_season_pass_doc_count("financial_docs", 0)

        bosses = self.api.get_bosses_data()
        self.assertGreaterEqual(len(bosses["bosses"]), 12)
        self.assertEqual(len(bosses["factions"]), 6)

        keys_data = self.api.get_keys_data()
        self.assertGreaterEqual(len(keys_data["items"]), 200)
        first_kid = keys_data["items"][0]["id"]
        self.assertTrue(self.api.toggle_key_owned(first_kid)["owned"])
        self.assertFalse(self.api.toggle_key_owned(first_kid)["owned"])

        self.assertGreaterEqual(len(self.api.get_route_maps_list()), 8)
        self.assertEqual(len(self.api.get_story_chapters_data()["chapters"]), 10)

        arsenal = self.api.get_weapons_arsenal()
        self.assertGreaterEqual(len(arsenal["arsenal"]), 5)
        self.assertGreaterEqual(len(arsenal["gunsmith"]), 25)
        mod_cat = self.api.get_modding_catalog()
        self.assertEqual(len(mod_cat["weapons"]), 110)
        ak74n_w = next(w for w in mod_cat["weapons"] if w["id"] == "ak74n")
        self.assertIn("factory_ak74n.png", ak74n_w["image_url"])
        self.assertIsInstance(mod_cat["slots"], list)
        self.assertIn("key", mod_cat["slots"][0])
        barrel_opts = self.api.get_weapon_slot_options("m4a1", "barrel")
        self.assertGreater(len(barrel_opts), 10)
        optic_opts = self.api.get_weapon_slot_options("m4a1", "optic")
        self.assertGreater(len(optic_opts), 50)
        opt = self.api.auto_optimize_weapon(mod_cat["weapons"][0]["id"], "meta_recoil", 4)
        self.assertTrue(opt["ok"])
        self.assertTrue(opt["base64_code"].startswith("TTCBUILD:"))

        # Rutas Óptimas (Custom tasks + cálculo con coordenadas proyectadas)
        rt = self.api.get_route_map_tasks("customs")
        self.assertGreater(len(rt["tasks"]), 20)
        self.assertGreater(len(rt["spawns"]), 5)
        first_task_id = rt["tasks"][0]["id"]
        route_res = self.api.compute_optimal_route("customs", [first_task_id], 0)
        self.assertTrue(route_res["ok"])
        self.assertGreater(len(route_res["ordered_stops"]), 0)
        self.assertIsNotNone(route_res["ordered_stops"][0]["x_pct"])

        # Bosses con coordenadas de spawn válidas y Radar HD calibrado
        reshala = next(b for b in bosses["bosses"] if b["id"] == "reshala")
        self.assertIn("Customs", reshala["map_spawns"])
        self.assertGreater(len(reshala["map_spawns"]["Customs"]), 0)
        self.assertIn("x", reshala["map_spawns"]["Customs"][0])
        radar_res = self.api.get_boss_spawn_map_url("reshala", "Customs")
        self.assertTrue(radar_res["ok"])
        self.assertIn("/cache/boss_maps/", radar_res["url"])

        duel = self.api.simulate_ballistics_duel(55, 45, 55, 4)
        self.assertTrue(duel["ok"])
        self.assertGreaterEqual(len(self.api.get_armor_catalog()), 20)

        flea = self.api.get_hideout_and_flea_data()
        self.assertGreaterEqual(len(flea["hideout"]), 50)
        self.assertGreaterEqual(len(self.api.get_containers_data()["items"]), 10)

        med = self.api.get_medical_and_provisions_data()
        self.assertEqual(len(med["medical"]), 43)
        self.assertEqual(len(med["provisions"]), 45)

        pmc = self.api.get_pmc_systems_data()
        self.assertEqual(len(pmc["skills"]), 35)
        self.assertEqual(self.api.set_prestige_lvl(3)["prestige_level"], 3)
        self.assertTrue(self.api.export_profile_json()["ok"])

    def test_weapon_builder_web_api_roundtrip(self):
        mod_cat = self.api.get_modding_catalog()
        self.assertGreaterEqual(len(mod_cat["weapons"]), 100)
        optic_opts = self.api.get_weapon_slot_options("m4a1", "optic")
        self.assertGreater(len(optic_opts), 20)
        opt = self.api.auto_optimize_weapon("m4a1", "meta_recoil", 4)
        self.assertTrue(opt["ok"])
        imp = self.api.import_weapon_build(opt["base64_code"])
        self.assertTrue(imp["ok"])
        self.assertEqual(imp["weapon_id"], "m4a1")
        self.assertEqual(imp["slots"], opt["slots"])
        # Importación inválida y vacía
        self.assertFalse(self.api.import_weapon_build("TTCBUILD:not-valid")["ok"])
        self.assertFalse(self.api.import_weapon_build("   ")["ok"])
        # Importación desde JSON
        from core.weapon_modding_engine import export_build_to_json
        raw_json = export_build_to_json("m4a1", opt["slots"], "WebTest")
        imp_json = self.api.import_weapon_build(raw_json)
        self.assertTrue(imp_json["ok"])
        self.assertEqual(imp_json["weapon_id"], "m4a1")

    def test_preraid_checklist_crud_and_reset(self):
        cc = self.api.get_command_center_data()
        items = cc["preraid_checklist"]
        self.assertEqual(len(items), 6)
        self.assertTrue(all(not it["checked"] for it in items))

        toggled = self.api.toggle_preraid_item("keys")
        self.assertTrue(toggled["ok"])
        self.assertTrue(next(i for i in toggled["preraid_checklist"] if i["id"] == "keys")["checked"])

        self.assertFalse(self.api.add_preraid_item("   ")["ok"])
        added = self.api.add_preraid_item("Balas M995")
        self.assertTrue(added["ok"])
        custom_items = [i for i in added["preraid_checklist"] if i["custom"]]
        self.assertEqual(len(custom_items), 1)
        custom_id = custom_items[0]["id"]

        # Reset desmarca todo pero conserva el ítem personalizado
        self.api.toggle_preraid_item(custom_id)
        reset_res = self.api.reset_preraid_checklist()
        self.assertTrue(reset_res["ok"])
        self.assertEqual(len(reset_res["preraid_checklist"]), 7)
        self.assertTrue(all(not i["checked"] for i in reset_res["preraid_checklist"]))

        # No elimina ítems base, sí elimina ítems custom
        no_del = self.api.remove_preraid_item("keys")
        self.assertEqual(len(no_del["preraid_checklist"]), 7)
        after_del = self.api.remove_preraid_item(custom_id)
        self.assertEqual(len(after_del["preraid_checklist"]), 6)

    def test_global_hotkey_parser_and_safe_lifecycle(self):
        import core.global_hotkey as gh

        with open(gh.__file__, "r", encoding="utf-8") as fh:
            src = fh.read().lower()
        self.assertNotIn("import tkinter", src)
        self.assertNotIn("import customtkinter", src)
        self.assertNotIn("import webview", src)

        mods, vk = gh.parse_hotkey_spec("Ctrl+Alt+T")
        self.assertEqual(mods, gh.MOD_CONTROL | gh.MOD_ALT | gh.MOD_NOREPEAT)
        self.assertEqual(vk, ord("T"))

        mods_fn, vk_fn = gh.parse_hotkey_spec("Ctrl+Shift+F9")
        self.assertEqual(mods_fn, gh.MOD_CONTROL | gh.MOD_SHIFT | gh.MOD_NOREPEAT)
        self.assertEqual(vk_fn, 0x78)

        with self.assertRaises(ValueError):
            gh.parse_hotkey_spec("")
        with self.assertRaises(ValueError):
            gh.parse_hotkey_spec("Ctrl+Alt")
        with self.assertRaises(ValueError):
            gh.parse_hotkey_spec("Ctrl+A+B")

    def test_game_mode_switch_and_raid_planner_endpoints(self):
        boot = self.api.get_bootstrap()
        self.assertEqual(boot["game_mode"], "pvp")
        self.assertIn("pve", boot["game_modes_meta"])
        self.assertIn("seasonal", boot["game_modes_meta"])

        # Marcar progreso en PvP
        first_item = self.api.get_command_center_data()["kappa_items"][0]["name"]
        self.api.toggle_kappa_item(first_item)
        self.assertEqual(self.api.get_command_center_data()["kpis"]["kappa"]["done"], 1)

        # Cambiar a PvE debe iniciar limpio
        pve_res = self.api.set_game_mode("pve")
        self.assertTrue(pve_res["ok"])
        self.assertEqual(pve_res["game_mode"], "pve")
        self.assertEqual(pve_res["command_center"]["kpis"]["kappa"]["done"], 0)

        # Cambiar a Seasonal y volver a PvP restaura progreso PvP
        sea_res = self.api.set_game_mode("seasonal")
        self.assertEqual(sea_res["game_mode"], "seasonal")
        back_pvp = self.api.set_game_mode("pvp")
        self.assertEqual(back_pvp["game_mode"], "pvp")
        self.assertEqual(back_pvp["command_center"]["kpis"]["kappa"]["done"], 1)

        # Raid Planner state & save config
        rp = self.api.get_raid_planner_state()
        self.assertTrue(rp["ok"])
        self.assertIn("config", rp)
        saved = self.api.save_raid_planner_config({
            "faction": "USEC",
            "player_level": 18,
            "goals": [{"type": "trader", "trader": "Prapor", "level": 2}],
        })
        self.assertTrue(saved["ok"])
        self.assertEqual(saved["config"]["faction"], "USEC")
        self.assertEqual(saved["config"]["player_level"], 18)

        # Ruta óptima con spawn automático (-1) si hay tareas con coordenadas
        maps = self.api.get_route_maps_list()
        if maps:
            m_tasks = self.api.get_route_map_tasks(maps[0]["key"])
            geo_tasks = [t["name"] for t in m_tasks.get("tasks", []) if any(o.get("candidates_count", 0) > 0 for o in t.get("objectives", []))]
            if geo_tasks:
                route_res = self.api.compute_optimal_route(maps[0]["key"], geo_tasks[:2], -1)
                self.assertTrue(route_res["ok"])
                self.assertTrue(route_res["auto_spawn"])
                self.assertGreaterEqual(len(route_res["ordered_stops"]), 1)

    def test_lightkeeper_and_thumbnail_manifests(self):
        import core.lightkeeper_data as lk_mod

        with open(lk_mod.__file__, "r", encoding="utf-8") as fh:
            lk_src = fh.read().lower()
        self.assertNotIn("import tkinter", lk_src)
        self.assertNotIn("import customtkinter", lk_src)
        self.assertEqual(len(lk_mod.TO_THE_LIGHT_QUESTS), 9)

        lk = self.api.get_lightkeeper_data()
        self.assertEqual(lk["meta"]["title"], "Lightkeeper")
        self.assertEqual(len(lk["to_the_light"]), 9)
        self.assertFalse(lk["to_the_light"][0]["completed"])

        toggled = self.api.toggle_lightkeeper_step("ttl_01")
        self.assertTrue(toggled["ok"])
        self.assertTrue(toggled["completed"])
        self.assertTrue(self.api.get_lightkeeper_data()["to_the_light"][0]["completed"])

        # Aislamiento de Lightkeeper al cambiar de modo de juego
        self.api.set_game_mode("pve")
        self.assertFalse(self.api.get_lightkeeper_data()["to_the_light"][0]["completed"])
        self.api.set_game_mode("pvp")
        self.assertTrue(self.api.get_lightkeeper_data()["to_the_light"][0]["completed"])

        # Logros EFT sin Arena y con miniaturas reales
        achs = self.api.get_pmc_systems_data()["achievements"]
        self.assertGreaterEqual(len(achs), 140)
        self.assertTrue(all(a.get("category") != "Maestría & Combate" for a in achs))
        self.assertTrue(all(bool(a.get("icon_url")) for a in achs))

        # Terminal, miniaturas ligeras de mapas y redes sociales en bootstrap
        boot = self.api.get_bootstrap()
        self.assertIn("twitch", boot["socials"])
        self.assertIn("youtube", boot["socials"])
        self.assertEqual(boot["socials"]["discord"], "https://discord.gg/Zbc7n7PgKb")
        bosses_payload = self.api.get_bosses_data()
        self.assertIn("raid_clock", bosses_payload)
        self.assertIn("active_mode", bosses_payload)
        self.assertIn("spawn_matrix", bosses_payload["bosses"][0])
        maps_cat = self.api.get_maps_catalog()
        self.assertTrue(all("thumb_url" in m for m in maps_cat))
        term = self.api.get_terminal_data()
        self.assertIn("terminal_steps", term)
        self.assertEqual(len(term["meta"]["hero_stats"]), 3)
        self.assertEqual(len(term["toc_stages"]), 12)
        self.assertTrue(any(s.get("savior_only") for s in term["toc_stages"]))
        self.assertEqual(len(term["zubr_table"]), 3)
        self.assertEqual(len(term["keys"]), 4)
        self.assertEqual(len(term["walkthrough_stages"]), 12)
        self.assertEqual(len(term["ending_achievements"]), 4)
        s05 = next(s for s in term["walkthrough_stages"] if s["num"] == "05")
        self.assertTrue(any("Secure_container_Alpha-1" in sc["url"] for sc in s05["screenshots"]))
        s10 = next(s for s in term["walkthrough_stages"] if s["num"] == "10")
        self.assertEqual([m["url"].split("/")[-1] for m in s10["maps"]], [
            "Terminal_Pier_Building_Map_bb0165dd.jpg",
            "TheTicketTerminalReachingPierPathMap_8a8cd4db.jpg",
        ])
        self.assertEqual([sc["url"].split("/")[-1] for sc in s10["screenshots"]], [
            "TerminalPierDoorKeyRooom_a3c7c1f3.jpg",
            "Pier_door_key_Spawn_01991cb4.jpg",
            "Pier_door_key_door_818ff94a.jpg",
        ])
        s11 = next(s for s in term["walkthrough_stages"] if s["num"] == "11")
        self.assertEqual([sc["url"].split("/")[-1] for sc in s11["screenshots"]], [
            "Zubr_Boat_64004143.jpg",
        ])
        for ek in ("savior", "debtor", "survivor", "fallen"):
            self.assertIn(ek, term["endings"])
            self.assertTrue(any(bool(st.get("walkthrough_es") or st.get("text")) for st in term["endings"][ek]["steps"]))

        # Finales completados (toggle_story_ending + aislamiento PvP/PvE)
        end_tog = self.api.toggle_story_ending("savior")
        self.assertTrue(end_tog["ok"])
        self.assertIn("savior", end_tog["endings_done"])
        self.assertEqual(self.api.get_story_chapters_data()["endings_done"], ["savior"])
        self.api.set_game_mode("pve")
        self.assertEqual(self.api.get_story_chapters_data()["endings_done"], [])
        self.api.set_game_mode("pvp")
        self.assertEqual(self.api.get_story_chapters_data()["endings_done"], ["savior"])

        # Icebreaker (pure core + get_icebreaker_data PvP vs PvE)
        import core.icebreaker_data as ice_mod
        import core.terminal_data as term_mod
        for mod in (ice_mod, term_mod):
            with open(mod.__file__, "r", encoding="utf-8") as fh:
                src = fh.read().lower()
            self.assertNotIn("import tkinter", src)
            self.assertNotIn("import customtkinter", src)

        ice_pvp = self.api.get_icebreaker_data()
        self.assertEqual(len(ice_pvp["meta"]["hero_stats"]), 3)
        self.assertEqual(ice_pvp["meta"]["kit_reward_count"], 5)
        self.assertEqual(len(ice_pvp["achievements"]), 2)
        self.assertEqual(len(ice_pvp["party_scaling"]), 7)
        self.assertEqual(len(ice_pvp["keycards"]), 5)
        self.assertEqual(len(ice_pvp["engine_keycard_spawns"]), 3)
        self.assertTrue(any(bool(st.get("walkthrough_es")) for st in ice_pvp["walkthrough_steps"]))
        self.api.set_game_mode("pve")
        self.assertEqual(self.api.get_icebreaker_data()["meta"]["kit_reward_count"], 10)
        self.api.set_game_mode("pvp")

        # Lightkeeper prerequisites & references
        self.assertEqual(len(lk["prerequisites"]), 3)
        self.assertTrue(all(len(st.get("references", [])) >= 1 for st in lk["to_the_light"]))

        # get_quest_guide incluye claves route_map_url y quest_pins
        ds = self.api._ds()
        if ds._quests_by_id:
            first_qid = next(iter(ds._quests_by_id))
            qd = self.api.get_quest_guide(first_qid)
            self.assertTrue(qd["ok"])
            self.assertIn("route_map_url", qd)
            self.assertIn("quest_pins", qd)
            self.assertIsInstance(qd["quest_pins"], list)

    def test_download_and_launch_update_blocks_untrusted_hosts(self):
        res = self.api.download_and_launch_update(
            "https://evil.example.com/TTC_Setup.exe",
            "TTC_Setup.exe",
        )
        self.assertFalse(res["ok"])
        self.assertIn("no autorizada", res["error"].lower())

        res_http = self.api.download_and_launch_update(
            "http://github.com/Patoma89/TarkovScope/releases/download/v2/TTC_Setup.exe",
            "TTC_Setup.exe",
        )
        self.assertFalse(res_http["ok"])

    def test_always_on_top_property_tracks_toggle(self):
        self.assertFalse(self.api.always_on_top)
        t1 = self.api.toggle_always_on_top()
        self.assertTrue(t1["always_on_top"])
        self.assertTrue(self.api.always_on_top)
        t2 = self.api.toggle_always_on_top()
        self.assertFalse(t2["always_on_top"])
        self.assertFalse(self.api.always_on_top)

    def test_web_ui_accessibility_and_css_guardrails(self):
        import re

        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web_ui"))
        with open(os.path.join(root, "styles.css"), encoding="utf-8") as fh:
            css = fh.read()
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn(":focus-visible", css)
        self.assertIn("tabular-nums", css)

        with open(os.path.join(root, "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertEqual(len(re.findall(r'role="dialog"', html)), 5)
        self.assertEqual(len(re.findall(r'aria-modal="true"', html)), 5)
        self.assertIn('aria-live="polite"', html)

        for js_name in (
            "app.js",
            "views_combat.js",
            "views_economy.js",
            "views_expeditions.js",
            "views_incursion.js",
            "views_progression.js",
            "views_raid_planner.js",
        ):
            with open(os.path.join(root, js_name), encoding="utf-8") as fh:
                js = fh.read()
            missing_alt = [
                m.group(0) for m in re.finditer(r"<img\b[^>]*>", js) if "alt=" not in m.group(0)
            ]
            self.assertEqual(missing_alt, [], f"Imágenes sin alt en {js_name}: {missing_alt}")


if __name__ == "__main__":
    unittest.main()
