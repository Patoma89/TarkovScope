"""
Pruebas de tema TarkovIndex, componentes anti-solapamiento y layout de Fase 1.
"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import customtkinter as ctk

from core import config, database, datastore
from ui import theme
from ui.components import IndexCard, KpiTile, ResponsiveGrid, SectionHeroCard, SegmentedBar
from ui.views.view_overview import ViewOverview
from ui.views.view_raid_planner import ViewRaidPlanner


def assert_no_sibling_overlap(testcase: unittest.TestCase, container, tol: int = 1) -> None:
    """Verifica que ningún par de hijos mapeados de un contenedor se solapen (> tol px)."""
    children = [w for w in container.winfo_children() if w.winfo_ismapped()]
    boxes = []
    for w in children:
        x1 = w.winfo_x()
        y1 = w.winfo_y()
        x2 = x1 + w.winfo_width()
        y2 = y1 + w.winfo_height()
        if w.winfo_width() <= 0 or w.winfo_height() <= 0:
            continue
        boxes.append((w, x1, y1, x2, y2))

    for i in range(len(boxes)):
        w1, ax1, ay1, ax2, ay2 = boxes[i]
        for j in range(i + 1, len(boxes)):
            w2, bx1, by1, bx2, by2 = boxes[j]
            ox = min(ax2, bx2) - max(ax1, bx1)
            oy = min(ay2, by2) - max(ay1, by1)
            testcase.assertFalse(
                ox > tol and oy > tol,
                f"Solapamiento detectado entre {w1} ({ax1},{ay1},{ax2},{ay2}) y {w2} ({bx1},{by1},{bx2},{by2})",
            )


def _cleanup_tk_root(root) -> None:
    """Cancela callbacks 'after' pendientes antes de destruir la ventana para evitar warnings de Tcl/Tk."""
    try:
        pending = root.tk.call("after", "info")
        for aid in pending:
            try:
                root.after_cancel(aid)
            except Exception:
                pass
    except Exception:
        pass
    try:
        root.destroy()
    except Exception:
        pass


class TestPhase1ThemeAndLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.mkdtemp(prefix="ttc_ui_phase1_")
        cls._tmp_db = os.path.join(cls._tmpdir, "tarkov_data.db")
        if os.path.exists(config.DB_PATH):
            shutil.copy2(config.DB_PATH, cls._tmp_db)
        cls._orig_cfg_db = config.DB_PATH
        cls._orig_db_db = database.DB_PATH
        cls._orig_ds_db = getattr(datastore, "DB_PATH", config.DB_PATH)
        cls._orig_default_ds = getattr(datastore, "_DEFAULT_DATASTORE", None)
        config.DB_PATH = cls._tmp_db
        database.DB_PATH = cls._tmp_db
        if hasattr(datastore, "DB_PATH"):
            datastore.DB_PATH = cls._tmp_db
        if hasattr(datastore, "_DEFAULT_DATASTORE"):
            datastore._DEFAULT_DATASTORE = None
        database.init_db(cls._tmp_db)

    @classmethod
    def tearDownClass(cls):
        config.DB_PATH = cls._orig_cfg_db
        database.DB_PATH = cls._orig_db_db
        if hasattr(datastore, "DB_PATH"):
            datastore.DB_PATH = cls._orig_ds_db
        if hasattr(datastore, "_DEFAULT_DATASTORE"):
            datastore._DEFAULT_DATASTORE = cls._orig_default_ds
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def test_tarkov_index_skins_registered_and_default(self):
        self.assertIn("tarkov_index_dark", config.THEME_SKINS)
        self.assertIn("tarkov_index_light", config.THEME_SKINS)
        self.assertIn("tarkov_index_dark", config.THEME_SKIN_META)
        self.assertIn("tarkov_index_light", config.THEME_SKIN_META)

        orig = theme.get_active_skin_id()
        try:
            theme.apply_ui_skin("tarkov_index_dark")
            self.assertFalse(theme.is_light_skin())
            self.assertEqual(config.THEME["bg_dark"], "#101210")
            self.assertEqual(config.THEME["accent_gold"], "#D7B981")

            theme.apply_ui_skin("tarkov_index_light")
            self.assertTrue(theme.is_light_skin())
            self.assertEqual(theme.get_accent_ink(), "#201B12")
        finally:
            theme.apply_ui_skin(orig)

    def test_components_and_views_zero_overlap_across_resolutions(self):
        try:
            root = ctk.CTk()
            root.attributes("-alpha", 0.0)
        except Exception as exc:
            self.skipTest(f"No hay servidor gráfico Tk disponible: {exc}")
            return

        try:
            root.grid_columnconfigure(0, weight=1)
            root.grid_rowconfigure(0, weight=1)

            # 1. ResponsiveGrid + Cards
            grid = ResponsiveGrid(root, min_col_width=280, max_cols=3, gap=12)
            grid.grid(row=0, column=0, sticky="nsew")
            for i in range(6):
                grid.add_item(
                    IndexCard(
                        grid,
                        icon="⌖",
                        eyebrow=f"CAT {i}",
                        title=f"Tarjeta de prueba {i}",
                        description="Descripción larga que debe ajustarse sin pisar tarjetas vecinas.",
                        footer_text="Metadata",
                    )
                )

            for width, expected_min_cols in ((1440, 3), (960, 2), (520, 1)):
                root.geometry(f"{width}x800+40+40")
                root.update()
                grid.relayout(force=True)
                root.update()
                self.assertGreaterEqual(grid._current_cols, expected_min_cols if width >= 960 else 1)
                assert_no_sibling_overlap(self, grid)

            grid.destroy()

            # 2. SectionHeroCard + SegmentedBar + KpiTile
            hero = SectionHeroCard(
                root,
                icon="🎯",
                eyebrow="TEST / HERO",
                title="Título Largo de Prueba",
                subtitle="Subtítulo suficientemente largo para validar el ajuste automático de línea.",
                meta_text="Fuente local",
            )
            hero.grid(row=0, column=0, sticky="ew")
            seg = SegmentedBar(hero.right_slot, items=[("a", "Vista A"), ("b", "Vista B")])
            seg.grid(row=0, column=0)
            tile = KpiTile(root, eyebrow="KPI", value="12 / 44", subtitle="Estado")
            tile.grid(row=1, column=0, sticky="ew")
            root.geometry("1280x800+40+40")
            root.update()
            assert_no_sibling_overlap(self, hero)
            assert_no_sibling_overlap(self, seg)
            hero.destroy()
            tile.destroy()

            # 3. ViewOverview y ViewRaidPlanner
            ov = ViewOverview(root)
            ov.grid(row=0, column=0, sticky="nsew")
            root.geometry("1440x900+20+20")
            root.update()
            ov.kpi_grid.relayout(force=True)
            ov.catalog_grid.relayout(force=True)
            root.update()
            assert_no_sibling_overlap(self, ov.kpi_grid)
            assert_no_sibling_overlap(self, ov.catalog_grid)
            assert_no_sibling_overlap(self, ov.spotlight)
            ov.destroy()

            rp = ViewRaidPlanner(root)
            rp.grid(row=0, column=0, sticky="nsew")
            root.geometry("1160x740+20+20")
            root.update()
            assert_no_sibling_overlap(self, rp.prog_container)
            rp.set_subview("route")
            root.update()
            assert_no_sibling_overlap(self, rp.route_container)
            rp.destroy()
        finally:
            _cleanup_tk_root(root)

    def test_app_mainloop_starts_navigates_and_exits_without_hang(self):
        import time
        import TarkovScope

        try:
            app = TarkovScope.TarkovScopeApp()
            app.attributes("-alpha", 0.0)
        except Exception as exc:
            self.skipTest(f"No hay servidor gráfico Tk disponible: {exc}")
            return

        t0 = time.perf_counter()
        try:
            def _step():
                if not app.winfo_exists():
                    return
                if getattr(app, "_window_exists", False):
                    app.switch_tab("raid_planner")
                    app.after(300, app.quit)
                else:
                    app.after(100, _step)

            app.after(100, _step)
            app.mainloop()
            elapsed = time.perf_counter() - t0
            self.assertLess(elapsed, 8.0)
            assert_no_sibling_overlap(self, app)
            assert_no_sibling_overlap(self, app.header_wrap)
        finally:
            _cleanup_tk_root(app)


if __name__ == "__main__":
    unittest.main()
