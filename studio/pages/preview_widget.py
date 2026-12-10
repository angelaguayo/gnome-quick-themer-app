"""
Live Preview Widget — Renders an isolated miniature Libadwaita window
reflecting active colors, border radius, border width, and window controls.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Gdk


class LivePreviewWidget(Gtk.Box):
    """Compact live preview mockup of a themed GNOME / Libadwaita window."""

    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.add_css_class("studio-preview-container")
        self._provider = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            self._provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 10,
        )

        # Outer window frame
        self.window_frame = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        self.window_frame.add_css_class("studio-pv-window")
        self.window_frame.set_hexpand(True)
        self.window_frame.set_size_request(-1, 150)

        # Sidebar
        self.sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.sidebar.add_css_class("studio-pv-sidebar")
        self.sidebar.set_size_request(130, -1)
        self.sidebar.set_margin_top(0)
        self.sidebar.set_margin_bottom(0)

        sb_title = Gtk.Label(label="Archivos", xalign=0)
        sb_title.add_css_class("studio-pv-title")
        self.sidebar.append(sb_title)

        for idx, item in enumerate(["Recientes", "Inicio", "Documentos"]):
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            row.add_css_class("studio-pv-nav-active" if idx == 1 else "studio-pv-nav")
            lbl = Gtk.Label(label=item, xalign=0)
            row.append(lbl)
            self.sidebar.append(row)

        # Main content area
        self.content_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.content_col.set_hexpand(True)

        # Headerbar
        self.headerbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.headerbar.add_css_class("studio-pv-header")

        self.controls_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
        self.controls_box.set_valign(Gtk.Align.CENTER)
        self.btn_close = Gtk.Box()
        self.btn_close.add_css_class("studio-pv-dot")
        self.btn_close.add_css_class("studio-pv-dot-close")
        self.btn_min = Gtk.Box()
        self.btn_min.add_css_class("studio-pv-dot")
        self.btn_min.add_css_class("studio-pv-dot-min")
        self.btn_max = Gtk.Box()
        self.btn_max.add_css_class("studio-pv-dot")
        self.btn_max.add_css_class("studio-pv-dot-max")
        self.controls_box.append(self.btn_min)
        self.controls_box.append(self.btn_max)
        self.controls_box.append(self.btn_close)

        self.header_title = Gtk.Label(label="Vista Previa en Vivo")
        self.header_title.set_hexpand(True)
        self.header_title.add_css_class("studio-pv-title")

        self.headerbar.append(self.header_title)
        self.headerbar.append(self.controls_box)

        # Body card
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        body.set_margin_top(10)
        body.set_margin_bottom(10)
        body.set_margin_start(12)
        body.set_margin_end(12)

        self.card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.card.add_css_class("studio-pv-card")

        text_col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        text_col.set_hexpand(True)
        self.lbl_primary = Gtk.Label(label="Elemento de interfaz", xalign=0)
        self.lbl_primary.add_css_class("studio-pv-text")
        self.lbl_muted = Gtk.Label(label="Subtítulo con texto atenuado", xalign=0)
        self.lbl_muted.add_css_class("studio-pv-muted")
        text_col.append(self.lbl_primary)
        text_col.append(self.lbl_muted)

        self.accent_btn = Gtk.Label(label="Aplicar")
        self.accent_btn.add_css_class("studio-pv-accent-btn")
        self.accent_btn.set_valign(Gtk.Align.CENTER)

        self.card.append(text_col)
        self.card.append(self.accent_btn)
        body.append(self.card)

        self.content_col.append(self.headerbar)
        self.content_col.append(body)

        self.window_frame.append(self.sidebar)
        self.window_frame.append(self.content_col)
        self.append(self.window_frame)

    def update_preview(self, config: dict) -> None:
        """Updates preview CSS and control layout from a preset/config dict."""
        win_bg = config.get("window_bg", "#2d353b")
        sb_bg = config.get("sidebar_bg", "#272e33")
        hb_bg = config.get("headerbar_bg", "#232a2e")
        surface = config.get("surface_elevated", "#343f44")
        accent = config.get("accent_color", "#a7c080")
        accent_fg = config.get("accent_fg", "#1a201c")
        text = config.get("text_primary", "#d3c6aa")
        muted = config.get("text_muted", "#859289")
        border = config.get("border_color", "#3d484d")

        win_r = int(config.get("window_radius", 12))
        btn_r = int(config.get("button_radius", 8))
        bw = int(config.get("border_width", 1))
        ctrl_size = max(10, min(18, int(config.get("window_controls_size", 13))))
        ctrl_style = config.get("window_controls_style", "traffic-hover")
        layout = config.get("button_layout", "right")

        # Reorder controls left/right
        self.headerbar.remove(self.controls_box)
        self.headerbar.remove(self.header_title)
        if layout.startswith("left"):
            self.headerbar.append(self.controls_box)
            self.headerbar.append(self.header_title)
        else:
            self.headerbar.append(self.header_title)
            self.headerbar.append(self.controls_box)

        compact = "compact" in layout
        self.btn_min.set_visible(not compact)
        self.btn_max.set_visible(not compact)

        if ctrl_style == "adwaita":
            close_c = muted
            min_c = muted
            max_c = muted
        else:
            close_c = "#ed6a5e"
            min_c = "#f4bf4f"
            max_c = "#61c554"

        css = f"""
        .studio-pv-window {{
            background-color: {win_bg};
            border: {bw}px solid {border};
            border-radius: {win_r}px;
            color: {text};
        }}
        .studio-pv-sidebar {{
            background-color: {sb_bg};
            border-right: 1px solid {border};
            border-top-left-radius: {win_r}px;
            border-bottom-left-radius: {win_r}px;
            padding: 10px;
        }}
        .studio-pv-header {{
            background-color: {hb_bg};
            border-bottom: 1px solid {border};
            border-top-right-radius: {win_r}px;
            padding: 8px 12px;
        }}
        .studio-pv-title {{
            font-weight: 700;
            font-size: 12px;
            color: {text};
        }}
        .studio-pv-nav {{
            padding: 4px 8px;
            border-radius: {btn_r}px;
            color: {muted};
            font-size: 11px;
        }}
        .studio-pv-nav-active {{
            padding: 4px 8px;
            border-radius: {btn_r}px;
            background-color: {surface};
            color: {accent};
            font-weight: 600;
            font-size: 11px;
        }}
        .studio-pv-card {{
            background-color: {surface};
            border: {bw}px solid {border};
            border-radius: {min(16, win_r)}px;
            padding: 10px 12px;
        }}
        .studio-pv-text {{
            color: {text};
            font-weight: 600;
            font-size: 12px;
        }}
        .studio-pv-muted {{
            color: {muted};
            font-size: 11px;
        }}
        .studio-pv-accent-btn {{
            background-color: {accent};
            color: {accent_fg};
            border-radius: {btn_r}px;
            padding: 5px 12px;
            font-weight: 700;
            font-size: 11px;
        }}
        .studio-pv-dot {{
            min-width: {ctrl_size}px;
            min-height: {ctrl_size}px;
            border-radius: 99px;
        }}
        .studio-pv-dot-close {{ background-color: {close_c}; }}
        .studio-pv-dot-min {{ background-color: {min_c}; }}
        .studio-pv-dot-max {{ background-color: {max_c}; }}
        """
        self._provider.load_from_string(css)
