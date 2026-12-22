"""
TarkovScope - Pruebas de regresión y calidad para el Weapon Builder (Modding Studio Pro).
Valida compatibilidad estricta por plataforma/calibre/montura, resolución de íconos al 100%,
auto-optimizador realista, sanitización de importaciones y compositor visual responsivo.
"""
import os
import re
import unittest

from core.image_cache import WEAPONS_DIR
from core.weapon_modding_data import (
    ATTACHMENTS_CATALOG,
    DOVETAIL_WEAPONS,
    MODDABLE_WEAPONS,
    MOD_SLOTS,
    get_attachment_image_key,
    get_available_attachments_for_slot,
)
from core.weapon_modding_engine import (
    auto_optimize_build,
    calculate_build_stats,
    compare_part_against_equipped,
    export_build_to_base64,
    import_build_from_base64,
    import_build_from_json,
)
from core.weapon_visual_compositor import (
    get_slot_hitboxes,
    render_weapon_workbench_composite,
)


class TestWeaponBuilderIntegrity(unittest.TestCase):
    def test_all_default_and_preset_parts_exist(self):
        for wid, weapon in MODDABLE_WEAPONS.items():
            for slot_key, part_id in (weapon.get("default_slots") or {}).items():
                self.assertIn(
                    part_id,
                    ATTACHMENTS_CATALOG,
                    f"{wid}.default_slots[{slot_key}] apunta a pieza inexistente: {part_id}",
                )
            for p_name, p_slots in (weapon.get("presets") or {}).items():
                for slot_key, part_id in p_slots.items():
                    self.assertIn(
                        part_id,
                        ATTACHMENTS_CATALOG,
                        f"{wid}.presets[{p_name}][{slot_key}] apunta a pieza inexistente: {part_id}",
                    )

    def test_all_weapons_have_parts_in_supported_slots(self):
        for wid, weapon in MODDABLE_WEAPONS.items():
            supported = weapon.get("supported_slots") or [s[0] for s in MOD_SLOTS]
            for slot_key in supported:
                avail = [p for p in get_available_attachments_for_slot(slot_key, wid) if p["id"] != "none"]
                self.assertGreater(
                    len(avail),
                    0,
                    f"{wid}.{slot_key} no tiene ninguna pieza compatible",
                )

    def test_all_attachments_resolve_to_existing_png(self):
        missing = []
        for pid in ATTACHMENTS_CATALOG:
            if pid == "none":
                continue
            icon_key = get_attachment_image_key(pid)
            if not os.path.exists(os.path.join(WEAPONS_DIR, f"{icon_key}.png")):
                missing.append((pid, icon_key))
        self.assertEqual(missing, [], f"Accesorios sin PNG en cache/weapons/: {missing[:10]}")


class TestWeaponCompatibilityRegression(unittest.TestCase):
    def _names(self, weapon_id: str, slot_key: str):
        return [
            p["name"].lower()
            for p in get_available_attachments_for_slot(slot_key, weapon_id)
            if p["id"] != "none"
        ]

    def test_ak74n_rejects_sako_and_wrong_calibers(self):
        for n in self._names("ak74n", "barrel"):
            for bad in ("sako", "7.62x54", ".338", "5.56", "12ga"):
                self.assertNotIn(bad, n, f"Fuga en ak74n.barrel: {n}")
        for n in self._names("ak74n", "muzzle"):
            for bad in ("7.62x54", ".338", "5.56", "12ga", "glock"):
                self.assertNotIn(bad, n, f"Fuga en ak74n.muzzle: {n}")
        for n in self._names("ak74n", "magazine"):
            for bad in ("5.56", "7.62x39", "7.62x51", "9x19"):
                self.assertNotIn(bad, n, f"Fuga en ak74n.magazine: {n}")

    def test_m4a1_rejects_mdr_aug_and_hk416_barrels(self):
        for n in self._names("m4a1", "barrel"):
            for bad in ("mdr", "aug", "scar", "g36", "hk 416"):
                self.assertNotIn(bad, n, f"Fuga en m4a1.barrel: {n}")
        for n in self._names("m4a1", "magazine"):
            for bad in ("aug", "g36", "ak-", "7.62x51"):
                self.assertNotIn(bad, n, f"Fuga en m4a1.magazine: {n}")

    def test_spear_and_dvl10_reject_m700_mosin_and_hk417(self):
        for wid in ("spear", "dvl10"):
            for n in self._names(wid, "barrel"):
                for bad in ("m700", "mosin", "sako"):
                    self.assertNotIn(bad, n, f"Fuga en {wid}.barrel: {n}")
            for n in self._names(wid, "muzzle"):
                for bad in ("mosin", "7.62x54"):
                    self.assertNotIn(bad, n, f"Fuga en {wid}.muzzle: {n}")
            for n in self._names(wid, "magazine"):
                for bad in ("hk417", "g28", "m700"):
                    self.assertNotIn(bad, n, f"Fuga en {wid}.magazine: {n}")

    def test_mp133_rejects_other_shotgun_platforms(self):
        for n in self._names("mp133", "barrel"):
            for bad in ("mp-43", "saiga-12", "aa-12", "m870"):
                self.assertNotIn(bad, n, f"Fuga en mp133.barrel: {n}")
        for n in self._names("mp133", "handguard"):
            for bad in ("saiga-12", "sok-12", "m870"):
                self.assertNotIn(bad, n, f"Fuga en mp133.handguard: {n}")
        for n in self._names("mp133", "pistol_grip"):
            for bad in ("m870", "saiga"):
                self.assertNotIn(bad, n, f"Fuga en mp133.pistol_grip: {n}")
        for n in self._names("mp133", "magazine"):
            for bad in ("sok-12", "saiga-12", "aa-12"):
                self.assertNotIn(bad, n, f"Fuga en mp133.magazine: {n}")

    def test_p90_rejects_glock_and_9x19_muzzles(self):
        for n in self._names("p90", "muzzle"):
            for bad in ("glock", "9x19", ".45", "mp5"):
                self.assertNotIn(bad, n, f"Fuga en p90.muzzle: {n}")

    def test_dovetail_optics_restricted_to_dovetail_weapons(self):
        wiki_dovetail = re.compile(r"\b(?:nspu|pso-?1|1p78|1p69|1p59|ekp-8-02|tyulpan|usp-1)\b", re.I)
        for wid in ("m4a1", "p90", "spear", "mp133", "dvl10"):
            self.assertNotIn(wid, DOVETAIL_WEAPONS)
            for n in self._names(wid, "optic"):
                self.assertIsNone(wiki_dovetail.search(n), f"Óptica dovetail filtrada en {wid}: {n}")
        for wid in ("ak74n", "vss"):
            self.assertIn(wid, DOVETAIL_WEAPONS)
            self.assertTrue(
                any(wiki_dovetail.search(n) for n in self._names(wid, "optic")),
                f"{wid} debería permitir ópticas dovetail",
            )


