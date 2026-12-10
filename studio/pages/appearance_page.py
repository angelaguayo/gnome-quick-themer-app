"""
Appearance Page — Icons, Cursors, System Fonts, Text Scaling, and Hinting
(replaces GNOME Tweaks directly inside GNOME Theme Studio).
"""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Pango", "1.0")
from gi.repository import Gtk, Adw, Pango

from studio.services import system_settings


HINTING_OPTIONS = [
    ("none", "Ninguno"),
    ("slight", "Ligero (Recomendado)"),
    ("medium", "Medio"),
    ("full", "Completo"),
]

ANTIALIAS_OPTIONS = [
    ("none", "Desactivado"),
    ("grayscale", "Escala de grises (Recomendado)"),
    ("rgba", "Subpíxel (RGBA)"),
]


class AppearancePage(Adw.PreferencesPage):
    """Icon themes, cursor themes, fonts, and rendering settings."""

    def __init__(self, on_toast):
        super().__init__()
        self.on_toast = on_toast
        self._syncing = False

        self._icon_themes = system_settings.list_icon_themes()
        self._cursor_themes = system_settings.list_cursor_themes()

        # Group 1: Icons & Cursors
        ic_group = Adw.PreferencesGroup(
            title="Iconos y Cursores",
            description="Los cambios se aplican inmediatamente en todo GNOME.",
        )

        self.icon_row = Adw.ComboRow(title="Tema de Iconos")
        self.icon_row.set_model(Gtk.StringList.new(self._icon_themes))
        self.icon_row.connect("notify::selected", self._on_icon_changed)
        ic_group.add(self.icon_row)

        self.cursor_row = Adw.ComboRow(title="Tema de Cursor")
        self.cursor_row.set_model(Gtk.StringList.new(self._cursor_themes))
        self.cursor_row.connect("notify::selected", self._on_cursor_changed)
        ic_group.add(self.cursor_row)

        self.cursor_size_row = Adw.SpinRow.new_with_range(16, 64, 4)
        self.cursor_size_row.set_title("Tamaño del Cursor (px)")
        self.cursor_size_row.connect("notify::value", self._on_cursor_size_changed)
        ic_group.add(self.cursor_size_row)
        self.add(ic_group)

        # Group 2: Typography
        font_group = Adw.PreferencesGroup(
            title="Tipografía del Sistema",
            description="Personaliza las fuentes de interfaz, terminal y títulos.",
        )
        font_dialog = Gtk.FontDialog()

        self.font_buttons: dict[tuple[str, str], Gtk.FontDialogButton] = {}
        font_defs = [
            ("org.gnome.desktop.interface", "font-name", "Fuente de Interfaz"),
            ("org.gnome.desktop.interface", "document-font-name", "Fuente de Documentos"),
            ("org.gnome.desktop.interface", "monospace-font-name", "Fuente Monoespaciada (Terminal)"),
            ("org.gnome.desktop.wm.preferences", "titlebar-font", "Fuente de Barra de Título"),
        ]
        for schema, key, title in font_defs:
            row = Adw.ActionRow(title=title)
            btn = Gtk.FontDialogButton(dialog=font_dialog)
            btn.set_valign(Gtk.Align.CENTER)
            btn.connect("notify::font-desc", self._on_font_changed, schema, key)
            row.add_suffix(btn)
            font_group.add(row)
            self.font_buttons[(schema, key)] = btn

        self.scale_row = Adw.SpinRow.new_with_range(0.75, 2.00, 0.05)
        self.scale_row.set_digits(2)
        self.scale_row.set_title("Factor de Escala de Texto")
        self.scale_row.set_subtitle("1.00 es el tamaño estándar")
        self.scale_row.connect("notify::value", self._on_scale_changed)
        font_group.add(self.scale_row)

        self.hinting_row = Adw.ComboRow(title="Hinting de Fuentes")
        self.hinting_row.set_model(Gtk.StringList.new([lbl for _, lbl in HINTING_OPTIONS]))
        self.hinting_row.connect("notify::selected", self._on_hinting_changed)
        font_group.add(self.hinting_row)

        self.aa_row = Adw.ComboRow(title="Suavizado (Antialiasing)")
        self.aa_row.set_model(Gtk.StringList.new([lbl for _, lbl in ANTIALIAS_OPTIONS]))
        self.aa_row.connect("notify::selected", self._on_aa_changed)
        font_group.add(self.aa_row)
        self.add(font_group)

        self.refresh()

    def refresh(self):
        self._syncing = True
        try:
            state = system_settings.get_appearance_state()

            if state["icon_theme"] in self._icon_themes:
                self.icon_row.set_selected(self._icon_themes.index(state["icon_theme"]))
            if state["cursor_theme"] in self._cursor_themes:
                self.cursor_row.set_selected(self._cursor_themes.index(state["cursor_theme"]))
            self.cursor_size_row.set_value(int(state["cursor_size"]))

            font_map = {
                ("org.gnome.desktop.interface", "font-name"): state["font_name"],
                ("org.gnome.desktop.interface", "document-font-name"): state["document_font_name"],
                ("org.gnome.desktop.interface", "monospace-font-name"): state["monospace_font_name"],
                ("org.gnome.desktop.wm.preferences", "titlebar-font"): state["titlebar_font"],
            }
            for k, btn in self.font_buttons.items():
                desc = Pango.FontDescription.from_string(font_map[k])
                btn.set_font_desc(desc)

            self.scale_row.set_value(float(state["text_scaling_factor"]))
            for idx, (val, _) in enumerate(HINTING_OPTIONS):
                if val == state["font_hinting"]:
                    self.hinting_row.set_selected(idx)
                    break
            for idx, (val, _) in enumerate(ANTIALIAS_OPTIONS):
                if val == state["font_antialiasing"]:
                    self.aa_row.set_selected(idx)
                    break
        finally:
            self._syncing = False

    def _on_icon_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(self._icon_themes):
                name = self._icon_themes[idx]
                system_settings.set_key("org.gnome.desktop.interface", "icon-theme", name)
                self.on_toast(f"Iconos cambiados a '{name}'.")

    def _on_cursor_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(self._cursor_themes):
                name = self._cursor_themes[idx]
                system_settings.set_key("org.gnome.desktop.interface", "cursor-theme", name)
                self.on_toast(f"Cursor cambiado a '{name}'.")

    def _on_cursor_size_changed(self, row, _pspec):
        if not self._syncing:
            system_settings.set_key("org.gnome.desktop.interface", "cursor-size", int(row.get_value()))

    def _on_font_changed(self, btn, _pspec, schema: str, key: str):
        if not self._syncing:
            desc = btn.get_font_desc()
            if desc is not None:
                system_settings.set_key(schema, key, desc.to_string())

    def _on_scale_changed(self, row, _pspec):
        if not self._syncing:
            system_settings.set_key("org.gnome.desktop.interface", "text-scaling-factor", round(float(row.get_value()), 2))

    def _on_hinting_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(HINTING_OPTIONS):
                system_settings.set_key("org.gnome.desktop.interface", "font-hinting", HINTING_OPTIONS[idx][0])

    def _on_aa_changed(self, row, _pspec):
        if not self._syncing:
            idx = row.get_selected()
            if 0 <= idx < len(ANTIALIAS_OPTIONS):
                system_settings.set_key("org.gnome.desktop.interface", "font-antialiasing", ANTIALIAS_OPTIONS[idx][0])
