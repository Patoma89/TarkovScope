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
        self.assertEqual(len(boot["skins_meta"]), 6)
        for sm in boot["skins_meta"]:
            self.assertTrue(sm.get("icon"))
            self.assertTrue(sm["label"].startswith(sm["icon"]))

        cc = boot["command_center"]
        self.assertIn("kpis", cc)
        self.assertIn("next_quests", cc)
        self.assertIn("kappa_items", cc)
        self.assertIn("bosses_radar", cc)
        self.assertIn("hideout_ready_list", cc)
        self.assertIn("missing_quest_keys", cc)
        self.assertIn("campaign_progress", cc)
        self.assertIn("raid_clock", cc)
        self.assertEqual(len(cc["kappa_items"]), 49)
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

        skin_res = self.api.set_skin("kord_breach")
        self.assertTrue(skin_res["ok"])
        self.assertEqual(self.api.get_bootstrap()["skin_id"], "kord_breach")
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
        self.assertEqual(notes[0]["version"], "3.2.0")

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
        self.assertEqual(len(bosses["factions"]), 7)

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
        self.assertEqual(len(mod_cat["weapons"]), 113)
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

        # Logros EFT sin Arena y con miniaturas reales (>= 135/154 oficiales BSG)
        achs = self.api.get_pmc_systems_data()["achievements"]
        self.assertGreaterEqual(len(achs), 140)
        self.assertTrue(all(a.get("category") != "Maestría & Combate" for a in achs))
        self.assertTrue(all(bool(a.get("icon_url")) for a in achs))
        real_achs = [a for a in achs if "_default_" not in (a.get("icon_url") or "")]
        self.assertGreaterEqual(len(real_achs), 135)
        by_name = {a["name"]: a["icon_url"] for a in achs}
        if "Savior" in by_name and "Savior (PVE ZONE)" in by_name:
            self.assertNotEqual(by_name["Savior"], by_name["Savior (PVE ZONE)"])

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

        # Lightkeeper prerequisites & references (sin capturas de tienda en pasos de Hideout/Comerciantes)
        self.assertEqual(len(lk["prerequisites"]), 3)
        raid_steps = {"ttl_01", "ttl_02", "ttl_03", "ttl_06", "ttl_08", "ttl_09"}
        trader_steps = {"ttl_04", "ttl_05", "ttl_07"}
        for st in lk["to_the_light"]:
            refs = st.get("references", [])
            if st["id"] in raid_steps:
                self.assertGreaterEqual(len(refs), 1, st["id"])
            elif st["id"] in trader_steps:
                self.assertEqual(len(refs), 0, st["id"])
            for rf in refs:
                self.assertNotIn("/cache/trader_stocks/", rf.get("url", ""))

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
            "ui_kit.js",
            "charts.js",
            "raid_hud.js",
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

    def test_frameless_window_actions_and_compact_hud_api(self):
        calls = []

        def fake_win_action(action, payload):
            calls.append((action, dict(payload)))
            if action == "toggle_maximize":
                return {"maximized": len([c for c in calls if c[0] == "toggle_maximize"]) % 2 == 1}
            return {"ok": True}

        api = TTCWebAPI(
            datastore=self.ds,
            db_path=self.db_path,
            on_window_action=fake_win_action,
            frameless=True,
        )
        boot = api.get_bootstrap()
        self.assertTrue(boot["frameless"])
        self.assertFalse(boot["maximized"])
        self.assertFalse(boot["compact_hud"])

        self.assertTrue(api.window_minimize()["ok"])
        self.assertTrue(api.window_toggle_maximize()["maximized"])
        self.assertFalse(api.window_toggle_maximize()["maximized"])
        self.assertTrue(api.set_compact_hud(True)["compact_hud"])
        self.assertFalse(api.set_compact_hud(False)["compact_hud"])
        self.assertTrue(api.window_close()["ok"])

        self.assertEqual(
            [c[0] for c in calls],
            ["minimize", "toggle_maximize", "toggle_maximize", "set_compact_hud", "set_compact_hud", "close"],
        )

        # Sin callback no debe lanzar excepciones
        self.assertTrue(self.api.window_minimize()["ok"])
        self.assertTrue(self.api.window_toggle_maximize()["maximized"])
        self.assertTrue(self.api.set_compact_hud(True)["compact_hud"])
        self.assertTrue(self.api.window_close()["ok"])

    def test_raid_hud_data_structure(self):
        hud = self.api.get_raid_hud_data("customs")
        for key in (
            "active_map",
            "active_map_name",
            "maps",
            "quests",
            "extractions",
            "preraid_checklist",
            "raid_clock",
            "game_mode",
            "pmc_level",
        ):
            self.assertIn(key, hud)
        self.assertIsInstance(hud["maps"], list)
        self.assertGreater(len(hud["maps"]), 0)
        self.assertEqual(hud["active_map"], "customs")
        self.assertIsInstance(hud["extractions"], list)
        self.assertGreater(len(hud["extractions"]), 0)
        self.assertGreater(len(hud["preraid_checklist"]), 0)
        for it in hud["preraid_checklist"]:
            self.assertTrue(bool(it.get("label_es")))
            self.assertTrue(bool(it.get("label_en")))

    def test_offline_fonts_and_v31_assets_integrity(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web_ui"))
        fonts_dir = os.path.join(root, "fonts")
        self.assertTrue(os.path.isdir(fonts_dir))
        woff_files = sorted(f for f in os.listdir(fonts_dir) if f.endswith(".woff2"))
        self.assertGreaterEqual(len(woff_files), 10)
        for fname in woff_files:
            fpath = os.path.join(fonts_dir, fname)
            with open(fpath, "rb") as fh:
                data = fh.read()
            self.assertEqual(data[:4], b"wOF2", f"Cabecera wOF2 inválida en {fname}")
            self.assertGreater(len(data), 3000, f"Fuente truncada: {fname}")

        # Validar que todas las variables CSS var(--ti-*) referenciadas en JS/HTML/CSS existan
        import re as _re

        defined_vars = set()
        for css_name in ("styles.css", "styles_modern.css"):
            with open(os.path.join(root, css_name), encoding="utf-8") as fh:
                defined_vars.update(_re.findall(r"(--ti-[a-zA-Z0-9_-]+)\s*:", fh.read()))
        used_vars = set()
        for fname in os.listdir(root):
            if fname.endswith((".js", ".css", ".html")):
                with open(os.path.join(root, fname), encoding="utf-8") as fh:
                    used_vars.update(_re.findall(r"var\((--ti-[a-zA-Z0-9_-]+)", fh.read()))
        self.assertEqual(sorted(used_vars - defined_vars), [], "Variables CSS --ti-* indefinidas")

        with open(os.path.join(root, "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        for ref in ("/styles_modern.css", "/ui_kit.js", "/charts.js", "/raid_hud.js"):
            self.assertIn(ref, html)
        self.assertNotIn("fonts.googleapis.com", html)

        with open(os.path.join(root, "styles_modern.css"), encoding="utf-8") as fh:
            modern_css = fh.read()
        self.assertNotIn("fonts.googleapis.com", modern_css)
        self.assertNotIn("http://", modern_css)
        self.assertNotIn("https://", modern_css)

    def test_patch_14_untar_end_of_the_line_weapons_and_ammo(self):
        import sqlite3
        from core.config import resolve_cache_read_path
        from core.database import seed_wiki_quests

        # Season 2 UNTAR Control (Patch 1.4.0.1)
        sp = self.api.get_season_pass_docs_data()
        self.assertIn("season_2", sp)
        s2 = sp["season_2"]
        self.assertEqual(s2["patch_version"], "1.4.0.1")
        self.assertEqual(s2["squad_limit"], 4)
        self.assertEqual(len(s2["global_modifiers"]), 6)
        self.assertEqual(len(s2["seasonal_quests"]), 14)
        self.assertIn("ExfilTrack", s2["gps_navigator"]["name"])

        # End of the Line + Guiding Hand (5 steps) + Bunker Quests (5) + Tunnel Map spawns + Povodyr
        eotl = self.api.get_end_of_the_line_data()
        self.assertEqual(eotl["meta"]["title"], "End of the Line")
        self.assertEqual(len(eotl["questline"]), 5)
        self.assertEqual(len(eotl["bunker_quests"]), 5)
        self.assertGreaterEqual(len(eotl["tunnel_map_spawns"]), 5)
        self.assertEqual(len(eotl["extracts"]), 3)
        self.assertIsNotNone(eotl["boss"])
        self.assertEqual(eotl["boss"]["id"], "povodyr")
        self.assertEqual(eotl["boss"]["total_hp"], 990)

        # Imagen y miniatura offline de End of the Line
        map_png = resolve_cache_read_path("maps", "endoftheline.png", min_bytes=5000)
        map_thumb = resolve_cache_read_path("maps/thumbs", "endoftheline.webp", min_bytes=2000)
        self.assertIsNotNone(map_png)
        self.assertIsNotNone(map_thumb)

        # Sembrar 486 quests en BD temporal (y verificar que preserva user_quest_progress)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO user_quest_progress (quest_id, is_completed) VALUES (1608, 1);")
            conn.commit()
        seeded = seed_wiki_quests(self.db_path)
        self.assertEqual(seeded, 486)
        self.ds.refresh()
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT is_completed FROM user_quest_progress WHERE quest_id = 1608;").fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], 1)

        # Catálogo ampliado de 486 quests y filtro por End of the Line
        all_q = self.api.get_quests_data("TODOS", "TODOS", "ALL", "", False)
        self.assertEqual(all_q["total"], 486)
        titles = {q["title"] for q in all_q["items"]}
        for expected in (
            "The Guiding Hand - Price of Scientific Discovery",
            "Junction Station",
            "Risk Management",
            "Strategic Reserve - Reconnaissance",
            "Suspicious Med History",
            "Full Disclosure",
            "Reshaping the Market",
        ):
            self.assertIn(expected, titles)
        eotl_q = self.api.get_quests_data("TODOS", "End of the Line", "ALL", "", False)
        self.assertGreaterEqual(eotl_q["count"], 6)

        # Armas 1.4.0.0 en arsenal y builder
        arsenal = self.api.get_weapons_arsenal()
        all_ids = {w["id"] for w in arsenal["all_weapons"]}
        for wid in ("famas_g2", "hk_g3_sef", "hk_417a2"):
            self.assertIn(wid, all_ids)
        mod_ids = {w["id"] for w in self.api.get_modding_catalog()["weapons"]}
        for wid in ("famas_g2", "hk_g3_sef", "hk_417a2"):
            self.assertIn(wid, mod_ids)

        # Munición 5.7x28mm SS201 FMJ & SB193 rebalanceada
        from core.ammo_complete_data import COMPLETE_AMMO_DATA

        by_id = {a["id"]: a for a in COMPLETE_AMMO_DATA}
        self.assertIn("57x28_ss201", by_id)
        self.assertEqual(by_id["57x28_ss201"]["damage"], 55)
        self.assertEqual(by_id["57x28_ss201"]["penetrationPower"], 30.0)
        self.assertEqual(by_id["57x28_sb193"]["damage"], 54)
        self.assertEqual(by_id["57x28_sb193"]["penetrationPower"], 35.0)

    def test_battle_pass_tracker_and_untar_skin(self):
        import core.battle_pass_data as bp_mod

        with open(bp_mod.__file__, "r", encoding="utf-8") as fh:
            src = fh.read().lower()
        self.assertNotIn("import tkinter", src)
        self.assertNotIn("import customtkinter", src)
        self.assertNotIn("import webview", src)

        # Skin temática UNTAR
        sk = self.api.set_skin("untar_peacekeeper")
        self.assertTrue(sk["ok"])
        self.assertEqual(self.api.get_bootstrap()["skin_id"], "untar_peacekeeper")

        # Season 2 (50 premios, 11 páginas, 499 docs, límites 25/10/10, End of the Line recomendado)
        s2 = self.api.get_battle_pass_tracker_data("s2")
        self.assertTrue(s2["ok"])
        self.assertEqual(s2["summary"]["rewards_total"], 50)
        self.assertEqual(s2["summary"]["total_docs"], 499)
        self.assertEqual(len(s2["pages"]), 11)
        self.assertEqual(s2["daily_limits"]["seasonal"]["limit"], 25)
        self.assertEqual(s2["daily_limits"]["pvp"]["limit"], 10)
        self.assertEqual(s2["daily_limits"]["pve"]["limit"], 10)
        self.assertIn("End of the Line", {m["map"] for m in s2["recommended_maps"]})

        # Season 1 (53 premios, 12 páginas, 501 docs, límites 40/25/15)
        s1 = self.api.get_battle_pass_tracker_data("s1")
        self.assertEqual(s1["summary"]["rewards_total"], 53)
        self.assertEqual(s1["summary"]["total_docs"], 501)
        self.assertEqual(len(s1["pages"]), 12)
        self.assertEqual(s1["daily_limits"]["seasonal"]["limit"], 40)

        # Toggles y desbloqueo de página 2 al completar página 1
        t1 = self.api.toggle_battle_pass_reward("s2", 1)
        self.assertEqual(t1["summary"]["claimed_count"], 1)
        self.assertFalse(t1["pages"][1]["unlocked"])
        p1 = self.api.set_battle_pass_page_claimed("s2", 1, True)
        self.assertTrue(p1["pages"][0]["complete"])
        self.assertTrue(p1["pages"][1]["unlocked"])

        # Conteo de docs con auto-incremento diario e intercambios 5→1
        d1 = self.api.set_battle_pass_doc_count("s2", "financial_docs", 7, True)
        self.assertEqual(d1["summary"]["exchange_5_to_1_available"], 1)
        self.assertEqual(d1["daily"]["found"], 7)
        d0 = self.api.set_battle_pass_daily_count("s2", 0)
        self.assertEqual(d0["daily"]["found"], 0)

        # Verificar que el 100% de las 103 recompensas tienen render oficial .webp en disco
        from core.config import resolve_cache_read_path
        official_cards = 0
        for payload in (s2, s1):
            for rw in payload["rewards"]:
                url = rw.get("icon_url", "")
                self.assertTrue(url.startswith("/cache/battlepass/"), f"Missing icon_url: {rw}")
                self.assertTrue(url.endswith(".webp"), f"Expected official .webp card: {url}")
                self.assertTrue(rw.get("is_official_render"), f"Not marked official: {rw}")
                official_cards += 1
                fname = url.split("/")[-1]
                self.assertIsNotNone(resolve_cache_read_path("battlepass", fname, min_bytes=500), f"Missing asset file: {fname}")
        self.assertEqual(official_cards, 103)

        # Track, Ignore (reduce docs_remaining_needed) y Requisitos personalizados por tarjeta
        rem_before = self.api.get_battle_pass_tracker_data("s2")["summary"]["docs_remaining_needed"]
        tr = self.api.toggle_battle_pass_tracked("s2", 2)
        self.assertEqual(tr["summary"]["tracked_count"], 1)
        self.assertTrue(tr["rewards"][1]["tracked"])
        ig = self.api.toggle_battle_pass_ignored("s2", 6)
        self.assertEqual(ig["summary"]["ignored_count"], 1)
        self.assertTrue(ig["rewards"][5]["ignored"])
        self.assertLess(ig["summary"]["docs_remaining_needed"], rem_before)
        rq_add = self.api.set_battle_pass_reward_req("s2", 1, "financial_docs", 3)
        self.assertEqual(rq_add["rewards"][0]["requirements"][0]["doc_id"], "financial_docs")
        self.assertEqual(rq_add["rewards"][0]["requirements"][0]["count"], 3)
        rq_del = self.api.set_battle_pass_reward_req("s2", 1, "financial_docs", 0)
        self.assertEqual(rq_del["rewards"][0]["requirements"], [])

    def test_css_layout_overflow_guardrails(self):
        root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        with open(os.path.join(root, "web_ui", "styles.css"), "r", encoding="utf-8") as f:
            base_css = f.read()
        with open(os.path.join(root, "web_ui", "styles_modern.css"), "r", encoding="utf-8") as f:
            mod_css = f.read()
        # Sidebar footer social row uses 3-column grid with overflow containment
        self.assertIn("grid-template-columns: repeat(3, minmax(0, 1fr));", base_css)
        self.assertIn(".sidebar-footer-card", base_css)
        self.assertIn("overflow: hidden; min-width: 0;", base_css)
        # Collapsed sidebar hides patch-notes button
        self.assertIn(".app-shell.sidebar-collapsed .sidebar-patch-btn", mod_css)
        # Segmented tabs wrap and selects clamp max-width
        self.assertIn(".ti-seg-tabs { display: inline-flex; flex-wrap: wrap; max-width: 100%;", base_css)
        self.assertIn("max-width: 100%; min-width: 0;", base_css)
        # Modals sit above slide-over drawer (950 > 920)
        import re as _re
        m_modal = _re.search(r"\.modal-backdrop\s*\{[^}]*z-index:\s*(\d+)", base_css)
        m_drawer = _re.search(r"\.ttc-drawer-backdrop\s*\{[^}]*z-index:\s*(\d+)", mod_css)
        self.assertIsNotNone(m_modal)
        self.assertIsNotNone(m_drawer)
        self.assertGreater(int(m_modal.group(1)), int(m_drawer.group(1)))


if __name__ == "__main__":
    unittest.main()
