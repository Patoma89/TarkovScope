"""
TarkovScope - Librería de Componentes UI Estilo TarkovIndex (Anti-Solapamiento)
Provee bloques reutilizables basados 100% en grid/pack estricto, wrap dinámico,
grillas responsivas y la paleta táctica activa (THEME).
"""
from typing import Callable, List, Optional, Sequence, Tuple
import customtkinter as ctk

from core.config import THEME
from core.i18n import tr
from ui.theme import bind_card_hover, get_accent_ink, get_hover_border, ui_font


def attach_dynamic_wrap(
    label: ctk.CTkLabel,
    container,
    horizontal_pad: int = 32,
    min_wrap: int = 160,
) -> None:
    """Actualiza el wraplength de un CTkLabel en píxeles lógicos sin loops de DPI."""
    initial_wrap = max(min_wrap, 240)
    state = {"after_id": None, "last_w": 0, "last_target": initial_wrap}
    try:
        label.configure(wraplength=initial_wrap)
    except Exception:
        pass

    def _apply() -> None:
        state["after_id"] = None
        try:
            if not label.winfo_exists() or not container.winfo_exists():
                return
            w = container.winfo_width()
            if w <= 40:
                return
            scaling = label._get_widget_scaling() if hasattr(label, "_get_widget_scaling") else 1.0
            logical_w = int(w / max(0.5, scaling))
            target = max(min_wrap, logical_w - horizontal_pad)
            state["last_w"] = w
            if abs(target - state["last_target"]) >= 16:
                state["last_target"] = target
                label.configure(wraplength=target)
        except Exception:
            pass

    def _on_configure(event=None) -> None:
        if event is not None:
            w = getattr(event, "width", 0)
            if w <= 40 or abs(w - state["last_w"]) < 12:
                return
        if state["after_id"] is not None:
            try:
                container.after_cancel(state["after_id"])
            except Exception:
                pass
        try:
            if container.winfo_exists():
                state["after_id"] = container.after(50, _apply)
        except Exception:
            pass

    try:
        container.bind("<Configure>", _on_configure, add="+")
    except Exception:
        pass


class TarkovPage(ctk.CTkFrame):
    """Contenedor base de página con breadcrumb, botón ← Volver y cuerpo scrollable."""

    def __init__(
        self,
        master,
        section_title: str = "",
        on_back: Optional[Callable[[], None]] = None,
        back_label: str = "",
        **kwargs,
    ):
        super().__init__(master, fg_color=THEME["bg_dark"], corner_radius=0, **kwargs)
        self._on_back = on_back
        self._section_title = section_title

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        # Fila 0: Breadcrumb + Botón ← Volver
        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.grid(row=0, column=0, padx=24, pady=(12, 4), sticky="ew")
        self.top_bar.grid_columnconfigure(0, weight=1)

        self.breadcrumb_lbl = ctk.CTkLabel(
            self.top_bar,
            text=f"{tr('header.ref_library', 'Biblioteca de referencia')}  /  {section_title}",
            font=ui_font(12, "bold"),
            text_color=THEME["text_dim"],
            anchor="w",
        )
        self.breadcrumb_lbl.grid(row=0, column=0, sticky="w")

        self.back_btn = ctk.CTkButton(
            self.top_bar,
            text="",
            height=28,
            corner_radius=8,
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            border_width=1,
            border_color=THEME["border"],
            text_color=THEME["accent_gold"],
            font=ui_font(12, "bold"),
            command=self._trigger_back,
        )
        self.set_back_target(back_label, on_back)

        # Fila 1: Scroll principal
        self.scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=THEME["bg_dark"],
            corner_radius=0,
            scrollbar_button_color=THEME["border"],
            scrollbar_button_hover_color=THEME["accent_gold"],
        )
        self.scroll.grid(row=1, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)

        self.body = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.body.grid(row=0, column=0, padx=24, pady=(4, 28), sticky="nsew")
        self.body.grid_columnconfigure(0, weight=1)

    def _trigger_back(self) -> None:
        if callable(self._on_back):
            self._on_back()

    def set_section_title(self, title: str) -> None:
        self._section_title = title
        if self.breadcrumb_lbl.winfo_exists():
            self.breadcrumb_lbl.configure(
                text=f"{tr('header.ref_library', 'Biblioteca de referencia')}  /  {title}"
            )

    def set_back_target(self, label: str, callback: Optional[Callable[[], None]]) -> None:
        self._on_back = callback
        if not self.back_btn.winfo_exists():
            return
        if label and callable(callback):
            self.back_btn.configure(text=tr("header.back_to", "← Volver a {section}", section=label))
            self.back_btn.grid(row=0, column=1, padx=(12, 0), sticky="e")
        else:
            self.back_btn.grid_forget()


