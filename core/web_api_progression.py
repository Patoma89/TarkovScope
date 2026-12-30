"""
TarkovScope - Mixin API WebView2: Progresión
Expone Quests & Traders, Dossier Wiki Offline, Inventario de Traders (LL1-LL4),
Quest Tracker & Rutas Óptimas, Planner de Progresión y Quests de Historia.
Módulo de lógica pura (sin Tkinter ni pywebview).
"""
import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from core.config import CACHE_DIR, resolve_cache_read_path
from core.end_of_the_line_data import (
    END_OF_THE_LINE_BUNKER_QUESTS,
    END_OF_THE_LINE_EXTRACTS,
    END_OF_THE_LINE_META,
    END_OF_THE_LINE_PREREQS,
    END_OF_THE_LINE_WARNINGS,
    GUIDING_HAND_QUESTLINE,
    TUNNEL_MAP_SPAWNS,
)
from core.game_mode import get_active_game_mode
from core.icebreaker_data import (
    ICEBREAKER_ACCESS_STEPS,
    ICEBREAKER_ACHIEVEMENT_IDS,
    ICEBREAKER_AUDIO_TAPE,
    ICEBREAKER_BOARDING_CHECKLIST,
    ICEBREAKER_BOSSES_EXTRACT,
    ICEBREAKER_ENGINE_KEYCARD_SPAWNS,
    ICEBREAKER_ENTRY_ITEM,
    ICEBREAKER_FARE_ITEMS,
    ICEBREAKER_KEYCARDS,
    ICEBREAKER_META,
    ICEBREAKER_PARTY_SCALING,
)
from core.lightkeeper_data import (
    LIGHTKEEPER_META,
    LIGHTKEEPER_UNLOCK_REWARDS,
    TO_THE_LIGHT_QUESTS,
)
from core.terminal_data import (
    TERMINAL_ENDINGS_META,
    TERMINAL_KEYS,
    TERMINAL_META,
    TERMINAL_TOC_STAGES,
    TERMINAL_WALKTHROUGH_STAGES,
    TERMINAL_WARNINGS,
    TERMINAL_ZUBR_TABLE,
)
from core.maps_data import normalize_map_key
from core.progression_goals import GOAL_LABELS, GOAL_TYPES, quest_names, resolve_goals
from core.progression_plan_store import (
    drop_task_objectives,
    effective_reputation,
    load_config,
    load_progress,
    parse_float,
    push_completion_to_quests_tab,
    reconcile_done,
    save_config,
    save_progress,
    set_manual_reputation,
    sync_quest_completion,
)
from core.progression_planner import ANYWHERE, PlannerState, build_raid_plan, select_quests
from core.quest_guides_data import get_quest_tactical_guide
from core.quest_route_data import (
    APP_MAP_LABELS,
    OBJECTIVE_TYPE_LABELS,
    PLANNABLE_TRADERS,
    ROUTE_MAPS_SUBDIR,
    get_route_maps,
    get_tasks_for_map,
    load_route_dataset,
    objective_label,
    world_to_image,
)
from core.quest_route_planner import Stop, plan_route, rank_spawns
from core.trader_assortment_data import get_trader_assortment, get_trader_requirements
from core.user_data import get_user_preference, set_user_preference


_MANIFEST_CACHE: Dict[str, Dict[str, str]] = {}


