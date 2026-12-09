"""
====================================================================
TARKOV SCOPE v2.1 - Ultimate Escape from Tarkov Companion
Diseño TarkovIndex (Sidebar + Header Utility & Mode Switcher + Viewport)
con Raid Planner integrado y arquitectura 100% CustomTkinter.
====================================================================
"""
import json
import logging
import os
import sys
import threading
from typing import Any, Callable, Dict, List, Optional, Tuple
import customtkinter as ctk

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from core.config import APP_VERSION, BASE_DIR, BUNDLE_DIR, THEME
from core.database import init_db, is_db_populated
from core.datastore import get_datastore
from core.game_mode import GAME_MODES, GAME_MODE_META, get_active_game_mode, switch_game_mode
from core.i18n import get_active_lang, set_active_lang, t_ui, tr
from core.sync_service import SyncService
from core.updater import check_github_release
from core.user_data import get_user_preference, set_user_preference
from ui.components import attach_dynamic_wrap
from ui.image_utils import clear_image_ram_cache, prewarm_ui_thumbnails
from ui.patch_notes_modal import PatchNotesModal
from ui.tab_ballistics import TabBallistics
from ui.tab_bosses import TabBosses
from ui.tab_containers import TabContainers
from ui.tab_flea import TabFlea
from ui.tab_keys import TabKeys
from ui.tab_lore import TabLore
from ui.tab_maps import TabMaps
from ui.tab_medical import TabMedical
from ui.tab_pmc_systems import TabPMCSystems
from ui.tab_quests import TabQuests
from ui.tab_story_quests import TabStoryQuests
from ui.tab_weapons import TabWeapons
from ui.theme import (
    apply_ui_skin,
    bind_card_hover,
    get_accent_ink,
    get_active_skin_id,
    get_hover_border,
    is_light_skin,
    ui_font,
)
from ui.update_modal import UpdateDialog
from ui.views import ViewOverview, ViewRaidPlanner

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("TarkovScope.Main")