class SectionHeroCard(ctk.CTkFrame):
    """Tarjeta Hero superior estilo TarkovIndex con eyebrow, título, subtítulo y slot derecho."""

    def __init__(
        self,
        master,
        icon: str,
        eyebrow: str,
        title: str,
        subtitle: str,
        meta_text: str = "",
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
            **kwargs,
        )
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        left = ctk.CTkFrame(self, fg_color="transparent")
        left.grid(row=0, column=0, padx=20, pady=18, sticky="nsew")
        left.grid_columnconfigure(1, weight=1)

        icon_box = ctk.CTkFrame(
            left,
            width=40,
            height=40,
            corner_radius=9,
            fg_color=THEME["bg_row"],
            border_width=1,
            border_color=THEME["border_alt"],
        )
        icon_box.grid(row=0, column=0, rowspan=2, padx=(0, 14), pady=(0, 6), sticky="nw")
        icon_box.grid_propagate(False)
        icon_box.grid_columnconfigure(0, weight=1)
        icon_box.grid_rowconfigure(0, weight=1)
        ctk.CTkLabel(
            icon_box,
            text=icon,
            font=ui_font(18, "bold"),
            text_color=THEME["accent_gold"],
        ).grid(row=0, column=0)

        self.eyebrow_lbl = ctk.CTkLabel(
            left,
            text=eyebrow.upper(),
            font=ui_font(11, "bold"),
            text_color=THEME["accent_gold"],
            anchor="w",
        )
        self.eyebrow_lbl.grid(row=0, column=1, sticky="w")

        self.title_lbl = ctk.CTkLabel(
            left,
            text=title,
            font=ui_font(26, "bold"),
            text_color=THEME["text_main"],
            anchor="w",
        )
        self.title_lbl.grid(row=1, column=1, pady=(2, 4), sticky="w")

        self.subtitle_lbl = ctk.CTkLabel(
            left,
            text=subtitle,
            font=ui_font(13),
            text_color=THEME["text_muted"],
            justify="left",
            anchor="w",
        )
        self.subtitle_lbl.grid(row=2, column=0, columnspan=2, pady=(2, 0), sticky="ew")
        attach_dynamic_wrap(self.subtitle_lbl, left, horizontal_pad=20, min_wrap=220)

        if meta_text:
            self.meta_lbl = ctk.CTkLabel(
                left,
                text=meta_text,
                font=ui_font(11),
                text_color=THEME["text_dim"],
                anchor="w",
            )
            self.meta_lbl.grid(row=3, column=0, columnspan=2, pady=(8, 0), sticky="w")
        else:
            self.meta_lbl = None

        self.right_slot = ctk.CTkFrame(self, fg_color="transparent")
        self.right_slot.grid(row=0, column=1, padx=(0, 20), pady=18, sticky="e")