def _norm_k(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def _resolve_strict_map_key(raw_map: str) -> str:
    """Devuelve la clave de ruta exacta para un mapa real, o '' para 'Any Location' / Traders / Hideout."""
    clean = str(raw_map or "").strip().lower()
    if not clean or clean in (
        "any location", "cualquier mapa", "any", "multiple", "todos",
        "all", "traders", "comerciantes", "hideout", "refugio", "various",
    ):
        return ""
    aliases = {
        "the lab": "lab",
        "labs": "lab",
        "night factory": "factory",
        "streets": "streetsoftarkov",
        "streets of tarkov": "streetsoftarkov",
        "ground zero": "groundzero",
        "ground zero 21+": "groundzero",
    }
    if clean in aliases:
        return aliases[clean]
    norm = normalize_map_key(clean)
    return norm if norm in APP_MAP_LABELS else ""


def _load_manifest(subdir: str) -> Dict[str, str]:
    cached = _MANIFEST_CACHE.get(subdir)
    if cached is not None:
        return cached
    mpath = resolve_cache_read_path(subdir, "manifest.json", min_bytes=2)
    data: Dict[str, str] = {}
    if mpath and os.path.isfile(mpath):
        try:
            with open(mpath, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                data = {str(k): str(v) for k, v in raw.items()}
        except Exception:
            data = {}
    _MANIFEST_CACHE[subdir] = data
    return data


def _resolve_quest_thumb(quest: Dict[str, Any]) -> str:
    manifest = _load_manifest("quests")
    qid = str(quest.get("id", "") or "")
    title = str(quest.get("title", "") or "")
    fn = manifest.get(qid) or manifest.get(_norm_k(title))
    if fn:
        return f"/cache/quests/{fn}"
    mk = normalize_map_key(quest.get("primary_map", ""))
    if mk and resolve_cache_read_path("maps", f"{mk}.png", min_bytes=100):
        return f"/cache/maps/{mk}.png"
    tr = str(quest.get("trader_name", "prapor") or "prapor").lower().replace(" ", "_")
    return f"/cache/avatars/{tr}.png"


WIKI_TRADERS_ORDER = [
    "Prapor", "Therapist", "Fence", "Skier", "Peacekeeper",
    "Mechanic", "Ragman", "Jaeger", "Lightkeeper", "BTR Driver", "Ref",
]

ASSORTMENT_TRADERS = [
    "Prapor", "Therapist", "Skier", "Peacekeeper",
    "Mechanic", "Ragman", "Jaeger", "Ref", "Fence",
]


class WebAPIProgressionMixin:
    """Endpoints de Quests, Dossier Wiki, Traders LL1-LL4, Rutas Óptimas e Historia."""

    # --- QUESTS & TRADERS ---

    def get_quests_data(
        self,
        trader: str = "TODOS",
        map_filter: str = "TODOS",
        mode: str = "CORRELATIVE",
        query: str = "",
        hide_completed: bool = False,
    ) -> Dict[str, Any]:
        ds = self._ds()
        quests = ds.get_quests(
            trader_filter=trader or "TODOS",
            map_filter=map_filter or "TODOS",
            search_query=query or "",
            hide_completed=bool(hide_completed),
            progression_mode=mode or "CORRELATIVE",
        )
        done, total = ds.get_quest_completion_counts()
        traders = [
            {
                "name": t,
                "avatar_url": f"/cache/avatars/{t.lower().replace(' ', '_')}.png",
            }
            for t in WIKI_TRADERS_ORDER
        ]
        items = [
            {
                "id": int(q.get("id", 0)),
                "title": q.get("title", ""),
                "trader_name": q.get("trader_name", ""),
                "trader_avatar": f"/cache/avatars/{str(q.get('trader_name', 'prapor')).lower().replace(' ', '_')}.png",
                "thumb_url": _resolve_quest_thumb(q),
                "primary_map": q.get("primary_map", "Any Location"),
                "level_req": int(q.get("level_req", 1) or 1),
                "exp": int(q.get("exp", 0) or 0),
                "is_completed": bool(q.get("is_completed")),
                "is_kappa": bool(q.get("is_kappa")),
                "is_lightkeeper": bool(q.get("is_lightkeeper")),
                "objectives_lines": q.get("objectives_lines", [])[:6],
                "rewards_lines": q.get("rewards_lines", [])[:5],
                "wiki_url": q.get("wiki_url", ""),
            }
            for q in quests
        ]
        return {
            "traders": traders,
            "done": done,
            "total": total,
            "count": len(items),
            "items": items,
        }

    def _build_quest_maps(
        self,
        quest: Dict[str, Any],
        guide: Dict[str, Any],
        r_tasks: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        q_title = str(quest.get("title", "") or "")
        r_task = r_tasks.get(q_title)
        if not r_task:
            q_nk = _norm_k(q_title)
            for tk, tv in r_tasks.items():
                if _norm_k(tk) == q_nk:
                    r_task = tv
                    break

        quest_maps: List[Dict[str, Any]] = []
        if isinstance(r_task, dict):
            objs = [o for o in (r_task.get("objectives") or []) if isinstance(o, dict) and o.get("candidates")]
            ordered_maps: List[str] = []
            by_map: Dict[str, List[Dict[str, Any]]] = {}
            for o in objs:
                omk = _resolve_strict_map_key(str(o.get("map") or ""))
                if not omk:
                    continue
                if omk not in by_map:
                    ordered_maps.append(omk)
                    by_map[omk] = []
                by_map[omk].append(o)

            for mk in ordered_maps:
                calib = self._load_route_map_calib(mk)
                if not calib or not calib.get("image"):
                    continue
                pins: List[Dict[str, Any]] = []
                for obj_num, o in enumerate(by_map[mk], 1):
                    # Proyectar todas las ubicaciones posibles (deduplicadas en pantalla)
                    raw_pts: List[Tuple[float, float]] = []
                    for cand in (o.get("candidates") or []):
                        if not isinstance(cand, (list, tuple)) or len(cand) < 2:
                            continue
                        z = float(cand[2]) if len(cand) > 2 else 0.0
                        pct = self._project_world_pct((float(cand[0]), float(cand[1]), z), calib)
                        if not pct:
                            continue
                        if any(((pct[0] - px) ** 2 + (pct[1] - py) ** 2) <= 1.44 for px, py in raw_pts):
                            continue
                        raw_pts.append(pct)
                        if len(raw_pts) >= 8:
                            break
                    lbl = objective_label(o)
                    for sub_idx, pct in enumerate(raw_pts):
                        badge = f"{obj_num}" if len(raw_pts) == 1 else f"{obj_num}{chr(97 + sub_idx)}"
                        pins.append({
                            "num": obj_num,
                            "badge": badge,
                            "label": lbl,
                            "type": str(o.get("type", "visit")),
                            "optional": bool(o.get("optional")),
                            "map_key": mk,
                            "x_pct": pct[0],
                            "y_pct": pct[1],
                        })
                if pins:
                    quest_maps.append({
                        "map_key": mk,
                        "map_label": APP_MAP_LABELS.get(mk, mk.title()),
                        "image_url": f"/cache/{ROUTE_MAPS_SUBDIR}/{calib['image']}",
                        "calibrated": True,
                        "pins": pins,
                    })

        if not quest_maps:
            raw_pm = str(quest.get("primary_map") or "").strip()
            strict_mk = _resolve_strict_map_key(raw_pm if raw_pm else (guide.get("map_key") or ""))
            if strict_mk:
                calib = self._load_route_map_calib(strict_mk)
                img_url = (
                    f"/cache/{ROUTE_MAPS_SUBDIR}/{calib['image']}"
                    if calib and calib.get("image")
                    else f"/cache/maps/{strict_mk}.png"
                )
                quest_maps.append({
                    "map_key": strict_mk,
                    "map_label": APP_MAP_LABELS.get(strict_mk, strict_mk.title()),
                    "image_url": img_url,
                    "calibrated": bool(calib and calib.get("image")),
                    "pins": [],
                })
        return quest_maps

    def get_quest_guide(self, quest_id: int) -> Dict[str, Any]:
        ds = self._ds()
        quest = ds._quests_by_id.get(int(quest_id))
        if not quest:
            return {"ok": False, "error": "Quest no encontrada"}
        guide = get_quest_tactical_guide(quest)

        quest_maps: List[Dict[str, Any]] = []
        try:
            r_tasks = load_route_dataset().get("tasks", {}) or {}
            quest_maps = self._build_quest_maps(quest, guide, r_tasks)
        except Exception:
            quest_maps = []

        first_map = quest_maps[0] if quest_maps else {}
        route_map_url = first_map.get("image_url", "") if first_map.get("calibrated") else ""
        map_image_url = first_map.get("image_url", "")
        quest_pins = list(first_map.get("pins") or [])
        maps_summary = (
            " · ".join(m["map_label"] for m in quest_maps)
            if quest_maps
            else str(quest.get("primary_map") or "Any Location")
        )

        return {
            "ok": True,
            "quest": {
                "id": int(quest.get("id", 0)),
                "title": quest.get("title", ""),
                "trader_name": quest.get("trader_name", ""),
                "thumb_url": _resolve_quest_thumb(quest),
                "primary_map": quest.get("primary_map", "Any Location"),
                "maps_summary": maps_summary,
                "level_req": int(quest.get("level_req", 1) or 1),
                "exp": int(quest.get("exp", 0) or 0),
                "is_completed": bool(quest.get("is_completed")),
                "is_kappa": bool(quest.get("is_kappa")),
                "is_lightkeeper": bool(quest.get("is_lightkeeper")),
                "objectives_lines": quest.get("objectives_lines", []),
                "rewards_lines": quest.get("rewards_lines", []),
                "prereq_titles": quest.get("prereq_titles", []),
                "unlocks_titles": quest.get("unlocks_titles", []),
                "wiki_url": quest.get("wiki_url", ""),
            },
            "guide": guide,
            "quest_maps": quest_maps,
            "map_image_url": map_image_url,
            "route_map_url": route_map_url,
            "quest_pins": quest_pins,
        }

    def toggle_quest_synced(self, quest_id: int) -> Dict[str, Any]:
        ds = self._ds()
        new_state = ds.toggle_quest(int(quest_id))
        quest = ds._quests_by_id.get(int(quest_id))
        if quest:
            try:
                sync_quest_completion(quest.get("title", ""), bool(new_state), db_path=self._db_path)
            except Exception:
                pass
        done, total = ds.get_quest_completion_counts()
        return {
            "ok": True,
            "quest_id": int(quest_id),
            "is_completed": bool(new_state),
            "done": done,
            "total": total,
            "command_center": self.get_command_center_data(),
        }

    # --- INVENTARIO DE TRADERS (LL1 - LL4) ---

    def get_trader_assortment_data(self, trader: str = "Prapor", ll: int = 1) -> Dict[str, Any]:
        clean_trader = trader if trader in ASSORTMENT_TRADERS else "Prapor"
        clean_ll = max(1, min(4, int(ll or 1)))
        items = get_trader_assortment(clean_trader, clean_ll)
        reqs = get_trader_requirements(clean_trader, clean_ll)
        stock_file = f"{clean_trader.replace(' ', '').capitalize()}{clean_ll}Stock.png"
        stock_path = resolve_cache_read_path("trader_stocks", stock_file, min_bytes=100)
        stock_image_url = (
            f"/cache/trader_stocks/{stock_file}"
            if stock_path and os.path.isfile(stock_path)
            else ""
        )
        return {
            "traders": [
                {"name": t, "avatar_url": f"/cache/avatars/{t.lower().replace(' ', '_')}.png"}
                for t in ASSORTMENT_TRADERS
            ],
            "trader": clean_trader,
            "ll": clean_ll,
            "requirements": reqs,
            "stock_image_url": stock_image_url,
            "items": items,
        }

    # --- QUEST TRACKER & RUTAS ÓPTIMAS ---

    @staticmethod
    def _load_route_map_calib(map_key: str) -> Optional[Dict[str, Any]]:
        calib_path = os.path.join(CACHE_DIR, ROUTE_MAPS_SUBDIR, f"{map_key}.json")
        if not os.path.isfile(calib_path):
            return None
        try:
            with open(calib_path, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return None

    @staticmethod
    def _project_world_pct(
        pos: Tuple[float, float, float],
        calib: Optional[Dict[str, Any]],
    ) -> Optional[Tuple[float, float]]:
        if not calib:
            return None
        w = float(calib.get("width") or 0)
        h = float(calib.get("height") or 0)
        if w <= 0 or h <= 0:
            return None
        try:
            px, py = world_to_image(float(pos[0]), float(pos[2]), calib)
            xp = (px / w) * 100.0
            yp = (py / h) * 100.0
            if -10.0 <= xp <= 110.0:
                xp = max(1.5, min(98.5, xp))
            if -10.0 <= yp <= 110.0:
                yp = max(1.5, min(98.5, yp))
            return (round(xp, 2), round(yp, 2))
        except Exception:
            return None

    def get_route_maps_list(self) -> List[Dict[str, Any]]:
        dataset = load_route_dataset()
        maps = get_route_maps(dataset)
        out = []
        for m in maps:
            calib = self._load_route_map_calib(m["key"])
            img_url = (
                f"/cache/{ROUTE_MAPS_SUBDIR}/{calib['image']}"
                if calib and calib.get("image")
                else f"/cache/maps/{normalize_map_key(m['key'])}.png"
            )
            out.append({
                "key": m["key"],
                "label": m.get("name", m["key"].title()),
                "spawns_count": len(m.get("spawns") or []),
                "extracts_count": len(m.get("extracts") or []),
                "image_url": img_url,
            })
        return out

    def get_route_map_tasks(self, map_key: str) -> Dict[str, Any]:
        dataset = load_route_dataset()
        maps = get_route_maps(dataset)
        map_info = next((m for m in maps if m["key"] == map_key), {})
        calib = self._load_route_map_calib(map_key)
        img_url = (
            f"/cache/{ROUTE_MAPS_SUBDIR}/{calib['image']}"
            if calib and calib.get("image")
            else f"/cache/maps/{normalize_map_key(map_key)}.png"
        )
        raw_tasks = get_tasks_for_map(map_key, dataset)
        tasks_out = []
        for t in raw_tasks:
            t_name = t.get("name", "")
            objs = t.get("objectives") or []
            tasks_out.append({
                "id": t_name,
                "name": t_name,
                "trader": t.get("trader", ""),
                "kappa": bool(t.get("kappa")),
                "min_level": int(t.get("min_level", 0) or 0),
                "objectives_count": len(objs),
                "objectives": [
                    {
                        "index": o.get("index", idx),
                        "label": objective_label(o),
                        "optional": bool(o.get("optional")),
                        "candidates_count": len(o.get("candidates") or []),
                    }
                    for idx, o in enumerate(objs)
                ],
            })

        spawns_out = []
        for idx, sp in enumerate((map_info.get("spawns") or [])[:40]):
            pos = sp.get("pos") or [0.0, 0.0, 0.0]
            pct = self._project_world_pct(
                (float(pos[0]), float(pos[1]), float(pos[2]) if len(pos) > 2 else 0.0),
                calib,
            )
            spawns_out.append({
                "index": idx,
                "label": sp.get("label") or f"Spawn #{idx + 1}",
                "pos": list(pos),
                "x_pct": pct[0] if pct else None,
                "y_pct": pct[1] if pct else None,
            })

        return {
            "map_key": map_key,
            "name": map_info.get("name", map_key.title()),
            "image_url": img_url,
            "calibrated": bool(calib),
            "meta": map_info.get("meta") or {},
            "spawns": spawns_out,
            "extracts": map_info.get("extracts") or [],
            "tasks": tasks_out,
        }

    def compute_optimal_route(
        self,
        map_key: str,
        task_ids: List[str],
        spawn_index: int = -1,
    ) -> Dict[str, Any]:
        dataset = load_route_dataset()
        maps = get_route_maps(dataset)
        map_info = next((m for m in maps if m["key"] == map_key), {})
        calib = self._load_route_map_calib(map_key)
        spawns = map_info.get("spawns") or []
        extracts = map_info.get("extracts") or []
        tasks = get_tasks_for_map(map_key, dataset)
        selected_set = {str(t) for t in (task_ids or [])}

        stops: List[Stop] = []
        for task in tasks:
            t_name = str(task.get("name") or "")
            if t_name not in selected_set:
                continue
            objs = task.get("objectives") or []
            mandatory = [o for o in objs if not o.get("optional") and o.get("candidates")]
            chosen_objs = mandatory if mandatory else [o for o in objs if o.get("candidates")]
            for idx, obj in enumerate(chosen_objs):
                cands = [
                    (float(c[0]), float(c[1]), float(c[2]) if len(c) > 2 else 0.0)
                    for c in (obj.get("candidates") or [])
                    if isinstance(c, (list, tuple)) and len(c) >= 2
                ]
                if not cands:
                    continue
                lbl = objective_label(obj)
                stops.append(Stop(
                    key=f"{t_name}::{obj.get('index', idx)}",
                    label=f"{t_name} — {lbl}",
                    quest=t_name,
                    candidates=cands,
                ))

        if not stops:
            return {"ok": False, "error": "Selecciona al menos una misión con objetivos geolocalizados."}

        solo_extracts = [
            ex for ex in extracts
            if not ex.get("coop")
            and "(co-op)" not in str(ex.get("name") or "").lower()
            and "friendship bridge" not in str(ex.get("name") or "").lower()
        ]
        candidate_extracts = solo_extracts or extracts
        ext_tuples = []
        for ex in candidate_extracts:
            ep = ex.get("pos")
            if ep and len(ep) >= 2:
                ext_tuples.append((
                    str(ex.get("name") or "Extract"),
                    (float(ep[0]), float(ep[1]), float(ep[2]) if len(ep) > 2 else 0.0),
                ))

        auto_spawn = False
        chosen_idx = int(spawn_index) if spawn_index is not None else -1
        start_pos = (0.0, 0.0, 0.0)
        start_label = "Spawn"

        if spawns and chosen_idx < 0:
            auto_spawn = True
            spawn_pairs = [
                (
                    sp.get("label") or f"Spawn #{i + 1}",
                    (
                        float((sp.get("pos") or [0.0, 0.0, 0.0])[0]),
                        float((sp.get("pos") or [0.0, 0.0, 0.0])[1]),
                        float((sp.get("pos") or [0.0, 0.0, 0.0])[2]) if len(sp.get("pos") or []) > 2 else 0.0,
                    ),
                )
                for i, sp in enumerate(spawns)
            ]
            ranking = rank_spawns(spawn_pairs, stops, ext_tuples)
            best_label, plan = ranking[0]
            chosen_idx = next((i for i, (lbl, _p) in enumerate(spawn_pairs) if lbl == best_label), 0)
            start_label = best_label
        else:
            if spawns and 0 <= chosen_idx < len(spawns):
                sp = spawns[chosen_idx]
                p = sp.get("pos") or [0.0, 0.0, 0.0]
                start_pos = (float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else 0.0)
                start_label = sp.get("label") or f"Spawn #{chosen_idx + 1}"
            plan = plan_route(start_pos, stops, ext_tuples)

        start_pct = self._project_world_pct(plan.start, calib)
        ext_pct = self._project_world_pct(plan.extract_point, calib) if plan.extract_point else None

        ordered_stops = []
        for leg in plan.legs:
            if leg.stop is None:
                continue
            lpct = self._project_world_pct(leg.point, calib)
            ordered_stops.append({
                "key": leg.stop.key,
                "quest": leg.stop.quest,
                "label": leg.stop.label,
                "distance": round(float(leg.distance), 1),
                "cumulative": round(float(leg.cumulative), 1),
                "pos": list(leg.point),
                "x_pct": lpct[0] if lpct else None,
                "y_pct": lpct[1] if lpct else None,
            })

        return {
            "ok": True,
            "auto_spawn": auto_spawn,
            "spawn_index": chosen_idx,
            "spawn_label": start_label,
            "total_distance": round(float(plan.total_distance), 1),
            "exact": bool(plan.exact),
            "start": {
                "label": start_label,
                "pos": list(plan.start),
                "x_pct": start_pct[0] if start_pct else None,
                "y_pct": start_pct[1] if start_pct else None,
            },
            "extract_name": plan.extract_name or "",
            "extract": {
                "name": plan.extract_name or "",
                "pos": list(plan.extract_point) if plan.extract_point else None,
                "x_pct": ext_pct[0] if ext_pct else None,
                "y_pct": ext_pct[1] if ext_pct else None,
            } if plan.extract_point else None,
            "ordered_stops": ordered_stops,
        }

    # --- RAID PLANNER (PLAN DE PROGRESIÓN + SECUENCIA DE RAIDS) ---

    def _reconcile_planner_progress(self, progression: Dict[str, Any], cfg: Dict[str, Any]) -> Dict[str, Any]:
        progress = load_progress(db_path=self._db_path)
        if progression.get("tasks"):
            quests = self._ds().get_quests()
            completed = [q.get("title", "") for q in quests if q.get("is_completed")]
            known = [q.get("title", "") for q in quests]
            new_done = reconcile_done(
                progression,
                progress["done"],
                completed,
                known,
                cfg.get("faction", "BEAR"),
            )
            if new_done != progress["done"]:
                removed = progress["done"] - new_done
                progress["done"] = new_done
                progress["objectives"] = drop_task_objectives(progress["objectives"], removed)
                save_progress(progress, db_path=self._db_path)
        return progress

    def get_raid_planner_state(self) -> Dict[str, Any]:
        ds = load_route_dataset()
        progression = ds.get("progression", {})
        cfg = load_config(db_path=self._db_path)
        progress = self._reconcile_planner_progress(progression, cfg)
        tasks = progression.get("tasks", {})
        faction = cfg.get("faction", "BEAR") or "BEAR"
        q_names = quest_names(progression, faction) if tasks else []

        reps_display = {
            t: (f"{float(cfg['reps'][t]['rep']):.2f}" if t in (cfg.get("reps") or {}) else "")
            for t in PLANNABLE_TRADERS
        }

        goal_types_out = [{"key": k, "label": lbl} for k, lbl in GOAL_TYPES]
        special_goals = progression.get("goals", {})
        goal_hints: Dict[str, str] = {}
        if special_goals.get("kappa"):
            k = special_goals["kappa"]
            goal_hints["kappa"] = (
                f"{', '.join(k['traders'])} en LL{k['level']}; quests: {', '.join(k['quest_names'])}; nivel {k['player_level']}."
            )
        if special_goals.get("lightkeeper"):
            lk = special_goals["lightkeeper"]
            goal_hints["lightkeeper"] = f"Para habilitar {lk['quest']}: {', '.join(lk['quest_names'])}."

        base_payload: Dict[str, Any] = {
            "ok": True,
            "has_data": bool(tasks),
            "config": {
                "faction": faction,
                "player_level": int(cfg.get("player_level", 1) or 1),
                "goals": cfg.get("goals", []),
                "reps_display": reps_display,
            },
            "traders": list(PLANNABLE_TRADERS),
            "goal_types": goal_types_out,
            "goal_labels": dict(GOAL_LABELS),
            "goal_hints": goal_hints,
            "quest_names": q_names,
            "completed_count": len(progress["done"]),
            "summary": None,
            "raids": [],
            "offraid": [],
            "blocked": [],
        }

        if not tasks:
            return base_payload

        goals = resolve_goals(progression, cfg.get("goals", []))
        if not goals.targets and not goals.required:
            base_payload["summary"] = {
                "targets": [],
                "required": [],
                "notes": list(goals.notes),
                "level_warnings": [],
                "n_quests": 0,
                "n_raids": 0,
                "empty_goals": True,
            }
            return base_payload

        rep = effective_reputation(progression, cfg.get("reps", {}), progress["done"])
        state = PlannerState(
            player_level=int(cfg.get("player_level", 1) or 1),
            faction=faction,
            completed=set(progress["done"]),
            reputation=rep,
        )
        sel = select_quests(progression, goals.targets, state, [], goals.required)
        plan = build_raid_plan(
            progression,
            sel.task_ids,
            state.completed,
            state.faction,
            state.reputation,
            set(progress["objectives"]),
        )

        notes = list(goals.notes)
        if goals.player_level > state.player_level:
            notes.insert(0, f"Necesitás nivel {goals.player_level} (tenés {state.player_level}).")
        if sel.level_warnings:
            notes.append(
                "Nivel requerido más adelante: "
                + ", ".join(f"{t} LL{l} → Nv.{pl}" for t, l, pl in sel.level_warnings)
            )

        targets_out = [
            {
                "trader": tr_it.trader,
                "level": int(tr_it.level),
                "current_reputation": round(float(tr_it.current_reputation), 2),
                "required_reputation": round(float(tr_it.required_reputation), 2),
                "planned_gain": round(float(tr_it.planned_gain), 2),
                "already_met": bool(tr_it.already_met),
                "reachable": bool(tr_it.reachable),
                "required_player_level": int(tr_it.required_player_level),
                "level_ok": tr_it.required_player_level <= state.player_level,
            }
            for tr_it in sel.targets
        ]
        required_out = [{"name": n, "reachable": bool(r)} for n, r in sel.required]

        raids_out = []
        for idx, raid in enumerate(plan.raids):
            map_lbl = "Cualquier mapa" if raid.map_key == ANYWHERE else APP_MAP_LABELS.get(raid.map_key, raid.map_key)
            r_tasks = []
            for t in raid.tasks:
                obj_labels = sorted({OBJECTIVE_TYPE_LABELS.get(o["type"], o["type"]) for o in t.objectives})
                obj_keys = [f"{t.task_id}#{o['index']}" for o in t.objectives]
                r_tasks.append({
                    "task_id": t.task_id,
                    "name": t.name,
                    "trader": t.trader,
                    "finishes": bool(t.finishes),
                    "done": t.task_id in progress["done"],
                    "objectives_labels": obj_labels,
                    "objective_keys": obj_keys,
                })
            raids_out.append({
                "number": int(raid.number),
                "is_next": idx == 0,
                "map_key": raid.map_key,
                "map_label": map_lbl,
                "can_route": raid.map_key != ANYWHERE,
                "tasks": r_tasks,
            })

        offraid_labels_map = {
            "giveItem": "Entregar ítems",
            "giveQuestItem": "Entregar ítem de quest",
            "findItem": "Conseguir ítems (FiR)",
            "buildWeapon": "Armar arma (Gunsmith)",
            "traderLevel": "Nivel de trader",
            "taskStatus": "Estado de otra quest",
            "skill": "Nivel de habilidad",
            "sellItem": "Vender ítems",
            "experience": "Experiencia",
            "traderStanding": "Reputación",
        }
        offraid_out = [
            {
                "task_id": tid,
                "name": tasks[tid]["name"],
                "trader": tasks[tid].get("trader", ""),
                "labels": sorted({offraid_labels_map.get(o["type"], o["type"]) for o in objs}),
            }
            for tid, objs in plan.offraid
            if tid in tasks
        ]
        blocked_out = [tasks[tid]["name"] for tid in plan.blocked if tid in tasks]

        base_payload["summary"] = {
            "targets": targets_out,
            "required": required_out,
            "notes": notes,
            "level_warnings": [list(w) for w in sel.level_warnings],
            "n_quests": len(sel.task_ids),
            "n_raids": len(plan.raids),
            "empty_goals": False,
        }
        base_payload["raids"] = raids_out
        base_payload["offraid"] = offraid_out
        base_payload["blocked"] = blocked_out
        return base_payload

    def save_raid_planner_config(self, cfg_payload: Dict[str, Any]) -> Dict[str, Any]:
        cfg = load_config(db_path=self._db_path)
        progress = load_progress(db_path=self._db_path)
        payload = cfg_payload if isinstance(cfg_payload, dict) else {}

        fac = str(payload.get("faction", cfg.get("faction", "BEAR"))).upper()
        cfg["faction"] = fac if fac in ("BEAR", "USEC") else "BEAR"
        try:
            cfg["player_level"] = max(1, min(79, int(payload.get("player_level", cfg.get("player_level", 1)))))
        except (TypeError, ValueError):
            pass

        if isinstance(payload.get("goals"), list):
            clean_goals = []
            for g in payload["goals"]:
                if not isinstance(g, dict):
                    continue
                kind = str(g.get("type", "trader"))
                if kind == "trader":
                    trader = g.get("trader", "Prapor")
                    if trader not in PLANNABLE_TRADERS:
                        trader = "Prapor"
                    try:
                        lvl = max(2, min(4, int(g.get("level", 2))))
                    except (TypeError, ValueError):
                        lvl = 2
                    clean_goals.append({"type": "trader", "trader": trader, "level": lvl})
                elif kind == "quest":
                    clean_goals.append({"type": "quest", "name": str(g.get("name", "")).strip()})
                elif kind in ("kappa", "lightkeeper"):
                    clean_goals.append({"type": kind})
            cfg["goals"] = clean_goals

        reps_in = payload.get("reps_input")
        if isinstance(reps_in, dict):
            for trader in PLANNABLE_TRADERS:
                if trader in reps_in:
                    set_manual_reputation(cfg, trader, parse_float(str(reps_in[trader])), progress["done"])

        save_config(cfg, db_path=self._db_path)
        return self.get_raid_planner_state()

    def toggle_raid_planner_task(self, task_id: str, done: bool) -> Dict[str, Any]:
        ds_prog = load_route_dataset().get("progression", {})
        tasks = ds_prog.get("tasks", {})
        cfg = load_config(db_path=self._db_path)
        progress = load_progress(db_path=self._db_path)
        tid = str(task_id)
        is_done = bool(done)

        if is_done:
            progress["done"].add(tid)
        else:
            progress["done"].discard(tid)
            progress["objectives"] = drop_task_objectives(progress["objectives"], [tid])

        if tid in tasks:
            push_completion_to_quests_tab(self._ds(), tasks[tid]["name"], is_done)
            if is_done:
                sync_quest_completion(
                    tasks[tid]["name"],
                    True,
                    datastore=None,
                    progression=ds_prog,
                    faction=cfg.get("faction", "BEAR"),
                    db_path=self._db_path,
                )
        save_progress(progress, db_path=self._db_path)
        return {
            "ok": True,
            "planner": self.get_raid_planner_state(),
            "command_center": self.get_command_center_data(),
        }

    def complete_raid_planner_raid(
        self,
        task_ids: List[str],
        objective_keys: List[str],
    ) -> Dict[str, Any]:
        ds_prog = load_route_dataset().get("progression", {})
        tasks = ds_prog.get("tasks", {})
        cfg = load_config(db_path=self._db_path)
        progress = load_progress(db_path=self._db_path)

        for tid in (task_ids or []):
            s_tid = str(tid)
            progress["done"].add(s_tid)
            if s_tid in tasks:
                push_completion_to_quests_tab(self._ds(), tasks[s_tid]["name"], True)
                sync_quest_completion(
                    tasks[s_tid]["name"],
                    True,
                    datastore=None,
                    progression=ds_prog,
                    faction=cfg.get("faction", "BEAR"),
                    db_path=self._db_path,
                )
        for key in (objective_keys or []):
            progress["objectives"].add(str(key))

        save_progress(progress, db_path=self._db_path)
        return {
            "ok": True,
            "planner": self.get_raid_planner_state(),
            "command_center": self.get_command_center_data(),
        }

    # --- QUESTS DE HISTORIA (10 CAPÍTULOS) ---

    def _load_story_endings_done(self) -> set:
        raw = get_user_preference("story_endings_done", "[]", db_path=self._db_path)
        try:
            arr = json.loads(raw or "[]")
            return {str(x).lower() for x in arr} if isinstance(arr, list) else set()
        except Exception:
            return set()

    def _safe_cache_url(self, rel_url: str, fallback: str = "/cache/items/_default_item.webp") -> str:
        u = str(rel_url or "").strip()
        if u.startswith("/cache/"):
            parts = [p for p in u[len("/cache/"):].split("/") if p]
            if resolve_cache_read_path(*parts, min_bytes=50):
                return u
        return fallback

    def get_story_chapters_data(self) -> Dict[str, Any]:
        ds = self._ds()
        chapters = ds.get_wiki_story_chapters()
        completed = ds.get_completed_story_ids()
        endings_done = sorted(self._load_story_endings_done())
        out_chapters: List[Dict[str, Any]] = []
        for ch in chapters:
            c = dict(ch)
            if c.get("icon_file"):
                c["icon_url"] = f"/cache/story_chapters/{c['icon_file']}"
            if c.get("banner_file"):
                c["banner_url"] = f"/cache/story_chapters/{c['banner_file']}"
            objectives = []
            for obj in c.get("objectives", []):
                o_copy = dict(obj)
                o_copy["is_completed"] = str(o_copy.get("id", "")) in completed or bool(o_copy.get("is_completed"))
                objectives.append(o_copy)
            c["objectives"] = objectives
            c["completed_count"] = sum(1 for o in objectives if o["is_completed"])
            c["total_count"] = len(objectives)

            guide_steps = []
            for gs in c.get("guide_steps", []):
                g_copy = dict(gs)
                gal = []
                for im in g_copy.get("gallery", []) or []:
                    im_copy = dict(im)
                    if im_copy.get("file"):
                        im_copy["url"] = f"/cache/story_chapters/gallery/{im_copy['file']}"
                    gal.append(im_copy)
                g_copy["gallery"] = gal
                guide_steps.append(g_copy)
            c["guide_steps"] = guide_steps
            out_chapters.append(c)
        return {
            "chapters": out_chapters,
            "endings_done": endings_done,
            "endings_total": len(TERMINAL_ENDINGS_META),
        }

    # --- EXPEDICIÓN END OF THE LINE (PATCH 1.4.0.1) ---

    def get_end_of_the_line_data(self) -> Dict[str, Any]:
        from core.bosses_data import get_boss_by_id

        ds = self._ds()
        done_by_id = {
            int(q.get("id", 0)): bool(q.get("is_completed"))
            for q in ds.get_quests()
            if int(q.get("id", 0)) >= 1600
        }
        bunker_quests = [
            {**bq, "is_completed": done_by_id.get(int(bq["quest_id"]), False)}
            for bq in END_OF_THE_LINE_BUNKER_QUESTS
        ]
        povodyr = get_boss_by_id("povodyr")
        return {
            "meta": dict(END_OF_THE_LINE_META),
            "prereqs": list(END_OF_THE_LINE_PREREQS),
            "questline": list(GUIDING_HAND_QUESTLINE),
            "bunker_quests": bunker_quests,
            "tunnel_map_spawns": list(TUNNEL_MAP_SPAWNS),
            "extracts": list(END_OF_THE_LINE_EXTRACTS),
            "warnings": list(END_OF_THE_LINE_WARNINGS),
            "boss": povodyr if povodyr.get("id") == "povodyr" else None,
        }

    def toggle_story_quest(self, quest_id: str) -> Dict[str, Any]:
        ds = self._ds()
        new_state = ds.toggle_story_quest(str(quest_id))
        return {"ok": True, "quest_id": str(quest_id), "is_completed": bool(new_state)}

    def toggle_story_ending(self, ending_id: str) -> Dict[str, Any]:
        eid = str(ending_id or "").strip().lower()
        valid_ids = {m["id"] for m in TERMINAL_ENDINGS_META}
        done = self._load_story_endings_done()
        if eid in valid_ids:
            if eid in done:
                done.remove(eid)
                new_state = False
            else:
                done.add(eid)
                new_state = True
            set_user_preference("story_endings_done", json.dumps(sorted(done)), db_path=self._db_path)
        else:
            new_state = False
        return {
            "ok": eid in valid_ids,
            "ending_id": eid,
            "achieved": new_state,
            "endings_done": sorted(done),
            "endings_total": len(TERMINAL_ENDINGS_META),
        }

    # --- ICEBREAKER (EXPEDICIÓN BOREAS) ---

    def get_icebreaker_data(self) -> Dict[str, Any]:
        ds = self._ds()
        mode = get_active_game_mode(db_path=self._db_path)
        chapters = ds.get_wiki_story_chapters()
        boreas = next((c for c in chapters if str(c.get("title", "")).strip().lower() == "boreas"), {})

        walkthrough_steps: List[Dict[str, Any]] = []
        for idx, gs in enumerate(boreas.get("guide_steps", []) or [], start=1):
            gal = []
            for im in gs.get("gallery", []) or []:
                fn = im.get("file", "")
                if fn and resolve_cache_read_path("story_chapters", "gallery", fn, min_bytes=50):
                    gal.append({
                        "file": fn,
                        "caption": im.get("caption", ""),
                        "caption_es": im.get("caption_es", im.get("caption", "")),
                        "url": f"/cache/story_chapters/gallery/{fn}",
                    })
            title_en = str(gs.get("title", "") or "")
            title_es = str(gs.get("title_es", "") or "") or title_en
            walk_en = str(gs.get("walkthrough_en", "") or gs.get("text", "") or "")
            walk_es = str(gs.get("walkthrough_es", "") or "") or walk_en
            walkthrough_steps.append({
                "num": f"{idx:02d}",
                "title": title_en,
                "title_es": title_es,
                "text": walk_es or walk_en,
                "walkthrough_en": walk_en,
                "walkthrough_es": walk_es,
                "conditions": gs.get("conditions", []) or [],
                "related_items": gs.get("related_items", []) or [],
                "bullets": gs.get("bullets", []) or [],
                "gallery": gal,
            })

        access_steps = []
        for st in ICEBREAKER_ACCESS_STEPS:
            sc = dict(st)
            gal = []
            for im in st.get("gallery", []):
                fn = im.get("file", "")
                u = self._safe_cache_url(f"/cache/story_chapters/gallery/{fn}", "")
                if u:
                    gal.append({"url": u, "caption": im.get("caption", "")})
            sc["gallery"] = gal
            access_steps.append(sc)

        fare_items = [
            {**it, "icon_url": self._safe_cache_url(it.get("icon_url", ""))}
            for it in ICEBREAKER_FARE_ITEMS
        ]
        boarding = []
        for it in ICEBREAKER_BOARDING_CHECKLIST:
            ic = dict(it)
            ic["icon_url"] = self._safe_cache_url(ic.get("icon_url", ""))
            ic["qty_active"] = ic["qty_pve"] if mode == "pve" else ic["qty_pvp"]
            boarding.append(ic)

        keycards = []
        for kc in ICEBREAKER_KEYCARDS:
            kcopy = dict(kc)
            kcopy["icon_url"] = self._safe_cache_url(kcopy.get("icon_url", ""), "/cache/items/_default_item.webp")
            kcopy["images"] = [
                u for u in (self._safe_cache_url(img, "") for img in kc.get("images", [])) if u
            ]
            keycards.append(kcopy)

        bosses_zones = []
        for z in ICEBREAKER_BOSSES_EXTRACT.get("zones", []):
            zc = dict(z)
            zc["image_url"] = self._safe_cache_url(zc.get("image_url", ""), "/cache/maps/thumbs/icebreaker.webp")
            bosses_zones.append(zc)

        all_achs = (self.get_pmc_systems_data() or {}).get("achievements", []) if hasattr(self, "get_pmc_systems_data") else []
        ach_by_id = {str(a.get("id", "")): a for a in all_achs}
        achievements = []
        for aid in ICEBREAKER_ACHIEVEMENT_IDS:
            ach = ach_by_id.get(aid)
            if ach:
                ac = dict(ach)
                ac["icon_url"] = self._safe_cache_url(ac.get("icon_url", ""), "/cache/achievements/_default_legendary.png")
                achievements.append(ac)

        entry_item = {
            **ICEBREAKER_ENTRY_ITEM,
            "icon_url": self._safe_cache_url(ICEBREAKER_ENTRY_ITEM.get("icon_url", "")),
        }

        boss_cards = []
        for bc in ICEBREAKER_BOSSES_EXTRACT.get("boss_cards", []):
            bc_copy = dict(bc)
            bc_copy["avatar_url"] = self._safe_cache_url(bc_copy.get("avatar_url", ""), "/cache/avatars/wedge.png")
            boss_cards.append(bc_copy)

        engine_spawns = []
        for sp in ICEBREAKER_ENGINE_KEYCARD_SPAWNS:
            u = self._safe_cache_url(sp.get("url", ""), "")
            if u:
                engine_spawns.append({**sp, "url": u})

        audio_tape = {
            **ICEBREAKER_AUDIO_TAPE,
            "items": [
                {**it, "icon_url": self._safe_cache_url(it.get("icon_url", ""))}
                for it in ICEBREAKER_AUDIO_TAPE.get("items", [])
            ],
            "spawn_img": self._safe_cache_url(ICEBREAKER_AUDIO_TAPE.get("spawn_img", ""), ""),
            "intercom_img": self._safe_cache_url(ICEBREAKER_AUDIO_TAPE.get("intercom_img", ""), ""),
        }

        boreas_quests = []
        for q in ds.get_quests(progression_mode="ALL"):
            qt = str(q.get("title", "") or "").lower()
            mp = str(q.get("primary_map", "") or "").lower()
            if "boreas" in qt or "icebreaker" in qt or "icebreaker" in mp:
                boreas_quests.append({
                    "id": int(q.get("id", 0)),
                    "title": q.get("title", ""),
                    "trader_name": q.get("trader_name", "Mechanic"),
                    "primary_map": q.get("primary_map", "Icebreaker"),
                    "is_completed": bool(q.get("is_completed")),
                    "thumb_url": _resolve_quest_thumb(q),
                })

        kit_reward_count = 10 if mode == "pve" else 5
        meta = dict(ICEBREAKER_META)
        meta["game_mode"] = mode
        meta["kit_reward_count"] = kit_reward_count
        meta["banner_url"] = self._safe_cache_url(meta["banner_url"], "/cache/maps/thumbs/icebreaker.webp")
        meta["map_thumb_url"] = self._safe_cache_url(meta["map_thumb_url"], "/cache/maps/icebreaker.png")

        return {
            "meta": meta,
            "access_steps": access_steps,
            "entry_item": entry_item,
            "fare_items": fare_items,
            "boarding_checklist": boarding,
            "party_scaling": ICEBREAKER_PARTY_SCALING,
            "bosses_extract": {
                "boss_cards": boss_cards,
                "heli_fare_en": ICEBREAKER_BOSSES_EXTRACT["heli_fare_en"],
                "heli_fare_es": ICEBREAKER_BOSSES_EXTRACT["heli_fare_es"],
                "no_insurance_en": ICEBREAKER_BOSSES_EXTRACT["no_insurance_en"],
                "no_insurance_es": ICEBREAKER_BOSSES_EXTRACT["no_insurance_es"],
                "zones": bosses_zones,
            },
            "keycards": keycards,
            "engine_keycard_spawns": engine_spawns,
            "audio_tape": audio_tape,
            "walkthrough_steps": walkthrough_steps,
            "quests": boreas_quests,
            "achievements": achievements,
        }

    # --- LIGHTKEEPER & CADENA 'TO THE LIGHT' ---

    def _load_lk_done_ids(self) -> set:
        raw = get_user_preference("lk_ttl_done", "[]", db_path=self._db_path)
        try:
            arr = json.loads(raw or "[]")
            return {str(x) for x in arr} if isinstance(arr, list) else set()
        except Exception:
            return set()

    def get_lightkeeper_data(self) -> Dict[str, Any]:
        ds = self._ds()
        mode = get_active_game_mode(db_path=self._db_path)
        done_ids = self._load_lk_done_ids()
        q_man = _load_manifest("quests")

        step_ref_gallery: Dict[str, List[Dict[str, str]]] = {
            "ttl_01": [
                {"kind": "Marked map · The Lab", "kind_es": "Mapa marcado · The Lab", "caption": "The Lab — Stashing room (O11) & Ventilation Shaft extract", "url": "/cache/lightkeeper/Trust_but_Verify_map.png"},
                {"kind": "Stash spot", "kind_es": "Punto de entrega", "caption": "Server cubicle (O11) — 40s hard drive plant", "url": "/cache/lightkeeper/Trust_but_Verify_location.png"},
                {"kind": "Extraction", "kind_es": "Extracción", "caption": "Ventilation Shaft extract (no backpack)", "url": "/cache/lightkeeper/Labs_Ventilation_Shaft_Extract.png"},
            ],
            "ttl_02": [
                {"kind": "Marked map · Camera", "kind_es": "Mapa marcado · Cámara", "caption": "Customs — Convenience store near bridge", "url": "/cache/lightkeeper/False_Call_Store_Map.png"},
                {"kind": "Stash spot", "kind_es": "Punto de entrega", "caption": "WI-FI Camera on AC unit behind convenience store", "url": "/cache/lightkeeper/False_Call_Camera_Location.png"},
                {"kind": "Marked map · Transit", "kind_es": "Mapa marcado · Tránsito", "caption": "Customs — Shoreline transit zone (yellow flare)", "url": "/cache/lightkeeper/False_Call_Transit_Map.png"},
                {"kind": "Transit spot", "kind_es": "Zona de tránsito", "caption": "Fire yellow flare inside Shoreline transit area", "url": "/cache/lightkeeper/False_Call_Transit.png"},
            ],
            "ttl_03": [
                {"kind": "1 / 3 · Woods (Marked)", "kind_es": "1 / 3 · Woods (Marcado)", "caption": "Woods — Weather station & sawmill guardhouse marked", "url": "/cache/lightkeeper/Clip_Their_Wings_Woods_Map.png"},
                {"kind": "1a · Weather station", "kind_es": "1a · Estación meteo", "caption": "Woods — Jammer at mountain weather station", "url": "/cache/lightkeeper/Clip_Their_Wings_Woods_Weather.png"},
                {"kind": "1b · Sawmill cabin", "kind_es": "1b · Caseta aserradero", "caption": "Woods — Jammer at sawmill brick guardhouse", "url": "/cache/lightkeeper/Clip_Their_Wings_Woods_Guardhouse.png"},
                {"kind": "2 / 3 · Customs (Marked)", "kind_es": "2 / 3 · Customs (Marcado)", "caption": "Customs — Roadside construction 2F marked", "url": "/cache/lightkeeper/Clip_Their_Wings_Customs_Map.png"},
                {"kind": "2a · Construction 2F", "kind_es": "2a · Obra 2do piso", "caption": "Customs — Signal jammer spot on 2F construction", "url": "/cache/lightkeeper/Clip_Their_Wings_Customs_Plant.png"},
                {"kind": "3 / 3 · Shoreline (Marked)", "kind_es": "3 / 3 · Shoreline (Marcado)", "caption": "Shoreline — Health Resort Admin 2F marked", "url": "/cache/lightkeeper/Clip_Their_Wings_Shoreline_Map.png"},
                {"kind": "3a · Resort Admin 2F", "kind_es": "3a · Resort Admin 2F", "caption": "Shoreline — Signal jammer in Admin 2F archives", "url": "/cache/lightkeeper/Clip_Their_Wings_Shoreline_Plant.png"},
            ],
            "ttl_04": [],
            "ttl_05": [],
            "ttl_06": [
                {"kind": "Combat map · The Lab", "kind_es": "Mapa combate · The Lab", "caption": "The Lab — Eliminate 2 PMCs in one raid", "url": "/cache/route_maps/lab.jpg"},
            ],
            "ttl_07": [],
            "ttl_08": [
                {"kind": "1 / 3 · Reserve (RB-BK)", "kind_es": "1 / 3 · Reserve (RB-BK)", "caption": "Reserve — RB-BK marked room marked on map", "url": "/cache/lightkeeper/Other_Side_Reserve_RBBK_Map.png"},
                {"kind": "1b · Reserve (RB-PKPM)", "kind_es": "1b · Reserve (RB-PKPM)", "caption": "Reserve — RB-PKPM underground bunker marked", "url": "/cache/lightkeeper/Other_Side_Reserve_RBPKPM_Map.png"},
                {"kind": "2 / 3 · Streets (Factory)", "kind_es": "2 / 3 · Streets (Factory)", "caption": "Streets — Abandoned Factory marked room on map", "url": "/cache/lightkeeper/Other_Side_Streets_Factory_Map.png"},
                {"kind": "2b · Streets (Chek 13)", "kind_es": "2b · Streets (Chek 13)", "caption": "Streets — Mysterious marked room Chek 13 on map", "url": "/cache/lightkeeper/Other_Side_Streets_Chek13_Map.png"},
                {"kind": "3 / 3 · Customs (Dorm 314)", "kind_es": "3 / 3 · Customs (Dorm 314)", "caption": "Customs — Dorm room 314 marked on map", "url": "/cache/lightkeeper/Other_Side_Customs_Dorms314_Map.png"},
                {"kind": "3b · Dorm 314 door", "kind_es": "3b · Puerta Dorm 314", "caption": "Customs — Dorm 314 marked room entrance", "url": "/cache/lightkeeper/Other_Side_Customs_Dorms314_Door.png"},
            ],
            "ttl_09": [
                {"kind": "1a · Black Chalet map", "kind_es": "1a · Mapa Chalet sur", "caption": "Lighthouse — V3 Flash drive at Black Chalet", "url": "/cache/lightkeeper/Getting_Acquainted_Chalet_Map.png"},
                {"kind": "1b · Chalet laptop", "kind_es": "1b · Laptop Chalet", "caption": "V3 Flash drive spawn on Chalet dining table", "url": "/cache/lightkeeper/Getting_Acquainted_Chalet_Spawn.png"},
                {"kind": "2a · Tennis court map", "kind_es": "2a · Mapa Cancha tenis", "caption": "Lighthouse — V3 Flash drive tent location", "url": "/cache/lightkeeper/Getting_Acquainted_Tennis_Map.png"},
                {"kind": "2b · Tennis tent spawn", "kind_es": "2b · Carpa Tenis", "caption": "V3 Flash drive spawn on table inside tent", "url": "/cache/lightkeeper/Getting_Acquainted_Tennis_Spawn.png"},
                {"kind": "3 · Peninsula bridge", "kind_es": "3 · Puente Península", "caption": "Cross claymore bridge with active Encoded DSP", "url": "/cache/story_chapters/gallery/LightkeeperMap_4b1b6374.jpg"},
                {"kind": "4 · Lighthouse door", "kind_es": "4 · Puerta del Faro", "caption": "Enter Lighthouse tower compound to meet Lightkeeper", "url": "/cache/story_chapters/gallery/Lightkeeper_Area_Door_b053c735.jpg"},
            ],
        }

        prerequisites = [
            {
                "eyebrow_en": "Unlock Lighthouse",
                "eyebrow_es": "Desbloquear Lighthouse",
                "headline": "$8,000",
                "body_en": "Unlock the map during Tour. Learn about Terminal through the Shoreline intercom first.",
                "body_es": "Desbloqueá el mapa durante el capítulo Tour. Hablá primero con el intercomunicador de Shoreline.",
            },
            {
                "eyebrow_en": "Trader loyalty",
                "eyebrow_es": "Lealtad de comerciantes",
                "headline": "LL3",
                "body_en": "Standard traders other than Fence and Ref, per the reworked 1.1.5.0 notes (Therapist, Skier, Peacekeeper, Mechanic, Ragman, Jaeger).",
                "body_es": "Nivel 3 con los comerciantes estándar salvo Fence y Ref según las notas del rework 1.1.5.0.",
            },
            {
                "eyebrow_en": "Speak to Mechanic",
                "eyebrow_es": "Hablar con Mechanic",
                "headline": "Trust but Verify",
                "body_en": "Ask about working with Lightkeeper to begin the questline. Complete To the Light, including Getting Acquainted, and encode the DSP before visiting the peninsula.",
                "body_es": "Preguntá por Lightkeeper para iniciar la cadena. Completá To the Light hasta Getting Acquainted y codificá el DSP antes de cruzar.",
            },
        ]

        ttl_rows = []
        for idx, step in enumerate(TO_THE_LIGHT_QUESTS, start=1):
            row = dict(step)
            fn = q_man.get(_norm_k(step["title"]))
            if fn:
                row["thumb_url"] = f"/cache/quests/{fn}"
            elif "Lighthouse" in step.get("location_label", ""):
                row["thumb_url"] = "/cache/maps/thumbs/lighthouse.webp"
            else:
                row["thumb_url"] = f"/cache/avatars/{step.get('trader', 'mechanic').lower()}.png"
            row["route_num"] = idx
            row["completed"] = step["id"] in done_ids
            refs = []
            for rf in step_ref_gallery.get(step["id"], []):
                safe_u = self._safe_cache_url(rf["url"], "")
                if safe_u:
                    refs.append({**rf, "url": safe_u})
            row["references"] = refs
            ttl_rows.append(row)

        r_tasks = load_route_dataset().get("tasks", {}) or {}
        norm_rt = {_norm_k(k): v for k, v in r_tasks.items()}
        lk_quests = []
        for q in ds.get_quests(progression_mode="ALL"):
            if str(q.get("trader_name", "")).lower() == "lightkeeper" or q.get("is_lightkeeper"):
                q_title = str(q.get("title", "") or "")
                r_task = r_tasks.get(q_title) or norm_rt.get(_norm_k(q_title))
                qmaps = self._build_quest_maps(q, get_quest_tactical_guide(q), {q_title: r_task} if r_task else {})
                maps_labels = [m["map_label"] for m in qmaps]
                pins_count = sum(len(m.get("pins") or []) for m in qmaps)
                lk_quests.append({
                    "id": int(q.get("id", 0)),
                    "title": q_title,
                    "trader_name": q.get("trader_name", "Lightkeeper"),
                    "primary_map": q.get("primary_map", "Lighthouse"),
                    "maps_labels": maps_labels,
                    "maps_label": " · ".join(maps_labels) if maps_labels else q.get("primary_map", "Lighthouse"),
                    "maps_count": len(qmaps),
                    "pins_count": pins_count,
                    "level_req": int(q.get("level_req", 1) or 1),
                    "exp": int(q.get("exp", 0) or 0),
                    "is_completed": bool(q.get("is_completed")),
                    "thumb_url": _resolve_quest_thumb(q),
                    "objectives_lines": q.get("objectives_lines", [])[:6],
                    "rewards_lines": q.get("rewards_lines", [])[:5],
                    "wiki_url": q.get("wiki_url", ""),
                })

        rewards = []
        for r in LIGHTKEEPER_UNLOCK_REWARDS:
            rc = dict(r)
            rc["icon_url"] = self._safe_cache_url(rc.get("icon_url", ""), "/cache/avatars/lightkeeper.png")
            rewards.append(rc)

        meta = dict(LIGHTKEEPER_META)
        meta["game_mode"] = mode
        meta["patch_note"] = "The reworked access chain introduced in patch 1.1.5.0."
        meta["patch_note_es"] = "Cadena de acceso rediseñada introducida en el parche 1.1.5.0."
        return {
            "meta": meta,
            "prerequisites": prerequisites,
            "to_the_light": ttl_rows,
            "quests": lk_quests,
            "rewards": rewards,
        }

    def toggle_lightkeeper_step(self, step_id: str) -> Dict[str, Any]:
        sid = str(step_id or "")
        done_ids = self._load_lk_done_ids()
        if sid in done_ids:
            done_ids.remove(sid)
            new_state = False
        else:
            done_ids.add(sid)
            new_state = True
        set_user_preference("lk_ttl_done", json.dumps(sorted(done_ids)), db_path=self._db_path)
        return {"ok": True, "step_id": sid, "completed": new_state}

    # --- TERMINAL (CAPÍTULO FINAL & 4 FINALES) ---

    def get_terminal_data(self) -> Dict[str, Any]:
        ds = self._ds()
        mode = get_active_game_mode(db_path=self._db_path)
        endings_done = sorted(self._load_story_endings_done())
        chapters = ds.get_wiki_story_chapters()
        ticket = next((c for c in chapters if str(c.get("title", "")).strip().lower() == "the ticket"), {})
        raw_steps = ticket.get("guide_steps", []) or []

        def _fmt_steps(tag: str) -> List[Dict[str, Any]]:
            out = []
            for st in raw_steps:
                t = str(st.get("title", "") or "")
                if tag in t.upper():
                    t_es = str(st.get("title_es", "") or "") or t
                    walk_en = str(st.get("walkthrough_en", "") or st.get("text", "") or "")
                    walk_es = str(st.get("walkthrough_es", "") or "") or walk_en
                    gal = []
                    for im in (st.get("gallery") or []):
                        ic = dict(im)
                        if ic.get("file"):
                            u = self._safe_cache_url(f"/cache/story_chapters/gallery/{ic['file']}", "")
                            if u:
                                ic["url"] = u
                                gal.append(ic)
                    out.append({
                        "title": t.replace(tag, "").strip(),
                        "title_es": t_es.replace(tag, "").strip(),
                        "raw_title": t,
                        "text": walk_es or walk_en,
                        "walkthrough_en": walk_en,
                        "walkthrough_es": walk_es,
                        "conditions": st.get("conditions", []) or [],
                        "bullets": st.get("bullets", []),
                        "gallery": gal,
                    })
            return out

        terminal_steps = _fmt_steps("[TERMINAL]")

        def _resolve_gal(arr: List[Dict[str, Any]]) -> List[Dict[str, str]]:
            out_g = []
            for im in (arr or []):
                fn = im.get("file", "")
                u = self._safe_cache_url(f"/cache/story_chapters/gallery/{fn}", "")
                if u:
                    out_g.append({
                        "url": u,
                        "caption_en": im.get("caption_en", im.get("caption", "")),
                        "caption_es": im.get("caption_es", im.get("caption", "")),
                    })
            return out_g

        walkthrough_stages = []
        for st in TERMINAL_WALKTHROUGH_STAGES:
            sc = dict(st)
            sc["maps"] = _resolve_gal(st.get("maps", []))
            sc["screenshots"] = _resolve_gal(st.get("screenshots", []))
            sc["extra_gallery"] = _resolve_gal(st.get("extra_gallery", []))
            walkthrough_stages.append(sc)

        warnings_loadout = [
            {**it, "icon_url": self._safe_cache_url(it.get("icon_url", ""))}
            for it in TERMINAL_WARNINGS.get("loadout_items", [])
        ]

        keys_out = []
        for k in TERMINAL_KEYS:
            kc = dict(k)
            kc["icon_url"] = self._safe_cache_url(kc.get("icon_url", ""))
            kc["images"] = [
                u for u in (self._safe_cache_url(img, "") for img in k.get("images", [])) if u
            ]
            keys_out.append(kc)

        all_achs = (self.get_pmc_systems_data() or {}).get("achievements", []) if hasattr(self, "get_pmc_systems_data") else []
        ach_by_id = {str(a.get("id", "")): a for a in all_achs}

        endings: Dict[str, Any] = {}
        ending_achievements: List[Dict[str, Any]] = []
        for em in TERMINAL_ENDINGS_META:
            eid = em["id"]
            ach_key = em["ach_id_pve"] if mode == "pve" else em["ach_id_pvp"]
            ach = ach_by_id.get(ach_key) or ach_by_id.get(em["ach_id_pvp"])
            if ach:
                ac = dict(ach)
                ac["icon_url"] = self._safe_cache_url(ac.get("icon_url", ""), "/cache/achievements/_default_legendary.png")
                ac["ending_id"] = eid
                ac["ending_color"] = em["color"]
                ending_achievements.append(ac)
            endings[eid] = {
                **em,
                "entry_item_icon": self._safe_cache_url(em.get("entry_item_icon", "")),
                "achieved": eid in endings_done,
                "steps": _fmt_steps(em["tag"]),
            }

        meta = dict(TERMINAL_META)
        meta["game_mode"] = mode
        meta["banner_url"] = self._safe_cache_url(meta["banner_url"], "/cache/maps/thumbs/shoreline.webp")
        meta["entry_map_url"] = self._safe_cache_url(meta["entry_map_url"], "/cache/maps/thumbs/shoreline.webp")
        meta["access_es"] = "Tarjeta RFID / Carta + The Ticket · Acceso por torre de vigilancia de Shoreline (21:00–06:00)"
        meta["access_en"] = "Encoded RFID / Letter + The Ticket · Shoreline Harbor Watchtower (21:00–06:00)"

        return {
            "meta": meta,
            "toc_stages": TERMINAL_TOC_STAGES,
            "warnings": {
                **TERMINAL_WARNINGS,
                "loadout_items": warnings_loadout,
            },
            "zubr_table": TERMINAL_ZUBR_TABLE,
            "keys": keys_out,
            "walkthrough_stages": walkthrough_stages,
            "terminal_steps": terminal_steps,
            "ending_achievements": ending_achievements,
            "endings": endings,
            "endings_done": endings_done,
            "endings_total": len(TERMINAL_ENDINGS_META),
        }
