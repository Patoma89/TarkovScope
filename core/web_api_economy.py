"""
TarkovScope - Mixin API WebView2: Economía, Refugio, Contenedores, Medicina & PMC
Expone Hideout Correlativo (68 niveles), Ítems FiR, Crafteos, Barters, Cultist Circle,
Contenedores/Rigs, Medicina/45 Provisiones/14 Efectos de Salud, PMC Systems (35 Skills,
Scav Karma, BTR/Transits, Prestige 1-6, 32 Logros, 24 Prendas), Lore y Perfil JSON.
Módulo de lógica pura (sin Tkinter ni pywebview).
"""
import json
import os
import re
from typing import Any, Dict, List

from core.config import CACHE_DIR, READONLY_CACHE_DIR, resolve_cache_read_path
from core.weapons_data import KAPPA_COLLECTOR_ITEMS

from core.barters_data import (
    BARTERS_CATALOG,
    CULTIST_CIRCLE_INFO,
    CULTIST_REPEATABLE_SACRIFICES,
    CULTIST_UNIQUE_SACRIFICES,
)
from core.containers_data import SICC_VS_DOCS_COMPARISON, get_all_storage_items
from core.hideout_crafts_data import HIDEOUT_CRAFTS_DATA, HIDEOUT_STATION_ICONS
from core.lore_data import LORE_UNIVERSE_SECTIONS
from core.medical_data import MEDICAL_CATALOG, MEDICAL_CATEGORIES, SYMPTOM_FILTERS
from core.pmc_prestige_achievements_data import (
    ACHIEVEMENTS_CATALOG,
    ARENA_REF_SYNC_GUIDE,
    PRESTIGE_LEVELS_DATA,
    PRESTIGE_RESET_MATRIX,
    TACTICAL_CLOTHING_CATALOG,
)
from core.pmc_systems_data import (
    BTR_SERVICE_DATA,
    PMC_SKILLS_CATALOG,
    SCAV_KARMA_ACTIONS,
    SCAV_KARMA_BRACKETS,
    SKILL_LEVELING_MECHANICS,
    TRANSITS_CATALOG,
)
from core.provisions_health_data import HEALTH_EFFECTS_CATALOG, PROVISIONS_CATALOG
from core.battle_pass_data import (
    BATTLE_PASS_SEASONS,
    compute_battle_pass_summary,
    normalize_season_id,
)
from core.season_pass_docs_data import (
    SEASON_2_UNTAR_DATA,
    SEASON_PASS_DOC_TYPES,
    SEASON_PASS_MAP_SUMMARY,
    SEASON_PASS_META,
)
from core.user_data import (
    get_prestige_level,
    get_unlocked_achievement_ids,
    get_user_preference,
    set_prestige_level,
    set_user_preference,
    toggle_achievement_unlocked,
)