class KpiTile(ctk.CTkFrame):
    """Caja compacta de métrica KPI estilo TarkovIndex."""

    def __init__(
        self,
        master,
        eyebrow: str,
        value: str,
        subtitle: str = "",
        value_color: Optional[str] = None,
        on_click: Optional[Callable[[], None]] = None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=THEME["bg_row"],
            corner_radius=10,
            border_width=1,
            border_color=THEME["border"],
            **kwargs,
        )
        self._on_click = on_click
        self.grid_columnconfigure(0, weight=1)

        self.eyebrow_lbl = ctk.CTkLabel(
            self,
            text=eyebrow.upper(),
            font=ui_font(10, "bold"),
            text_color=THEME["text_dim"],
            anchor="w",
        )
        self.eyebrow_lbl.grid(row=0, column=0, padx=14, pady=(10, 2), sticky="w")

        self.value_lbl = ctk.CTkLabel(
            self,
            text=value,
            font=ui_font(20, "bold"),
            text_color=value_color or THEME["text_main"],
            anchor="w",
        )
        self.value_lbl.grid(row=1, column=0, padx=14, pady=(0, 2), sticky="w")

        self.subtitle_lbl = ctk.CTkLabel(
            self,
            text=subtitle,
            font=ui_font(11),
            text_color=THEME["text_muted"],
            anchor="w",
        )
        self.subtitle_lbl.grid(row=2, column=0, padx=14, pady=(0, 10), sticky="ew")
        attach_dynamic_wrap(self.subtitle_lbl, self, horizontal_pad=28, min_wrap=120)

        if callable(on_click):
            bind_card_hover(
                self,
                normal_border=THEME["border"],
                hover_border=get_hover_border(),
                normal_fg=THEME["bg_row"],
                hover_fg=THEME["bg_card_hover"],
            )
            self._bind_click(self)

    def _bind_click(self, widget) -> None:
        try:
            widget.configure(cursor="hand2")
        except Exception:
            pass
        widget.bind("<Button-1>", lambda _e: self._on_click(), add="+")
        for child in widget.winfo_children():
            self._bind_click(child)

    def set_value(
        self,
        value: str,
        subtitle: Optional[str] = None,
        value_color: Optional[str] = None,
    ) -> None:
        if not self.winfo_exists():
            return
        cfg = {"text": value}
        if value_color is not None:
            cfg["text_color"] = value_color
        self.value_lbl.configure(**cfg)
        if subtitle is not None:
            self.subtitle_lbl.configure(text=subtitle)


