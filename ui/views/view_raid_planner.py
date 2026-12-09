"""
TarkovScope - Vista Raid Planner (Estilo TarkovIndex)
Unifica el Planner de Progresión (Metas -> Secuencia de Raids) y el Quest Tracker
(Mapa + Spawn -> Ruta Óptima) en una sola vista moderna, responsiva y libre de solapamientos.
"""
import json
import logging
import threading
import tkinter as tk
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

import customtkinter as ctk

from core.config import THEME
from core.datastore import get_datastore
from core.game_mode import GAME_MODE_META, get_active_game_mode
from core.i18n import t_ui
from core.progression_goals import GOAL_LABELS, GOAL_TYPES, quest_names, resolve_goals
from core.progression_plan_store import (
    drop_task_objectives,
    effective_reputation,
    get_completed_quest_keys,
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
from core.progression_planner import ANYWHERE, PlannerState, RaidPlan, Selection, build_raid_plan, select_quests
from core.quest_route_data import (
    APP_MAP_LABELS,
    OBJECTIVE_TYPE_LABELS,
    PLANNABLE_TRADERS,
    get_route_maps,
    get_tasks_for_map,
    load_route_dataset,
    normalize_quest_name,
    objective_label,
)
from core.quest_route_planner import RoutePlan, Stop, plan_route, rank_spawns
from core.route_map_renderer import render_route_map, world_to_view
from core.user_data import get_user_preference, set_user_preference
from ui.components import (
    EmptyStateCard,
    KpiTile,
    ResponsiveGrid,
    SectionHeroCard,
    SegmentedBar,
    TarkovPage,
    attach_dynamic_wrap,
)
from ui.theme import get_accent_ink, ui_font

logger = logging.getLogger("TarkovScope.RaidPlanner")

RAIDS_PAGE = 8
QUEST_ROWS_PER_BATCH = 15
PREF_ACTIVE = "quest_tracker_active"
PREF_MAP = "quest_tracker_map"

OFFRAID_LABELS = {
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
TYPE_BY_LABEL = {label: key for key, label in GOAL_TYPES}


def _map_label(key: str) -> str:
    return t_ui("Cualquier mapa", "Any map") if key == ANYWHERE else APP_MAP_LABELS.get(key, key)


def _auto_spawn_label() -> str:
    return t_ui("★ Elegir el mejor spawn", "★ Pick best spawn")


def _tip_text() -> str:
    return t_ui(
        "Tip: hacé clic sobre tu punto de aparición en el mapa para fijar ese spawn.",
        "Tip: click on your spawn point on the map to select that spawn.",
    )


class ViewRaidPlanner(TarkovPage):
    """Vista unificada de Planeo de Raid: Plan de Progresión + Ruta de Incursión."""

    RAIDS_FIRST_PASS = 3
    RAIDS_PER_BATCH = 2

    def __init__(
        self,
        master,
        on_back: Optional[Callable[[], None]] = None,
        back_label: str = "",
        initial_subview: str = "progression",
        **kwargs,
    ):
        super().__init__(
            master,
            section_title="Raid Planner",
            on_back=on_back,
            back_label=back_label,
            **kwargs,
        )
        self._subview: str = initial_subview if initial_subview in ("progression", "route") else "progression"

        # Estado Plan de Progresión
        self.progression: Dict[str, Any] = {}
        self.cfg: Dict[str, Any] = load_config()
        self.progress: Dict[str, Set[str]] = load_progress()
        self.selection: Optional[Selection] = None
        self.plan: Optional[RaidPlan] = None
        self.show_all_raids: bool = False
        self._prog_token: int = 0
        self._prog_render_token: int = 0
        self._debounce_id: Optional[str] = None
        self._last_signature: Optional[tuple] = None
        self.goal_rows: List[Dict[str, Any]] = []
        self.rep_entries: Dict[str, ctk.CTkEntry] = {}
        self._quest_names: List[str] = []
        self._goals = None
        self._prog_content: Optional[ctk.CTkFrame] = None

        # Estado Ruta de Incursión
        self.dataset: Dict[str, Any] = {}
        self.maps: List[Dict[str, Any]] = []
        self.map_key: str = ""
        self.active: Set[str] = self._load_active()
        self.completed_keys: Set[str] = set()
        self.spawn_index: int = -1
        self.only_active = ctk.BooleanVar(value=False)
        self.hide_completed = ctk.BooleanVar(value=False)
        self.zoom_route = ctk.BooleanVar(value=True)
        self._route_render_token: int = 0
        self._route_list_token: int = 0
        self._search_after: Optional[str] = None
        self._resize_after: Optional[str] = None
        self._view: Optional[Dict[str, Any]] = None
        self._ctk_img: Optional[ctk.CTkImage] = None
        self._map_render_size: Tuple[int, int] = (780, 520)
        self.faction: str = self.cfg.get("faction", "BEAR") or "BEAR"

        self._build_ui()
        self.set_subview(self._subview, initial=True)
        self.reload_data()

    # ------------------------------------------------------------------ UI Base
    def _build_ui(self) -> None:
        mode_title = GAME_MODE_META.get(get_active_game_mode(), {}).get("title", "PvP")
        self.hero = SectionHeroCard(
            self.body,
            icon="🎯",
            eyebrow=f"{t_ui('OPERACIONES / PLANEO DE RAID', 'OPERATIONS / RAID PLANNING')}  ·  {mode_title.upper()}",
            title="Raid Planner",
            subtitle=t_ui(
                "Planificá tus metas de progresión por secuencia de raids y trazá la ruta óptima desde tu spawn hasta la extracción.",
                "Plan your progression goals by raid sequence and trace the optimal route from spawn to extract.",
            ),
            meta_text=t_ui(
                "Sincronizado con tus misiones completadas · Fuentes: Wiki oficial y tarkov.dev",
                "Synced with your completed quests · Sources: Official Wiki & tarkov.dev",
            ),
        )
        self.hero.grid(row=0, column=0, pady=(0, 14), sticky="ew")

        self.subview_bar = SegmentedBar(
            self.hero.right_slot,
            items=[
                ("progression", t_ui("📋 Plan de Progresión", "📋 Progression Plan")),
                ("route", t_ui("🧭 Ruta de Incursión", "🧭 Raid Route")),
            ],
            active_key=self._subview,
            on_change=self.set_subview,
        )
        self.subview_bar.grid(row=0, column=0, sticky="e")

        self.subview_host = ctk.CTkFrame(self.body, fg_color="transparent")
        self.subview_host.grid(row=1, column=0, sticky="nsew")
        self.subview_host.grid_columnconfigure(0, weight=1)
        self.subview_host.grid_rowconfigure(0, weight=1)

        self._build_progression_subview()
        self._build_route_subview()

    def set_subview(self, subview: str, initial: bool = False) -> None:
        target = subview if subview in ("progression", "route") else "progression"
        self._subview = target
        self.subview_bar.set_active(target)
        if target == "progression":
            self.route_container.grid_remove()
            self.prog_container.grid(row=0, column=0, sticky="nsew")
            if not initial:
                self.on_tab_activated()
        else:
            self.prog_container.grid_remove()
            self.route_container.grid(row=0, column=0, sticky="nsew")
            if not initial:
                self.on_tab_activated()
                self.after(30, self._maybe_update_map_size)

    # ------------------------------------------------------------------ Subvista A: Plan de Progresión
    def _build_progression_subview(self) -> None:
        self.prog_container = ctk.CTkFrame(self.subview_host, fg_color="transparent")
        self.prog_container.grid_columnconfigure(0, weight=0, minsize=336)
        self.prog_container.grid_columnconfigure(1, weight=1)
        self.prog_container.grid_rowconfigure(0, weight=1)

        # Panel izquierdo: Configuración & Metas
        side = ctk.CTkFrame(
            self.prog_container,
            width=336,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
        )
        side.grid(row=0, column=0, padx=(0, 14), sticky="new")
        side.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            side,
            text=t_ui("CONFIGURACIÓN Y METAS", "SETUP & GOALS"),
            font=ui_font(12, "bold"),
            text_color=THEME["accent_gold"],
            anchor="w",
        ).grid(row=0, column=0, padx=16, pady=(14, 2), sticky="w")

        desc_lbl = ctk.CTkLabel(
            side,
            text=t_ui(
                "Elegí tus metas y calculamos un plan unificado de raids.",
                "Pick your goals and we build one unified raid plan.",
            ),
            font=ui_font(12),
            text_color=THEME["text_muted"],
            justify="left",
            anchor="w",
        )
        desc_lbl.grid(row=1, column=0, padx=16, pady=(0, 10), sticky="ew")
        attach_dynamic_wrap(desc_lbl, side, horizontal_pad=32, min_wrap=220)

        # Facción y Nivel en filas grid limpias
        fac_row = ctk.CTkFrame(side, fg_color="transparent")
        fac_row.grid(row=2, column=0, padx=16, pady=4, sticky="ew")
        fac_row.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            fac_row, text=t_ui("Facción", "Faction"), font=ui_font(13, "bold"), text_color=THEME["text_main"]
        ).grid(row=0, column=0, sticky="w")
        self.faction_seg = ctk.CTkSegmentedButton(
            fac_row,
            values=["BEAR", "USEC"],
            font=ui_font(12, "bold"),
            fg_color=THEME["bg_inset"],
            selected_color=THEME["accent_gold"],
            selected_hover_color=THEME["accent_yellow"],
            unselected_color=THEME["bg_row"],
            text_color=THEME["text_main"],
            command=lambda _v: self._config_changed(),
        )
        self.faction_seg.grid(row=0, column=1, sticky="e")
        self.faction_seg.set(self.cfg.get("faction", "BEAR"))

        lvl_row = ctk.CTkFrame(side, fg_color="transparent")
        lvl_row.grid(row=3, column=0, padx=16, pady=4, sticky="ew")
        lvl_row.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            lvl_row, text=t_ui("Nivel de jugador", "Player level"), font=ui_font(13, "bold"), text_color=THEME["text_main"]
        ).grid(row=0, column=0, sticky="w")
        self.level_entry = ctk.CTkEntry(
            lvl_row,
            width=68,
            font=ui_font(13, "bold"),
            justify="center",
            fg_color=THEME["bg_inset"],
            border_color=THEME["border"],
            text_color=THEME["text_main"],
        )
        self.level_entry.grid(row=0, column=1, sticky="e")
        self.level_entry.insert(0, str(self.cfg.get("player_level", 1)))
        self.level_entry.bind("<FocusOut>", lambda _e: self._config_changed())
        self.level_entry.bind("<Return>", lambda _e: self._config_changed())

        ctk.CTkFrame(side, height=1, fg_color=THEME["border_soft"]).grid(
            row=4, column=0, padx=16, pady=(10, 10), sticky="ew"
        )

        ctk.CTkLabel(
            side, text=t_ui("METAS ACTIVAS", "ACTIVE GOALS"), font=ui_font(11, "bold"), text_color=THEME["accent_gold"]
        ).grid(row=5, column=0, padx=16, pady=(0, 6), sticky="w")

        self.goals_frame = ctk.CTkFrame(side, fg_color="transparent")
        self.goals_frame.grid(row=6, column=0, padx=12, sticky="ew")
        self.goals_frame.grid_columnconfigure(0, weight=1)

        btn_row = ctk.CTkFrame(side, fg_color="transparent")
        btn_row.grid(row=7, column=0, padx=16, pady=(8, 4), sticky="ew")
        btn_row.grid_columnconfigure(0, weight=1)
        btn_row.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            btn_row,
            text=t_ui("+ Agregar meta", "+ Add goal"),
            font=ui_font(12, "bold"),
            height=34,
            corner_radius=8,
            fg_color=THEME["bg_row"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border_alt"],
            text_color=THEME["text_main"],
            command=self._add_goal,
        ).grid(row=0, column=0, padx=(0, 4), sticky="ew")

        self.calc_btn = ctk.CTkButton(
            btn_row,
            text=t_ui("Calcular plan", "Calculate"),
            font=ui_font(12, "bold"),
            height=34,
            corner_radius=8,
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_yellow"],
            text_color=get_accent_ink(),
            command=self._config_changed,
        )
        self.calc_btn.grid(row=0, column=1, padx=(4, 0), sticky="ew")

        ctk.CTkFrame(side, height=1, fg_color=THEME["border_soft"]).grid(
            row=8, column=0, padx=16, pady=(12, 10), sticky="ew"
        )

        ctk.CTkLabel(
            side,
            text=t_ui("REPUTACIÓN ACTUAL (OPCIONAL)", "CURRENT REPUTATION (OPTIONAL)"),
            font=ui_font(11, "bold"),
            text_color=THEME["accent_gold"],
            anchor="w",
        ).grid(row=9, column=0, padx=16, pady=(0, 2), sticky="w")

        rep_hint = ctk.CTkLabel(
            side,
            text=t_ui(
                "Vacío = estimado por quests hechas. Si cargás tu rep del juego, suma desde ahí.",
                "Blank = estimated from completed quests. Enter in-game rep to add from there.",
            ),
            font=ui_font(11),
            text_color=THEME["text_dim"],
            justify="left",
            anchor="w",
        )
        rep_hint.grid(row=10, column=0, padx=16, pady=(0, 8), sticky="ew")
        attach_dynamic_wrap(rep_hint, side, horizontal_pad=32, min_wrap=220)

        reps = ctk.CTkFrame(side, fg_color="transparent")
        reps.grid(row=11, column=0, padx=14, sticky="ew")
        reps.grid_columnconfigure(0, weight=1, uniform="repcol")
        reps.grid_columnconfigure(1, weight=1, uniform="repcol")

        for i, trader in enumerate(PLANNABLE_TRADERS):
            cell = ctk.CTkFrame(reps, fg_color="transparent")
            cell.grid(row=i // 2, column=i % 2, padx=3, pady=3, sticky="ew")
            cell.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                cell,
                text=trader,
                anchor="w",
                font=ui_font(11, "bold"),
                text_color=THEME["text_muted"],
            ).grid(row=0, column=0, padx=(0, 4), sticky="w")
            e = ctk.CTkEntry(
                cell,
                width=58,
                height=26,
                font=ui_font(11),
                justify="center",
                placeholder_text="auto",
                fg_color=THEME["bg_inset"],
                border_color=THEME["border"],
                text_color=THEME["text_main"],
            )
            info = self.cfg.get("reps", {}).get(trader)
            if info:
                e.insert(0, f"{float(info['rep']):.2f}")
            e.grid(row=0, column=1, sticky="e")
            e.bind("<FocusOut>", lambda _e: self._config_changed())
            e.bind("<Return>", lambda _e: self._config_changed())
            self.rep_entries[trader] = e

        self.sync_lbl = ctk.CTkLabel(
            side,
            text="",
            font=ui_font(11),
            text_color=THEME["text_dim"],
            justify="left",
            anchor="w",
        )
        self.sync_lbl.grid(row=12, column=0, padx=16, pady=(10, 14), sticky="ew")
        attach_dynamic_wrap(self.sync_lbl, side, horizontal_pad=32, min_wrap=220)

        # Panel derecho: Plan calculado
        self.prog_main = ctk.CTkFrame(
            self.prog_container,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
        )
        self.prog_main.grid(row=0, column=1, sticky="nsew")
        self.prog_main.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------ Subvista B: Ruta de Incursión
    def _build_route_subview(self) -> None:
        self.route_container = ctk.CTkFrame(self.subview_host, fg_color="transparent")
        self.route_container.grid_columnconfigure(0, weight=0, minsize=330)
        self.route_container.grid_columnconfigure(1, weight=1)
        self.route_container.grid_rowconfigure(0, weight=1)

        # Lateral izquierdo: Mapa + Quests del mapa
        side = ctk.CTkFrame(
            self.route_container,
            width=330,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
        )
        side.grid(row=0, column=0, padx=(0, 14), sticky="nsew")
        side.grid_propagate(False)
        side.grid_columnconfigure(0, weight=1)
        side.grid_rowconfigure(6, weight=1)

        ctk.CTkLabel(
            side,
            text=t_ui("QUESTS EN EL MAPA", "MAP QUESTS"),
            font=ui_font(12, "bold"),
            text_color=THEME["accent_gold"],
            anchor="w",
        ).grid(row=0, column=0, padx=16, pady=(14, 2), sticky="w")

        route_desc = ctk.CTkLabel(
            side,
            text=t_ui(
                "Marcá tus quests activas y calculamos la ruta más corta hasta la extracción.",
                "Select active quests and we compute the shortest path to extraction.",
            ),
            font=ui_font(12),
            text_color=THEME["text_muted"],
            justify="left",
            anchor="w",
        )
        route_desc.grid(row=1, column=0, padx=16, pady=(0, 8), sticky="ew")
        attach_dynamic_wrap(route_desc, side, horizontal_pad=32, min_wrap=220)

        self.map_menu = ctk.CTkOptionMenu(
            side,
            values=["—"],
            command=self._on_map_menu,
            font=ui_font(13, "bold"),
            fg_color=THEME["bg_row"],
            button_color=THEME["accent_gold"],
            button_hover_color=THEME["accent_yellow"],
            text_color=THEME["text_main"],
            dropdown_fg_color=THEME["bg_card"],
            dropdown_hover_color=THEME["bg_card_hover"],
            dropdown_font=ui_font(12),
            height=34,
        )
        self.map_menu.grid(row=2, column=0, padx=14, pady=(0, 8), sticky="ew")

        self.search_entry = ctk.CTkEntry(
            side,
            placeholder_text=t_ui("Buscar quest...", "Search quest..."),
            font=ui_font(12),
            height=32,
            fg_color=THEME["bg_inset"],
            border_color=THEME["border"],
            text_color=THEME["text_main"],
        )
        self.search_entry.grid(row=3, column=0, padx=14, pady=(0, 6), sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda _e: self._on_search_key())

        opts = ctk.CTkFrame(side, fg_color="transparent")
        opts.grid(row=4, column=0, padx=14, pady=(2, 4), sticky="ew")
        opts.grid_columnconfigure(0, weight=1)
        opts.grid_columnconfigure(1, weight=1)
        ctk.CTkCheckBox(
            opts,
            text=t_ui("Solo activas", "Active only"),
            variable=self.only_active,
            command=self._populate_quests,
            font=ui_font(11, "bold"),
            text_color=THEME["text_main"],
            fg_color=THEME["accent_gold"],
            checkmark_color=get_accent_ink(),
            height=22,
            width=22,
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkCheckBox(
            opts,
            text=t_ui("Ocultar hechas", "Hide done"),
            variable=self.hide_completed,
            command=self._populate_quests,
            font=ui_font(11, "bold"),
            text_color=THEME["text_muted"],
            fg_color=THEME["accent_green"],
            checkmark_color=get_accent_ink(),
            height=22,
            width=22,
        ).grid(row=0, column=1, sticky="e")

        self.count_lbl = ctk.CTkLabel(
            side, text="", font=ui_font(11, "bold"), text_color=THEME["text_dim"], anchor="w"
        )
        self.count_lbl.grid(row=5, column=0, padx=16, pady=(2, 4), sticky="w")

        self.quest_scroll = ctk.CTkScrollableFrame(
            side,
            height=520,
            fg_color="transparent",
            scrollbar_button_color=THEME["border"],
            scrollbar_button_hover_color=THEME["accent_gold"],
        )
        self.quest_scroll.grid(row=6, column=0, padx=6, pady=(0, 12), sticky="nsew")
        self.quest_scroll.grid_columnconfigure(0, weight=1)

        # Panel derecho: Controles Spawn + Mapa + Pasos
        self.route_main = ctk.CTkFrame(
            self.route_container,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
        )
        self.route_main.grid(row=0, column=1, sticky="nsew")
        self.route_main.grid_columnconfigure(0, weight=1)
        self.route_main.bind("<Configure>", self._on_route_main_resize, add="+")

        bar = ctk.CTkFrame(self.route_main, fg_color="transparent")
        bar.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")
        bar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            bar, text="Spawn:", font=ui_font(13, "bold"), text_color=THEME["text_main"]
        ).grid(row=0, column=0, padx=(0, 8), sticky="w")

        self.spawn_menu = ctk.CTkOptionMenu(
            bar,
            values=[_auto_spawn_label()],
            command=self._on_spawn_menu,
            font=ui_font(12, "bold"),
            fg_color=THEME["bg_row"],
            button_color=THEME["accent_green"],
            button_hover_color=THEME["green_light"],
            text_color=THEME["text_main"],
            dropdown_fg_color=THEME["bg_card"],
            dropdown_hover_color=THEME["bg_card_hover"],
            dropdown_font=ui_font(12),
            height=32,
        )
        self.spawn_menu.grid(row=0, column=1, padx=(0, 12), sticky="ew")

        ctk.CTkCheckBox(
            bar,
            text=t_ui("Zoom a la ruta", "Zoom to route"),
            variable=self.zoom_route,
            command=self._recalculate_route,
            font=ui_font(12, "bold"),
            text_color=THEME["text_main"],
            fg_color=THEME["accent_gold"],
            checkmark_color=get_accent_ink(),
            height=22,
            width=22,
        ).grid(row=0, column=2, padx=(0, 12), sticky="e")

        self.status_lbl = ctk.CTkLabel(
            bar, text="", font=ui_font(11, "bold"), text_color=THEME["accent_green"], anchor="e"
        )
        self.status_lbl.grid(row=0, column=3, sticky="e")

        self.tip_lbl = ctk.CTkLabel(
            self.route_main,
            text=_tip_text(),
            font=ui_font(12),
            text_color=THEME["text_dim"],
            justify="left",
            anchor="w",
        )
        self.tip_lbl.grid(row=1, column=0, padx=16, pady=(0, 6), sticky="ew")
        attach_dynamic_wrap(self.tip_lbl, self.route_main, horizontal_pad=32, min_wrap=280)

        self.map_lbl = ctk.CTkLabel(
            self.route_main,
            text="",
            fg_color=THEME["bg_inset"],
            corner_radius=10,
            cursor="crosshair",
        )
        self.map_lbl.grid(row=2, column=0, padx=16, pady=6)
        self.map_lbl.bind("<Button-1>", self._on_map_click)

        self.steps_frame = ctk.CTkFrame(self.route_main, fg_color="transparent")
        self.steps_frame.grid(row=3, column=0, padx=16, pady=(8, 18), sticky="ew")
        self.steps_frame.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------ Metas (Progresión)
    def _render_goals(self) -> None:
        for w in self.goals_frame.winfo_children():
            w.destroy()
        self.goal_rows = []
        for i, goal in enumerate(self.cfg.get("goals", [])):
            kind = goal.get("type", "trader")
            box = ctk.CTkFrame(
                self.goals_frame,
                fg_color=THEME["bg_row"],
                corner_radius=9,
                border_width=1,
                border_color=THEME["border"],
            )
            box.grid(row=i, column=0, sticky="ew", pady=4)
            box.grid_columnconfigure(0, weight=1)

            type_menu = ctk.CTkOptionMenu(
                box,
                values=[label for _k, label in GOAL_TYPES],
                font=ui_font(12, "bold"),
                fg_color=THEME["btn_surface"],
                button_color=THEME["accent_gold"],
                button_hover_color=THEME["accent_yellow"],
                text_color=THEME["text_main"],
                dropdown_fg_color=THEME["bg_card"],
                dropdown_font=ui_font(12),
                command=lambda label, idx=i: self._change_type(idx, label),
            )
            type_menu.set(GOAL_LABELS.get(kind, GOAL_LABELS["trader"]))
            type_menu.grid(row=0, column=0, padx=(8, 4), pady=(8, 4), sticky="ew")

            ctk.CTkButton(
                box,
                text="✕",
                width=28,
                height=28,
                font=ui_font(12, "bold"),
                fg_color="transparent",
                hover_color=THEME["btn_hover"],
                text_color=THEME["accent_red"],
                command=lambda idx=i: self._remove_goal(idx),
            ).grid(row=0, column=1, padx=(2, 6), pady=(8, 4))

            row: Dict[str, Any] = {"type": kind, "menu": type_menu}
            body = ctk.CTkFrame(box, fg_color="transparent")
            body.grid(row=1, column=0, columnspan=2, padx=8, pady=(0, 8), sticky="ew")
            body.grid_columnconfigure(0, weight=1)

            if kind == "trader":
                trader_menu = ctk.CTkOptionMenu(
                    body,
                    values=PLANNABLE_TRADERS,
                    width=130,
                    font=ui_font(12, "bold"),
                    fg_color=THEME["btn_surface"],
                    button_color=THEME["accent_gold"],
                    button_hover_color=THEME["accent_yellow"],
                    text_color=THEME["text_main"],
                    dropdown_fg_color=THEME["bg_card"],
                    dropdown_font=ui_font(12),
                    command=lambda _v: self._config_changed(),
                )
                trader_menu.set(goal.get("trader", "Prapor"))
                trader_menu.grid(row=0, column=0, padx=(0, 6), sticky="w")

                ll_seg = ctk.CTkSegmentedButton(
                    body,
                    values=["LL2", "LL3", "LL4"],
                    font=ui_font(11, "bold"),
                    fg_color=THEME["bg_inset"],
                    selected_color=THEME["accent_green"],
                    selected_hover_color=THEME["green_light"],
                    unselected_color=THEME["btn_surface"],
                    text_color=THEME["text_main"],
                    command=lambda _v: self._config_changed(),
                )
                ll_seg.set(f"LL{max(2, min(4, int(goal.get('level', 2))))}")
                ll_seg.grid(row=0, column=1, sticky="e")
                row.update(trader=trader_menu, level=ll_seg)
            elif kind == "quest":
                entry = ctk.CTkEntry(
                    body,
                    font=ui_font(12),
                    placeholder_text=t_ui("Nombre de la quest (Enter)", "Quest name (Enter)"),
                    fg_color=THEME["bg_inset"],
                    border_color=THEME["border"],
                    text_color=THEME["text_main"],
                )
                if goal.get("name"):
                    entry.insert(0, goal["name"])
                entry.grid(row=0, column=0, sticky="ew")
                entry.bind("<Return>", lambda _e: self._config_changed())
                entry.bind("<FocusOut>", lambda _e: self._config_changed())
                row["name"] = entry
            else:
                info_lbl = ctk.CTkLabel(
                    body,
                    text=self._goal_description(kind),
                    font=ui_font(11),
                    text_color=THEME["text_muted"],
                    justify="left",
                    anchor="w",
                )
                info_lbl.grid(row=0, column=0, sticky="ew")
                attach_dynamic_wrap(info_lbl, box, horizontal_pad=24, min_wrap=200)

            self.goal_rows.append(row)

    def _goal_description(self, kind: str) -> str:
        special = self.progression.get("goals", {})
        if kind == "kappa" and special.get("kappa"):
            k = special["kappa"]
            return (
                f"{', '.join(k['traders'])} en LL{k['level']}; quests: {', '.join(k['quest_names'])}; "
                f"nivel {k['player_level']}."
            )
        if kind == "lightkeeper" and special.get("lightkeeper"):
            lk = special["lightkeeper"]
            return f"Para habilitar {lk['quest']}: {', '.join(lk['quest_names'])}."
        return t_ui("Sin datos: sincronizá la base de datos.", "No data: sync the database.")

    def _match_quest(self, text: str) -> str:
        key = normalize_quest_name(text)
        if not key:
            return ""
        for n in self._quest_names:
            if normalize_quest_name(n) == key:
                return n
        for n in self._quest_names:
            if normalize_quest_name(n).startswith(key):
                return n
        for n in self._quest_names:
            if key in normalize_quest_name(n):
                return n
        return text.strip()

    def _add_goal(self) -> None:
        self._read_form()
        used = {g.get("trader") for g in self.cfg["goals"] if g.get("type") == "trader"}
        trader = next((t for t in PLANNABLE_TRADERS if t not in used), "Prapor")
        self.cfg["goals"].append({"type": "trader", "trader": trader, "level": 2})
        self._render_goals()
        self._config_changed()

    def _remove_goal(self, idx: int) -> None:
        self._read_form()
        if 0 <= idx < len(self.cfg["goals"]):
            self.cfg["goals"].pop(idx)
        self._render_goals()
        self._config_changed()

    def _change_type(self, idx: int, label: str) -> None:
        self._read_form()
        kind = TYPE_BY_LABEL.get(label, "trader")
        if 0 <= idx < len(self.cfg["goals"]):
            self.cfg["goals"][idx] = (
                {"type": kind, "trader": "Prapor", "level": 2} if kind == "trader" else {"type": kind}
            )
        self._render_goals()
        self._config_changed()

    def _read_form(self) -> None:
        self.cfg["faction"] = self.faction_seg.get() or "BEAR"
        self.faction = self.cfg["faction"]
        try:
            self.cfg["player_level"] = max(1, min(79, int(self.level_entry.get().strip())))
        except ValueError:
            pass
        goals = []
        for row in self.goal_rows:
            kind = row["type"]
            if kind == "trader":
                goals.append(
                    {
                        "type": "trader",
                        "trader": row["trader"].get(),
                        "level": int(row["level"].get().replace("LL", "") or 2),
                    }
                )
            elif kind == "quest":
                name = self._match_quest(row["name"].get())
                if name and name != row["name"].get():
                    row["name"].delete(0, "end")
                    row["name"].insert(0, name)
                goals.append({"type": "quest", "name": name})
            else:
                goals.append({"type": kind})
        if self.goal_rows or not self.cfg.get("goals"):
            self.cfg["goals"] = goals
        for trader, entry in self.rep_entries.items():
            set_manual_reputation(self.cfg, trader, parse_float(entry.get()), self.progress["done"])

    def _config_changed(self) -> None:
        self._read_form()
        save_config(self.cfg)
        if self._debounce_id is not None:
            try:
                self.after_cancel(self._debounce_id)
            except Exception:
                pass
        self.calc_btn.configure(text=t_ui("Calculando…", "Calculating…"))
        self._debounce_id = self.after(220, self._debounced_recalc)

    def _debounced_recalc(self) -> None:
        self._debounce_id = None
        self._recalculate_progression()

    # ------------------------------------------------------------------ Carga & Sincronización
    def reload_data(self, force: bool = False) -> None:
        if not self.winfo_exists():
            return
        mode_title = GAME_MODE_META.get(get_active_game_mode(), {}).get("title", "PvP")
        self.hero.eyebrow_lbl.configure(
            text=f"{t_ui('OPERACIONES / PLANEO DE RAID', 'OPERATIONS / RAID PLANNING')}  ·  {mode_title.upper()}"
        )

        # Recargar preferencias del perfil actual (importante tras cambiar PvP/PvE/Seasonal)
        self.cfg = load_config()
        self.progress = load_progress()
        self._last_signature = None
        self.selection = None
        self.plan = None
        self.faction_seg.set(self.cfg.get("faction", "BEAR"))
        self.level_entry.delete(0, "end")
        self.level_entry.insert(0, str(self.cfg.get("player_level", 1)))
        for trader, entry in self.rep_entries.items():
            entry.delete(0, "end")
            info = self.cfg.get("reps", {}).get(trader)
            if info:
                entry.insert(0, f"{float(info['rep']):.2f}")

        ds = load_route_dataset(force=force)
        self.dataset = ds
        self.progression = ds.get("progression", {})
        self.faction = self.cfg.get("faction", "BEAR") or "BEAR"
        self._quest_names = quest_names(self.progression, self.faction)
        self._render_goals()

        if not self.progression.get("tasks"):
            self._show_progression_empty(
                t_ui("Sin datos de progresión", "No progression data"),
                t_ui(
                    "Sincronizá la base de datos con conexión a internet para calcular tu plan de raids.",
                    "Sync the database with an internet connection to compute your raid plan.",
                ),
            )
        else:
            self._import_quests_tab()
            self._recalculate_progression()

        # Subvista Ruta de Incursión
        self.active = self._load_active()
        self._refresh_completed_state()
        self.maps = get_route_maps(self.dataset)
        if not self.maps:
            self.map_menu.configure(values=[t_ui("Sin datos", "No data")])
            self.map_menu.set(t_ui("Sin datos", "No data"))
            self._show_route_message(
                t_ui(
                    "No hay datos de rutas. Sincronizá la base de datos con conexión a internet.",
                    "No route data available. Sync the database with an internet connection.",
                )
            )
            return

        names = [m["name"] for m in self.maps]
        self.map_menu.configure(values=names)
        saved = get_user_preference(PREF_MAP, "")
        initial = next((m for m in self.maps if m["key"] == saved), None)
        if initial is None:
            initial = max(
                self.maps,
                key=lambda m: sum(1 for t in self._tasks_here(m["key"]) if t["name"] in self.active),
            )
        self._select_map(initial["key"])

    def on_tab_activated(self) -> None:
        if self.progression.get("tasks"):
            prev_done = set(self.progress["done"])
            prev_obj = set(self.progress["objectives"])
            latest = load_progress()
            self.progress["done"] = latest["done"]
            self.progress["objectives"] = latest["objectives"]
            changed = self._import_quests_tab()
            if changed or self.progress["done"] != prev_done or self.progress["objectives"] != prev_obj or self.plan is None:
                self._recalculate_progression()

        new_faction = self.cfg.get("faction", "BEAR") or "BEAR"
        faction_changed = new_faction != self.faction
        self.faction = new_faction
        was_active = set(self.active)
        state_changed = self._refresh_completed_state()
        if state_changed or faction_changed:
            self._populate_quests()
            if faction_changed or self.active != was_active:
                self._recalculate_route()

    def _import_quests_tab(self) -> bool:
        completed, known = self._quests_tab_state()
        new_done = reconcile_done(
            self.progression,
            self.progress["done"],
            completed,
            known,
            self.cfg.get("faction", "BEAR"),
        )
        changed = new_done != self.progress["done"]
        if changed:
            removed = self.progress["done"] - new_done
            self.progress["done"] = new_done
            self.progress["objectives"] = drop_task_objectives(self.progress["objectives"], removed)
            save_progress(self.progress)
        self.sync_lbl.configure(
            text=t_ui(
                f"{len(self.progress['done'])} quests completadas registradas (sincronizadas con Quests).",
                f"{len(self.progress['done'])} completed quests tracked (synced with Quests).",
            )
        )
        return changed

    @staticmethod
    def _quests_tab_state() -> Tuple[List[str], List[str]]:
        try:
            quests = get_datastore().get_quests()
        except Exception:
            return [], []
        return [q.get("title", "") for q in quests if q.get("is_completed")], [q.get("title", "") for q in quests]

    # ------------------------------------------------------------------ Cálculo Progresión
    def _state(self) -> PlannerState:
        rep = effective_reputation(self.progression, self.cfg.get("reps", {}), self.progress["done"])
        return PlannerState(
            player_level=int(self.cfg.get("player_level", 1)),
            faction=self.cfg.get("faction", "BEAR"),
            completed=set(self.progress["done"]),
            reputation=rep,
        )

    def _recalculate_progression(self) -> None:
        if not self.progression.get("tasks"):
            return
        goals = resolve_goals(self.progression, self.cfg.get("goals", []))
        if not goals.targets and not goals.required:
            self._show_progression_empty(
                t_ui("Agregá al menos una meta", "Add at least one goal"),
                t_ui(
                    "Elegí nivel de trader, Kappa, Lightkeeper o una quest puntual en el panel izquierdo.",
                    "Pick a trader level, Kappa, Lightkeeper or a specific quest on the left panel.",
                )
                + ("\n\n" + "\n".join(goals.notes) if goals.notes else ""),
            )
            return

        self._prog_token += 1
        token = self._prog_token
        state = self._state()
        done_obj = set(self.progress["objectives"])
        prefer = list(self.selection.task_ids) if self.selection else []
        self.calc_btn.configure(text=t_ui("Calculando…", "Calculating…"))
        if self._prog_content is None:
            self._show_progression_empty(
                t_ui("Calculando plan...", "Calculating plan..."),
                t_ui("Analizando árbol de dependencias y agrupando raids por mapa.", "Analyzing dependencies and grouping raids by map."),
            )

        def worker():
            try:
                sel = select_quests(self.progression, goals.targets, state, prefer, goals.required)
                plan = build_raid_plan(
                    self.progression,
                    sel.task_ids,
                    state.completed,
                    state.faction,
                    state.reputation,
                    done_obj,
                )
            except Exception as exc:
                logger.exception("Fallo al calcular el plan de progresión")
                err = str(exc) or exc.__class__.__name__
                try:
                    self.after(0, lambda: self._apply_prog_error(token, err))
                except (RuntimeError, tk.TclError):
                    pass
                return
            try:
                self.after(0, lambda: self._apply_prog(token, sel, plan, state, goals))
            except (RuntimeError, tk.TclError):
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _apply_prog_error(self, token: int, err: str) -> None:
        if not self.winfo_exists() or token != self._prog_token:
            return
        self.calc_btn.configure(text=t_ui("Calcular plan", "Calculate"))
        self._show_progression_empty(
            t_ui("Error al calcular el plan", "Could not compute plan"),
            f"{err}\n\n" + t_ui("Probá sincronizar la base de datos y volver a intentar.", "Try syncing the database and retrying."),
        )

    def _apply_prog(self, token: int, sel: Selection, plan: RaidPlan, state: PlannerState, goals) -> None:
        if not self.winfo_exists() or token != self._prog_token:
            return
        self.calc_btn.configure(text=t_ui("Calcular plan", "Calculate"))
        self.selection, self.plan, self._goals = sel, plan, goals
        sig = (
            tuple(sel.task_ids),
            tuple((r.map_key, tuple((t.task_id, t.finishes) for t in r.tasks)) for r in plan.raids),
            tuple((t.trader, t.level, round(t.current_reputation, 3), round(t.planned_gain, 3), t.reachable) for t in sel.targets),
            tuple(sel.required),
            tuple(sel.level_warnings),
            tuple(goals.notes),
            goals.player_level,
            state.player_level,
            frozenset(self.progress["done"]),
            self.show_all_raids,
        )
        if sig == self._last_signature and self._prog_content is not None:
            return
        self._last_signature = sig
        self._render_plan(state)

    def _swap_prog_content(self, new_frame: ctk.CTkFrame) -> None:
        new_frame.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")
        old = self._prog_content
        self._prog_content = new_frame
        if old is not None and old is not new_frame:
            old.grid_forget()
            self.after(30, old.destroy)

    def _show_progression_empty(self, title: str, message: str) -> None:
        self.calc_btn.configure(text=t_ui("Calcular plan", "Calculate"))
        self._prog_render_token += 1
        self._last_signature = None
        box = ctk.CTkFrame(self.prog_main, fg_color="transparent")
        box.grid_columnconfigure(0, weight=1)
        EmptyStateCard(box, title=title, message=message).grid(row=0, column=0, sticky="ew")
        self._swap_prog_content(box)

    def _render_plan(self, state: PlannerState) -> None:
        self._prog_render_token += 1
        token = self._prog_render_token
        content = ctk.CTkFrame(self.prog_main, fg_color="transparent")
        content.grid_columnconfigure(0, weight=1)

        sel, plan, goals = self.selection, self.plan, self._goals
        tasks = self.progression.get("tasks", {})
        row = 0

        # Tarjetas resumen de metas
        summary_grid = ResponsiveGrid(content, min_col_width=250, max_cols=2, gap=10)
        summary_grid.grid(row=row, column=0, pady=(0, 12), sticky="ew")
        row += 1

        for tr_item in sel.targets:
            if tr_item.already_met:
                status = t_ui("Meta alcanzada", "Goal reached")
                color = THEME["accent_green"]
            elif tr_item.reachable:
                status = f"+{tr_item.planned_gain:.2f} rep"
                color = THEME["accent_green"]
            else:
                status = t_ui("Insuficiente", "Insufficient")
                color = THEME["accent_red"]
            detail = f"Rep: {tr_item.current_reputation:.2f} → {tr_item.required_reputation:.2f}"
            if tr_item.required_player_level > state.player_level:
                detail += f" · Nv.{tr_item.required_player_level} req."
            summary_grid.add_item(
                KpiTile(
                    summary_grid,
                    eyebrow=f"{tr_item.trader} LL{tr_item.level}",
                    value=status,
                    subtitle=detail,
                    value_color=color,
                )
            )

        if sel.required:
            ok = sum(1 for _n, r in sel.required if r)
            missing = [n for n, r in sel.required if not r]
            status = t_ui("Todas en plan", "All planned") if not missing else t_ui(f"Faltan {len(missing)}", f"Missing {len(missing)}")
            detail = ", ".join(n for n, _r in sel.required)
            summary_grid.add_item(
                KpiTile(
                    summary_grid,
                    eyebrow=t_ui(f"Quests obligatorias ({ok}/{len(sel.required)})", f"Required quests ({ok}/{len(sel.required)})"),
                    value=status,
                    subtitle=detail,
                    value_color=THEME["accent_green"] if not missing else THEME["accent_red"],
                )
            )
        summary_grid.relayout(force=True)

        # Encabezado de resumen
        n_quests = len(sel.task_ids)
        ctk.CTkLabel(
            content,
            text=t_ui(
                f"{n_quests} quests · {len(plan.raids)} raids planificadas",
                f"{n_quests} quests · {len(plan.raids)} planned raids",
            ),
            font=ui_font(17, "bold"),
            text_color=THEME["text_main"],
            anchor="w",
        ).grid(row=row, column=0, pady=(2, 4), sticky="w")
        row += 1

        notes = list(goals.notes)
        if goals.player_level > state.player_level:
            notes.insert(0, t_ui(
                f"Necesitás nivel {goals.player_level} (tenés {state.player_level}).",
                f"Requires player level {goals.player_level} (you are {state.player_level}).",
            ))
        if sel.level_warnings:
            notes.append(
                t_ui("Nivel requerido más adelante: ", "Player level needed later: ")
                + ", ".join(f"{t} LL{l} → Nv.{pl}" for t, l, pl in sel.level_warnings)
            )
        for note in notes:
            nl = ctk.CTkLabel(
                content,
                text=f"⚠ {note}",
                font=ui_font(12),
                text_color=THEME["accent_yellow"],
                justify="left",
                anchor="w",
            )
            nl.grid(row=row, column=0, pady=2, sticky="ew")
            attach_dynamic_wrap(nl, content, horizontal_pad=24, min_wrap=220)
            row += 1

        if not plan.raids and n_quests == 0:
            ctk.CTkLabel(
                content,
                text=t_ui("No hace falta completar más quests para estas metas.", "No further quests needed for these goals."),
                font=ui_font(13),
                text_color=THEME["text_muted"],
                anchor="w",
            ).grid(row=row, column=0, pady=8, sticky="w")
            self._swap_prog_content(content)
            return

        raids = plan.raids if self.show_all_raids else plan.raids[:RAIDS_PAGE]
        first, rest = raids[: self.RAIDS_FIRST_PASS], raids[self.RAIDS_FIRST_PASS :]
        for i, raid in enumerate(first):
            self._raid_card(content, raid, row, is_next=(i == 0))
            row += 1

        self._swap_prog_content(content)
        tail_row = row + len(rest)

        def render_batch(start: int):
            if token != self._prog_render_token or not content.winfo_exists():
                return
            for j, raid in enumerate(rest[start : start + self.RAIDS_PER_BATCH]):
                self._raid_card(content, raid, row + start + j, is_next=False)
            if start + self.RAIDS_PER_BATCH < len(rest):
                self.after(4, lambda: render_batch(start + self.RAIDS_PER_BATCH))
            else:
                self._render_prog_tail(content, tail_row, plan, tasks)

        if rest:
            self.after(4, lambda: render_batch(0))
        else:
            self._render_prog_tail(content, tail_row, plan, tasks)

    def _raid_card(self, parent: ctk.CTkFrame, raid, row: int, is_next: bool) -> None:
        card = ctk.CTkFrame(
            parent,
            fg_color=THEME["bg_row"],
            corner_radius=10,
            border_width=1,
            border_color=THEME["accent_gold"] if is_next else THEME["border"],
        )
        card.grid(row=row, column=0, pady=5, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.grid(row=0, column=0, padx=14, pady=(10, 6), sticky="ew")
        head.grid_columnconfigure(0, weight=1)

        title_text = (
            f"{'PRÓXIMA RAID · ' if is_next else ''}Raid {raid.number} · {_map_label(raid.map_key)}"
        )
        ctk.CTkLabel(
            head,
            text=title_text,
            font=ui_font(14, "bold"),
            text_color=THEME["accent_gold"] if is_next else THEME["text_main"],
            anchor="w",
        ).grid(row=0, column=0, padx=(0, 8), sticky="w")

        col_idx = 1
        if raid.map_key != ANYWHERE:
            ctk.CTkButton(
                head,
                text=t_ui("▶ Trazar ruta", "▶ Trace route"),
                width=124,
                height=28,
                corner_radius=7,
                font=ui_font(11, "bold"),
                fg_color=THEME["accent_gold"],
                hover_color=THEME["accent_yellow"],
                text_color=get_accent_ink(),
                command=lambda r=raid: self._play_raid(r),
            ).grid(row=0, column=col_idx, padx=(0, 6), sticky="e")
            col_idx += 1

        ctk.CTkButton(
            head,
            text=t_ui("✓ Completar raid", "✓ Complete raid"),
            width=132,
            height=28,
            corner_radius=7,
            font=ui_font(11, "bold"),
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["accent_green"],
            text_color=THEME["accent_green"],
            command=lambda r=raid: self._complete_raid(r),
        ).grid(row=0, column=col_idx, sticky="e")

        for i, t in enumerate(raid.tasks, start=1):
            q_row = ctk.CTkFrame(card, fg_color="transparent")
            q_row.grid(row=i, column=0, padx=14, pady=2, sticky="ew")
            q_row.grid_columnconfigure(1, weight=1)

            var = ctk.BooleanVar(value=t.task_id in self.progress["done"])
            ctk.CTkCheckBox(
                q_row,
                text="",
                variable=var,
                width=22,
                height=22,
                checkbox_width=18,
                checkbox_height=18,
                fg_color=THEME["accent_green"],
                checkmark_color=get_accent_ink(),
                border_color=THEME["border_alt"],
                command=lambda tid=t.task_id, v=var: self._set_done([tid], v.get()),
            ).grid(row=0, column=0, padx=(0, 6), sticky="nw")

            objs = ", ".join(sorted({OBJECTIVE_TYPE_LABELS.get(o["type"], o["type"]) for o in t.objectives}))
            extra = "" if t.finishes else t_ui(" (parcial: sigue en otra raid)", " (partial: continues)")
            text_lbl = ctk.CTkLabel(
                q_row,
                text=f"{t.name}  —  {t.trader} · {objs}{extra}",
                font=ui_font(12, "bold" if t.finishes else "normal"),
                text_color=THEME["text_main"] if t.finishes else THEME["accent_blue"],
                justify="left",
                anchor="w",
            )
            text_lbl.grid(row=0, column=1, sticky="ew")
            attach_dynamic_wrap(text_lbl, card, horizontal_pad=64, min_wrap=200)

        ctk.CTkFrame(card, height=8, fg_color="transparent").grid(row=len(raid.tasks) + 1, column=0)

    def _render_prog_tail(self, content: ctk.CTkFrame, row: int, plan: RaidPlan, tasks: Dict[str, Any]) -> None:
        if len(plan.raids) > RAIDS_PAGE:
            label = (
                t_ui("Mostrar menos", "Show less")
                if self.show_all_raids
                else t_ui(f"Mostrar las {len(plan.raids)} raids", f"Show all {len(plan.raids)} raids")
            )
            ctk.CTkButton(
                content,
                text=label,
                height=32,
                corner_radius=8,
                font=ui_font(12, "bold"),
                fg_color=THEME["bg_row"],
                hover_color=THEME["bg_card_hover"],
                border_width=1,
                border_color=THEME["border"],
                text_color=THEME["text_main"],
                command=self._toggle_all_raids,
            ).grid(row=row, column=0, pady=(6, 4), sticky="w")
            row += 1

        if plan.offraid:
            off_box = ctk.CTkFrame(
                content,
                fg_color=THEME["bg_row"],
                corner_radius=10,
                border_width=1,
                border_color=THEME["border"],
            )
            off_box.grid(row=row, column=0, pady=(10, 4), sticky="ew")
            off_box.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                off_box,
                text=t_ui("FUERA DE RAID (ENTREGAS, GUNSMITH, ÍTEMS)", "OFF-RAID (HAND-INS, GUNSMITH, ITEMS)"),
                font=ui_font(11, "bold"),
                text_color=THEME["accent_gold"],
                anchor="w",
            ).grid(row=0, column=0, padx=14, pady=(10, 4), sticky="w")
            lines = []
            for tid, objs in plan.offraid:
                labels = sorted({OFFRAID_LABELS.get(o["type"], o["type"]) for o in objs})
                lines.append(f"• {tasks[tid]['name']} ({tasks[tid].get('trader', '')}): {', '.join(labels)}")
            off_lbl = ctk.CTkLabel(
                off_box,
                text="\n".join(lines),
                font=ui_font(12),
                text_color=THEME["text_muted"],
                justify="left",
                anchor="w",
            )
            off_lbl.grid(row=1, column=0, padx=14, pady=(0, 10), sticky="ew")
            attach_dynamic_wrap(off_lbl, off_box, horizontal_pad=28, min_wrap=220)
            row += 1

        if plan.blocked:
            names = ", ".join(tasks[t]["name"] for t in plan.blocked)
            blk_lbl = ctk.CTkLabel(
                content,
                text=t_ui(f"No se pudieron ubicar en raids: {names}", f"Could not place into raids: {names}"),
                font=ui_font(12),
                text_color=THEME["accent_red"],
                justify="left",
                anchor="w",
            )
            blk_lbl.grid(row=row, column=0, pady=(8, 0), sticky="ew")
            attach_dynamic_wrap(blk_lbl, content, horizontal_pad=24, min_wrap=220)

    def _toggle_all_raids(self) -> None:
        self.show_all_raids = not self.show_all_raids
        self._last_signature = None
        self._render_plan(self._state())

    def _set_done(self, task_ids: List[str], done: bool, objective_keys: Sequence[str] = ()) -> None:
        tasks = self.progression.get("tasks", {})
        ds = get_datastore()
        for tid in task_ids:
            if done:
                self.progress["done"].add(tid)
            else:
                self.progress["done"].discard(tid)
                self.progress["objectives"] = drop_task_objectives(self.progress["objectives"], [tid])
            if tid in tasks:
                push_completion_to_quests_tab(ds, tasks[tid]["name"], done)
                if done:
                    sync_quest_completion(
                        tasks[tid]["name"],
                        True,
                        datastore=None,
                        progression=self.progression,
                        faction=self.cfg.get("faction", "BEAR"),
                    )
        for key in objective_keys:
            self.progress["objectives"].add(key)
        save_progress(self.progress)
        self.sync_lbl.configure(
            text=t_ui(
                f"{len(self.progress['done'])} quests completadas registradas (sincronizadas con Quests).",
                f"{len(self.progress['done'])} completed quests tracked (synced with Quests).",
            )
        )
        self._recalculate_progression()
        top = self.winfo_toplevel()
        if hasattr(top, "refresh_hud_kpis"):
            top.refresh_hud_kpis()

    def _complete_raid(self, raid) -> None:
        finished = [t.task_id for t in raid.tasks if t.finishes]
        keys = [f"{t.task_id}#{o['index']}" for t in raid.tasks for o in t.objectives]
        self._set_done(finished, True, keys)

    def _play_raid(self, raid) -> None:
        names = [t.name for t in raid.tasks]
        self.load_raid_route(raid.map_key, names, f"Raid {raid.number}")

    # ------------------------------------------------------------------ Ruta de Incursión
    def _load_active(self) -> Set[str]:
        try:
            return set(json.loads(get_user_preference(PREF_ACTIVE, "[]") or "[]"))
        except (ValueError, TypeError):
            return set()

    def _save_active(self) -> None:
        set_user_preference(PREF_ACTIVE, json.dumps(sorted(self.active)))

    def _tasks_here(self, map_key: Optional[str] = None) -> List[Dict[str, Any]]:
        return get_tasks_for_map(map_key or self.map_key, self.dataset, self.faction)

    def _current_map(self) -> Dict[str, Any]:
        return self.dataset.get("maps", {}).get(self.map_key, {})

    def _refresh_completed_state(self) -> bool:
        new_keys = get_completed_quest_keys(
            get_datastore(),
            self.dataset.get("progression"),
            self.faction,
        )
        pruned = {n for n in self.active if normalize_quest_name(n) not in new_keys}
        active_changed = pruned != self.active
        if active_changed:
            self.active = pruned
            self._save_active()
        changed = (new_keys != self.completed_keys) or active_changed
        self.completed_keys = new_keys
        return changed

    def _on_map_menu(self, name: str) -> None:
        m = next((m for m in self.maps if m["name"] == name), None)
        if m:
            self._select_map(m["key"])

    def _select_map(self, key: str) -> None:
        self.map_key = key
        set_user_preference(PREF_MAP, key)
        m = self._current_map()
        self.map_menu.set(m.get("name", key))
        self.spawn_index = -1
        labels = [_auto_spawn_label()] + [s["label"] for s in m.get("spawns", [])]
        self.spawn_menu.configure(values=labels)
        self.spawn_menu.set(_auto_spawn_label())
        self._populate_quests()
        self._recalculate_route()

    def load_raid_route(self, map_key: str, quest_names_list: List[str], caption: str = "") -> None:
        self.faction = self.cfg.get("faction", "BEAR") or "BEAR"
        self._refresh_completed_state()
        self.active = {
            n for n in quest_names_list if normalize_quest_name(n) not in self.completed_keys
        }
        self._save_active()
        self.only_active.set(True)
        if caption:
            self.tip_lbl.configure(
                text=f"{caption}  ·  {_tip_text()}",
                text_color=THEME["accent_gold"],
            )
        self.set_subview("route")
        if map_key in self.dataset.get("maps", {}):
            self._select_map(map_key)
        else:
            self._populate_quests()
            self._recalculate_route()

    def _on_search_key(self) -> None:
        if self._search_after is not None:
            try:
                self.after_cancel(self._search_after)
            except Exception:
                pass
        self._search_after = self.after(150, self._populate_quests)

    def _populate_quests(self) -> None:
        self._search_after = None
        self._route_list_token += 1
        token = self._route_list_token
        for w in self.quest_scroll.winfo_children():
            w.destroy()
        if not self.map_key:
            return
        query = self.search_entry.get().strip().lower()
        tasks = self._tasks_here()
        done_set = self.completed_keys
        n_done = sum(1 for t in tasks if normalize_quest_name(t["name"]) in done_set)
        n_active = sum(
            1 for t in tasks if t["name"] in self.active and normalize_quest_name(t["name"]) not in done_set
        )
        self.count_lbl.configure(
            text=t_ui(
                f"{n_active} en ruta · {n_done} hechas · {len(tasks)} total",
                f"{n_active} in route · {n_done} done · {len(tasks)} total",
            )
        )
        tasks.sort(
            key=lambda t: (
                normalize_quest_name(t["name"]) in done_set,
                t["name"] not in self.active,
                t["name"].lower(),
            )
        )
        hide_done = self.hide_completed.get()
        only_act = self.only_active.get()
        visible = [
            t
            for t in tasks
            if (not hide_done or normalize_quest_name(t["name"]) not in done_set)
            and (not only_act or (t["name"] in self.active and normalize_quest_name(t["name"]) not in done_set))
            and (not query or query in t["name"].lower())
        ]
        if not visible:
            ctk.CTkLabel(
                self.quest_scroll,
                text=t_ui("Ninguna quest coincide.", "No quests match."),
                font=ui_font(12),
                text_color=THEME["text_dim"],
            ).grid(row=0, column=0, pady=12)
            return

        def render_batch(start: int):
            if token != self._route_list_token or not self.winfo_exists():
                return
            for r_idx, t in enumerate(visible[start : start + QUEST_ROWS_PER_BATCH], start=start):
                self._quest_row(r_idx, t)
            if start + QUEST_ROWS_PER_BATCH < len(visible):
                self.after(4, lambda: render_batch(start + QUEST_ROWS_PER_BATCH))

        render_batch(0)

    def _quest_row(self, row: int, t: Dict[str, Any]) -> None:
        is_done = normalize_quest_name(t["name"]) in self.completed_keys
        is_active = (not is_done) and (t["name"] in self.active)
        var = ctk.BooleanVar(value=is_active)
        n_pos = sum(1 for o in t["objectives"] if o.get("candidates"))
        sub = f"{t['trader'] or 'Trader'} · {n_pos} " + t_ui("punto(s)", "point(s)")
        row_bg = THEME["bg_row_done"] if is_done else (THEME["bg_row"] if is_active else "transparent")

        cell = ctk.CTkFrame(self.quest_scroll, fg_color=row_bg, corner_radius=8)
        cell.grid(row=row, column=0, sticky="ew", pady=2)
        cell.grid_columnconfigure(0, weight=1)

        ctk.CTkCheckBox(
            cell,
            text=t["name"],
            variable=var,
            font=ui_font(12, "bold"),
            text_color=THEME["green_light"] if is_done else (THEME["text_main"] if is_active else THEME["text_muted"]),
            fg_color=THEME["accent_gold"],
            checkmark_color=get_accent_ink(),
            height=22,
            state="disabled" if is_done else "normal",
            command=lambda name=t["name"], v=var: self._toggle_quest(name, v.get()),
        ).grid(row=0, column=0, padx=(8, 4), pady=(6, 0), sticky="w")

        ctk.CTkButton(
            cell,
            text=t_ui("✓ Hecha", "✓ Done") if is_done else "✓",
            width=62 if is_done else 28,
            height=22,
            corner_radius=6,
            border_width=1,
            border_color=THEME["accent_green"] if is_done else THEME["border"],
            fg_color=THEME["bg_row_done"] if is_done else THEME["btn_surface"],
            hover_color=THEME["btn_hover"],
            text_color=THEME["green_light"] if is_done else THEME["text_dim"],
            font=ui_font(11, "bold"),
            command=lambda name=t["name"], new_done=(not is_done): self._toggle_quest_completed(name, new_done),
        ).grid(row=0, column=1, padx=(2, 8), pady=(6, 0), sticky="e")

        ctk.CTkLabel(
            cell, text=sub, font=ui_font(11), text_color=THEME["text_dim"], anchor="w"
        ).grid(row=1, column=0, columnspan=2, padx=34, pady=(0, 5), sticky="w")

    def _toggle_quest(self, name: str, on: bool) -> None:
        if on:
            self.active.add(name)
        else:
            self.active.discard(name)
        self._save_active()
        self._populate_quests()
        self._recalculate_route()

    def _toggle_quest_completed(self, name: str, done: bool) -> None:
        sync_quest_completion(
            name,
            done,
            datastore=get_datastore(),
            progression=self.dataset.get("progression"),
            faction=self.faction,
        )
        was_active = name in self.active
        self._refresh_completed_state()
        self._populate_quests()
        if was_active:
            self._recalculate_route()
        top = self.winfo_toplevel()
        if hasattr(top, "refresh_hud_kpis"):
            top.refresh_hud_kpis()

    def _on_spawn_menu(self, label: str) -> None:
        spawns = self._current_map().get("spawns", [])
        self.spawn_index = next((i for i, s in enumerate(spawns) if s["label"] == label), -1)
        self._recalculate_route()

    def _on_route_main_resize(self, _event=None) -> None:
        if self._subview != "route":
            return
        if self._resize_after is not None:
            try:
                self.after_cancel(self._resize_after)
            except Exception:
                pass
        self._resize_after = self.after(140, self._maybe_update_map_size)

    def _compute_map_target_size(self) -> Tuple[int, int]:
        avail_w = self.route_main.winfo_width() - 36
        if avail_w < 300:
            avail_w = 780
        w = max(580, min(920, int(avail_w)))
        h = int(round(w * 2 / 3))
        return (w, h)

    def _maybe_update_map_size(self) -> None:
        self._resize_after = None
        if not self.winfo_exists() or not self.map_key:
            return
        new_size = self._compute_map_target_size()
        if abs(new_size[0] - self._map_render_size[0]) >= 45:
            self._map_render_size = new_size
            self._recalculate_route()

    def _on_map_click(self, event) -> None:
        if not self._view:
            return
        spawns = self._current_map().get("spawns", [])
        if not spawns:
            return
        img_w, img_h = self._ctk_img.cget("size") if self._ctk_img else self._map_render_size
        lbl_w, lbl_h = self.map_lbl.winfo_width(), self.map_lbl.winfo_height()
        scaling = self.map_lbl._get_widget_scaling() if hasattr(self.map_lbl, "_get_widget_scaling") else 1.0
        ix = event.x / scaling - (lbl_w / scaling - img_w) / 2
        iy = event.y / scaling - (lbl_h / scaling - img_h) / 2
        best, best_d = -1, float("inf")
        for i, s in enumerate(spawns):
            sx, sy = world_to_view(s["pos"], self._view)
            d = (sx - ix) ** 2 + (sy - iy) ** 2
            if d < best_d:
                best, best_d = i, d
        if best >= 0 and best_d <= 60 ** 2:
            self.spawn_index = best
            self.spawn_menu.set(spawns[best]["label"])
            self._recalculate_route()

    def _active_stops(self) -> Tuple[List[Stop], List[Tuple[str, str]]]:
        stops: List[Stop] = []
        loose: List[Tuple[str, str]] = []
        for t in self._tasks_here():
            if t["name"] not in self.active:
                continue
            for o in t["objectives"]:
                if o.get("optional"):
                    continue
                cands = [tuple(c) for c in o.get("candidates") or []]
                if cands:
                    stops.append(Stop(f"{t['name']}#{o['index']}", objective_label(o), t["name"], cands))
                else:
                    loose.append((t["name"], objective_label(o)))
        return stops, loose

    def _recalculate_route(self) -> None:
        if not self.map_key:
            return
        self._route_render_token += 1
        token = self._route_render_token
        m = self._current_map()
        stops, loose = self._active_stops()
        spawns = m.get("spawns", [])
        extracts = [(e["name"], tuple(e["pos"])) for e in m.get("extracts", [])]
        spawn_index = self.spawn_index
        zoom = self.zoom_route.get()
        target_size = self._compute_map_target_size()
        self._map_render_size = target_size
        self.status_lbl.configure(text=t_ui("Calculando ruta…", "Calculating route…"))

        def worker():
            try:
                ranking: List[Tuple[str, RoutePlan]] = []
                plan: Optional[RoutePlan] = None
                chosen = spawn_index
                if stops and spawns:
                    if chosen < 0:
                        ranking = rank_spawns([(s["label"], tuple(s["pos"])) for s in spawns], stops, extracts)
                        best_label = ranking[0][0]
                        chosen = next(i for i, s in enumerate(spawns) if s["label"] == best_label)
                        plan = ranking[0][1]
                    else:
                        plan = plan_route(tuple(spawns[chosen]["pos"]), stops, extracts)
                alts = []
                if plan:
                    for leg in plan.stop_legs:
                        alts += [c for i, c in enumerate(leg.stop.candidates) if i != leg.candidate_index]
                img, view = render_route_map(
                    self.map_key,
                    plan,
                    spawns,
                    chosen,
                    m.get("extracts", []),
                    alts,
                    crop_to_route=zoom and plan is not None,
                    target_size=target_size,
                )
            except Exception as exc:
                logger.exception("Fallo al calcular la ruta")
                err = str(exc) or exc.__class__.__name__
                try:
                    self.after(0, lambda: self._apply_route_error(token, err))
                except (RuntimeError, tk.TclError):
                    pass
                return
            try:
                self.after(0, lambda: self._apply_route_result(token, img, view, plan, ranking, chosen, loose, len(stops)))
            except (RuntimeError, tk.TclError):
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _apply_route_error(self, token: int, err: str) -> None:
        if not self.winfo_exists() or token != self._route_render_token:
            return
        self.status_lbl.configure(text=t_ui("Error de ruta", "Route error"))
        self._show_route_message(
            t_ui(
                f"No se pudo calcular la ruta: {err}\nProbá sincronizar la base de datos.",
                f"Could not compute route: {err}\nTry syncing the database.",
            )
        )

    def _apply_route_result(self, token, img, view, plan, ranking, chosen, loose, n_stops) -> None:
        if not self.winfo_exists() or token != self._route_render_token:
            return
        self._view = view
        self._ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
        self.map_lbl.configure(image=self._ctk_img, text="", width=img.size[0], height=img.size[1])
        if self.spawn_index < 0 and 0 <= chosen < len(self._current_map().get("spawns", [])):
            self.status_lbl.configure(text=t_ui("Spawn óptimo automático", "Auto best spawn"))
        else:
            self.status_lbl.configure(text="")
        self._render_steps(plan, ranking, chosen, loose, n_stops)

    def _show_route_message(self, text: str) -> None:
        for w in self.steps_frame.winfo_children():
            w.destroy()
        lbl = ctk.CTkLabel(
            self.steps_frame,
            text=text,
            font=ui_font(13),
            text_color=THEME["text_muted"],
            justify="left",
            anchor="w",
        )
        lbl.grid(row=0, column=0, sticky="ew")
        attach_dynamic_wrap(lbl, self.steps_frame, horizontal_pad=16, min_wrap=240)

    def _step_row(self, row: int, badge: str, color: str, title: str, detail: str) -> None:
        f = ctk.CTkFrame(
            self.steps_frame,
            fg_color=THEME["bg_row"],
            corner_radius=8,
            border_width=1,
            border_color=THEME["border"],
        )
        f.grid(row=row, column=0, sticky="ew", pady=3)
        f.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            f,
            text=badge,
            width=32,
            height=28,
            corner_radius=14,
            fg_color=color,
            text_color=get_accent_ink(),
            font=ui_font(12, "bold"),
        ).grid(row=0, column=0, rowspan=2, padx=(10, 10), pady=8)

        t_lbl = ctk.CTkLabel(
            f, text=title, font=ui_font(13, "bold"), text_color=THEME["text_main"], anchor="w"
        )
        t_lbl.grid(row=0, column=1, padx=(0, 10), pady=(7, 0), sticky="ew")
        attach_dynamic_wrap(t_lbl, f, horizontal_pad=64, min_wrap=200)

        d_lbl = ctk.CTkLabel(
            f, text=detail, font=ui_font(12), text_color=THEME["text_muted"], justify="left", anchor="w"
        )
        d_lbl.grid(row=1, column=1, padx=(0, 10), pady=(0, 7), sticky="ew")
        attach_dynamic_wrap(d_lbl, f, horizontal_pad=64, min_wrap=200)

    def _render_steps(self, plan: Optional[RoutePlan], ranking, chosen: int, loose, n_stops: int) -> None:
        for w in self.steps_frame.winfo_children():
            w.destroy()
        spawns = self._current_map().get("spawns", [])
        if n_stops == 0:
            msg = (
                t_ui(
                    "Las quests activas no tienen puntos fijos en este mapa (p. ej. eliminar enemigos).",
                    "Active quests have no fixed map markers (e.g. eliminate enemies).",
                )
                if loose
                else t_ui(
                    "Marcá al menos una quest activa con objetivos en este mapa para calcular la ruta.",
                    "Select at least one active quest with map objectives to compute the route.",
                )
            )
            self._show_route_message(msg)
            self._render_loose(loose, 1)
            return
        if not plan:
            self._show_route_message(t_ui("Este mapa no tiene spawns PMC en los datos.", "No PMC spawns found for this map."))
            return

        row = 0
        spawn_label = spawns[chosen]["label"] if 0 <= chosen < len(spawns) else "Spawn"
        ctk.CTkLabel(
            self.steps_frame,
            text=t_ui(
                f"RUTA SUGERIDA · {round(plan.total_distance)} m aprox.",
                f"SUGGESTED ROUTE · ~{round(plan.total_distance)} m",
            ),
            font=ui_font(15, "bold"),
            text_color=THEME["accent_gold"],
            anchor="w",
        ).grid(row=row, column=0, sticky="w", pady=(0, 6))
        row += 1

        self._step_row(row, "S", THEME["accent_green"], f"{t_ui('Arrancás en', 'Spawn at')} {spawn_label}", t_ui("Punto de aparición", "Spawn point"))
        row += 1

        n = 0
        for leg in plan.legs:
            if leg.stop is None:
                self._step_row(
                    row,
                    "E",
                    THEME["accent_blue"],
                    f"{t_ui('Extraé por', 'Extract via')} {plan.extract_name}",
                    t_ui(f"{round(leg.distance)} m desde el último objetivo", f"{round(leg.distance)} m from last objective"),
                )
            else:
                n += 1
                verb = t_ui("Arrancá por", "Start with") if n == 1 else t_ui("Seguí con", "Continue with")
                extra = ""
                if len(leg.stop.candidates) > 1:
                    extra = t_ui(
                        " · ubicación más cercana elegida",
                        " · closest candidate selected",
                    )
                self._step_row(
                    row,
                    str(n),
                    THEME["accent_gold"],
                    f"{verb} {leg.stop.quest}",
                    f"{leg.stop.label} · {round(leg.distance)} m{extra}",
                )
            row += 1

        if ranking and len(ranking) > 1:
            best = ranking[0][1].total_distance
            others = ", ".join(
                f"{lbl.split(' (')[0]} (+{round(p.total_distance - best)} m)" for lbl, p in ranking[1:4]
            )
            alt_lbl = ctk.CTkLabel(
                self.steps_frame,
                text=t_ui(f"Spawns alternativos: {others}", f"Alternative spawns: {others}"),
                font=ui_font(12),
                text_color=THEME["text_dim"],
                justify="left",
                anchor="w",
            )
            alt_lbl.grid(row=row, column=0, sticky="ew", pady=(8, 0))
            attach_dynamic_wrap(alt_lbl, self.steps_frame, horizontal_pad=16, min_wrap=240)
            row += 1

        note = t_ui(
            "Distancias en línea recta entre puntos. ",
            "Straight-line distances between points. ",
        ) + (
            t_ui("Orden óptimo exacto.", "Exact optimal order.")
            if plan.exact
            else t_ui("Muchas paradas: orden aproximado.", "Many stops: approximate order.")
        )
        note_lbl = ctk.CTkLabel(
            self.steps_frame,
            text=note,
            font=ui_font(11),
            text_color=THEME["text_dim"],
            justify="left",
            anchor="w",
        )
        note_lbl.grid(row=row, column=0, sticky="ew", pady=(4, 0))
        attach_dynamic_wrap(note_lbl, self.steps_frame, horizontal_pad=16, min_wrap=240)
        row += 1
        self._render_loose(loose, row)

    def _render_loose(self, loose: List[Tuple[str, str]], row: int) -> None:
        if not loose:
            return
        ctk.CTkLabel(
            self.steps_frame,
            text=t_ui("Durante la raid (sin punto fijo):", "In raid (no fixed marker):"),
            font=ui_font(13, "bold"),
            text_color=THEME["text_main"],
            anchor="w",
        ).grid(row=row, column=0, sticky="w", pady=(10, 2))
        for i, (quest, label) in enumerate(loose, start=1):
            l_lbl = ctk.CTkLabel(
                self.steps_frame,
                text=f"• {quest}: {label}",
                font=ui_font(12),
                text_color=THEME["text_muted"],
                justify="left",
                anchor="w",
            )
            l_lbl.grid(row=row + i, column=0, sticky="ew")
            attach_dynamic_wrap(l_lbl, self.steps_frame, horizontal_pad=16, min_wrap=240)

    def destroy(self) -> None:
        for attr in ("_debounce_id", "_search_after", "_resize_after"):
            aid = getattr(self, attr, None)
            if aid is not None:
                try:
                    self.after_cancel(aid)
                except Exception:
                    pass
                setattr(self, attr, None)
        super().destroy()