class WebAPIEconomyMixin:
    """Endpoints de Hideout, FiR, Barters, Contenedores, Medicina, PMC y Lore."""

    @staticmethod
    def _norm_key(text: str) -> str:
        return re.sub(r"[^a-z0-9]", "", str(text or "").lower())

    @classmethod
    def _build_item_icon_lookup(cls) -> Dict[str, str]:
        lookup: Dict[str, str] = {}
        for it in KAPPA_COLLECTOR_ITEMS:
            nk = cls._norm_key(it.get("name", ""))
            img_k = str(it.get("icon_key") or it.get("image_key") or "").lower()
            if nk and img_k:
                lookup[nk] = f"/cache/gear/{img_k}.png"
        for b in BARTERS_CATALOG:
            ck = str(b.get("cache_key", "")).lower()
            nk = cls._norm_key(re.sub(r"\s*\([^)]*\)$", "", str(b.get("reward", ""))))
            if nk and ck and nk not in lookup:
                lookup[nk] = f"/cache/gear/{ck}.png"
        for c in HIDEOUT_CRAFTS_DATA:
            ik = str(c.get("icon_key", "")).lower()
            nk = cls._norm_key(re.sub(r"\s*\([^)]*\)$", "", str(c.get("output", ""))))
            if nk and ik and nk not in lookup:
                lookup[nk] = f"/cache/gear/{ik}.png"
        for base_dir in (CACHE_DIR, READONLY_CACHE_DIR):
            gdir = os.path.join(base_dir, "gear")
            if not os.path.isdir(gdir):
                continue
            for fn in os.listdir(gdir):
                if not fn.endswith(".png"):
                    continue
                stem = re.sub(r"^(rew|kappa|craft|prov|case|sec)_", "", fn[:-4])
                nk = cls._norm_key(stem)
                if nk and nk not in lookup:
                    lookup[nk] = f"/cache/gear/{fn}"
        return lookup

    # --- HIDEOUT, FIR, CRAFTEOS, BARTERS & CULTIST ---

    def get_hideout_and_flea_data(self) -> Dict[str, Any]:
        ds = self._ds()
        icon_lookup = self._build_item_icon_lookup()
        modules = []
        for mod in ds.get_hideout_modules(progression_mode="ALL"):
            m = dict(mod)
            m["is_unlocked"] = ds.is_hideout_module_unlocked(mod)
            st_info = HIDEOUT_STATION_ICONS.get(mod.get("station", ""), {})
            ik = st_info.get("icon_key", "")
            m["icon_url"] = f"/cache/gear/{ik}.png" if ik else ""
            modules.append(m)

        items_man: Dict[str, str] = {}
        imp = resolve_cache_read_path("items", "manifest.json", min_bytes=2)
        if imp and os.path.isfile(imp):
            try:
                with open(imp, "r", encoding="utf-8") as fh:
                    raw = json.load(fh)
                if isinstance(raw, dict):
                    items_man = raw
            except Exception:
                items_man = {}

        def _is_valid_fir_item(name: str) -> bool:
            low = (name or "").strip().lower()
            if len(low) < 2:
                return False
            bad_prefixes = (
                "a way ", "and mark ", "and hand over ", "any 3", "any 5",
                "any evidence", "any info", "any item", "any russian", "any pmc",
                "any boss", "survive ", "eliminate ", "locate ",
            )
            if low.startswith(bad_prefixes):
                return False
            if len(low) > 58 and any(sep in low for sep in (" inside ", " about ", " with an ")):
                return False
            return True

        fir_agg: Dict[str, Dict[str, Any]] = {}
        for row in ds._fir_items:
            name = row.get("item_name", "")
            if not _is_valid_fir_item(name):
                continue
            nk = self._norm_key(name)
            fn = items_man.get(nk)
            icon_url = f"/cache/items/{fn}" if fn else icon_lookup.get(nk, "")
            if not icon_url and nk:
                for k, u in icon_lookup.items():
                    if len(k) >= 5 and (k in nk or nk in k):
                        icon_url = u
                        break
            if not icon_url:
                icon_url = "/cache/items/_default_item.webp"
            entry = fir_agg.setdefault(name, {
                "item_name": name,
                "total_required": 0,
                "collected": ds.get_stash_count(name),
                "icon_url": icon_url,
                "quests": [],
            })
            qty = int(row.get("count_required", 1) or 1)
            entry["total_required"] += qty
            entry["quests"].append(f"{qty}x {row.get('quest_title', '')} ({row.get('trader_name', '')})")

        crafts = []
        for c in HIDEOUT_CRAFTS_DATA:
            cc = dict(c)
            ik = c.get("icon_key", "")
            cc["icon_url"] = f"/cache/gear/{ik}.png" if ik else ""
            crafts.append(cc)

        barters = []
        for b in BARTERS_CATALOG:
            bc = dict(b)
            ck = b.get("cache_key", "")
            bc["icon_url"] = f"/cache/gear/{ck}.png" if ck else ""
            barters.append(bc)

        return {
            "hideout": modules,
            "fir_items": sorted(fir_agg.values(), key=lambda x: x["item_name"].lower()),
            "kappa_items": self.get_command_center_data().get("kappa_items", []),
            "crafts": crafts,
            "barters": barters,
            "cultist": {
                "info": CULTIST_CIRCLE_INFO,
                "unique": CULTIST_UNIQUE_SACRIFICES,
                "repeatable": CULTIST_REPEATABLE_SACRIFICES,
            },
        }

    def toggle_hideout_module(self, module_key: str) -> Dict[str, Any]:
        ds = self._ds()
        new_state = ds.toggle_hideout_module(str(module_key))
        return {
            "ok": True,
            "module_key": str(module_key),
            "is_completed": bool(new_state),
            "command_center": self.get_command_center_data(),
        }

    def set_fir_stash_count(self, item_name: str, count: int) -> Dict[str, Any]:
        ds = self._ds()
        val = ds.set_stash_count(str(item_name), int(count))
        return {"ok": True, "item_name": str(item_name), "count": val}

    # --- CONTENEDORES, RIGS & MOCHILAS ---

    def get_containers_data(self) -> Dict[str, Any]:
        items = []
        for it in get_all_storage_items():
            copy = dict(it)
            ck = it.get("cache_key", "")
            copy["icon_url"] = f"/cache/gear/{ck}.png" if ck else ""
            items.append(copy)
        return {
            "items": items,
            "sicc_vs_docs": SICC_VS_DOCS_COMPARISON,
        }

    # --- MEDICINA, PROVISIONES & EFECTOS DE SALUD ---

    def get_medical_and_provisions_data(self) -> Dict[str, Any]:
        meds = []
        for m in MEDICAL_CATALOG:
            copy = dict(m)
            copy["icon_url"] = f"/cache/medical/{m['id']}.png"
            meds.append(copy)

        provs = []
        for p in PROVISIONS_CATALOG:
            copy = dict(p)
            ik = p.get("icon_key", p["id"])
            copy["icon_url"] = f"/cache/gear/{ik}.png"
            provs.append(copy)

        return {
            "categories": MEDICAL_CATEGORIES,
            "symptoms": SYMPTOM_FILTERS,
            "medical": meds,
            "provisions": provs,
            "health_effects": HEALTH_EFFECTS_CATALOG,
        }

    # --- PMC SYSTEMS (SKILLS, KARMA, BTR, PRESTIGE, LOGROS, ROPA) & LORE ---

    def get_pmc_systems_data(self) -> Dict[str, Any]:
        unlocked = get_unlocked_achievement_ids(db_path=self._db_path)
        prestige_lvl = get_prestige_level(db_path=self._db_path)

        skills = []
        for sk in PMC_SKILLS_CATALOG:
            s = dict(sk)
            ck = sk.get("cache_key", "")
            s["icon_url"] = f"/cache/gear/{ck}.png" if ck else ""
            skills.append(s)

        prestige = []
        for pr in PRESTIGE_LEVELS_DATA:
            p = dict(pr)
            ik = pr.get("icon_key", "")
            p["icon_url"] = f"/cache/gear/{ik}.png" if ik else ""
            prestige.append(p)

        manifest = {}
        mpath = resolve_cache_read_path("achievements", "manifest.json", min_bytes=2)
        if mpath and os.path.isfile(mpath):
            try:
                with open(mpath, "r", encoding="utf-8") as fh:
                    manifest = json.load(fh)
            except Exception:
                manifest = {}

        arena_kw = (
            "teamfight", "blastgang", "lasthero", "shootout", "checkpoint",
            "gladiator life", "round mvp", "tarkov arena", "arena",
        )

        def _is_arena_ach(ach: Dict[str, Any]) -> bool:
            if ach.get("category") == "Maestría & Combate":
                return True
            blob = f"{ach.get('name', '')} {ach.get('condition_en', '')} {ach.get('condition_es', '')} {ach.get('tip_en', '')}".lower()
            return any(k in blob for k in arena_kw)

        achievements = []
        for a in ACHIEVEMENTS_CATALOG:
            if _is_arena_ach(a):
                continue
            ac = dict(a)
            ac["unlocked"] = a["id"] in unlocked
            raw_name = a.get("name", "")
            stripped = re.sub(r"\([^)]*\)", "", raw_name)
            nk = self._norm_key(raw_name)
            nk_no = self._norm_key(stripped)
            fn = manifest.get(a.get("id", "")) or manifest.get(nk) or manifest.get(nk_no)
            if fn:
                ac["icon_url"] = f"/cache/achievements/{fn}"
            elif a.get("id") == "ach_prestige_1":
                ac["icon_url"] = "/cache/gear/prestige_1.png"
            else:
                rar = str(a.get("rarity", "")).lower()
                if "legend" in rar:
                    ac["icon_url"] = "/cache/achievements/_default_legendary.png"
                elif "rare" in rar or "raro" in rar:
                    ac["icon_url"] = "/cache/achievements/_default_rare.png"
                else:
                    ac["icon_url"] = "/cache/achievements/_default_common.png"
            achievements.append(ac)

        clothing = []
        for c in TACTICAL_CLOTHING_CATALOG:
            cc = dict(c)
            ik = c.get("icon_key", c["id"])
            cc["icon_url"] = f"/cache/gear/{ik}.png"
            clothing.append(cc)

        return {
            "skills": skills,
            "skill_mechanics": SKILL_LEVELING_MECHANICS,
            "scav_karma_brackets": SCAV_KARMA_BRACKETS,
            "scav_karma_actions": SCAV_KARMA_ACTIONS,
            "btr_service": BTR_SERVICE_DATA,
            "transits": TRANSITS_CATALOG,
            "prestige_level": prestige_lvl,
            "prestige_levels": prestige,
            "prestige_reset_matrix": PRESTIGE_RESET_MATRIX,
            "arena_ref_guide": ARENA_REF_SYNC_GUIDE,
            "achievements": achievements,
            "clothing": clothing,
            "lore": LORE_UNIVERSE_SECTIONS,
        }

    def toggle_achievement(self, ach_id: str) -> Dict[str, Any]:
        new_state = toggle_achievement_unlocked(str(ach_id), db_path=self._db_path)
        return {
            "ok": True,
            "ach_id": str(ach_id),
            "unlocked": bool(new_state),
            "command_center": self.get_command_center_data(),
        }

    def set_prestige_lvl(self, level: int) -> Dict[str, Any]:
        clamped = set_prestige_level(int(level), db_path=self._db_path)
        return {
            "ok": True,
            "prestige_level": clamped,
            "command_center": self.get_command_center_data(),
        }

    # --- DOCS DEL PASE DE TEMPORADA (SEASON 1: KORD BREACH) ---

    def get_season_pass_docs_data(self) -> Dict[str, Any]:
        ds = self._ds()
        mode = get_user_preference("bp_docs_mode", "pvp", db_path=self._db_path) or "pvp"
        if mode not in SEASON_PASS_META["daily_limits"]:
            mode = "pvp"
        daily_found = ds.get_stash_count("bpdoc_daily_today")
        docs = []
        total_collected = 0
        for doc in SEASON_PASS_DOC_TYPES:
            d = dict(doc)
            cnt = ds.get_stash_count(f"bpdoc:{doc['id']}")
            d["collected"] = cnt
            total_collected += cnt
            docs.append(d)
        done_by_id = {
            int(q.get("id", 0)): bool(q.get("is_completed"))
            for q in ds.get_quests()
            if int(q.get("id", 0)) >= 1600
        }
        s2_copy = dict(SEASON_2_UNTAR_DATA)
        s2_copy["seasonal_quests"] = [
            {**sq, "is_completed": done_by_id.get(int(sq["quest_id"]), False)}
            for sq in SEASON_2_UNTAR_DATA.get("seasonal_quests", [])
        ]
        return {
            "meta": SEASON_PASS_META,
            "mode": mode,
            "daily_found": daily_found,
            "total_collected": total_collected,
            "docs": docs,
            "map_guides": SEASON_PASS_MAP_SUMMARY,
            "season_2": s2_copy,
        }

    def set_season_pass_doc_count(self, doc_id: str, count: int) -> Dict[str, Any]:
        ds = self._ds()
        safe_count = max(0, min(999, int(count)))
        ds.set_stash_count(f"bpdoc:{str(doc_id).strip()}", safe_count)
        return {"ok": True, "doc_id": str(doc_id), "count": safe_count}

    def set_season_pass_daily_count(self, count: int) -> Dict[str, Any]:
        ds = self._ds()
        safe_count = max(0, min(99, int(count)))
        ds.set_stash_count("bpdoc_daily_today", safe_count)
        return {"ok": True, "daily_found": safe_count}

    def set_season_pass_mode(self, mode: str) -> Dict[str, Any]:
        clean = str(mode or "pvp").strip().lower()
        if clean not in ("seasonal", "pvp", "pve"):
            clean = "pvp"
        set_user_preference("bp_docs_mode", clean, db_path=self._db_path)
        return {"ok": True, "mode": clean}

    # --- BATTLE PASS TRACKER NATIVO (SEASON 2 & SEASON 1) ---

    def _load_bp_int_set(self, sid: str, suffix: str) -> set:
        raw = get_user_preference(f"bp_{sid}_{suffix}", "[]", db_path=self._db_path) or "[]"
        try:
            arr = json.loads(raw)
            return {int(x) for x in arr if isinstance(x, (int, str)) and str(x).isdigit()}
        except Exception:
            return set()

    def _save_bp_int_set(self, sid: str, suffix: str, levels: set) -> None:
        set_user_preference(
            f"bp_{sid}_{suffix}",
            json.dumps(sorted(int(x) for x in levels)),
            db_path=self._db_path,
        )

    def _load_bp_claimed(self, sid: str) -> set:
        return self._load_bp_int_set(sid, "claimed")

    def _save_bp_claimed(self, sid: str, levels: set) -> None:
        self._save_bp_int_set(sid, "claimed", levels)

    def _load_bp_reqs(self, sid: str) -> Dict[str, Dict[str, int]]:
        raw = get_user_preference(f"bp_{sid}_reqs", "{}", db_path=self._db_path) or "{}"
        try:
            data = json.loads(raw)
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _save_bp_reqs(self, sid: str, reqs: Dict[str, Dict[str, int]]) -> None:
        set_user_preference(f"bp_{sid}_reqs", json.dumps(reqs), db_path=self._db_path)

    def get_battle_pass_tracker_data(self, season_id: str = "s2") -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        ds = self._ds()
        doc_counts: Dict[str, int] = {}
        for doc in SEASON_PASS_DOC_TYPES:
            did = doc["id"]
            cnt = ds.get_stash_count(f"bp_{sid}_doc:{did}")
            if cnt == 0 and sid == "s1":
                cnt = ds.get_stash_count(f"bpdoc:{did}")
            doc_counts[did] = cnt

        daily_found = ds.get_stash_count(f"bp_{sid}_daily")
        if daily_found == 0 and sid == "s1":
            daily_found = ds.get_stash_count("bpdoc_daily_today")

        mode = get_user_preference("bp_docs_mode", "seasonal", db_path=self._db_path) or "seasonal"
        if mode not in ("seasonal", "pvp", "pve"):
            mode = "seasonal"

        claimed = self._load_bp_claimed(sid)
        tracked = self._load_bp_int_set(sid, "tracked")
        ignored = self._load_bp_int_set(sid, "ignored")
        custom_reqs = self._load_bp_reqs(sid)
        payload = compute_battle_pass_summary(
            sid,
            doc_counts,
            claimed,
            daily_found,
            mode,
            tracked_levels=tracked,
            ignored_levels=ignored,
            custom_reqs=custom_reqs,
        )
        payload["ok"] = True
        return payload

    def toggle_battle_pass_reward(self, season_id: str, level: int) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        lv = int(level)
        claimed = self._load_bp_claimed(sid)
        if lv in claimed:
            claimed.remove(lv)
        else:
            claimed.add(lv)
        self._save_bp_claimed(sid, claimed)
        return self.get_battle_pass_tracker_data(sid)

    def toggle_battle_pass_tracked(self, season_id: str, level: int) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        lv = int(level)
        tracked = self._load_bp_int_set(sid, "tracked")
        if lv in tracked:
            tracked.remove(lv)
        else:
            tracked.add(lv)
        self._save_bp_int_set(sid, "tracked", tracked)
        return self.get_battle_pass_tracker_data(sid)

    def toggle_battle_pass_ignored(self, season_id: str, level: int) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        lv = int(level)
        ignored = self._load_bp_int_set(sid, "ignored")
        if lv in ignored:
            ignored.remove(lv)
        else:
            ignored.add(lv)
        self._save_bp_int_set(sid, "ignored", ignored)
        return self.get_battle_pass_tracker_data(sid)

    def set_battle_pass_reward_req(
        self,
        season_id: str,
        level: int,
        doc_id: str,
        count: int,
    ) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        lv_key = str(int(level))
        did = str(doc_id or "").strip()
        valid_ids = {d["id"] for d in SEASON_PASS_DOC_TYPES}
        if did not in valid_ids:
            return self.get_battle_pass_tracker_data(sid)

        custom_reqs = self._load_bp_reqs(sid)
        if lv_key not in custom_reqs or not isinstance(custom_reqs[lv_key], dict):
            # Copiar default_reqs actuales como base editable para no perder los existentes
            base: Dict[str, int] = {}
            for rw in BATTLE_PASS_SEASONS[sid]["rewards"]:
                if str(rw["level"]) == lv_key:
                    for r in rw.get("default_reqs") or []:
                        base[r["doc_id"]] = int(r["count"])
                    break
            custom_reqs[lv_key] = base

        safe_cnt = max(0, min(99, int(count)))
        if safe_cnt <= 0:
            custom_reqs[lv_key].pop(did, None)
        else:
            custom_reqs[lv_key][did] = safe_cnt
        self._save_bp_reqs(sid, custom_reqs)
        return self.get_battle_pass_tracker_data(sid)

    def set_battle_pass_page_claimed(self, season_id: str, page: int, claimed_flag: bool) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        pg = int(page)
        claimed = self._load_bp_claimed(sid)
        for rw in BATTLE_PASS_SEASONS[sid]["rewards"]:
            if int(rw["page"]) == pg:
                lv = int(rw["level"])
                if claimed_flag:
                    claimed.add(lv)
                else:
                    claimed.discard(lv)
        self._save_bp_claimed(sid, claimed)
        return self.get_battle_pass_tracker_data(sid)

    def set_battle_pass_doc_count(
        self,
        season_id: str,
        doc_id: str,
        count: int,
        track_daily_delta: bool = False,
    ) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        did = str(doc_id or "").strip()
        ds = self._ds()
        old_cnt = ds.get_stash_count(f"bp_{sid}_doc:{did}")
        if old_cnt == 0 and sid == "s1":
            old_cnt = ds.get_stash_count(f"bpdoc:{did}")
        new_cnt = max(0, min(999, int(count)))
        ds.set_stash_count(f"bp_{sid}_doc:{did}", new_cnt)
        if sid == "s1":
            ds.set_stash_count(f"bpdoc:{did}", new_cnt)
        if track_daily_delta and did != "classified_docs" and new_cnt > old_cnt:
            cur_daily = ds.get_stash_count(f"bp_{sid}_daily")
            if cur_daily == 0 and sid == "s1":
                cur_daily = ds.get_stash_count("bpdoc_daily_today")
            next_daily = min(99, cur_daily + (new_cnt - old_cnt))
            ds.set_stash_count(f"bp_{sid}_daily", next_daily)
            if sid == "s1":
                ds.set_stash_count("bpdoc_daily_today", next_daily)
        return self.get_battle_pass_tracker_data(sid)

    def set_battle_pass_daily_count(self, season_id: str, count: int) -> Dict[str, Any]:
        sid = normalize_season_id(season_id)
        safe = max(0, min(99, int(count)))
        ds = self._ds()
        ds.set_stash_count(f"bp_{sid}_daily", safe)
        if sid == "s1":
            ds.set_stash_count("bpdoc_daily_today", safe)
        return self.get_battle_pass_tracker_data(sid)

    # --- EXPORTAR / IMPORTAR PERFIL JSON ---

    def export_profile_json(self) -> Dict[str, Any]:
        return {"ok": True, "profile": self._ds().export_profile()}

    def import_profile_json(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        ok = self._ds().import_profile(profile_data)
        return {
            "ok": bool(ok),
            "command_center": self.get_command_center_data() if ok else None,
        }