class LegacyTabHost(ctk.CTkFrame):
    """Envuelve temporalmente pestañas legacy (Fases 2-4) con barra de breadcrumb y ← Volver."""

    def __init__(
        self,
        master,
        tab_cls,
        section_title: str,
        on_back: Optional[Callable[[], None]] = None,
        back_label: str = "",
        **kwargs,
    ):
        super().__init__(master, fg_color=THEME["bg_dark"], corner_radius=0, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self._on_back = on_back

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, padx=24, pady=(12, 6), sticky="ew")
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top,
            text=f"{tr('header.ref_library', 'Biblioteca de referencia')}  /  {section_title}",
            font=ui_font(12, "bold"),
            text_color=THEME["text_dim"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.back_btn = ctk.CTkButton(
            top,
            text="",
            height=28,
            corner_radius=8,
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["accent_gold"],
            font=ui_font(12, "bold"),
            command=lambda: self._on_back() if callable(self._on_back) else None,
        )
        self.set_back_target(back_label, on_back)

        self.inner = tab_cls(self)
        self.inner.grid(row=1, column=0, padx=20, pady=(2, 16), sticky="nsew")

    def set_back_target(self, label: str, callback: Optional[Callable[[], None]]) -> None:
        self._on_back = callback
        if not self.back_btn.winfo_exists():
            return
        if label and callable(callback):
            self.back_btn.configure(text=tr("header.back_to", "← Volver a {section}", section=label))
            self.back_btn.grid(row=0, column=1, padx=(12, 0), sticky="e")
        else:
            self.back_btn.grid_forget()

    def on_tab_activated(self) -> None:
        if hasattr(self.inner, "on_tab_activated"):
            self.inner.on_tab_activated()

    def reload_data(self, force: bool = False) -> None:
        if hasattr(self.inner, "reload_data"):
            try:
                self.inner.reload_data(force=force)
            except TypeError:
                self.inner.reload_data()


class TarkovScopeApp(ctk.CTk):
    """Ventana principal de TarkovScope con shell de 3 zonas estilo TarkovIndex."""

    _LEGACY_ROUTE_ALIASES: Dict[str, Tuple[str, str]] = {
        "command_center": ("overview", ""),
        "progression_planner": ("raid_planner", "progression"),
        "quest_tracker": ("raid_planner", "route"),
        "road_to_kappa": ("flea", "KAPPA"),
    }

    def __init__(self):
        super().__init__()
        self.title("TarkovScope — Tactical Companion")
        self.geometry("1440x900")
        self.minsize(1160, 740)
        self._apply_ctk_mode()
        self.configure(fg_color=THEME["bg_dark"])

        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TTC.TacticalTarkovCompanion")
        except Exception:
            pass

        icon_path = os.path.join(BUNDLE_DIR, "ttc.ico")
        if not os.path.exists(icon_path):
            icon_path = os.path.join(BASE_DIR, "ttc.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

        init_db()
        if is_db_populated():
            get_datastore().ensure_loaded()

        self._always_on_top: bool = False
        self._sidebar_collapsed: bool = get_user_preference("sidebar_collapsed", "0") == "1"
        self._active_game_mode: str = get_active_game_mode()
        self._current_tab_key: str = "overview"
        self._active_nav_key: str = ""
        self._nav_history: List[str] = []

        self.tabs: Dict[str, ctk.CTkFrame] = {}
        self._nav_rows: Dict[str, Dict[str, Any]] = {}
        self._nav_meta: Dict[str, Tuple[str, str, str]] = {}
        self._mode_cards: Dict[str, Dict[str, Any]] = {}

        # Estado del buscador inline
        self._search_after_id: Optional[str] = None
        self._search_popup: Optional[ctk.CTkFrame] = None
        self._search_results: List[Dict[str, Any]] = []
        self._search_selected_idx: int = -1
        self._search_result_widgets: List[ctk.CTkFrame] = []

        self._tab_classes = {
            "overview": ViewOverview,
            "raid_planner": ViewRaidPlanner,
            "quests": TabQuests,
            "story_quests": TabStoryQuests,
            "pmc_systems": TabPMCSystems,
            "flea": TabFlea,
            "keys": TabKeys,
            "medical": TabMedical,
            "containers": TabContainers,
            "weapons": TabWeapons,
            "ballistics": TabBallistics,
            "maps": TabMaps,
            "bosses": TabBosses,
            "lore": TabLore,
        }

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_workspace()

        self.bind("<Control-k>", lambda _e: self.open_global_search())
        self.bind("<Control-K>", lambda _e: self.open_global_search())
        self.bind("<Control-f>", lambda _e: self.open_global_search())
        self.bind("<Control-F>", lambda _e: self.open_global_search())
        self.bind("<Button-1>", self._on_root_click, add="+")

        self.switch_tab("overview", record_history=False)
        self._check_initial_sync()
        self.after(150, self._prewarm_background_caches)

    def _apply_ctk_mode(self) -> None:
        try:
            ctk.set_appearance_mode("Light" if is_light_skin() else "Dark")
        except Exception:
            pass

    def _get_nav_groups(self) -> List[Tuple[str, List[Tuple[str, str, str, str]]]]:
        return [
            (
                tr("nav.group.kb", "BASE DE CONOCIMIENTO"),
                [("overview", "⌖", tr("nav.overview", "Overview"), "")],
            ),
            (
                tr("nav.group.progression", "PROGRESIÓN"),
                [
                    ("raid_planner", "🎯", tr("nav.raid_planner", "Raid Planner"), "★"),
                    ("quests", "📜", tr("nav.quests", "Quests"), ""),
                    ("story_quests", "📕", tr("nav.story_quests", "Main Story"), ""),
                    ("road_to_kappa", "🏆", tr("nav.road_to_kappa", "Road to Kappa"), ""),
                    ("pmc_systems", "⭐", tr("nav.skills", "Skills & Achievements"), ""),
                ],
            ),
            (
                tr("nav.group.items_combat", "ÍTEMS Y COMBATE"),
                [
                    ("flea", "📦", tr("nav.items", "Items, Hideout & FiR"), ""),
                    ("keys", "🔑", tr("nav.keys", "Keys & Keycards"), ""),
                    ("medical", "💉", tr("nav.medical", "Medical & Stims"), ""),
                    ("containers", "🎒", tr("nav.containers", "Secure Containers"), ""),
                    ("weapons", "🔫", tr("nav.weapons", "Weapons & Builder"), ""),
                    ("ballistics", "💥", tr("nav.ballistics", "Ammo & Armour"), ""),
                ],
            ),
            (
                tr("nav.group.locations", "UBICACIONES"),
                [
                    ("maps", "🧭", tr("nav.maps", "Maps"), ""),
                    ("bosses", "💀", tr("nav.bosses", "Bosses & Enemies"), ""),
                ],
            ),
            (
                tr("nav.group.info", "INFORMACIÓN"),
                [
                    ("lore", "📖", tr("nav.lore", "Story & Lore"), ""),
                    ("patch_notes", "📋", tr("nav.patch_notes_page", "Patch Notes"), ""),
                ],
            ),
        ]

    # ------------------------------------------------------------------ Zona 1: Sidebar
    def _build_sidebar(self) -> None:
        collapsed = bool(self._sidebar_collapsed)
        sb_width = 66 if collapsed else 256

        self.sidebar_wrap = ctk.CTkFrame(self, width=sb_width, fg_color=THEME["bg_deep"], corner_radius=0)
        self.sidebar_wrap.grid(row=0, column=0, sticky="nsew")
        self.sidebar_wrap.grid_propagate(False)
        self.sidebar_wrap.grid_columnconfigure(0, weight=1)
        self.sidebar_wrap.grid_columnconfigure(1, weight=0)
        self.sidebar_wrap.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(self.sidebar_wrap, fg_color=THEME["bg_deep"], corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(2, weight=1)

        # Divisor vertical derecho 1px
        ctk.CTkFrame(self.sidebar_wrap, width=1, fg_color=THEME["border_soft"], corner_radius=0).grid(
            row=0, column=1, sticky="ns"
        )

        # 1. Marca + Botón colapsar
        brand_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand_box.grid(row=0, column=0, padx=10 if collapsed else 16, pady=(14, 10), sticky="ew")
        brand_box.grid_columnconfigure(1, weight=1)

        if not collapsed:
            emblem = ctk.CTkFrame(
                brand_box,
                width=32,
                height=32,
                corner_radius=8,
                fg_color=THEME["bg_row"],
                border_width=1,
                border_color=THEME["border_alt"],
            )
            emblem.grid(row=0, column=0, rowspan=2, padx=(0, 10), sticky="w")
            emblem.grid_propagate(False)
            emblem.grid_columnconfigure(0, weight=1)
            emblem.grid_rowconfigure(0, weight=1)
            ctk.CTkLabel(
                emblem, text="⌖", font=ui_font(16, "bold"), text_color=THEME["accent_gold"]
            ).grid(row=0, column=0)

            word_row = ctk.CTkFrame(brand_box, fg_color="transparent")
            word_row.grid(row=0, column=1, sticky="w")
            ctk.CTkLabel(
                word_row, text="TARKOV", font=ui_font(14, "bold"), text_color=THEME["text_main"]
            ).pack(side="left")
            ctk.CTkLabel(
                word_row, text="SCOPE", font=ui_font(14, "bold"), text_color=THEME["accent_gold"]
            ).pack(side="left")

            ctk.CTkLabel(
                brand_box,
                text="TACTICAL DATABASE",
                font=ui_font(9, "bold"),
                text_color=THEME["text_dim"],
                anchor="w",
            ).grid(row=1, column=1, sticky="w")

        self.btn_collapse_sidebar = ctk.CTkButton(
            brand_box,
            text="»" if collapsed else "«",
            width=42 if collapsed else 28,
            height=28,
            corner_radius=7,
            fg_color=THEME["bg_row"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["accent_gold"],
            font=ui_font(12, "bold"),
            command=self.toggle_sidebar_collapsed,
        )
        self.btn_collapse_sidebar.grid(
            row=0, column=0 if collapsed else 2, rowspan=2, sticky="ew" if collapsed else "e"
        )

        ctk.CTkFrame(self.sidebar, height=1, fg_color=THEME["border_soft"]).grid(
            row=1, column=0, padx=10 if collapsed else 16, sticky="ew"
        )

        # 2. Grupos de Navegación
        nav_scroll = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=THEME["border"],
            scrollbar_button_hover_color=THEME["accent_gold"],
        )
        nav_scroll.grid(row=2, column=0, padx=6 if collapsed else 10, pady=6, sticky="nsew")
        nav_scroll.grid_columnconfigure(0, weight=1)

        self._nav_rows.clear()
        self._nav_meta.clear()
        row_idx = 0

        for grp_i, (cat_title, items) in enumerate(self._get_nav_groups()):
            if collapsed:
                if grp_i > 0:
                    ctk.CTkFrame(nav_scroll, height=1, fg_color=THEME["border_soft"]).grid(
                        row=row_idx, column=0, padx=8, pady=5, sticky="ew"
                    )
                    row_idx += 1
            else:
                ctk.CTkLabel(
                    nav_scroll,
                    text=cat_title,
                    font=ui_font(10, "bold"),
                    text_color=THEME["text_dim"],
                    anchor="w",
                ).grid(row=row_idx, column=0, padx=8, pady=(10 if grp_i > 0 else 4, 4), sticky="ew")
                row_idx += 1

            for route_key, icon_txt, label_text, badge_txt in items:
                self._nav_meta[route_key] = (cat_title, icon_txt, label_text)
                item_frame = self._create_nav_item(
                    nav_scroll, route_key, icon_txt, label_text, badge_txt, collapsed
                )
                item_frame.grid(row=row_idx, column=0, padx=2, pady=1, sticky="ew")
                row_idx += 1

        # 3. Footer compacto
        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.grid(row=3, column=0, padx=8 if collapsed else 14, pady=(4, 12), sticky="ew")
        footer.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(footer, height=1, fg_color=THEME["border_soft"]).grid(
            row=0, column=0, pady=(0, 8), sticky="ew"
        )

        self.db_status_lbl = ctk.CTkLabel(
            footer,
            text="●" if collapsed else tr("sidebar.db_ready", "● Base local lista"),
            font=ui_font(11, "bold"),
            text_color=THEME["accent_green"],
            anchor="center" if collapsed else "w",
        )
        self.db_status_lbl.grid(row=1, column=0, pady=(0, 6), sticky="ew")

        actions = ctk.CTkFrame(footer, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew")
        if collapsed:
            actions.grid_columnconfigure(0, weight=1)
            self.btn_export = ctk.CTkButton(
                actions, text="📤", width=44, height=26, corner_radius=6,
                fg_color=THEME["bg_row"], hover_color=THEME["bg_card_hover"],
                border_width=1, border_color=THEME["border"], text_color=THEME["text_muted"],
                font=ui_font(12), command=self.export_profile,
            )
            self.btn_export.grid(row=0, column=0, pady=2)
            self.btn_import = ctk.CTkButton(
                actions, text="📥", width=44, height=26, corner_radius=6,
                fg_color=THEME["bg_row"], hover_color=THEME["bg_card_hover"],
                border_width=1, border_color=THEME["border"], text_color=THEME["text_muted"],
                font=ui_font(12), command=self.import_profile,
            )
            self.btn_import.grid(row=1, column=0, pady=2)
            self.update_btn = ctk.CTkButton(
                actions, text="🔄", width=44, height=26, corner_radius=6,
                fg_color=THEME["bg_row"], hover_color=THEME["bg_card_hover"],
                border_width=1, border_color=THEME["border"], text_color=THEME["text_muted"],
                font=ui_font(12), command=self.check_for_app_updates,
            )
            self.update_btn.grid(row=2, column=0, pady=2)
        else:
            for col in range(3):
                actions.grid_columnconfigure(col, weight=1, uniform="sbfoot")
            self.btn_export = ctk.CTkButton(
                actions, text=t_ui("Export", "Export"), height=28, corner_radius=7,
                fg_color=THEME["bg_row"], hover_color=THEME["bg_card_hover"],
                border_width=1, border_color=THEME["border"], text_color=THEME["text_muted"],
                font=ui_font(11, "bold"), command=self.export_profile,
            )
            self.btn_export.grid(row=0, column=0, padx=(0, 3), sticky="ew")
            self.btn_import = ctk.CTkButton(
                actions, text=t_ui("Import", "Import"), height=28, corner_radius=7,
                fg_color=THEME["bg_row"], hover_color=THEME["bg_card_hover"],
                border_width=1, border_color=THEME["border"], text_color=THEME["text_muted"],
                font=ui_font(11, "bold"), command=self.import_profile,
            )
            self.btn_import.grid(row=0, column=1, padx=2, sticky="ew")
            self.update_btn = ctk.CTkButton(
                actions, text=f"v{APP_VERSION}", height=28, corner_radius=7,
                fg_color=THEME["bg_row"], hover_color=THEME["bg_card_hover"],
                border_width=1, border_color=THEME["border"], text_color=THEME["accent_gold"],
                font=ui_font(11, "bold"), command=self.check_for_app_updates,
            )
            self.update_btn.grid(row=0, column=2, padx=(3, 0), sticky="ew")

    def _create_nav_item(
        self,
        parent,
        route_key: str,
        icon_txt: str,
        label_text: str,
        badge_txt: str,
        collapsed: bool,
    ) -> ctk.CTkFrame:
        row_frame = ctk.CTkFrame(
            parent,
            height=34,
            corner_radius=8,
            fg_color="transparent",
            border_width=1,
            border_color=THEME["bg_deep"],
        )
        row_frame.grid_propagate(False)
        row_frame.grid_rowconfigure(0, weight=1)

        if collapsed:
            row_frame.grid_columnconfigure(0, weight=1)
            ico_lbl = ctk.CTkLabel(
                row_frame, text=icon_txt, font=ui_font(15, "bold"), text_color=THEME["text_muted"]
            )
            ico_lbl.grid(row=0, column=0)
            txt_lbl = None
            chev_lbl = None
        else:
            row_frame.grid_columnconfigure(1, weight=1)
            ico_lbl = ctk.CTkLabel(
                row_frame,
                text=icon_txt,
                width=22,
                font=ui_font(13, "bold"),
                text_color=THEME["text_muted"],
                anchor="center",
            )
            ico_lbl.grid(row=0, column=0, padx=(10, 8), sticky="w")

            txt_lbl = ctk.CTkLabel(
                row_frame,
                text=label_text,
                font=ui_font(12, "bold"),
                text_color=THEME["text_muted"],
                anchor="w",
            )
            txt_lbl.grid(row=0, column=1, sticky="ew")

            right_txt = badge_txt if badge_txt else "›"
            chev_lbl = ctk.CTkLabel(
                row_frame,
                text=right_txt,
                font=ui_font(12, "bold"),
                text_color=THEME["accent_gold"] if badge_txt else THEME["text_dim"],
                anchor="e",
            )
            chev_lbl.grid(row=0, column=2, padx=(6, 10), sticky="e")

        self._nav_rows[route_key] = {
            "frame": row_frame,
            "ico": ico_lbl,
            "txt": txt_lbl,
            "chev": chev_lbl,
            "badge": badge_txt,
        }

        def _on_click(_e=None, k=route_key) -> None:
            if k == "patch_notes":
                self.open_patch_notes()
            else:
                self.switch_tab(k)

        def _bind_all(w) -> None:
            try:
                w.configure(cursor="hand2")
            except Exception:
                pass
            w.bind("<Button-1>", _on_click, add="+")
            for ch in w.winfo_children():
                _bind_all(ch)

        _bind_all(row_frame)
        return row_frame

    def _apply_nav_button_state(self, tab_key: str, active: bool) -> None:
        meta = self._nav_rows.get(tab_key)
        if not meta:
            return
        frame = meta["frame"]
        if not frame.winfo_exists():
            return
        if active:
            frame.configure(fg_color=THEME["active_tab_bg"], border_color=THEME["border_alt"])
            meta["ico"].configure(text_color=THEME["accent_gold"])
            if meta["txt"] is not None:
                meta["txt"].configure(text_color=THEME["text_main"])
            if meta["chev"] is not None:
                meta["chev"].configure(text_color=THEME["accent_gold"])
        else:
            frame.configure(fg_color="transparent", border_color=THEME["bg_deep"])
            meta["ico"].configure(text_color=THEME["text_muted"])
            if meta["txt"] is not None:
                meta["txt"].configure(text_color=THEME["text_muted"])
            if meta["chev"] is not None:
                meta["chev"].configure(
                    text_color=THEME["accent_gold"] if meta["badge"] else THEME["text_dim"]
                )

    def _rebuild_sidebar_only(self) -> None:
        current_key = self._current_tab_key or "overview"
        try:
            self.sidebar_wrap.destroy()
        except Exception:
            pass
        self._build_sidebar()
        self._apply_nav_button_state(current_key, True)

    def toggle_sidebar_collapsed(self) -> None:
        self._sidebar_collapsed = not self._sidebar_collapsed
        set_user_preference("sidebar_collapsed", "1" if self._sidebar_collapsed else "0")
        self._rebuild_sidebar_only()

    # ------------------------------------------------------------------ Zona 2 & 3: Header + Viewport
    def _build_workspace(self) -> None:
        self.workspace_wrap = ctk.CTkFrame(self, fg_color=THEME["bg_dark"], corner_radius=0)
        self.workspace_wrap.grid(row=0, column=1, sticky="nsew")
        self.workspace_wrap.grid_columnconfigure(0, weight=1)
        self.workspace_wrap.grid_rowconfigure(0, weight=0)
        self.workspace_wrap.grid_rowconfigure(1, weight=1)

        # Header fijo (2 filas)
        self.header_wrap = ctk.CTkFrame(self.workspace_wrap, fg_color=THEME["bg_deep"], corner_radius=0)
        self.header_wrap.grid(row=0, column=0, sticky="ew")
        self.header_wrap.grid_columnconfigure(0, weight=1)

        # Fila 1: Utility Bar (Buscador Global + Controles)
        util_bar = ctk.CTkFrame(self.header_wrap, fg_color="transparent")
        util_bar.grid(row=0, column=0, padx=24, pady=(12, 8), sticky="ew")
        util_bar.grid_columnconfigure(0, weight=1)

        self.search_box_wrap = ctk.CTkFrame(
            util_bar,
            height=38,
            fg_color=THEME["bg_inset"],
            corner_radius=9,
            border_width=1,
            border_color=THEME["border"],
        )
        self.search_box_wrap.grid(row=0, column=0, padx=(0, 12), sticky="ew")
        self.search_box_wrap.grid_propagate(False)
        self.search_box_wrap.grid_columnconfigure(1, weight=1)
        self.search_box_wrap.grid_rowconfigure(0, weight=1)

        ctk.CTkLabel(
            self.search_box_wrap,
            text="🔍",
            font=ui_font(13),
            text_color=THEME["text_dim"],
        ).grid(row=0, column=0, padx=(12, 6))

        self.global_search_entry = ctk.CTkEntry(
            self.search_box_wrap,
            placeholder_text=tr(
                "header.search_placeholder",
                "Buscar quests, ítems, armas, mapas, bosses...",
            ),
            fg_color="transparent",
            border_width=0,
            text_color=THEME["text_main"],
            font=ui_font(13),
        )
        self.global_search_entry.grid(row=0, column=1, sticky="ew")
        self.global_search_entry.bind("<KeyRelease>", self._on_global_search_key)
        self.global_search_entry.bind("<Down>", lambda _e: self._move_search_sel(1))
        self.global_search_entry.bind("<Up>", lambda _e: self._move_search_sel(-1))
        self.global_search_entry.bind("<Return>", lambda _e: self._activate_search_sel())
        self.global_search_entry.bind("<Escape>", lambda _e: self._close_search_popup())

        ctk.CTkLabel(
            self.search_box_wrap,
            text="Ctrl+K",
            font=ui_font(10, "bold"),
            text_color=THEME["text_dim"],
            fg_color=THEME["bg_row"],
            corner_radius=5,
            padx=7,
            height=22,
        ).grid(row=0, column=2, padx=(6, 10))

        ctrl_row = ctk.CTkFrame(util_bar, fg_color="transparent")
        ctrl_row.grid(row=0, column=1, sticky="e")

        # Toggle Dark / Light
        self.theme_toggle_btn = ctk.CTkButton(
            ctrl_row,
            text="☀" if is_light_skin() else "🌙",
            width=38,
            height=36,
            corner_radius=9,
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["accent_gold"],
            font=ui_font(14, "bold"),
            command=self.toggle_dark_light,
        )
        self.theme_toggle_btn.grid(row=0, column=0, padx=(0, 6))

        # Toggle Idioma ES / EN
        self.lang_toggle_btn = ctk.CTkButton(
            ctrl_row,
            text=get_active_lang().upper(),
            width=42,
            height=36,
            corner_radius=9,
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["text_main"],
            font=ui_font(12, "bold"),
            command=self.toggle_language,
        )
        self.lang_toggle_btn.grid(row=0, column=1, padx=(0, 6))

        # Always on Top
        self.btn_topmost = ctk.CTkButton(
            ctrl_row,
            text="📌",
            width=38,
            height=36,
            corner_radius=9,
            fg_color=THEME["active_tab_bg"] if self._always_on_top else THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["accent_blue"] if self._always_on_top else THEME["border"],
            text_color=THEME["accent_blue"] if self._always_on_top else THEME["text_muted"],
            font=ui_font(13, "bold"),
            command=self.toggle_always_on_top,
        )
        self.btn_topmost.grid(row=0, column=2, padx=(0, 6))

        # Botón Sync primario dorado
        self.sync_btn = ctk.CTkButton(
            ctrl_row,
            text=t_ui("⟳ Sincronizar", "⟳ Sync"),
            width=126,
            height=36,
            corner_radius=9,
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_yellow"],
            text_color=get_accent_ink(),
            font=ui_font(12, "bold"),
            command=self.start_sync_in_background,
        )
        self.sync_btn.grid(row=0, column=3)

        # Fila 2: Game Mode Switcher Card (PvP / PvE / Seasonal)
        mode_shell = ctk.CTkFrame(
            self.header_wrap,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
        )
        mode_shell.grid(row=1, column=0, padx=24, pady=(0, 12), sticky="ew")
        mode_shell.grid_columnconfigure(0, weight=1)

        mode_top = ctk.CTkFrame(mode_shell, fg_color="transparent")
        mode_top.grid(row=0, column=0, padx=14, pady=(10, 8), sticky="ew")
        mode_top.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            mode_top,
            text=tr("header.game_mode", "SELECCIONAR MODO DE JUEGO"),
            font=ui_font(10, "bold"),
            text_color=THEME["text_main"],
        ).grid(row=0, column=0, padx=(0, 10), sticky="w")

        ctk.CTkLabel(
            mode_top,
            text=tr("header.game_mode_sub", "Cambiá entre perfiles de progresión independientes."),
            font=ui_font(11),
            text_color=THEME["text_dim"],
            anchor="w",
        ).grid(row=0, column=1, sticky="w")

        self.mode_active_lbl = ctk.CTkLabel(
            mode_top,
            text="",
            font=ui_font(11, "bold"),
            text_color=THEME["accent_green"],
            anchor="e",
        )
        self.mode_active_lbl.grid(row=0, column=2, sticky="e")

        cards_row = ctk.CTkFrame(mode_shell, fg_color="transparent")
        cards_row.grid(row=1, column=0, padx=14, pady=(0, 12), sticky="ew")
        for idx in range(3):
            cards_row.grid_columnconfigure(idx, weight=1, uniform="gamemode")

        self._mode_cards.clear()
        mode_icons = {"pvp": "⚔", "pve": "🛡", "seasonal": "📅"}
        for idx, mode_id in enumerate(GAME_MODES):
            meta = GAME_MODE_META[mode_id]
            sub = meta["subtitle_en"] if get_active_lang() == "en" else meta["subtitle_es"]
            card = ctk.CTkFrame(
                cards_row,
                height=52,
                corner_radius=9,
                border_width=1,
            )
            card.grid(
                row=0,
                column=idx,
                padx=(0 if idx == 0 else 5, 0 if idx == 2 else 5),
                sticky="ew",
            )
            card.grid_propagate(False)
            card.grid_columnconfigure(1, weight=1)
            card.grid_rowconfigure(0, weight=1)

            ico = ctk.CTkLabel(card, text=mode_icons[mode_id], font=ui_font(16, "bold"))
            ico.grid(row=0, column=0, padx=(14, 10))

            txt_box = ctk.CTkFrame(card, fg_color="transparent")
            txt_box.grid(row=0, column=1, sticky="w")
            t_lbl = ctk.CTkLabel(txt_box, text=meta["title"], font=ui_font(13, "bold"), anchor="w")
            t_lbl.grid(row=0, column=0, sticky="w")
            s_lbl = ctk.CTkLabel(txt_box, text=sub, font=ui_font(11), anchor="w")
            s_lbl.grid(row=1, column=0, sticky="w")

            check_lbl = ctk.CTkLabel(card, text="○", font=ui_font(14, "bold"))
            check_lbl.grid(row=0, column=2, padx=(8, 14), sticky="e")

            self._mode_cards[mode_id] = {
                "card": card,
                "ico": ico,
                "title": t_lbl,
                "sub": s_lbl,
                "check": check_lbl,
            }

            def _bind_mode(w, mid=mode_id) -> None:
                try:
                    w.configure(cursor="hand2")
                except Exception:
                    pass
                w.bind("<Button-1>", lambda _e: self._on_game_mode_selected(mid), add="+")
                for ch in w.winfo_children():
                    _bind_mode(ch, mid)

            _bind_mode(card)

        self._refresh_game_mode_ui()

        # Divisor inferior del header
        ctk.CTkFrame(self.header_wrap, height=1, fg_color=THEME["border_soft"], corner_radius=0).grid(
            row=2, column=0, sticky="ew"
        )

        # Viewport principal
        self.content_frame = ctk.CTkFrame(self.workspace_wrap, fg_color=THEME["bg_dark"], corner_radius=0)
        self.content_frame.grid(row=1, column=0, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

    def _refresh_game_mode_ui(self) -> None:
        active_id = self._active_game_mode
        active_title = GAME_MODE_META.get(active_id, {}).get("title", "PvP")
        if hasattr(self, "mode_active_lbl") and self.mode_active_lbl.winfo_exists():
            self.mode_active_lbl.configure(
                text=tr("header.active_badge", "✓ {mode} activo", mode=active_title)
            )
        ink = get_accent_ink()
        for mode_id, parts in self._mode_cards.items():
            card = parts["card"]
            if not card.winfo_exists():
                continue
            is_act = mode_id == active_id
            if is_act:
                card.configure(fg_color=THEME["accent_gold"], border_color=THEME["accent_gold"])
                parts["ico"].configure(text_color=ink)
                parts["title"].configure(text_color=ink)
                parts["sub"].configure(text_color=ink)
                parts["check"].configure(text="✓", text_color=ink)
            else:
                card.configure(fg_color=THEME["bg_row"], border_color=THEME["border"])
                parts["ico"].configure(text_color=THEME["text_muted"])
                parts["title"].configure(text_color=THEME["text_main"])
                parts["sub"].configure(text_color=THEME["text_dim"])
                parts["check"].configure(text="○", text_color=THEME["text_dim"])

    def _on_game_mode_selected(self, mode_id: str) -> None:
        if mode_id == self._active_game_mode:
            return
        self._active_game_mode = switch_game_mode(mode_id, datastore=get_datastore())
        self._refresh_game_mode_ui()
        for tab_frame in self.tabs.values():
            if hasattr(tab_frame, "reload_data"):
                try:
                    tab_frame.reload_data()
                except TypeError:
                    tab_frame.reload_data()
        self.refresh_hud_kpis()

    # ------------------------------------------------------------------ Navegación & Historial
    def _resolve_route(self, key: str, sub_view: str = "") -> Tuple[str, str]:
        if key in self._LEGACY_ROUTE_ALIASES:
            mapped_key, mapped_sub = self._LEGACY_ROUTE_ALIASES[key]
            return mapped_key, sub_view or mapped_sub
        return key, sub_view

    def _tab_label(self, key: str) -> str:
        meta = self._nav_meta.get(key)
        return meta[2] if meta else key.replace("_", " ").title()

    def _get_or_create_tab(self, tab_key: str) -> ctk.CTkFrame:
        if tab_key not in self.tabs:
            cls = self._tab_classes[tab_key]
            prev_key = self._nav_history[-1] if self._nav_history else ""
            back_lbl = self._tab_label(prev_key) if prev_key else ""
            if tab_key == "overview":
                frame = cls(
                    self.content_frame,
                    on_navigate=self.navigate_to_section,
                    on_back=self.go_back,
                    back_label=back_lbl,
                )
            elif tab_key == "raid_planner":
                frame = cls(
                    self.content_frame,
                    on_back=self.go_back,
                    back_label=back_lbl,
                )
            else:
                frame = LegacyTabHost(
                    self.content_frame,
                    tab_cls=cls,
                    section_title=self._tab_label(tab_key),
                    on_back=self.go_back,
                    back_label=back_lbl,
                )
            frame.grid(row=0, column=0, sticky="nsew")
            self.tabs[tab_key] = frame
        return self.tabs[tab_key]

    def switch_tab(self, selected_key: str, sub_view: str = "", record_history: bool = True) -> None:
        if not self.winfo_exists():
            return
        if selected_key == "patch_notes":
            self.open_patch_notes()
            return

        resolved_key, resolved_sub = self._resolve_route(selected_key, sub_view)
        if resolved_key not in self._tab_classes:
            resolved_key = "overview"

        prev_key = self._active_nav_key
        if prev_key == resolved_key and resolved_key in self.tabs:
            if resolved_sub:
                self._apply_subview(resolved_key, resolved_sub)
            return

        if record_history and prev_key and prev_key != resolved_key:
            if not self._nav_history or self._nav_history[-1] != prev_key:
                self._nav_history.append(prev_key)
                if len(self._nav_history) > 20:
                    self._nav_history.pop(0)

        if prev_key and prev_key != resolved_key and prev_key in self.tabs:
            self.tabs[prev_key].grid_remove()

        self._current_tab_key = resolved_key
        self._active_nav_key = resolved_key

        was_cached = resolved_key in self.tabs
        target_frame = self._get_or_create_tab(resolved_key)
        back_key = self._nav_history[-1] if self._nav_history else ""
        if hasattr(target_frame, "set_back_target"):
            target_frame.set_back_target(self._tab_label(back_key) if back_key else "", self.go_back)

        target_frame.grid(row=0, column=0, sticky="nsew")
        target_frame.tkraise()
        if was_cached and hasattr(target_frame, "on_tab_activated"):
            target_frame.on_tab_activated()
        if resolved_sub:
            self._apply_subview(resolved_key, resolved_sub)

        if prev_key and prev_key != resolved_key:
            self._apply_nav_button_state(prev_key, False)
        self._apply_nav_button_state(resolved_key, True)

    def _apply_subview(self, tab_key: str, sub_view: str) -> None:
        frame = self.tabs.get(tab_key)
        if not frame:
            return
        inner = frame.inner if isinstance(frame, LegacyTabHost) else frame
        if tab_key == "raid_planner" and hasattr(inner, "set_subview"):
            inner.set_subview(sub_view)
        elif tab_key == "flea" and hasattr(inner, "_switch_mode"):
            inner._switch_mode(sub_view)
        elif tab_key == "pmc_systems" and hasattr(inner, "_switch_view"):
            inner._switch_view(sub_view)

    def navigate_to_section(self, tab_key: str, sub_view: str = "") -> None:
        self.switch_tab(tab_key, sub_view=sub_view, record_history=True)

    def go_back(self) -> None:
        if not self._nav_history:
            self.switch_tab("overview", record_history=False)
            return
        prev = self._nav_history.pop()
        self.switch_tab(prev, record_history=False)

    def refresh_hud_kpis(self) -> None:
        ov = self.tabs.get("overview")
        if ov is not None and ov.winfo_exists() and hasattr(ov, "reload_data"):
            ov.reload_data()

    # ------------------------------------------------------------------ Tema e Idioma
    def toggle_dark_light(self) -> None:
        new_skin = "tarkov_index_dark" if is_light_skin() else "tarkov_index_light"
        set_user_preference("ui_skin", new_skin)
        apply_ui_skin(new_skin)
        self._apply_ctk_mode()
        self.configure(fg_color=THEME["bg_dark"])
        self._rebuild_workspace()

    def toggle_language(self) -> None:
        new_lang = "en" if get_active_lang() == "es" else "es"
        set_active_lang(new_lang)
        self._rebuild_workspace()

    def _rebuild_workspace(self) -> None:
        current_key = self._current_tab_key or "overview"
        self._close_search_popup()
        for frame in list(self.tabs.values()):
            try:
                frame.destroy()
            except Exception:
                pass
        self.tabs.clear()
        self._active_nav_key = ""

        try:
            self.sidebar_wrap.destroy()
        except Exception:
            pass
        try:
            self.workspace_wrap.destroy()
        except Exception:
            pass

        self._build_sidebar()
        self._build_workspace()
        self.switch_tab(current_key, record_history=False)

    # ------------------------------------------------------------------ Buscador Global Inline
    def open_global_search(self) -> None:
        if hasattr(self, "global_search_entry") and self.global_search_entry.winfo_exists():
            self.global_search_entry.focus_set()
            self.global_search_entry.select_range(0, "end")

    def _on_global_search_key(self, event) -> None:
        if event.keysym in ("Up", "Down", "Return", "Escape"):
            return
        if self._search_after_id is not None:
            try:
                self.after_cancel(self._search_after_id)
            except Exception:
                pass
        self._search_after_id = self.after(140, self._run_inline_search)

    def _run_inline_search(self) -> None:
        self._search_after_id = None
        if not self.winfo_exists():
            return
        q = self.global_search_entry.get().strip()
        if len(q) < 2:
            self._close_search_popup()
            return
        results = get_datastore().global_search(q)[:10]
        self._show_search_popup(results)

    def _show_search_popup(self, results: List[Dict[str, Any]]) -> None:
        self._close_search_popup()
        self._search_results = results
        self._search_selected_idx = 0 if results else -1

        popup = ctk.CTkFrame(
            self,
            fg_color=THEME["bg_card"],
            corner_radius=10,
            border_width=1,
            border_color=THEME["accent_gold"],
        )
        popup.grid_columnconfigure(0, weight=1)
        self._search_popup = popup
        self._search_result_widgets = []

        if not results:
            ctk.CTkLabel(
                popup,
                text=tr("search.no_results", "No se encontraron resultados coincidentes."),
                font=ui_font(12),
                text_color=THEME["text_dim"],
            ).grid(row=0, column=0, padx=16, pady=14, sticky="w")
        else:
            for idx, item in enumerate(results):
                row_f = ctk.CTkFrame(
                    popup,
                    fg_color=THEME["bg_card_hover"] if idx == 0 else "transparent",
                    corner_radius=7,
                )
                row_f.grid(row=idx, column=0, padx=6, pady=2, sticky="ew")
                row_f.grid_columnconfigure(1, weight=1)

                ctk.CTkLabel(
                    row_f,
                    text=item.get("category", ""),
                    font=ui_font(10, "bold"),
                    fg_color=THEME["bg_row"],
                    text_color=THEME["accent_gold"],
                    corner_radius=5,
                    padx=8,
                    height=22,
                ).grid(row=0, column=0, rowspan=2, padx=(8, 10), pady=6, sticky="w")

                ctk.CTkLabel(
                    row_f,
                    text=item.get("title", ""),
                    font=ui_font(12, "bold"),
                    text_color=THEME["text_main"],
                    anchor="w",
                ).grid(row=0, column=1, padx=(0, 8), pady=(5, 0), sticky="w")

                sub_lbl = ctk.CTkLabel(
                    row_f,
                    text=item.get("subtitle", ""),
                    font=ui_font(11),
                    text_color=THEME["text_muted"],
                    anchor="w",
                )
                sub_lbl.grid(row=1, column=1, padx=(0, 8), pady=(0, 5), sticky="w")
                attach_dynamic_wrap(sub_lbl, popup, horizontal_pad=160, min_wrap=200)

                def _bind_row(w, i=idx) -> None:
                    try:
                        w.configure(cursor="hand2")
                    except Exception:
                        pass
                    w.bind("<Button-1>", lambda _e: self._activate_search_idx(i), add="+")
                    for ch in w.winfo_children():
                        _bind_row(ch, i)

                _bind_row(row_f)
                self._search_result_widgets.append(row_f)

            ctk.CTkLabel(
                popup,
                text="↑ ↓ Navegar · Enter Abrir · Esc Cerrar",
                font=ui_font(10),
                text_color=THEME["text_dim"],
            ).grid(row=len(results), column=0, padx=12, pady=(4, 8), sticky="e")

        # Posicionar justo debajo de search_box_wrap sin tapar controles laterales
        self.update_idletasks()
        sx = self.search_box_wrap.winfo_rootx() - self.winfo_rootx()
        sy = self.search_box_wrap.winfo_rooty() - self.winfo_rooty() + self.search_box_wrap.winfo_height() + 4
        sw = max(460, self.search_box_wrap.winfo_width())
        popup.configure(width=sw)
        popup.place(x=sx, y=sy)
        popup.lift()

    def _move_search_sel(self, delta: int) -> None:
        if not self._search_results or not self._search_popup:
            return
        n = len(self._search_results)
        self._search_selected_idx = (self._search_selected_idx + delta) % n
        for idx, row_f in enumerate(self._search_result_widgets):
            if row_f.winfo_exists():
                row_f.configure(fg_color=THEME["bg_card_hover"] if idx == self._search_selected_idx else "transparent")

    def _activate_search_sel(self) -> None:
        if 0 <= self._search_selected_idx < len(self._search_results):
            self._activate_search_idx(self._search_selected_idx)

    def _activate_search_idx(self, idx: int) -> None:
        if not (0 <= idx < len(self._search_results)):
            return
        item = self._search_results[idx]
        self._close_search_popup()
        self._handle_global_search_nav(item.get("tab", "overview"), item.get("target", ""))

    def _close_search_popup(self) -> None:
        if self._search_popup is not None:
            try:
                self._search_popup.destroy()
            except Exception:
                pass
            self._search_popup = None
        self._search_results = []
        self._search_result_widgets = []
        self._search_selected_idx = -1

    def _on_root_click(self, event) -> None:
        if self._search_popup is None:
            return
        w = event.widget
        while w is not None:
            if w in (self._search_popup, self.search_box_wrap):
                return
            w = getattr(w, "master", None)
        self._close_search_popup()

    def _handle_global_search_nav(self, tab_key: str, target: str) -> None:
        self.switch_tab(tab_key)
        frame = self.tabs.get(tab_key)
        if not frame:
            return
        tab_frame = frame.inner if isinstance(frame, LegacyTabHost) else frame

        if tab_key == "quests" and hasattr(tab_frame, "search_entry"):
            tab_frame.search_entry.delete(0, "end")
            tab_frame.search_entry.insert(0, target)
            tab_frame._reset_and_apply_filters()
        elif tab_key == "maps" and hasattr(tab_frame, "_select_map"):
            tab_frame._select_map(target)
        elif tab_key == "bosses" and hasattr(tab_frame, "_select_boss"):
            tab_frame._select_boss(target)
        elif tab_key == "ballistics":
            if target.startswith("ARMOR:") and hasattr(tab_frame, "_open_armor_from_search"):
                tab_frame._open_armor_from_search(target.split(":", 1)[1])
            else:
                if hasattr(tab_frame, "_exit_armor_mode"):
                    tab_frame._exit_armor_mode()
                if hasattr(tab_frame, "search_entry"):
                    tab_frame.search_entry.delete(0, "end")
                    tab_frame.search_entry.insert(0, target)
                    tab_frame._reset_and_filter()
        elif tab_key == "containers" and hasattr(tab_frame, "open_from_search"):
            tab_frame.open_from_search(target)
        elif tab_key == "flea" and hasattr(tab_frame, "_quick_search"):
            tab_frame._quick_search(target)
        elif tab_key == "keys" and hasattr(tab_frame, "entry_search"):
            tab_frame.entry_search.delete(0, "end")
            tab_frame.entry_search.insert(0, target)
            if hasattr(tab_frame, "_schedule_render_keys"):
                tab_frame._schedule_render_keys()
        elif tab_key == "medical":
            if hasattr(tab_frame, "open_from_search"):
                tab_frame.open_from_search(target)
            elif hasattr(tab_frame, "entry_search"):
                tab_frame.entry_search.delete(0, "end")
                tab_frame.entry_search.insert(0, target)
                if hasattr(tab_frame, "_schedule_render_items"):
                    tab_frame._schedule_render_items()
        elif tab_key == "weapons" and target.startswith("MALFUNCTION:") and hasattr(tab_frame, "_switch_mode"):
            tab_frame._switch_mode("MALFUNCTIONS")
        elif tab_key == "pmc_systems" and hasattr(tab_frame, "open_from_search"):
            tab_frame.open_from_search(target)

    # ------------------------------------------------------------------ Sync / Updates / Perfil
    def _check_initial_sync(self) -> None:
        if not is_db_populated():
            self.start_sync_in_background()

    def _prewarm_background_caches(self) -> None:
        def worker():
            try:
                from core.quest_route_data import load_route_dataset
                load_route_dataset()
            except Exception:
                pass
            try:
                get_datastore().get_wiki_story_chapters()
            except Exception:
                pass
            try:
                prewarm_ui_thumbnails()
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def start_sync_in_background(self) -> None:
        self.sync_btn.configure(state="disabled", text=t_ui("⏳ Sincronizando…", "⏳ Syncing…"))
        collapsed = bool(self._sidebar_collapsed)
        self.db_status_lbl.configure(
            text="●" if collapsed else tr("sidebar.db_syncing", "● Descargando datos..."),
            text_color=THEME["accent_yellow"],
        )

        def worker():
            service = SyncService()

            def progress(_pct, msg):
                def update_ui():
                    if not self.winfo_exists():
                        return
                    if not self._sidebar_collapsed:
                        self.db_status_lbl.configure(text=f"● {msg}")

                self.after(0, update_ui)

            success = service.sync_all(progress_callback=progress)

            def on_finish():
                if not self.winfo_exists():
                    return
                self.sync_btn.configure(state="normal", text=t_ui("⟳ Sincronizar", "⟳ Sync"))
                is_col = bool(self._sidebar_collapsed)
                if success:
                    clear_image_ram_cache()
                    self.db_status_lbl.configure(
                        text="●" if is_col else tr("sidebar.db_ready", "● Base local lista"),
                        text_color=THEME["accent_green"],
                    )
                    for tab_obj in self.tabs.values():
                        if hasattr(tab_obj, "reload_data"):
                            try:
                                tab_obj.reload_data(force=True)
                            except TypeError:
                                tab_obj.reload_data()
                    self.refresh_hud_kpis()
                else:
                    self.db_status_lbl.configure(
                        text="●" if is_col else "● Error al sincronizar",
                        text_color=THEME["accent_red"],
                    )

            self.after(0, on_finish)

        threading.Thread(target=worker, daemon=True).start()

    def open_patch_notes(self) -> None:
        PatchNotesModal(self)

    def check_for_app_updates(self) -> None:
        collapsed = bool(self._sidebar_collapsed)
        self.update_btn.configure(state="disabled", text="⏳")

        def worker():
            info = check_github_release()

            def on_done():
                if not self.winfo_exists():
                    return
                self.update_btn.configure(
                    state="normal",
                    text="🔄" if collapsed else f"v{APP_VERSION}",
                )
                UpdateDialog(self, info)

            try:
                self.after(0, on_done)
            except RuntimeError:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def toggle_always_on_top(self) -> None:
        self._always_on_top = not self._always_on_top
        self.attributes("-topmost", self._always_on_top)
        self.btn_topmost.configure(
            fg_color=THEME["active_tab_bg"] if self._always_on_top else THEME["bg_card"],
            border_color=THEME["accent_blue"] if self._always_on_top else THEME["border"],
            text_color=THEME["accent_blue"] if self._always_on_top else THEME["text_muted"],
        )

    def export_profile(self) -> None:
        from tkinter import filedialog
        file_path = filedialog.asksaveasfilename(
            parent=self,
            title="Guardar Respaldo de Progreso TarkovScope",
            defaultextension=".json",
            filetypes=[("Perfil TTC (*.json)", "*.json")],
            initialfile=f"perfil_{self._active_game_mode}.json",
        )
        if not file_path:
            return
        try:
            data = get_datastore().export_profile()
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            if not self._sidebar_collapsed:
                self.db_status_lbl.configure(text="✓ Perfil exportado", text_color=THEME["accent_green"])
        except Exception as e:
            logger.error("Error al exportar perfil: %s", e)
            if not self._sidebar_collapsed:
                self.db_status_lbl.configure(text="✕ Error al exportar", text_color=THEME["accent_red"])

    def import_profile(self) -> None:
        from tkinter import filedialog
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Cargar Respaldo de Progreso TarkovScope",
            filetypes=[("Perfil TTC (*.json)", "*.json")],
        )
        if not file_path or not os.path.exists(file_path):
            return
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            ok = get_datastore().import_profile(data)
            if ok:
                if not self._sidebar_collapsed:
                    self.db_status_lbl.configure(text="✓ Perfil restaurado", text_color=THEME["accent_green"])
                for tab_obj in self.tabs.values():
                    if hasattr(tab_obj, "reload_data"):
                        tab_obj.reload_data()
                self.refresh_hud_kpis()
            else:
                if not self._sidebar_collapsed:
                    self.db_status_lbl.configure(text="✕ Formato inválido", text_color=THEME["accent_red"])
        except Exception as e:
            logger.error("Error al importar perfil: %s", e)
            if not self._sidebar_collapsed:
                self.db_status_lbl.configure(text="✕ Error al importar", text_color=THEME["accent_red"])


_APP_MUTEX_HANDLE = None


def _acquire_app_mutex() -> None:
    global _APP_MUTEX_HANDLE
    if sys.platform.startswith("win"):
        try:
            import ctypes
            _APP_MUTEX_HANDLE = ctypes.windll.kernel32.CreateMutexW(
                None, False, "TTC_TacticalTarkovCompanion_Mutex"
            )
        except Exception:
            pass


def main():
    _acquire_app_mutex()
    app = TarkovScopeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