class TestWeaponEngineAndOptimizer(unittest.TestCase):
    def test_auto_optimize_profiles_produce_valid_builds(self):
        cap_re = re.compile(r"(\d+)\s*(?:-?\s*round|\brd\b|cartuchos)", re.I)
        for wid in ("m4a1", "ak74n", "spear", "p90", "mp133", "dvl10", "glock17"):
            weapon = MODDABLE_WEAPONS[wid]
            supported = set(weapon["supported_slots"])
            for goal in ("meta_recoil", "max_ergo", "balanced", "budget"):
                slots = auto_optimize_build(wid, goal=goal, max_ll=4)
                self.assertEqual(set(slots.keys()), supported)
                for sk, pid in slots.items():
                    valid_ids = {p["id"] for p in get_available_attachments_for_slot(sk, wid)}
                    self.assertIn(pid, valid_ids, f"{wid}.{sk} eligió pieza incompatible {pid} en {goal}")
                optic_name = ATTACHMENTS_CATALOG.get(slots.get("optic", "none"), {}).get("name", "").lower()
                if wid not in DOVETAIL_WEAPONS:
                    self.assertNotIn("nspu", optic_name, f"{wid} ({goal}) equipó NSPU-M")
                if wid in ("m4a1", "ak74n") and goal == "meta_recoil":
                    mag_name = ATTACHMENTS_CATALOG.get(slots.get("magazine", "none"), {}).get("name", "")
                    m = cap_re.search(mag_name)
                    if m:
                        self.assertGreaterEqual(int(m.group(1)), 20, f"{wid} eligió cargador muy chico: {mag_name}")

    def test_compare_part_with_precomputed_base_stats(self):
        slots = dict(MODDABLE_WEAPONS["m4a1"]["default_slots"])
        base = calculate_build_stats("m4a1", slots)
        self.assertIn("effective_recoil_reduction_pct", base)
        d1 = compare_part_against_equipped("m4a1", slots, "foregrip", "fg_zenit_rk2")
        d2 = compare_part_against_equipped("m4a1", slots, "foregrip", "fg_zenit_rk2", base_stats=base)
        self.assertEqual(d1, d2)

    def test_import_sanitizes_invalid_slots_and_parts(self):
        import base64
        import json

        # Base64 con slot y pieza inválidos
        payload = {"w": "p90", "n": "BadImport", "s": {"optic": "optic_aimpoint_t1", "bogus_slot": "x", "muzzle": "does_not_exist"}}
        encoded = "TTCBUILD:" + base64.b64encode(json.dumps(payload).encode("utf-8")).decode("utf-8")
        parsed = import_build_from_base64(encoded)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["slots"], {"optic": "optic_aimpoint_t1"})

        # Round-trip válido
        b64_ok = export_build_to_base64("m4a1", MODDABLE_WEAPONS["m4a1"]["default_slots"], "RoundTrip")
        self.assertEqual(import_build_from_base64(b64_ok)["weapon_id"], "m4a1")

        # JSON con slots inválidos
        bad_json = json.dumps({
            "weapon_id": "p90",
            "name": "JsonTest",
            "items": [
                {"slotId": "mod_optic", "_tpl": "optic_pk06"},
                {"slotId": "mod_handguard", "_tpl": "hg_m4_mk16"},
                {"slotId": "mod_muzzle", "_tpl": "invalid_part"},
            ],
        })
        parsed_j = import_build_from_json(bad_json)
        self.assertIsNotNone(parsed_j)
        self.assertEqual(parsed_j["slots"], {"optic": "optic_pk06"})


class TestWeaponVisualCompositorBounds(unittest.TestCase):
    def test_hitboxes_within_canvas_and_composite_renders(self):
        for size in ((720, 230), (880, 250), (1040, 320)):
            w, h = size
            boxes = get_slot_hitboxes("m4a1", size)
            self.assertEqual(len(boxes), 9)
            for hb in boxes:
                self.assertGreaterEqual(hb["bx"], 0)
                self.assertGreaterEqual(hb["by"], 0)
                self.assertLessEqual(hb["bx"] + hb["bw"], w)
                self.assertLessEqual(hb["by"] + hb["bh"], h)
            img = render_weapon_workbench_composite(
                "m4a1",
                MODDABLE_WEAPONS["m4a1"]["default_slots"],
                target_size=size,
                active_slot="optic",
            )
            self.assertEqual(img.size, size)


if __name__ == "__main__":
    unittest.main()
