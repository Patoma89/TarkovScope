"""
TarkovScope - Vista Overview (Home estilo TarkovIndex)
Presenta el resumen operativo del perfil activo (PvP / PvE / Seasonal),
KPIs principales, Spotlight del Raid Planner y la grilla de exploración de la base de datos.
"""
from typing import Callable, List, Optional, Tuple
import customtkinter as ctk

from core.config import THEME
from core.datastore import get_datastore
from core.game_mode import GAME_MODE_META, get_active_game_mode
from core.i18n import get_active_lang, t_ui
from core.pmc_prestige_achievements_data import ACHIEVEMENTS_CATALOG
from core.progression_plan_store import load_config as load_plan_config, load_progress as load_plan_progress
from core.tarkov_time import get_tarkov_raid_times
from core.user_data import get_prestige_level, get_unlocked_achievement_ids
from core.weapons_data import KAPPA_COLLECTOR_ITEMS
from ui.components import (
    IndexCard,
    KpiTile,
    ResponsiveGrid,
    SectionHeroCard,
    TarkovPage,
    attach_dynamic_wrap,
)
from ui.theme import get_accent_ink, ui_font


class ViewOverview(TarkovPage):
    """Home estilo TarkovIndex con KPIs, Raid Planner Spotlight y grilla de categorías."""

    def __init__(
        self,
        master,
        on_navigate: Optional[Callable[[str, str], None]] = None,
        on_back: Optional[Callable[[], None]] = None,
        back_label: str = "",
        **kwargs,
    ):
        super().__init__(
            master,
            section_title="Overview",
            on_back=on_back,
            back_label=back_label,
            **kwargs,
        )
        self._on_navigate = on_navigate
        self._clock_after_id: Optional[str] = None
        self._build_ui()
        self.reload_data()
        self._schedule_clock()

    def _navigate(self, route_key: str, sub_view: str = "") -> None:
        if callable(self._on_navigate):
            self._on_navigate(route_key, sub_view)

    def _build_ui(self) -> None:
        mode_id = get_active_game_mode()
        mode_title = GAME_MODE_META.get(mode_id, {}).get("title", "PvP")

        # 1. Hero Card
        self.hero = SectionHeroCard(
            self.body,
            icon="⌖",
            eyebrow=f"{t_ui('BASE DE DATOS TÁCTICA', 'TACTICAL DATABASE')}  /  {mode_title.upper()}",
            title="TarkovScope",
            subtitle=t_ui(
                "Compañero táctico offline-first para Escape from Tarkov: misiones, Raid Planner, balística, armas, mapas, economía y Hideout.",
                "Offline-first Escape from Tarkov companion: quests, Raid Planner, ballistics, weapons, maps, economy and Hideout.",
            ),
            meta_text=t_ui(
                "Datos locales en memoria RAM (<1 ms) · Perfiles independientes PvP / PvE / Seasonal",
                "In-memory local RAM datastore (<1 ms) · Independent PvP / PvE / Seasonal profiles",
            ),
        )
        self.hero.grid(row=0, column=0, pady=(0, 14), sticky="ew")

        right = self.hero.right_slot
        right.grid_columnconfigure(0, weight=1)

        self.clock_badge = ctk.CTkLabel(
            right,
            text="🔆 --:--  |  🌙 --:--",
            height=30,
            corner_radius=8,
            fg_color=THEME["bg_row"],
            text_color=THEME["text_main"],
            font=ui_font(12, "bold", mono=True),
            padx=12,
        )
        self.clock_badge.grid(row=0, column=0, pady=(0, 8), sticky="e")

        ctk.CTkButton(
            right,
            text=t_ui("🎯 Abrir Raid Planner", "🎯 Open Raid Planner"),
            height=34,
            corner_radius=8,
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_yellow"],
            text_color=get_accent_ink(),
            font=ui_font(12, "bold"),
            command=lambda: self._navigate("raid_planner", "progression"),
        ).grid(row=1, column=0, sticky="e")

        # 2. Franja de 4 KPIs
        self.kpi_grid = ResponsiveGrid(self.body, min_col_width=210, max_cols=4, gap=12)
        self.kpi_grid.grid(row=1, column=0, pady=(0, 14), sticky="ew")

        self.kpi_quests = KpiTile(
            self.kpi_grid,
            eyebrow="QUESTS",
            value="0 / 0",
            subtitle=t_ui("0% completado", "0% complete"),
            value_color=THEME["accent_gold"],
            on_click=lambda: self._navigate("quests", ""),
        )
        self.kpi_kappa = KpiTile(
            self.kpi_grid,
            eyebrow="COLLECTOR (KAPPA)",
            value="0 / 44",
            subtitle=t_ui("Ítems FiR en alijo", "FiR items in stash"),
            value_color=THEME["accent_green"],
            on_click=lambda: self._navigate("flea", "KAPPA"),
        )
        self.kpi_hideout = KpiTile(
            self.kpi_grid,
            eyebrow="HIDEOUT",
            value="0 / 0",
            subtitle=t_ui("Módulos construidos", "Built modules"),
            value_color=THEME["accent_blue"],
            on_click=lambda: self._navigate("flea", "HIDEOUT"),
        )
        self.kpi_pmc = KpiTile(
            self.kpi_grid,
            eyebrow=t_ui("LOGROS & PRESTIGIO", "ACHIEVEMENTS & PRESTIGE"),
            value="0 / 0",
            subtitle=t_ui("Prestigio 0", "Prestige 0"),
            value_color=THEME["text_main"],
            on_click=lambda: self._navigate("pmc_systems", "achievements"),
        )
        for tile in (self.kpi_quests, self.kpi_kappa, self.kpi_hideout, self.kpi_pmc):
            self.kpi_grid.add_item(tile)
        self.kpi_grid.relayout(force=True)

        # 3. Spotlight Exclusivo: Planeo de Raid
        self.spotlight = ctk.CTkFrame(
            self.body,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["accent_gold"],
        )
        self.spotlight.grid(row=2, column=0, pady=(0, 18), sticky="ew")
        self.spotlight.grid_columnconfigure(0, weight=1)
        self.spotlight.grid_columnconfigure(1, weight=0)

        sp_left = ctk.CTkFrame(self.spotlight, fg_color="transparent")
        sp_left.grid(row=0, column=0, padx=18, pady=14, sticky="nsew")
        sp_left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sp_left,
            text=t_ui("EXCLUSIVO TARKOVSCOPE · PLANEO DE RAID", "TARKOVSCOPE EXCLUSIVE · RAID PLANNING"),
            font=ui_font(10, "bold"),
            text_color=THEME["accent_gold"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            sp_left,
            text=t_ui("Raid Planner: Metas + Ruta Óptima por Spawn", "Raid Planner: Goals + Optimal Spawn Route"),
            font=ui_font(17, "bold"),
            text_color=THEME["text_main"],
            anchor="w",
        ).grid(row=1, column=0, pady=(2, 4), sticky="w")

        self.spotlight_summary_lbl = ctk.CTkLabel(
            sp_left,
            text="",
            font=ui_font(12),
            text_color=THEME["text_muted"],
            justify="left",
            anchor="w",
        )
        self.spotlight_summary_lbl.grid(row=2, column=0, sticky="ew")
        attach_dynamic_wrap(self.spotlight_summary_lbl, sp_left, horizontal_pad=24, min_wrap=220)

        sp_actions = ctk.CTkFrame(self.spotlight, fg_color="transparent")
        sp_actions.grid(row=0, column=1, padx=18, pady=14, sticky="e")

        ctk.CTkButton(
            sp_actions,
            text=t_ui("📋 Plan de Progresión", "📋 Progression Plan"),
            height=34,
            corner_radius=8,
            fg_color=THEME["accent_gold"],
            hover_color=THEME["accent_yellow"],
            text_color=get_accent_ink(),
            font=ui_font(12, "bold"),
            command=lambda: self._navigate("raid_planner", "progression"),
        ).grid(row=0, column=0, padx=(0, 8))

        ctk.CTkButton(
            sp_actions,
            text=t_ui("🧭 Ruta de Incursión", "🧭 Raid Route"),
            height=34,
            corner_radius=8,
            fg_color=THEME["bg_row"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border_alt"],
            text_color=THEME["text_main"],
            font=ui_font(12, "bold"),
            command=lambda: self._navigate("raid_planner", "route"),
        ).grid(row=0, column=1)

        # 4. Explorar la base de datos
        ctk.CTkLabel(
            self.body,
            text=t_ui("Explorar la base de datos", "Browse the database"),
            font=ui_font(18, "bold"),
            text_color=THEME["text_main"],
            anchor="w",
        ).grid(row=3, column=0, pady=(2, 10), sticky="w")

        self.catalog_grid = ResponsiveGrid(self.body, min_col_width=290, max_cols=3, gap=12)
        self.catalog_grid.grid(row=4, column=0, sticky="ew")
        self._populate_catalog_cards()

    def _catalog_entries(self) -> List[Tuple[str, str, str, str, str, str, str]]:
        return [
            (
                "📜",
                t_ui("PROGRESIÓN", "PROGRESSION"),
                t_ui("Quests", "Quests"),
                t_ui(
                    "Árbol correlativo completo, filtros por trader o mapa, guías offline y requisitos Kappa.",
                    "Full correlative quest tree, trader/map filters, offline guides and Kappa requirements.",
                ),
                t_ui("Catálogo & Cadena", "Catalog & Chain"),
                "quests",
                "",
            ),
            (
                "📕",
                t_ui("PROGRESIÓN", "PROGRESSION"),
                t_ui("Historia Principal", "Main Story"),
                t_ui(
                    "Los 10 capítulos de la campaña principal de Tarkov, finales y progreso paso a paso.",
                    "All 10 main campaign chapters, endings and step-by-step progression.",
                ),
                t_ui("10 Capítulos", "10 Chapters"),
                "story_quests",
                "",
            ),
            (
                "🏆",
                t_ui("PROGRESIÓN", "PROGRESSION"),
                "Road to Kappa",
                t_ui(
                    "Seguimiento de los 44 ítems FiR de Collector y misiones obligatorias para el contenedor Kappa.",
                    "Track all 44 Collector FiR items and required quests for the Kappa container.",
                ),
                t_ui("44 ítems FiR", "44 FiR items"),
                "flea",
                "KAPPA",
            ),
            (
                "⭐",
                t_ui("PROGRESIÓN", "PROGRESSION"),
                t_ui("Skills, Logros & Prestigio", "Skills, Achievements & Prestige"),
                t_ui(
                    "Habilidades de personaje, maestría de armas, catálogo de logros y niveles de Prestigio.",
                    "Character skills, weapon mastery, achievement catalog and Prestige levels.",
                ),
                t_ui("PMC & Sistemas", "PMC & Systems"),
                "pmc_systems",
                "",
            ),
            (
                "🔫",
                t_ui("ÍTEMS Y COMBATE", "ITEMS & COMBAT"),
                t_ui("Armas & Weapon Builder", "Weapons & Weapon Builder"),
                t_ui(
                    "Workbench interactivo con ranuras, estadísticas en vivo, presets Gunsmith y fallos.",
                    "Interactive workbench with slots, live stats, Gunsmith presets and malfunctions.",
                ),
                t_ui("Modding Studio", "Modding Studio"),
                "weapons",
                "",
            ),
            (
                "💥",
                t_ui("ÍTEMS Y COMBATE", "ITEMS & COMBAT"),
                t_ui("Munición, Blindaje & Duelo", "Ammunition, Armour & Duel"),
                t_ui(
                    "Tabla balística por calibre, placas y chalecos Clase 1-6 y simulador de disparos para matar.",
                    "Caliber ballistics table, Class 1-6 armour & plates and STK duel simulator.",
                ),
                t_ui("Balística & Placas", "Ballistics & Plates"),
                "ballistics",
                "",
            ),
            (
                "🎒",
                t_ui("ÍTEMS Y COMBATE", "ITEMS & COMBAT"),
                t_ui("Contenedores Seguros & Rigs", "Secure Containers & Rigs"),
                t_ui(
                    "Comparativa de contenedores seguros, chalecos tácticos, mochilas y cajas de almacenamiento.",
                    "Compare secure containers, tactical rigs, backpacks and storage cases.",
                ),
                t_ui("Capacidad & Peso", "Capacity & Weight"),
                "containers",
                "",
            ),
            (
                "🔑",
                t_ui("ÍTEMS Y COMBATE", "ITEMS & COMBAT"),
                t_ui("Llaves & Keycards", "Keys & Keycards"),
                t_ui(
                    "Catálogo completo de llaves por mapa, uso en quests, loot de alto valor y control de posesión.",
                    "Complete key catalog by map, quest usage, high-value loot and owned tracker.",
                ),
                t_ui("Checklist de Llaves", "Keys Checklist"),
                "keys",
                "",
            ),
            (
                "💉",
                t_ui("ÍTEMS Y COMBATE", "ITEMS & COMBAT"),
                t_ui("Medicina, Stims & Provisiones", "Medical, Stims & Provisions"),
                t_ui(
                    "Inyectores, kits quirúrgicos, tiempos de uso, efectos secundarios y provisiones.",
                    "Injectors, surgical kits, use times, side effects and provisions.",
                ),
                t_ui("Supervivencia", "Survival"),
                "medical",
                "",
            ),
            (
                "🧭",
                t_ui("UBICACIONES", "LOCATIONS"),
                t_ui("Mapas Interactivos", "Interactive Maps"),
                t_ui(
                    "Planos tácticos en HD con extracciones, llaves, loot, zonas de bosses y alfileres propios.",
                    "HD tactical maps with extracts, keys, loot, boss zones and custom markers.",
                ),
                t_ui("Mapas & Alfileres", "Maps & Markers"),
                "maps",
                "",
            ),
            (
                "💀",
                t_ui("UBICACIONES", "LOCATIONS"),
                t_ui("Bosses & Facciones", "Bosses & Enemy Factions"),
                t_ui(
                    "Probabilidades de spawn PvP/PvE, guardias, mapas de aparición, HP y facciones enemigas.",
                    "PvP/PvE spawn rates, guards, spawn maps, HP and enemy factions.",
                ),
                t_ui("Intel de Combate", "Combat Intel"),
                "bosses",
                "",
            ),
            (
                "📦",
                t_ui("ECONOMÍA Y REFUGIO", "ECONOMY & HIDEOUT"),
                t_ui("Traders, Hideout, Barters & FiR", "Traders, Hideout, Barters & FiR"),
                t_ui(
                    "Estaciones del Hideout, crafteos rentables, intercambios, ítems FiR y surtido por Trader.",
                    "Hideout stations, crafting recipes, barters, FiR items and Trader assortment.",
                ),
                t_ui("Alijo & Refugio", "Stash & Hideout"),
                "flea",
                "",
            ),
        ]

    def _populate_catalog_cards(self) -> None:
        self.catalog_grid.clear()
        for icon, eyebrow, title, desc, footer, route_key, sub_view in self._catalog_entries():
            card = IndexCard(
                self.catalog_grid,
                icon=icon,
                eyebrow=eyebrow,
                title=title,
                description=desc,
                footer_text=footer,
                on_click=lambda rk=route_key, sv=sub_view: self._navigate(rk, sv),
            )
            self.catalog_grid.add_item(card)
        self.catalog_grid.relayout(force=True)

    def reload_data(self) -> None:
        if not self.winfo_exists():
            return
        try:
            ds = get_datastore()
            q_done, q_total = ds.get_quest_completion_counts()
            q_pct = int(round((q_done / q_total) * 100)) if q_total else 0
            self.kpi_quests.set_value(
                f"{q_done} / {q_total}",
                t_ui(f"{q_pct}% completado", f"{q_pct}% complete"),
                THEME["accent_gold"],
            )

            k_total = len(KAPPA_COLLECTOR_ITEMS)
            k_done = sum(1 for it in KAPPA_COLLECTOR_ITEMS if ds.get_stash_count(f"kappa:{it['name']}") >= 1)
            self.kpi_kappa.set_value(
                f"{k_done} / {k_total}",
                t_ui("Ítems FiR en alijo", "FiR items in stash"),
                THEME["accent_green"],
            )

            h_mods = ds.get_hideout_modules(progression_mode="ALL")
            h_total = len(h_mods)
            h_done = sum(1 for m in h_mods if m.get("is_completed"))
            self.kpi_hideout.set_value(
                f"{h_done} / {h_total}",
                t_ui("Módulos construidos", "Built modules"),
                THEME["accent_blue"],
            )

            a_total = len(ACHIEVEMENTS_CATALOG)
            a_done = len(get_unlocked_achievement_ids())
            prestige = get_prestige_level()
            self.kpi_pmc.set_value(
                f"{a_done} / {a_total}",
                t_ui(f"Prestigio {prestige}", f"Prestige {prestige}"),
                THEME["text_main"],
            )

            mode_id = get_active_game_mode()
            mode_title = GAME_MODE_META.get(mode_id, {}).get("title", "PvP")
            self.hero.eyebrow_lbl.configure(
                text=f"{t_ui('BASE DE DATOS TÁCTICA', 'TACTICAL DATABASE')}  /  {mode_title.upper()}"
            )

            cfg = load_plan_config()
            prog = load_plan_progress()
            n_goals = len(cfg.get("goals", []))
            faction = cfg.get("faction", "BEAR")
            lvl = cfg.get("player_level", 1)
            n_done = len(prog.get("done", set()))
            self.spotlight_summary_lbl.configure(
                text=t_ui(
                    f"Perfil {mode_title} · Facción {faction} · Nivel {lvl} · {n_goals} meta(s) configurada(s) · {n_done} quests sincronizadas.",
                    f"{mode_title} Profile · {faction} · Level {lvl} · {n_goals} goal(s) configured · {n_done} synced quests.",
                )
            )
            self.update_clock()
        except Exception:
            pass

    def update_clock(self) -> None:
        if not self.winfo_exists() or not hasattr(self, "clock_badge"):
            return
        try:
            t = get_tarkov_raid_times()
            l_ico = "🌙" if t["left_is_night"] else "🔆"
            r_ico = "🌙" if t["right_is_night"] else "🔆"
            self.clock_badge.configure(
                text=f"{l_ico} {t['left_short']}  |  {r_ico} {t['right_short']}",
                text_color=THEME["accent_yellow"] if t["cultists_window_active"] else THEME["text_main"],
            )
        except Exception:
            pass

    def _schedule_clock(self) -> None:
        if not self.winfo_exists():
            return
        self.update_clock()
        self._clock_after_id = self.after(1000, self._schedule_clock)

    def on_tab_activated(self) -> None:
        self.reload_data()

    def destroy(self) -> None:
        if self._clock_after_id is not None:
            try:
                self.after_cancel(self._clock_after_id)
            except Exception:
                pass
            self._clock_after_id = None
        super().destroy()
