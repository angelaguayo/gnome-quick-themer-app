"""
Presets Page — Browse, search, filter, preview, and 1-click apply presets.
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk, Adw, Gdk

from engine import presets as presets_mgr


class PresetsPage(Gtk.Box):
    """Preset gallery with search, dark/light/custom filters, and swatches."""

    def __init__(self, on_select_preset, on_apply_preset, on_toast):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.on_select_preset = on_select_preset
        self.on_apply_preset = on_apply_preset
        self.on_toast = on_toast
        self.filter_mode = "all"
        self.search_text = ""

        # Top toolbar: search + filter buttons
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        toolbar.set_margin_top(12)
        toolbar.set_margin_bottom(8)
        toolbar.set_margin_start(16)
        toolbar.set_margin_end(16)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Buscar preset por nombre...")
        self.search_entry.set_hexpand(True)
        self.search_entry.connect("search-changed", self._on_search_changed)
        toolbar.append(self.search_entry)

        filter_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=0)
        filter_box.add_css_class("linked")
        self._filter_btns = {}
        for key, label in [("all", "Todos"), ("dark", "Oscuros"), ("light", "Claros"), ("custom", "Propios")]:
            btn = Gtk.ToggleButton(label=label)
            btn.set_active(key == "all")
            btn.connect("toggled", self._on_filter_toggled, key)
            filter_box.append(btn)
            self._filter_btns[key] = btn
        toolbar.append(filter_box)
        self.append(toolbar)

        # Scrollable list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        clamp = Adw.Clamp(maximum_size=900, tightening_threshold=600)
        clamp.set_margin_top(8)
        clamp.set_margin_bottom(24)
        clamp.set_margin_start(16)
        clamp.set_margin_end(16)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        self.listbox.add_css_class("boxed-list")
        clamp.set_child(self.listbox)
        scrolled.set_child(clamp)
        self.append(scrolled)

        self.refresh()

    def _on_search_changed(self, entry):
        self.search_text = entry.get_text().strip().lower()
        self.refresh()

    def _on_filter_toggled(self, btn, mode):
        if not btn.get_active():
            if self.filter_mode == mode:
                btn.set_active(True)
            return
        self.filter_mode = mode
        for k, other in self._filter_btns.items():
            if k != mode and other.get_active():
                other.set_active(False)
        self.refresh()

    def refresh(self):
        while True:
            row = self.listbox.get_row_at_index(0)
            if row is None:
                break
            self.listbox.remove(row)

        all_presets = presets_mgr.load_presets()
        user_presets = presets_mgr.get_user_presets()

        count = 0
        for name in sorted(all_presets.keys(), key=str.lower):
            cfg = all_presets[name]
            is_custom = name in user_presets
            scheme = cfg.get("color_scheme", "dark")

            if self.filter_mode == "dark" and scheme != "dark":
                continue
            if self.filter_mode == "light" and scheme != "light":
                continue
            if self.filter_mode == "custom" and not is_custom:
                continue
            if self.search_text and self.search_text not in name.lower():
                continue

            row = self._build_preset_row(name, cfg, is_custom)
            self.listbox.append(row)
            count += 1

        if count == 0:
            empty = Adw.ActionRow(
                title="Sin resultados",
                subtitle="Prueba con otro filtro o crea un preset nuevo en Studio."
            )
            self.listbox.append(empty)

    def _build_preset_row(self, name: str, cfg: dict, is_custom: bool) -> Adw.ActionRow:
        scheme_label = "Claro" if cfg.get("color_scheme") == "light" else "Oscuro"
        badge = f"{scheme_label} • Personalizado" if is_custom else scheme_label
        wp_path = str(cfg.get("wallpaper_path") or "").strip()
        if wp_path:
            wp_label = f"{os.path.basename(wp_path)} (Predefinido)"
        else:
            wp_style = cfg.get("wallpaper_style", "abstract_waves")
            wp_label = f"{wp_style} (SVG)"

        row = Adw.ActionRow(
            title=name,
            subtitle=f"{badge} • Wallpaper: {wp_label}",
        )
        row.set_activatable(True)
        row.connect("activated", lambda _r: self.on_select_preset(name, cfg))

        # Swatch preview box
        swatches = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
        swatches.set_valign(Gtk.Align.CENTER)
        for key in ("window_bg", "sidebar_bg", "accent_color", "accent_secondary", "text_primary"):
            color_hex = cfg.get(key, "#888888")
            dot = Gtk.DrawingArea()
            dot.set_size_request(16, 16)
            dot.set_draw_func(self._draw_dot, color_hex)
            swatches.append(dot)
        row.add_prefix(swatches)

        # Action buttons
        if is_custom:
            del_btn = Gtk.Button(icon_name="user-trash-symbolic")
            del_btn.set_valign(Gtk.Align.CENTER)
            del_btn.add_css_class("flat")
            del_btn.set_tooltip_text("Eliminar preset personalizado")
            del_btn.connect("clicked", self._on_delete_clicked, name)
            row.add_suffix(del_btn)

        edit_btn = Gtk.Button(icon_name="document-edit-symbolic")
        edit_btn.set_valign(Gtk.Align.CENTER)
        edit_btn.add_css_class("flat")
        edit_btn.set_tooltip_text("Cargar en Studio para editar")
        edit_btn.connect("clicked", lambda _b: self.on_select_preset(name, cfg))
        row.add_suffix(edit_btn)

        apply_btn = Gtk.Button(label="Aplicar")
        apply_btn.set_valign(Gtk.Align.CENTER)
        apply_btn.add_css_class("suggested-action")
        apply_btn.connect("clicked", lambda _b: self.on_apply_preset(name, cfg))
        row.add_suffix(apply_btn)

        return row

    @staticmethod
    def _draw_dot(area, cr, width, height, hex_color):
        rgba = Gdk.RGBA()
        if not rgba.parse(hex_color):
            rgba.parse("#888888")
        cr.arc(width / 2, height / 2, min(width, height) / 2 - 1, 0, 6.283185)
        cr.set_source_rgba(rgba.red, rgba.green, rgba.blue, 1.0)
        cr.fill_preserve()
        cr.set_source_rgba(0.5, 0.5, 0.5, 0.35)
        cr.set_line_width(1.0)
        cr.stroke()

    def _on_delete_clicked(self, _btn, name: str):
        if presets_mgr.delete_custom_preset(name):
            self.on_toast(f"Preset '{name}' eliminado.")
            self.refresh()
        else:
            self.on_toast(f"No se pudo eliminar '{name}'.")