class IndexCard(ctk.CTkFrame):
    """Tarjeta de catálogo de 3 capas estilo TarkovIndex (sin textos ni iconos superpuestos)."""

    def __init__(
        self,
        master,
        icon: str,
        eyebrow: str,
        title: str,
        description: str,
        footer_text: str = "",
        on_click: Optional[Callable[[], None]] = None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=THEME["bg_card"],
            corner_radius=10,
            border_width=1,
            border_color=THEME["border"],
            **kwargs,
        )
        self._on_click = on_click
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Capa 1: Icono + Eyebrow + Flecha
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")
        top.grid_columnconfigure(1, weight=1)

        ico_box = ctk.CTkFrame(
            top,
            width=32,
            height=32,
            corner_radius=8,
            fg_color=THEME["bg_row"],
            border_width=1,
            border_color=THEME["border_alt"],
        )
        ico_box.grid(row=0, column=0, padx=(0, 10), sticky="w")
        ico_box.grid_propagate(False)
        ico_box.grid_columnconfigure(0, weight=1)
        ico_box.grid_rowconfigure(0, weight=1)
        ctk.CTkLabel(
            ico_box, text=icon, font=ui_font(15, "bold"), text_color=THEME["accent_gold"]
        ).grid(row=0, column=0)

        ctk.CTkLabel(
            top,
            text=eyebrow.upper(),
            font=ui_font(10, "bold"),
            text_color=THEME["text_dim"],
            anchor="w",
        ).grid(row=0, column=1, sticky="w")

        ctk.CTkLabel(
            top,
            text="↗",
            font=ui_font(13, "bold"),
            text_color=THEME["accent_gold"],
            anchor="e",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        # Capa 2: Título + Descripción
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.grid(row=1, column=0, padx=16, pady=(0, 10), sticky="nsew")
        mid.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            mid,
            text=title,
            font=ui_font(15, "bold"),
            text_color=THEME["text_main"],
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        desc_lbl = ctk.CTkLabel(
            mid,
            text=description,
            font=ui_font(12),
            text_color=THEME["text_muted"],
            justify="left",
            anchor="w",
        )
        desc_lbl.grid(row=1, column=0, pady=(4, 0), sticky="ew")
        attach_dynamic_wrap(desc_lbl, self, horizontal_pad=34, min_wrap=160)

        # Capa 3: Línea separadora + Metadata inferior
        if footer_text:
            ctk.CTkFrame(self, height=1, fg_color=THEME["border_soft"]).grid(
                row=2, column=0, padx=16, sticky="ew"
            )
            ctk.CTkLabel(
                self,
                text=footer_text,
                font=ui_font(11, "bold"),
                text_color=THEME["text_dim"],
                anchor="w",
            ).grid(row=3, column=0, padx=16, pady=(8, 12), sticky="w")
        else:
            ctk.CTkFrame(self, height=6, fg_color="transparent").grid(row=2, column=0)

        bind_card_hover(
            self,
            normal_border=THEME["border"],
            hover_border=get_hover_border(),
            normal_fg=THEME["bg_card"],
            hover_fg=THEME["bg_card_hover"],
        )
        if callable(on_click):
            self._bind_click(self)

    def _bind_click(self, widget) -> None:
        if isinstance(widget, ctk.CTkButton):
            return
        try:
            widget.configure(cursor="hand2")
        except Exception:
            pass
        widget.bind("<Button-1>", lambda _e: self._on_click(), add="+")
        for child in widget.winfo_children():
            self._bind_click(child)


class ResponsiveGrid(ctk.CTkFrame):
    """Grilla responsiva que recalcula columnas según el ancho real para evitar solapamientos."""

    def __init__(
        self,
        master,
        min_col_width: int = 300,
        max_cols: int = 3,
        gap: int = 12,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.min_col_width = max(120, int(min_col_width))
        self.max_cols = max(1, int(max_cols))
        self.gap = max(4, int(gap))
        self._items: List[ctk.CTkBaseClass] = []
        self._current_cols: int = 0
        self._last_cfg_w: int = 0
        self._relayout_after_id: Optional[str] = None
        self.bind("<Configure>", self._on_configure, add="+")

    def _on_configure(self, event=None) -> None:
        if event is not None:
            w = getattr(event, "width", 0)
            if w <= 20 or abs(w - self._last_cfg_w) < 12:
                return
            self._last_cfg_w = w
        if self._relayout_after_id is not None:
            try:
                self.after_cancel(self._relayout_after_id)
            except Exception:
                pass
        try:
            if self.winfo_exists():
                self._relayout_after_id = self.after(50, self.relayout)
        except Exception:
            pass

    def clear(self) -> None:
        for w in self._items:
            try:
                w.destroy()
            except Exception:
                pass
        self._items.clear()
        self._current_cols = 0

    def add_item(self, widget: ctk.CTkBaseClass, layout_now: bool = False) -> ctk.CTkBaseClass:
        self._items.append(widget)
        if layout_now:
            self.relayout(force=True)
        return widget

    def _compute_cols(self) -> int:
        w = self.winfo_width()
        if w <= 20 and self.master is not None:
            try:
                w = max(0, self.master.winfo_width() - 48)
            except Exception:
                w = 0
        if w <= 20:
            logical_w = 960
        else:
            scaling = self._get_widget_scaling() if hasattr(self, "_get_widget_scaling") else 1.0
            logical_w = int(w / max(0.5, scaling))
        cols = (logical_w + self.gap) // (self.min_col_width + self.gap)
        return max(1, min(self.max_cols, int(cols)))

    def relayout(self, force: bool = False) -> None:
        self._relayout_after_id = None
        if not self.winfo_exists():
            return
        cols = self._compute_cols()
        if not force and cols == self._current_cols:
            return
        self._current_cols = cols

        for w in self._items:
            try:
                w.grid_forget()
            except Exception:
                pass

        for c in range(self.max_cols + 1):
            self.grid_columnconfigure(c, weight=0, uniform="")
        for c in range(cols):
            self.grid_columnconfigure(c, weight=1, uniform="rgrid")

        half_gap = self.gap // 2
        for idx, w in enumerate(self._items):
            r = idx // cols
            c = idx % cols
            pad_l = 0 if c == 0 else half_gap
            pad_r = 0 if c == cols - 1 else half_gap
            w.grid(row=r, column=c, padx=(pad_l, pad_r), pady=(0, self.gap), sticky="nsew")


class SegmentedBar(ctk.CTkFrame):
    """Selector de sub-vistas estilo TarkovIndex (pill activa en dorado)."""

    def __init__(
        self,
        master,
        items: Sequence[Tuple[str, str]],
        active_key: str = "",
        on_change: Optional[Callable[[str], None]] = None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=THEME["bg_deep"],
            corner_radius=10,
            border_width=1,
            border_color=THEME["border"],
            **kwargs,
        )
        self._on_change = on_change
        self._buttons: dict[str, ctk.CTkButton] = {}
        self._active_key = active_key or (items[0][0] if items else "")

        for idx, (key, label) in enumerate(items):
            btn = ctk.CTkButton(
                self,
                text=label,
                height=30,
                corner_radius=8,
                font=ui_font(12, "bold"),
                border_width=0,
                command=lambda k=key: self._select(k),
            )
            btn.grid(row=0, column=idx, padx=3, pady=3)
            self._buttons[key] = btn

        self.set_active(self._active_key)

    def _select(self, key: str) -> None:
        if key == self._active_key:
            return
        self.set_active(key)
        if callable(self._on_change):
            self._on_change(key)

    def set_active(self, key: str) -> None:
        self._active_key = key
        ink = get_accent_ink()
        for k, btn in self._buttons.items():
            if not btn.winfo_exists():
                continue
            if k == key:
                btn.configure(
                    fg_color=THEME["accent_gold"],
                    hover_color=THEME["accent_gold"],
                    text_color=ink,
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=THEME["bg_card_hover"],
                    text_color=THEME["text_muted"],
                )


class StatBarRow(ctk.CTkFrame):
    """Barra de estadística con color semántico (oro daño, verde penetración, azul blindaje)."""

    def __init__(
        self,
        master,
        label: str,
        value_text: str,
        ratio: float,
        bar_color: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top, text=label, font=ui_font(11, "bold"), text_color=THEME["text_dim"], anchor="w"
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            top, text=value_text, font=ui_font(11, "bold", mono=True), text_color=THEME["text_main"], anchor="e"
        ).grid(row=0, column=1, sticky="e")

        bar = ctk.CTkProgressBar(
            self,
            height=6,
            corner_radius=3,
            fg_color=THEME["bg_inset"],
            progress_color=bar_color or THEME["accent_gold"],
        )
        bar.set(max(0.0, min(1.0, float(ratio))))
        bar.grid(row=1, column=0, pady=(3, 0), sticky="ew")


class EmptyStateCard(ctk.CTkFrame):
    """Estado vacío centrado con título, mensaje y acción opcional."""

    def __init__(
        self,
        master,
        title: str,
        message: str,
        action_label: str = "",
        on_action: Optional[Callable[[], None]] = None,
        **kwargs,
    ):
        super().__init__(
            master,
            fg_color=THEME["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=THEME["border"],
            **kwargs,
        )
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            self, text=title, font=ui_font(16, "bold"), text_color=THEME["text_main"]
        ).grid(row=0, column=0, padx=20, pady=(20, 6))

        msg_lbl = ctk.CTkLabel(
            self,
            text=message,
            font=ui_font(12),
            text_color=THEME["text_muted"],
            justify="center",
        )
        msg_lbl.grid(row=1, column=0, padx=24, pady=(0, 14), sticky="ew")
        attach_dynamic_wrap(msg_lbl, self, horizontal_pad=48, min_wrap=200)

        if action_label and callable(on_action):
            ctk.CTkButton(
                self,
                text=action_label,
                height=32,
                corner_radius=8,
                fg_color=THEME["accent_gold"],
                hover_color=THEME["accent_yellow"],
                text_color=get_accent_ink(),
                font=ui_font(12, "bold"),
                command=on_action,
            ).grid(row=2, column=0, pady=(0, 20))
